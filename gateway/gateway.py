#!/usr/bin/env python3
"""Friheim TLS gateway with realm routing (stdlib only).

One gateway service fronts every realm on three TLS listeners, one
per game channel (login/char/map). The launcher signs in once against
the global account API, the player selects Pure/Swift/Storm, and the
API mints the existing two-minute game ticket in that realm's database
only. The client opens TLS 1.3 to the channel's gateway port and sends
one routing frame inside TLS:

    AUTH <realm> <credential>\n

The listener supplies the channel; the realm exists only inside TLS.
Login credential: the realm game ticket. The gateway validates it
without consuming it (the selected realm's login-server still consumes
it atomically from the normal SSO packet), claims it once for routing,
and replies ``OK <route-ticket>``. Char/map credentials are that short
route ticket, bound to the same realm and account. After the frame the
stream is raw rAthena bytes spliced to the selected realm's hidden
internal login/char/map endpoint. Advertised char/map addresses are
never used for routing, and no realm backend port is public.

The game password never reaches the client or gateway. Production
ticket validation is an internal API call (see HttpTicketValidator);
the in-memory TokenStore has the same realm-bound semantics for local
proofs and must not be used as the production account database.
"""
import hashlib
import json
import os
import re
import secrets
import socket
import ssl
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

CHANNELS = ("login", "char", "map")
# Player-facing gateway ports. Backend realm ports are separate,
# internal-only configuration below and are never sent to clients.
DEFAULT_GATEWAY_PORTS = {"login": 16901, "char": 16902, "map": 16903}
ROUTE_TICKET_TTL = 120  # seconds; covers login -> char -> map entry
AUTH_TIMEOUT = 10
MAX_AUTH_FRAME = 512
REALM_ID = re.compile(r"^[a-z0-9][a-z0-9-]{1,31}$")
CREDENTIAL = re.compile(r"^[A-Za-z0-9_-]{32,256}$")

# Local defaults only. Production supplies internal service names via
# FRIHEIM_GW_REALMS_JSON; these ports stay loopback/internal there.
DEFAULT_REALMS = {
    "pure": {"host": "127.0.0.1", "login": 6900, "char": 6121, "map": 5121},
    "swift": {"host": "127.0.0.1", "login": 26900, "char": 26121, "map": 25121},
    "storm": {"host": "127.0.0.1", "login": 36900, "char": 36121, "map": 35121},
}


def _digest(value):
    return hashlib.sha256(value.encode()).digest()


def _parse_route(realm, route):
    if not isinstance(route, dict):
        raise ValueError(f"realm {realm}: route must be an object")
    host = route.get("host")
    if not isinstance(host, str) or not host or any(c.isspace() for c in host):
        raise ValueError(f"realm {realm}: invalid backend host")
    clean = {"host": host}
    for channel in CHANNELS:
        port = route.get(channel)
        if not isinstance(port, int) or not 1 <= port <= 65535:
            raise ValueError(f"realm {realm}: invalid {channel} port")
        clean[channel] = port
    return clean


def parse_realms(raw=None):
    """Parse and validate realm routes (env JSON or routes file).

    Two shapes per realm. Legacy flat route, one backend generation:

        {"pure": {"host": "pure-server", "login": 6900,
                  "char": 6121, "map": 5121}}

    Blue/green, for zero-downtime deploys (Allan, 2026-12-26: put the
    new server beside the old, send new traffic to the new one, take
    the old down once it has 0 characters):

        {"pure": {"active": "green",
                  "backends": {"blue": {...route...},
                               "green": {...route...}}}}

    New logins go to the active backend. The route ticket minted at
    login is bound to that backend generation, so char/map for a
    session that started before a flip keep splicing to the old
    backend until it drains. Invalid configuration fails closed; it
    is never guessed or partially applied.
    """
    if raw is None or raw == "":
        raw = json.dumps(DEFAULT_REALMS)
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError("realm routes are not valid JSON") from exc
    if not isinstance(parsed, dict) or not parsed:
        raise ValueError("realm routes must be a non-empty object")

    realms = {}
    for realm, route in parsed.items():
        if not isinstance(realm, str) or not REALM_ID.fullmatch(realm):
            raise ValueError(f"invalid realm id: {realm!r}")
        if isinstance(route, dict) and "backends" in route:
            backends_raw = route.get("backends")
            active = route.get("active")
            if not isinstance(backends_raw, dict) or not backends_raw:
                raise ValueError(f"realm {realm}: backends must be non-empty")
            backends = {}
            for name, backend_route in backends_raw.items():
                if not isinstance(name, str) or not REALM_ID.fullmatch(name):
                    raise ValueError(f"realm {realm}: invalid backend {name!r}")
                backends[name] = _parse_route(realm, backend_route)
            if active not in backends:
                raise ValueError(f"realm {realm}: active backend {active!r} "
                                 "is not in backends")
            realms[realm] = {"active": active, "backends": backends}
        else:
            realms[realm] = {"active": "blue",
                             "backends": {"blue": _parse_route(realm, route)}}
    return realms


class TokenStore:
    """Realm-bound local ticket validator and route-ticket store.

    ``mint_token`` stands in for the API minting a game ticket in one
    realm database. ``claim_login_ticket`` deliberately does not model
    consuming that game ticket: it only prevents the same ticket from
    minting more than one gateway route. The realm login-server remains
    the single consumer of the game ticket itself.
    """

    def __init__(self):
        self._game_tickets = {}  # digest -> (realm, account_id, expiry)
        self._route_claims = set()  # game-ticket digests already routed
        self._route_tickets = {}  # digest -> (realm, account_id, expiry)
        self._lock = threading.Lock()

    def mint_token(self, account_id, realm="pure", ttl=120):
        token = secrets.token_urlsafe(32)
        with self._lock:
            self._game_tickets[_digest(token)] = (
                realm, account_id, time.time() + ttl)
        return token

    def claim_login_ticket(self, realm, ticket, peer_ip=None):
        del peer_ip  # production API validation may bind/check it
        digest = _digest(ticket)
        now = time.time()
        with self._lock:
            entry = self._game_tickets.get(digest)
            if (not entry or entry[0] != realm or entry[2] < now
                    or digest in self._route_claims):
                return None
            self._route_claims.add(digest)
            return entry[1]

    # Backwards-compatible name for older local proofs. It now claims
    # a Pure routing slot; it does not consume the game ticket.
    def consume_token(self, token):
        return self.claim_login_ticket("pure", token)

    def mint_ticket(self, account_id, realm="pure", backend="blue"):
        ticket = secrets.token_urlsafe(32)
        with self._lock:
            self._route_tickets[_digest(ticket)] = (
                realm, account_id, time.time() + ROUTE_TICKET_TTL, backend)
        return ticket

    def check_ticket(self, ticket, realm="pure"):
        """Return (account_id, backend generation) or None."""
        with self._lock:
            entry = self._route_tickets.get(_digest(ticket))
        if not entry or entry[0] != realm or entry[2] < time.time():
            return None
        return entry[1], entry[3]


class HttpTicketValidator:
    """Validate a realm game ticket through the global account API.

    Required production contract (internal network only):

        POST /internal/gateway/validate-game-ticket
        Authorization: Bearer <gateway secret>
        {"realm":"swift","ticket":"...","peerIp":"203.0.113.7"}

        200 {"accountId":2000002,"realm":"swift","expiresAt":"..."}
        401/403/404/409 for invalid, expired, used or wrong-realm tickets

    The endpoint must check the ticket hash in the selected realm DB,
    expiry and used_at, and atomically claim it for one gateway route
    without marking the game ticket used. The login-server consumes it
    later. HTTPS is required except for an explicit loopback URL in a
    local test stack. The shared secret is a bootstrap control; mTLS is
    the production target alongside it or instead of it.
    """

    def __init__(self, url, secret, timeout=5):
        parsed = urllib.parse.urlparse(url)
        loopback = parsed.hostname in ("127.0.0.1", "::1", "localhost")
        # Plain HTTP only on loopback, or on an explicitly declared
        # internal container network (local stack: the API is not
        # published and the bearer secret still authenticates the
        # gateway). Production sets HTTPS and leaves the flag unset.
        internal_http = os.environ.get(
            "FRIHEIM_GW_VALIDATE_ALLOW_HTTP_INTERNAL") == "1"
        if parsed.scheme != "https" and not (
                parsed.scheme == "http" and (loopback or internal_http)):
            raise ValueError("gateway ticket validation URL must be HTTPS")
        if not secret:
            raise ValueError("gateway ticket validation secret is required")
        self.url = url
        self.secret = secret
        self.timeout = timeout
        self._route_tickets = {}
        self._lock = threading.Lock()

    def claim_login_ticket(self, realm, ticket, peer_ip=None):
        body = json.dumps({
            "realm": realm,
            "ticket": ticket,
            "peerIp": peer_ip or "",
        }).encode()
        request = urllib.request.Request(
            self.url,
            data=body,
            method="POST",
            headers={
                "Authorization": f"Bearer {self.secret}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                if response.status != 200:
                    return None
                payload = json.loads(response.read(8192))
        except (OSError, ValueError, urllib.error.URLError):
            return None
        if payload.get("realm") != realm:
            return None
        account_id = payload.get("accountId")
        return account_id if isinstance(account_id, int) else None

    def mint_ticket(self, account_id, realm="pure", backend="blue"):
        ticket = secrets.token_urlsafe(32)
        with self._lock:
            self._route_tickets[_digest(ticket)] = (
                realm, account_id, time.time() + ROUTE_TICKET_TTL, backend)
        return ticket

    def check_ticket(self, ticket, realm="pure"):
        """Return (account_id, backend generation) or None."""
        with self._lock:
            entry = self._route_tickets.get(_digest(ticket))
        if not entry or entry[0] != realm or entry[2] < time.time():
            return None
        return entry[1], entry[3]


def _splice(a, b):
    def pump(src, dst):
        try:
            while True:
                data = src.recv(65536)
                if not data:
                    break
                dst.sendall(data)
        except OSError:
            pass
        finally:
            for s in (src, dst):
                try:
                    s.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

    threading.Thread(target=pump, args=(a, b), daemon=True).start()
    pump(b, a)


class Gateway:
    def __init__(self, certfile, keyfile, backend_host=None,
                 channel_ports=None, store=None, realms=None,
                 routes_file=None, status_file=None):
        if realms is not None:
            self.realms = parse_realms(json.dumps(realms))
        elif channel_ports is not None:
            # Older proof shape: one Pure backend with explicit ports.
            route = {"host": backend_host or "127.0.0.1"}
            route.update(channel_ports)
            self.realms = parse_realms(json.dumps({"pure": route}))
        else:
            self.realms = parse_realms(os.environ.get("FRIHEIM_GW_REALMS_JSON"))
            if backend_host:
                for realm_routes in self.realms.values():
                    for route in realm_routes["backends"].values():
                        route["host"] = backend_host
        self.store = store or TokenStore()
        # Blue/green: routes file is hot-reloaded on change so flipping
        # the active backend never restarts the gateway (a restart
        # would drop every spliced in-game connection). The status
        # file reports live splices per realm/backend/channel so the
        # deploy script can wait for the old backend to drain to 0.
        self.routes_file = routes_file
        self.status_file = status_file
        self._routes_mtime = None
        self._routes_lock = threading.Lock()
        self._conns = {}        # (realm, backend, channel) -> count
        self._map_accounts = {}  # (realm, account) -> {backend: count}
        if self.routes_file:
            self._reload_routes(force=True)
            threading.Thread(target=self._watch_routes, daemon=True).start()
        self._write_status()
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_3
        ctx.maximum_version = ssl.TLSVersion.TLSv1_3
        ctx.load_cert_chain(certfile, keyfile)
        ctx.set_alpn_protocols(["friheim-gw/1"])
        self.ctx = ctx
        self.sock = None
        self.socks = {}
        self.ports = {}

    def _watch_routes(self):
        # Poll so a flip is applied (and status refreshed) within
        # seconds, without waiting for the next login and without
        # restarting the gateway.
        while True:
            time.sleep(2)
            self._reload_routes()

    def _reload_routes(self, force=False):
        """Hot-reload the routes file if it changed.

        A bad new file never replaces the working routes: log once per
        change and keep serving the old generation (fail closed).
        """
        if not self.routes_file:
            return
        try:
            mtime = os.stat(self.routes_file).st_mtime
        except OSError:
            return
        with self._routes_lock:
            if not force and mtime == self._routes_mtime:
                return
            self._routes_mtime = mtime
            try:
                with open(self.routes_file) as f:
                    realms = parse_realms(f.read())
            except (OSError, ValueError) as exc:
                print(f"gateway: keeping previous routes, "
                      f"routes file rejected: {exc}",
                      file=sys.stderr, flush=True)
                return
            self.realms = realms
        self._write_status()

    def _route(self, realm, backend=None):
        """(backend_name, route) for active or a named generation."""
        self._reload_routes()
        realm_routes = self.realms.get(realm)
        if realm_routes is None:
            return None, None
        name = backend or realm_routes["active"]
        return name, realm_routes["backends"].get(name)

    def _register(self, realm, backend, channel, account):
        with self._routes_lock:
            key = (realm, backend, channel)
            self._conns[key] = self._conns.get(key, 0) + 1
            if channel == "map" and account is not None:
                per_backend = self._map_accounts.setdefault(
                    (realm, account), {})
                per_backend[backend] = per_backend.get(backend, 0) + 1
        self._write_status()

    def _unregister(self, realm, backend, channel, account):
        with self._routes_lock:
            key = (realm, backend, channel)
            if self._conns.get(key, 0) > 1:
                self._conns[key] -= 1
            else:
                self._conns.pop(key, None)
            if channel == "map" and account is not None:
                per_backend = self._map_accounts.get((realm, account), {})
                if per_backend.get(backend, 0) > 1:
                    per_backend[backend] -= 1
                else:
                    per_backend.pop(backend, None)
                if not per_backend:
                    self._map_accounts.pop((realm, account), None)
        self._write_status()

    def _account_in_game_elsewhere(self, realm, account, backend):
        """True if the account has a live map splice on another
        generation. Two stacks share one realm database during a
        drain; the in-memory online checks of login/char do not cross
        generations, so the gateway refuses a second in-game session
        for the same account on the other backend (item-duplication
        guard). Same-backend duplicates keep stock rAthena handling.
        """
        with self._routes_lock:
            per_backend = self._map_accounts.get((realm, account), {})
            return any(name != backend and count > 0
                       for name, count in per_backend.items())

    def _write_status(self):
        if not self.status_file:
            return
        with self._routes_lock:
            realms = {}
            for realm, realm_routes in self.realms.items():
                backends = {}
                for name in realm_routes["backends"]:
                    counts = {channel: self._conns.get(
                        (realm, name, channel), 0) for channel in CHANNELS}
                    counts["total"] = sum(counts.values())
                    backends[name] = counts
                # Draining generations removed from the routes file
                # still report while splices remain.
                for (r, name, channel), count in self._conns.items():
                    if r == realm and name not in backends:
                        entry = backends.setdefault(
                            name, {c: 0 for c in CHANNELS} | {"total": 0})
                        entry[channel] += count
                        entry["total"] += count
                realms[realm] = {"active": realm_routes["active"],
                                 "backends": backends}
            payload = {"updatedAt": int(time.time()), "realms": realms}
        try:
            tmp = f"{self.status_file}.{os.getpid()}.{threading.get_ident()}.tmp"
            with open(tmp, "w") as f:
                json.dump(payload, f)
            os.replace(tmp, self.status_file)
        except OSError as exc:
            print(f"gateway: cannot write status file: {exc}",
                  file=sys.stderr, flush=True)

    @staticmethod
    def _listener(host, port):
        sock = socket.socket()
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind((host, port))
        sock.listen(64)
        return sock

    def serve(self, host, port):
        """Legacy single-listener mode: frame must name the channel."""
        self.sock = self._listener(host, port)
        self.port = self.sock.getsockname()[1]
        self.ports = {channel: self.port for channel in CHANNELS}
        self._accept_loop(self.sock, expected_channel=None)

    def serve_channels(self, host, ports=None):
        """Serve login/char/map on separate gateway ports.

        ``ports`` maps channel -> port; 0 asks the OS for a free port
        (proofs). The bound ports are exposed as ``self.ports``.
        """
        ports = ports or DEFAULT_GATEWAY_PORTS
        if set(ports) != set(CHANNELS):
            raise ValueError("gateway ports must define login, char and map")
        if len(set(ports.values())) != len(CHANNELS) and 0 not in ports.values():
            raise ValueError("gateway channel ports must be distinct")
        for channel in CHANNELS:
            port = ports[channel]
            if not isinstance(port, int) or not 0 <= port <= 65535:
                raise ValueError(f"invalid gateway {channel} port")
            sock = self._listener(host, port)
            self.socks[channel] = sock
            self.ports[channel] = sock.getsockname()[1]
        threads = [
            threading.Thread(
                target=self._accept_loop,
                args=(self.socks[channel], channel),
                daemon=True,
            )
            for channel in CHANNELS
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

    def _accept_loop(self, sock, expected_channel):
        while True:
            try:
                raw, peer = sock.accept()
            except OSError:
                return
            threading.Thread(
                target=self._handle,
                args=(raw, peer, expected_channel),
                daemon=True,
            ).start()

    @staticmethod
    def _read_auth_frame(conn, expected_channel=None):
        line = b""
        while not line.endswith(b"\n") and len(line) < MAX_AUTH_FRAME:
            chunk = conn.recv(1)
            if not chunk:
                return None
            line += chunk
        if not line.endswith(b"\n"):
            return None
        try:
            parts = line.decode("ascii").strip().split(" ")
        except UnicodeDecodeError:
            return None
        # Current frame on a channel port: AUTH <realm> <credential>.
        # The listener, not the client, decides login/char/map. The
        # four-field frame remains for the legacy single listener and
        # must agree with the port when both are present. The oldest
        # three-field Pure frame is migration-only.
        if len(parts) == 4 and parts[0] == "AUTH":
            _, realm, channel, credential = parts
        elif len(parts) == 3 and parts[0] == "AUTH" and expected_channel:
            _, realm, credential = parts
            channel = expected_channel
        elif len(parts) == 3 and parts[0] == "AUTH":
            realm, channel, credential = "pure", parts[1], parts[2]
        else:
            return None
        if (not REALM_ID.fullmatch(realm) or channel not in CHANNELS
                or not CREDENTIAL.fullmatch(credential)):
            return None
        if expected_channel and channel != expected_channel:
            return None
        return realm, channel, credential

    def _handle(self, raw, peer, expected_channel=None):
        peer_ip = peer[0] if peer else None
        try:
            raw.settimeout(AUTH_TIMEOUT)
            conn = self.ctx.wrap_socket(raw, server_side=True)
        except (ssl.SSLError, OSError):
            raw.close()
            return
        try:
            conn.settimeout(AUTH_TIMEOUT)
            frame = self._read_auth_frame(conn, expected_channel)
            if frame is None:
                conn.sendall(b"ERR bad-auth-frame\n")
                conn.close()
                return
            realm, channel, credential = frame
            if channel == "login":
                backend, route = self._route(realm)
                if route is None:
                    conn.sendall(b"ERR unknown-realm\n")
                    conn.close()
                    return
                account = self.store.claim_login_ticket(
                    realm, credential, peer_ip=peer_ip)
                if account is None:
                    conn.sendall(b"ERR ticket-rejected\n")
                    conn.close()
                    return
                if self._account_in_game_elsewhere(realm, account, backend):
                    conn.sendall(b"ERR account-in-game\n")
                    conn.close()
                    return
            else:
                checked = self.store.check_ticket(credential, realm=realm)
                if checked is None:
                    conn.sendall(b"ERR ticket-rejected\n")
                    conn.close()
                    return
                account, backend = checked
                # Char/map stay on the generation the login started on,
                # even after the active backend flips (drain).
                backend, route = self._route(realm, backend)
                if route is None:
                    conn.sendall(b"ERR backend-drained\n")
                    conn.close()
                    return
                if channel == "map" and self._account_in_game_elsewhere(
                        realm, account, backend):
                    conn.sendall(b"ERR account-in-game\n")
                    conn.close()
                    return

            try:
                backend_conn = socket.create_connection(
                    (route["host"], route[channel]), timeout=10)
            except OSError:
                conn.sendall(b"ERR backend-unavailable\n")
                conn.close()
                return
            if channel == "login":
                route_ticket = self.store.mint_ticket(
                    account, realm=realm, backend=backend)
                conn.sendall(f"OK {route_ticket}\n".encode())
            else:
                conn.sendall(b"OK\n")
            conn.settimeout(None)
            backend_conn.settimeout(None)
            self._register(realm, backend, channel, account)
            try:
                _splice(conn, backend_conn)
            finally:
                self._unregister(realm, backend, channel, account)
        except (ssl.SSLError, OSError):
            try:
                conn.close()
            except OSError:
                pass


def load_token_hashes(store, path, realm="pure"):
    """Bootstrap Pure tokens for the old local proof only.

    Production tickets are minted by the API in a realm database and
    validated through HttpTicketValidator, never files.
    """
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                store._game_tickets[bytes.fromhex(line)] = (
                    realm, 0, time.time() + 120)


def _read_secret():
    path = os.environ.get("FRIHEIM_GW_VALIDATE_SECRET_FILE")
    if path:
        with open(path) as f:
            return f.read().strip()
    return os.environ.get("FRIHEIM_GW_VALIDATE_SECRET", "")


if __name__ == "__main__":
    validate_url = os.environ.get("FRIHEIM_GW_VALIDATE_URL", "")
    store = (HttpTicketValidator(validate_url, _read_secret())
             if validate_url else TokenStore())
    gw = Gateway(
        os.environ["FRIHEIM_GW_CERT"],
        os.environ["FRIHEIM_GW_KEY"],
        backend_host=os.environ.get("FRIHEIM_GW_BACKEND") or None,
        store=store,
        routes_file=os.environ.get("FRIHEIM_GW_ROUTES_FILE") or None,
        status_file=os.environ.get("FRIHEIM_GW_STATUS_FILE") or None,
    )
    if os.environ.get("FRIHEIM_GW_TOKEN_HASHES"):
        if validate_url:
            raise SystemExit("token hash bootstrap is local-proof only")
        load_token_hashes(gw.store, os.environ["FRIHEIM_GW_TOKEN_HASHES"])
    host = os.environ.get("FRIHEIM_GW_HOST", "127.0.0.1")
    if os.environ.get("FRIHEIM_GW_SINGLE_PORT") == "1":
        port = int(os.environ.get("FRIHEIM_GW_PORT", "16901"))
        print(
            f"friheim gateway listening single-port={port}; realms="
            + ",".join(sorted(gw.realms)),
            flush=True,
        )
        gw.serve(host, port)
    else:
        ports = {
            "login": int(os.environ.get(
                "FRIHEIM_GW_LOGIN_PORT", DEFAULT_GATEWAY_PORTS["login"])),
            "char": int(os.environ.get(
                "FRIHEIM_GW_CHAR_PORT", DEFAULT_GATEWAY_PORTS["char"])),
            "map": int(os.environ.get(
                "FRIHEIM_GW_MAP_PORT", DEFAULT_GATEWAY_PORTS["map"])),
        }
        print(
            "friheim gateway listening "
            + " ".join(f"{channel}={ports[channel]}" for channel in CHANNELS)
            + "; realms=" + ",".join(sorted(gw.realms)),
            flush=True,
        )
        gw.serve_channels(host, ports)
