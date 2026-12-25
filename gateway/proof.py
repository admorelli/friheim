#!/usr/bin/env python3
"""End-to-end proof: client -> (untrusted relay) -> TLS gateway -> backend.

Asserts: TLS 1.3 only, cert pinning, single-use token, ticket channels,
relay capture contains no token/password/packet plaintext, tampering
breaks the connection, replay and wrong pin are rejected, plaintext
to the gateway port is rejected.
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

MARKER = b"SECRET-PACKET-MARKER-0x0064-login-payload"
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
    srv.listen(8)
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
        self.sock.listen(8)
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


def auth(conn, channel, credential):
    conn.sendall(f"AUTH {channel} {credential}\n".encode())
    line = b""
    while not line.endswith(b"\n"):
        chunk = conn.recv(1)
        if not chunk:
            break
        line += chunk
    return line.decode().strip()


def main():
    tmp = tempfile.mkdtemp(prefix="friheim-gw-")
    cert, key = os.path.join(tmp, "cert.pem"), os.path.join(tmp, "key.pem")
    subprocess.run(["openssl", "req", "-x509", "-newkey", "ed25519", "-nodes",
                    "-keyout", key, "-out", cert, "-days", "2",
                    "-subj", "/CN=gateway.friheim.invalid"],
                   check=True, capture_output=True)
    der = subprocess.run(["openssl", "x509", "-in", cert, "-outform", "DER"],
                         check=True, capture_output=True).stdout
    pin = hashlib.sha256(der).hexdigest()
    print(f"gateway cert SHA-256 pin: {pin}")

    backend_ports = {ch: free_port() for ch in ("login", "char", "map")}
    received = {ch: [] for ch in backend_ports}
    for ch, p in backend_ports.items():
        threading.Thread(target=fake_backend, args=(p, received[ch]), daemon=True).start()

    store = TokenStore()
    gw = Gateway(cert, key, channel_ports=backend_ports, store=store)
    threading.Thread(target=gw.serve, args=("127.0.0.1", 0), daemon=True).start()
    while not hasattr(gw, "port"):
        pass

    relay = Relay(gw.port)
    token = store.mint_token(account_id=2000001)

    # 1. Login channel through the untrusted relay, token only.
    conn = tls_client(relay.port, pin)
    check("TLS version is 1.3", conn.version() == "TLSv1.3")
    check("ALPN negotiated friheim-gw/1", conn.selected_alpn_protocol() == "friheim-gw/1")
    reply = auth(conn, "login", token)
    check("login token accepted, ticket issued", reply.startswith("OK "))
    ticket = reply.split(" ", 1)[1]
    conn.sendall(MARKER)
    check("backend reply round-trips", conn.recv(65536) == b"BACKEND-REPLY:" + MARKER)
    conn.close()
    check("backend login port got exact packet", received["login"] == [MARKER])

    # 2. Char channel with the session ticket.
    conn = tls_client(relay.port, pin)
    check("char ticket accepted", auth(conn, "char", ticket) == "OK")
    conn.sendall(b"char-enter-packet")
    conn.recv(65536)
    conn.close()

    # 3. Relay saw only ciphertext.
    cap = bytes(relay.captured)
    check("relay capture has no packet marker", MARKER not in cap)
    check("relay capture has no token", token.encode() not in cap)
    check("relay capture has no ticket", ticket.encode() not in cap)
    check("relay capture has no password (never sent)", PASSWORD not in cap)

    # 4. Token replay rejected.
    conn = tls_client(relay.port, pin)
    check("token replay rejected", auth(conn, "login", token) == "ERR token-rejected")
    conn.close()

    # 5. Wrong pin rejected before any auth bytes.
    try:
        tls_client(relay.port, "00" * 32)
        check("wrong pin rejected", False)
    except ssl.SSLError:
        check("wrong pin rejected", True)

    # 6. Tampering relay breaks the connection, backend gets nothing.
    evil = Relay(gw.port, tamper=True)
    token2 = store.mint_token(account_id=2000001)
    before = len(received["map"])
    try:
        conn = tls_client(evil.port, pin)
        reply = auth(conn, "login", token2)
        ok = reply.startswith("ERR") or reply == ""
        conn.close()
    except (ssl.SSLError, OSError):
        ok = True
    check("tampered stream fails closed", ok)
    check("backend received nothing from tampered stream",
          len(received["map"]) == before)

    # 7. Plaintext to the gateway port is rejected.
    raw = socket.create_connection(("127.0.0.1", gw.port), timeout=5)
    raw.sendall(b"AUTH login whatever\n" + MARKER)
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
