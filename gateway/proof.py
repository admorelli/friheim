#!/usr/bin/env python3
"""End-to-end proof: three TLS gateway ports route Pure/Swift/Storm.

Nine fake backends stand in for each realm's hidden internal
login/char/map ports. Clients know only the gateway login/char/map
ports; realm is sent inside TLS. Checks exact realm+channel routing,
wrong-channel and cross-realm rejection, one routing claim per game
ticket, unknown realm, TLS 1.3, ALPN, certificate pinning, relay
confidentiality, tamper failure and plaintext rejection.
"""
import hashlib
import os
import socket
import ssl
import subprocess
import sys
import tempfile
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gateway import Gateway, TokenStore  # noqa: E402

REALMS = ("pure", "swift", "storm")
CHANNELS = ("login", "char", "map")
MARKER = b"SECRET-PACKET-MARKER-0x0825-ticket-login"
PASSWORD = b"hunter2-never-sent"
results = []


def check(name, ok):
    results.append((name, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}")


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def fake_backend(port, received):
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", port))
    srv.listen(16)
    while True:
        conn, _ = srv.accept()

        def handle(c=conn):
            try:
                data = c.recv(65536)
                received.append(data)
                c.sendall(b"BACKEND-REPLY:" + data)
            except OSError:
                pass
            finally:
                c.close()

        threading.Thread(target=handle, daemon=True).start()


class Relay:
    """Untrusted TCP relay: captures everything, optionally tampers."""

    def __init__(self, target_port, tamper=False):
        self.target_port = target_port
        self.tamper = tamper
        self.captured = bytearray()
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(16)
        self.port = self.sock.getsockname()[1]
        threading.Thread(target=self._accept, daemon=True).start()

    def _accept(self):
        while True:
            try:
                client, _ = self.sock.accept()
            except OSError:
                return
            upstream = socket.create_connection(("127.0.0.1", self.target_port))
            threading.Thread(target=self._pump, args=(client, upstream, True), daemon=True).start()
            threading.Thread(target=self._pump, args=(upstream, client, False), daemon=True).start()

    def _pump(self, src, dst, from_client):
        flipped = False
        try:
            while True:
                data = src.recv(65536)
                if not data:
                    break
                self.captured += data
                if self.tamper and from_client and not flipped and len(data) > 60:
                    data = data[:60] + bytes([data[60] ^ 0xFF]) + data[61:]
                    flipped = True
                dst.sendall(data)
        except OSError:
            pass
        finally:
            for s in (src, dst):
                try:
                    s.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass


def tls_client(port, pin_sha256):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE  # pinning below replaces CA validation
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.set_alpn_protocols(["friheim-gw/1"])
    raw = socket.create_connection(("127.0.0.1", port), timeout=10)
    conn = ctx.wrap_socket(raw, server_hostname="gateway.friheim.invalid")
    der = conn.getpeercert(binary_form=True)
    if hashlib.sha256(der).hexdigest() != pin_sha256:
        conn.close()
        raise ssl.SSLError("certificate pin mismatch")
    return conn


def auth(conn, realm, credential, channel=None):
    # Current frame: channel is implicit in the gateway port. Passing
    # channel exercises the legacy explicit frame/mismatch rejection.
    frame = (f"AUTH {realm} {channel} {credential}\n" if channel
             else f"AUTH {realm} {credential}\n")
    conn.sendall(frame.encode())
    line = b""
    while not line.endswith(b"\n"):
        chunk = conn.recv(1)
        if not chunk:
            break
        line += chunk
    return line.decode().strip()


def routed_round_trip(port, pin, realm, credential, payload):
    conn = tls_client(port, pin)
    reply = auth(conn, realm, credential)
    if not reply.startswith("OK"):
        conn.close()
        return reply, None
    conn.sendall(payload)
    data = conn.recv(65536)
    conn.close()
    return reply, data


def main():
    tmp = tempfile.mkdtemp(prefix="friheim-gw-")
    cert, key = os.path.join(tmp, "cert.pem"), os.path.join(tmp, "key.pem")
    subprocess.run(
        ["openssl", "req", "-x509", "-newkey", "ed25519", "-nodes",
         "-keyout", key, "-out", cert, "-days", "2",
         "-subj", "/CN=gateway.friheim.invalid"],
        check=True, capture_output=True)
    der = subprocess.run(
        ["openssl", "x509", "-in", cert, "-outform", "DER"],
        check=True, capture_output=True).stdout
    pin = hashlib.sha256(der).hexdigest()
    print(f"gateway cert SHA-256 pin: {pin}")

    realms = {}
    received = {}
    for realm in REALMS:
        realms[realm] = {"host": "127.0.0.1"}
        for channel in CHANNELS:
            port = free_port()
            realms[realm][channel] = port
            received[(realm, channel)] = []
            threading.Thread(
                target=fake_backend,
                args=(port, received[(realm, channel)]),
                daemon=True,
            ).start()

    store = TokenStore()
    gw = Gateway(cert, key, realms=realms, store=store)
    threading.Thread(
        target=gw.serve_channels,
        args=("127.0.0.1", {channel: 0 for channel in CHANNELS}),
        daemon=True,
    ).start()
    while len(gw.ports) != len(CHANNELS):
        pass
    check("login/char/map gateway ports are separate",
          len(set(gw.ports.values())) == len(CHANNELS))
    backend_ports = {
        realms[realm][channel] for realm in REALMS for channel in CHANNELS}
    check("gateway ports hide backend ports",
          not backend_ports.intersection(gw.ports.values()))

    relays = {channel: Relay(gw.ports[channel]) for channel in CHANNELS}
    game_tickets = {}
    route_tickets = {}

    # Three gateway ports, three realms, all channels each. The login
    # payload stands in for the unchanged SSO packet containing the
    # realm game ticket; only that realm's hidden login backend gets it.
    for index, realm in enumerate(REALMS):
        game_tickets[realm] = store.mint_token(2000000 + index, realm=realm)
        payload = f"{realm}:".encode() + MARKER
        conn = tls_client(relays["login"].port, pin)
        if realm == "pure":
            check("TLS version is 1.3", conn.version() == "TLSv1.3")
            check("ALPN negotiated friheim-gw/1",
                  conn.selected_alpn_protocol() == "friheim-gw/1")
        reply = auth(conn, realm, game_tickets[realm])
        check(f"{realm} login ticket accepted, route ticket issued",
              reply.startswith("OK "))
        route_tickets[realm] = reply.split(" ", 1)[1]
        conn.sendall(payload)
        check(f"{realm} login backend reply round-trips",
              conn.recv(65536) == b"BACKEND-REPLY:" + payload)
        conn.close()

        for channel in ("char", "map"):
            payload = f"{realm}-{channel}-enter".encode()
            reply, data = routed_round_trip(
                relays[channel].port, pin, realm,
                route_tickets[realm], payload)
            check(f"{realm} {channel} route ticket accepted", reply == "OK")
            check(f"{realm} {channel} backend reply round-trips",
                  data == b"BACKEND-REPLY:" + payload)

    for realm in REALMS:
        for channel in CHANNELS:
            expected = (f"{realm}:".encode() + MARKER if channel == "login"
                        else f"{realm}-{channel}-enter".encode())
            check(f"exact backend {realm}/{channel}",
                  received[(realm, channel)] == [expected])

    # A route ticket is realm-bound even though all realms share the
    # same gateway service and certificate.
    conn = tls_client(relays["char"].port, pin)
    check("Swift route ticket rejected on Storm",
          auth(conn, "storm", route_tickets["swift"])
          == "ERR ticket-rejected")
    conn.close()

    # The port decides the channel: an explicit legacy frame naming a
    # different channel cannot redirect a char connection to map.
    conn = tls_client(relays["char"].port, pin)
    check("explicit wrong channel rejected on char gateway port",
          auth(conn, "pure", route_tickets["pure"], channel="map")
          == "ERR bad-auth-frame")
    conn.close()

    # A game ticket minted for Swift cannot claim a Pure route, and a
    # correctly routed game ticket cannot mint a second route. The
    # login-server, not the gateway, consumes the game ticket.
    wrong_realm = store.mint_token(2000100, realm="swift")
    conn = tls_client(relays["login"].port, pin)
    check("Swift game ticket rejected on Pure",
          auth(conn, "pure", wrong_realm) == "ERR ticket-rejected")
    conn.close()
    conn = tls_client(relays["login"].port, pin)
    check("game ticket routing replay rejected",
          auth(conn, "pure", game_tickets["pure"])
          == "ERR ticket-rejected")
    conn.close()

    conn = tls_client(relays["login"].port, pin)
    check("unknown realm rejected",
          auth(conn, "nowhere", wrong_realm) == "ERR unknown-realm")
    conn.close()

    cap = b"".join(bytes(relay.captured) for relay in relays.values())
    check("relay capture has no packet marker", MARKER not in cap)
    check("relay capture has no game tickets",
          all(t.encode() not in cap for t in game_tickets.values()))
    check("relay capture has no route tickets",
          all(t.encode() not in cap for t in route_tickets.values()))
    check("relay capture has no password (never sent)", PASSWORD not in cap)

    try:
        tls_client(relays["login"].port, "00" * 32)
        check("wrong pin rejected", False)
    except ssl.SSLError:
        check("wrong pin rejected", True)

    evil = Relay(gw.ports["login"], tamper=True)
    tamper_token = store.mint_token(2000200, realm="storm")
    before = sum(len(v) for v in received.values())
    try:
        conn = tls_client(evil.port, pin)
        reply = auth(conn, "storm", tamper_token)
        ok = reply.startswith("ERR") or reply == ""
        conn.close()
    except (ssl.SSLError, OSError):
        ok = True
    check("tampered stream fails closed", ok)
    check("backend received nothing from tampered stream",
          sum(len(v) for v in received.values()) == before)

    raw = socket.create_connection(("127.0.0.1", gw.ports["login"]), timeout=5)
    raw.sendall(b"AUTH pure whatever\n" + MARKER)
    try:
        got = raw.recv(1024)
    except OSError:
        got = b""
    raw.close()
    check("plaintext rejected at gateway", MARKER not in got and b"OK" not in got)

    failed = [n for n, ok in results if not ok]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
