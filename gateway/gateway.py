#!/usr/bin/env python3
"""Friheim TLS gateway prototype (stdlib only).

Sits in front of the rAthena login/char/map ports, which stay on the
internal network. Clients open TLS 1.3 to the gateway, present a short
single-use launcher token on the login channel, and get a short-lived
session ticket for the char/map channels. The game password never
reaches the client or the gateway: the launcher authenticates against
the API over HTTPS (Argon2id server-side) and only the token travels.

Wire format inside TLS, first line only:
    AUTH <channel> <credential>\n
channel: login | char | map
credential: single-use token (login) or session ticket (char/map)
Gateway replies "OK <ticket>\n" on login, "OK\n" on char/map,
or "ERR <reason>\n" and closes. After that the stream is raw rAthena
bytes spliced to the matching internal port.
"""
import hashlib
import secrets
import socket
import ssl
import threading
import time

CHANNEL_PORTS = {"login": 6900, "char": 6121, "map": 5121}
TICKET_TTL = 120  # seconds, char/map ticket after login


class TokenStore:
    """Single-use login tokens + short session tickets.

    Production: tokens are minted by the API after launcher HTTPS auth
    and validated here against the API/DB; this in-memory store is the
    prototype stand-in with the same semantics.
    """

    def __init__(self):
        self._tokens = {}   # sha256(token) -> account_id
        self._tickets = {}  # sha256(ticket) -> (account_id, expiry)
        self._lock = threading.Lock()

    def mint_token(self, account_id):
        token = secrets.token_urlsafe(32)
        with self._lock:
            self._tokens[hashlib.sha256(token.encode()).digest()] = account_id
        return token

    def consume_token(self, token):
        with self._lock:
            return self._tokens.pop(hashlib.sha256(token.encode()).digest(), None)

    def mint_ticket(self, account_id):
        ticket = secrets.token_urlsafe(32)
        with self._lock:
            self._tickets[hashlib.sha256(ticket.encode()).digest()] = (
                account_id, time.time() + TICKET_TTL)
        return ticket

    def check_ticket(self, ticket):
        with self._lock:
            entry = self._tickets.get(hashlib.sha256(ticket.encode()).digest())
        if not entry or entry[1] < time.time():
            return None
        return entry[0]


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
    def __init__(self, certfile, keyfile, backend_host="127.0.0.1",
                 channel_ports=None, store=None):
        self.backend_host = backend_host
        self.channel_ports = channel_ports or CHANNEL_PORTS
        self.store = store or TokenStore()
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_3
        ctx.maximum_version = ssl.TLSVersion.TLSv1_3
        ctx.load_cert_chain(certfile, keyfile)
        ctx.set_alpn_protocols(["friheim-gw/1"])
        self.ctx = ctx
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    def serve(self, host, port):
        self.sock.bind((host, port))
        self.sock.listen(64)
        self.port = self.sock.getsockname()[1]
        while True:
            try:
                raw, _ = self.sock.accept()
            except OSError:
                return
            threading.Thread(target=self._handle, args=(raw,), daemon=True).start()

    def _handle(self, raw):
        try:
            conn = self.ctx.wrap_socket(raw, server_side=True)
        except (ssl.SSLError, OSError):
            raw.close()
            return
        try:
            line = b""
            while not line.endswith(b"\n") and len(line) < 512:
                chunk = conn.recv(1)
                if not chunk:
                    conn.close()
                    return
                line += chunk
            parts = line.decode("ascii", "replace").strip().split(" ")
            if len(parts) != 3 or parts[0] != "AUTH" or parts[1] not in self.channel_ports:
                conn.sendall(b"ERR bad-auth-frame\n")
                conn.close()
                return
            channel, credential = parts[1], parts[2]
            if channel == "login":
                account = self.store.consume_token(credential)
                if account is None:
                    conn.sendall(b"ERR token-rejected\n")
                    conn.close()
                    return
                ticket = self.store.mint_ticket(account)
                conn.sendall(f"OK {ticket}\n".encode())
            else:
                if self.store.check_ticket(credential) is None:
                    conn.sendall(b"ERR ticket-rejected\n")
                    conn.close()
                    return
                conn.sendall(b"OK\n")
            backend = socket.create_connection(
                (self.backend_host, self.channel_ports[channel]), timeout=10)
            _splice(conn, backend)
        except (ssl.SSLError, OSError):
            try:
                conn.close()
            except OSError:
                pass


def load_token_hashes(store, path):
    """Bootstrap tokens for local proof: file of sha256(token) hex lines.
    Production tokens are minted/validated via the API, never files."""
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                store._tokens[bytes.fromhex(line)] = 0


if __name__ == "__main__":
    import os
    gw = Gateway(os.environ["FRIHEIM_GW_CERT"], os.environ["FRIHEIM_GW_KEY"],
                 backend_host=os.environ.get("FRIHEIM_GW_BACKEND", "127.0.0.1"))
    if os.environ.get("FRIHEIM_GW_TOKEN_HASHES"):
        load_token_hashes(gw.store, os.environ["FRIHEIM_GW_TOKEN_HASHES"])
    print("friheim gateway listening", flush=True)
    gw.serve(os.environ.get("FRIHEIM_GW_HOST", "127.0.0.1"),
             int(os.environ.get("FRIHEIM_GW_PORT", "16900")))
