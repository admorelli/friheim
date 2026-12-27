#!/usr/bin/env bash
# Friheim blue/green deploy (Allan, 2026-12-26): put the new server
# beside the old one, send new traffic to the new one through the TLS
# gateway, and take the old one down only once it has 0 characters.
# No restart ever disconnects a player who is already in game.
#
# Usage (from the umbrella/live tree root):
#   scripts/blue-green-deploy.sh bootstrap [--force]
#       One-time: recreate the gateway with hot-reloadable routes +
#       status files. Refuses while players are online (the gateway
#       restart itself would drop spliced connections).
#   scripts/blue-green-deploy.sh deploy <pure|swift|storm> <image>
#                                [--drain-timeout SECONDS] [--keep-old]
#       Start the inactive generation with <image> beside the active
#       one (same realm database, no published ports), wait until it
#       is ready, flip the gateway routes file, then drain the old
#       generation: wait for 0 gateway splices and stop/remove it.
#       On drain timeout the old generation keeps running; finish
#       later with `drain`. Never kills a backend with players.
#   scripts/blue-green-deploy.sh drain <realm> [--timeout SECONDS]
#   scripts/blue-green-deploy.sh rollback <realm>
#       Flip routes back to the other generation if it still runs.
#   scripts/blue-green-deploy.sh status
#
# Safety: both generations share the realm database during the drain.
# The gateway refuses a second in-game session for the same account
# on the other generation (ERR account-in-game). Direct backend
# ports stay loopback/dev-only; production exposes only the gateway.
# Do not deploy during WoE: both map-servers would run castle timers
# against the same database.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STATE_DIR="${FRIHEIM_BG_STATE_DIR:-$ROOT/gateway/.local/blue-green}"
ROUTES="$STATE_DIR/routes.json"
STATUS="$STATE_DIR/status.json"
GATEWAY_IMAGE="${FRIHEIM_GATEWAY_IMAGE:-localhost/friheim-gateway:blue-green}"
DRAIN_TIMEOUT=1800

realm_network() {
  case "$1" in
    pure)  echo "ro-vanilla_default" ;;
    swift) echo "friheim-swift_default" ;;
    storm) echo "friheim-storm_default" ;;
    *) echo "unknown realm: $1" >&2; exit 2 ;;
  esac
}
realm_ports() { # login char map (inside the container)
  case "$1" in
    pure)  echo "6900 6121 5121" ;;
    swift) echo "26900 26121 25121" ;;
    storm) echo "36900 36121 35121" ;;
  esac
}
realm_compose_file() {
  case "$1" in
    pure)  echo "docker-compose.argon2id.yml" ;;
    swift) echo "docker-compose.swift.yml" ;;
    storm) echo "docker-compose.storm.yml" ;;
  esac
}
initial_container() {
  case "$1" in
    pure)  echo "ro-vanilla_server_1" ;;
    swift) echo "friheim-swift_server_1" ;;
    storm) echo "friheim-storm_server_1" ;;
  esac
}

routes_py() { python3 - "$ROUTES" "$@"; }

active_gen() {
  routes_py "$1" <<'PY'
import json, sys
routes = json.load(open(sys.argv[1]))
print(routes[sys.argv[2]]["active"])
PY
}
active_host() {
  routes_py "$1" <<'PY'
import json, sys
routes = json.load(open(sys.argv[1]))
realm = routes[sys.argv[2]]
print(realm["backends"][realm["active"]]["host"])
PY
}
other_gen() { [ "$1" = "blue" ] && echo "green" || echo "blue"; }

write_initial_routes() {
  mkdir -p "$STATE_DIR"
  [ -f "$ROUTES" ] && return 0
  python3 - "$ROUTES" <<'PY'
import json, os, sys
topology = {
    "pure":  ("ro-vanilla_server_1", 6900, 6121, 5121),
    "swift": ("friheim-swift_server_1", 26900, 26121, 25121),
    "storm": ("friheim-storm_server_1", 36900, 36121, 35121),
}
routes = {realm: {"active": "blue", "backends": {"blue": {
    "host": host, "login": login, "char": char, "map": map_}}}
    for realm, (host, login, char, map_) in topology.items()}
tmp = sys.argv[1] + ".tmp"
with open(tmp, "w") as f:
    json.dump(routes, f, indent=2)
os.replace(tmp, sys.argv[1])
PY
  echo "routes initialised: $ROUTES (active=blue everywhere)"
}

players_online() {
  local total=0 port n
  for port in 18773 18774 18775; do
    n="$(curl -s -m 3 "http://127.0.0.1:$port/api/status" \
         | python3 -c 'import json,sys; print(json.load(sys.stdin).get("playersOnline",0))' \
         2>/dev/null || echo 0)"
    total=$((total + n))
  done
  echo "$total"
}

cmd_bootstrap() {
  local force=0
  [ "${1:-}" = "--force" ] && force=1
  write_initial_routes
  local online; online="$(players_online)"
  if [ "$online" != "0" ] && [ "$force" != "1" ]; then
    echo "refusing bootstrap: $online player(s) online; recreating the" >&2
    echo "gateway would drop their connections. Retry at 0 or --force." >&2
    exit 3
  fi
  local local_dir="$ROOT/gateway/.local"
  podman rm -f friheim-gateway >/dev/null 2>&1 || true
  # keep-id + own uid: key.pem/gateway-secret are 0600 muse-runner;
  # as nobody in rootless userns the gateway crash-looped on them.
  podman run -d --name friheim-gateway \
    --userns=keep-id --user "$(id -u):$(id -g)" \
    --restart unless-stopped --read-only --cap-drop ALL \
    --security-opt no-new-privileges \
    --network ro-vanilla_default \
    --network friheim-swift_default \
    --network friheim-storm_default \
    --network friheim-web \
    -p 127.0.0.1:16901:16901 -p 127.0.0.1:16902:16902 \
    -p 127.0.0.1:16903:16903 \
    -v "$local_dir/cert.pem:/run/secrets/gateway-cert.pem:ro" \
    -v "$local_dir/key.pem:/run/secrets/gateway-key.pem:ro" \
    -v "$local_dir/gateway-secret:/run/secrets/gateway-api-secret:ro" \
    -v "$STATE_DIR:/run/friheim:rw" \
    -e FRIHEIM_GW_HOST=0.0.0.0 \
    -e FRIHEIM_GW_LOGIN_PORT=16901 \
    -e FRIHEIM_GW_CHAR_PORT=16902 \
    -e FRIHEIM_GW_MAP_PORT=16903 \
    -e FRIHEIM_GW_CERT=/run/secrets/gateway-cert.pem \
    -e FRIHEIM_GW_KEY=/run/secrets/gateway-key.pem \
    -e FRIHEIM_GW_ROUTES_FILE=/run/friheim/routes.json \
    -e FRIHEIM_GW_STATUS_FILE=/run/friheim/status.json \
    -e FRIHEIM_GW_VALIDATE_URL=http://friheim-main-api:8081/internal/gateway/validate-game-ticket \
    -e FRIHEIM_GW_VALIDATE_SECRET_FILE=/run/secrets/gateway-api-secret \
    -e FRIHEIM_GW_VALIDATE_ALLOW_HTTP_INTERNAL=1 \
    "$GATEWAY_IMAGE" >/dev/null
  for _ in $(seq 1 30); do
    [ -f "$STATUS" ] && break
    sleep 1
  done
  podman logs friheim-gateway 2>&1 | tail -2
  cmd_status
}

wait_ready() { # container login char map
  local container="$1" login="$2" char="$3" map="$4" i
  for i in $(seq 1 90); do
    if podman exec "$container" bash -c \
        "grep -q \"Server is 'ready'\" log/map.log \
         && (exec 3<>/dev/tcp/127.0.0.1/$login) \
         && (exec 3<>/dev/tcp/127.0.0.1/$char) \
         && (exec 3<>/dev/tcp/127.0.0.1/$map)" 2>/dev/null; then
      return 0
    fi
    sleep 2
  done
  return 1
}

flip_routes() { # realm new_gen new_host
  routes_py "$1" "$2" "$3" "$(realm_ports "$1")" <<'PY'
import json, os, sys
path, realm, gen, host = sys.argv[1:5]
login, char, map_ = (int(p) for p in sys.argv[5].split())
routes = json.load(open(path))
routes[realm]["backends"][gen] = {
    "host": host, "login": login, "char": char, "map": map_}
routes[realm]["active"] = gen
tmp = path + ".tmp"
with open(tmp, "w") as f:
    json.dump(routes, f, indent=2)
os.replace(tmp, path)  # atomic: gateway never reads a half file
PY
}

peer_set_state() { # container active|draining (best effort: old images
  # without peer draining simply ignore the state files)
  podman exec "$1" bash -c \
    "printf '%s\n' '$2' > log/peer-login-state.txt; \
     printf '%s\n' '$2' > log/peer-char-state.txt; \
     printf '%s\n' '$2' > log/peer-map-state.txt" >/dev/null 2>&1 || true
}

peer_status() { # container -> native peer draining status, if present
  podman exec "$1" bash -c \
    'cat log/peer-login-status.txt log/peer-char-status.txt \
         log/peer-map-status.txt 2>/dev/null' 2>/dev/null || true
}

old_total() { # realm gen -> gateway splices still on that generation
  python3 - "$STATUS" "$1" "$2" <<'PY'
import json, sys
try:
    status = json.load(open(sys.argv[1]))
    print(status["realms"][sys.argv[2]]["backends"]
          .get(sys.argv[3], {}).get("total", 0))
except Exception:
    print(-1)
PY
}

cmd_drain() { # realm [timeout]
  local realm="$1" timeout="${2:-$DRAIN_TIMEOUT}"
  local active old_gen old_host waited=0 total
  active="$(active_gen "$realm")"
  old_gen="$(other_gen "$active")"
  old_host="$(routes_py "$realm" "$old_gen" <<'PY'
import json, sys
routes = json.load(open(sys.argv[1]))
print(routes[sys.argv[2]]["backends"].get(sys.argv[3], {}).get("host", ""))
PY
)"
  if [ -z "$old_host" ]; then
    echo "$realm: no $old_gen backend in routes; nothing to drain"
    return 0
  fi
  peer_set_state "$old_host" draining
  while :; do
    total="$(old_total "$realm" "$old_gen")"
    echo "$realm: $old_gen ($old_host) splices=$total active=$active"
    [ "$total" = "0" ] && break
    if [ "$waited" -ge "$timeout" ]; then
      echo "$realm: drain timeout after ${timeout}s; $old_host keeps" >&2
      echo "running. Finish later: $0 drain $realm" >&2
      return 3
    fi
    sleep 5; waited=$((waited + 5))
  done
  echo "$realm: $old_gen drained to 0; stopping $old_host"
  podman stop -t 30 "$old_host" >/dev/null 2>&1 || true
  podman rm "$old_host" >/dev/null 2>&1 || true
  routes_py "$realm" "$old_gen" <<'PY'
import json, os, sys
path, realm, gen = sys.argv[1:4]
routes = json.load(open(path))
routes[realm]["backends"].pop(gen, None)
tmp = path + ".tmp"
with open(tmp, "w") as f:
    json.dump(routes, f, indent=2)
os.replace(tmp, path)
PY
  echo "$realm: $old_gen removed; active=$active"
}

cmd_deploy() {
  local realm="$1" image="$2"; shift 2
  local keep_old=0
  while [ $# -gt 0 ]; do
    case "$1" in
      --drain-timeout) DRAIN_TIMEOUT="$2"; shift 2 ;;
      --keep-old) keep_old=1; shift ;;
      *) echo "unknown option: $1" >&2; exit 2 ;;
    esac
  done
  write_initial_routes
  local active new_gen old_host new_host network
  active="$(active_gen "$realm")"
  new_gen="$(other_gen "$active")"
  old_host="$(active_host "$realm")"
  new_host="friheim-$realm-$new_gen"
  network="$(realm_network "$realm")"
  read -r login char map <<<"$(realm_ports "$realm")"
  echo "$realm: active=$active ($old_host) -> $new_gen ($new_host, $image)"
  if podman container exists "$new_host"; then
    echo "container $new_host already exists; drain or remove it first" >&2
    exit 3
  fi
  # Copy realm env (DB credentials etc.) from the active container;
  # whitelist only, temp file 0600, deleted right after start.
  local env_file; env_file="$(mktemp)"; chmod 600 "$env_file"
  podman inspect "$old_host" \
    --format '{{range .Config.Env}}{{println .}}{{end}}' \
    | grep -E '^(DB_|INTER_|(PUBLIC_HOST|SERVER_NAME|FRIHEIM_PROFILE|LOGIN_PORT|CHAR_PORT|MAP_PORT|WEB_PORT)=)' \
    > "$env_file"
  podman run -d --name "$new_host" \
    --restart unless-stopped \
    --network "$network" \
    --env-file "$env_file" \
    -e FRIHEIM_PEER_GENERATION="$(date +%s)" \
    -v "friheim-$realm-$new_gen-logs:/opt/rathena/log" \
    "$image" >/dev/null
  rm -f "$env_file"
  if ! wait_ready "$new_host" "$login" "$char" "$map"; then
    echo "$realm: $new_host did not become ready; removing it," >&2
    echo "routes untouched, $active keeps serving. Last log lines:" >&2
    podman exec "$new_host" tail -20 log/map.log >&2 || true
    podman rm -f "$new_host" >/dev/null
    exit 1
  fi
  echo "$realm: $new_host ready; flipping gateway routes to $new_gen"
  flip_routes "$realm" "$new_gen" "$new_host"
  # Native peer draining: the old generation refuses new logins at the
  # login/char boundary and reports state/session counts; the gateway
  # remains the edge (TLS, tickets, realm routing) and its splice
  # count still decides when the old container may stop.
  peer_set_state "$old_host" draining
  peer_set_state "$new_host" active
  sleep 3
  echo "$realm: gateway splices on $active now: $(old_total "$realm" "$active")"
  local compose_file="$ROOT/$(realm_compose_file "$realm")"
  if [ -f "$compose_file" ]; then
    sed -i -E "s#image: localhost/friheim-server:[A-Za-z0-9._-]+#image: $image#" \
      "$compose_file"
    echo "$realm: $(basename "$compose_file") image -> $image (not recreated)"
  fi
  if [ "$keep_old" = "1" ]; then
    echo "$realm: --keep-old; finish with: $0 drain $realm"
    return 0
  fi
  cmd_drain "$realm" "$DRAIN_TIMEOUT"
}

cmd_rollback() {
  local realm="$1" active old_gen old_host
  active="$(active_gen "$realm")"
  old_gen="$(other_gen "$active")"
  old_host="$(routes_py "$realm" "$old_gen" <<'PY'
import json, sys
routes = json.load(open(sys.argv[1]))
print(routes[sys.argv[2]]["backends"].get(sys.argv[3], {}).get("host", ""))
PY
)"
  if [ -z "$old_host" ] || ! podman container exists "$old_host"; then
    echo "$realm: $old_gen backend is gone; rollback = deploy the" >&2
    echo "previous image again: $0 deploy $realm <previous-image>" >&2
    exit 3
  fi
  flip_routes "$realm" "$old_gen" "$old_host"
  peer_set_state "$old_host" active
  peer_set_state "friheim-$realm-$active" draining
  echo "$realm: routes flipped back to $old_gen ($old_host);"
  echo "sessions on $active drain naturally, then: $0 drain $realm"
}

cmd_status() {
  echo "== routes ($ROUTES)"
  cat "$ROUTES" 2>/dev/null || echo "(none; run bootstrap)"
  echo "== gateway status ($STATUS)"
  cat "$STATUS" 2>/dev/null || echo "(none yet)"
  echo
  podman ps --format '{{.Names}} {{.Image}} {{.Status}}' \
    | grep -E 'friheim-(gateway|pure|swift|storm)|ro-vanilla_server|friheim-(swift|storm)_server' || true
  echo "== native peer draining status"
  local realm gen host
  for realm in pure swift storm; do
    for gen in blue green; do
      host="friheim-$realm-$gen"
      if podman container exists "$host"; then
        echo "-- $host"
        peer_status "$host"
      fi
    done
  done
}

case "${1:-}" in
  bootstrap) shift; cmd_bootstrap "$@" ;;
  deploy) shift; cmd_deploy "$@" ;;
  drain) shift; realm="$1"; shift
         timeout="$DRAIN_TIMEOUT"
         [ "${1:-}" = "--timeout" ] && timeout="$2"
         cmd_drain "$realm" "$timeout" ;;
  rollback) shift; cmd_rollback "$1" ;;
  status) cmd_status ;;
  *) sed -n '2,30p' "$0"; exit 2 ;;
esac
