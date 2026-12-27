#!/usr/bin/env bash
set -euo pipefail
cd /opt/rathena
mkdir -p conf/import log

DB_HOST="${DB_HOST:-db}"
DB_PORT="${DB_PORT:-3306}"
DB_NAME="${DB_NAME:-ragnarok}"
DB_USER="${DB_USER:-ragnarok}"
DB_PASSWORD="${DB_PASSWORD:-ragnarok}"
PUBLIC_HOST="${PUBLIC_HOST:-127.0.0.1}"
SERVER_NAME="${SERVER_NAME:-RO Vanilla}"
INTER_USER="${INTER_USER:-s1}"
FRIHEIM_PROFILE="${FRIHEIM_PROFILE:-pure}"
FRIHEIM_PEER_GENERATION="${FRIHEIM_PEER_GENERATION:-1}"
LOGIN_PORT="${LOGIN_PORT:-6900}"
CHAR_PORT="${CHAR_PORT:-6121}"
MAP_PORT="${MAP_PORT:-5121}"
WEB_PORT="${WEB_PORT:-8888}"
INTER_PASSWORD="${INTER_PASSWORD:-p1}"

cat > conf/import/inter_conf.txt <<EOF
login_server_ip: ${DB_HOST}
login_server_port: ${DB_PORT}
login_server_id: ${DB_USER}
login_server_pw: ${DB_PASSWORD}
login_server_db: ${DB_NAME}
ipban_db_ip: ${DB_HOST}
ipban_db_port: ${DB_PORT}
ipban_db_id: ${DB_USER}
ipban_db_pw: ${DB_PASSWORD}
ipban_db_db: ${DB_NAME}
char_server_ip: ${DB_HOST}
char_server_port: ${DB_PORT}
char_server_id: ${DB_USER}
char_server_pw: ${DB_PASSWORD}
char_server_db: ${DB_NAME}
map_server_ip: ${DB_HOST}
map_server_port: ${DB_PORT}
map_server_id: ${DB_USER}
map_server_pw: ${DB_PASSWORD}
map_server_db: ${DB_NAME}
web_server_ip: ${DB_HOST}
web_server_port: ${DB_PORT}
web_server_id: ${DB_USER}
web_server_pw: ${DB_PASSWORD}
web_server_db: ${DB_NAME}
log_db_ip: ${DB_HOST}
log_db_port: ${DB_PORT}
log_db_id: ${DB_USER}
log_db_pw: ${DB_PASSWORD}
log_db_db: ${DB_NAME}
EOF

cat > conf/import/login_conf.txt <<EOF
new_account: no
use_MD5_passwords: no
friheim_ticket_only: yes
login_port: ${LOGIN_PORT}
peer_handoff_enabled: yes
peer_generation: ${FRIHEIM_PEER_GENERATION}
peer_state_file: log/peer-login-state.txt
peer_status_file: log/peer-login-status.txt
EOF

# Realm rate profile: pure keeps the committed battle_conf.txt untouched;
# swift/storm copy their approved profile over it (docs/rates-decision.md).
case "${FRIHEIM_PROFILE}" in
  pure) ;;
  swift|storm)
    cp "conf/import/profiles/${FRIHEIM_PROFILE}-battle_conf.txt" conf/import/battle_conf.txt
    ;;
  *)
    echo "Unknown FRIHEIM_PROFILE: ${FRIHEIM_PROFILE} (expected pure|swift|storm)" >&2
    exit 1
    ;;
esac
echo "Friheim realm profile: ${FRIHEIM_PROFILE} (${SERVER_NAME})"

cat > conf/import/char_conf.txt <<EOF
userid: ${INTER_USER}
passwd: ${INTER_PASSWORD}
server_name: ${SERVER_NAME}
login_ip: 127.0.0.1
login_port: ${LOGIN_PORT}
char_ip: ${PUBLIC_HOST}
char_port: ${CHAR_PORT}
pincode_enabled: no
peer_handoff_enabled: yes
peer_generation: ${FRIHEIM_PEER_GENERATION}
peer_state_file: log/peer-char-state.txt
peer_status_file: log/peer-char-status.txt
EOF

cat > conf/import/map_conf.txt <<EOF
userid: ${INTER_USER}
passwd: ${INTER_PASSWORD}
char_ip: 127.0.0.1
char_port: ${CHAR_PORT}
map_ip: ${PUBLIC_HOST}
map_port: ${MAP_PORT}
peer_handoff_enabled: yes
peer_generation: ${FRIHEIM_PEER_GENERATION}
peer_state_file: log/peer-map-state.txt
peer_status_file: log/peer-map-status.txt
EOF

cat > conf/import/web_conf.txt <<EOF
web_port: ${WEB_PORT}
EOF

echo "Waiting for database ${DB_HOST}:${DB_PORT}..."
for _ in $(seq 1 60); do
  if (exec 3<>"/dev/tcp/${DB_HOST}/${DB_PORT}") 2>/dev/null; then
    exec 3>&- 3<&-
    break
  fi
  sleep 2
done

pids=()
cleanup() {
  echo "Stopping rAthena servers..."
  kill "${pids[@]}" 2>/dev/null || true
  wait "${pids[@]}" 2>/dev/null || true
}
trap cleanup INT TERM

./login-server >log/login.log 2>&1 & pids+=($!)
sleep 2
./char-server >log/char.log 2>&1 & pids+=($!)
sleep 2
./map-server >log/map.log 2>&1 & pids+=($!)
./web-server >log/web.log 2>&1 & pids+=($!)

echo "rAthena started: profile=${FRIHEIM_PROFILE} login=${LOGIN_PORT} char=${CHAR_PORT} map=${MAP_PORT} web=${WEB_PORT} public_host=${PUBLIC_HOST}"
wait -n "${pids[@]}"
status=$?
cleanup
exit "$status"
