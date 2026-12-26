#!/usr/bin/env python3
"""Blue/green proof for the Friheim gateway (stdlib only).

Fake blue/green backends announce their generation on connect. The
proof flips the active backend through the routes file (no gateway
restart) and checks: new logins land on green, a session that started
on blue keeps char/map on blue, the same account cannot enter the
game on green while its blue map session is live, the status file
counts splices per generation, blue drains to 0 after disconnect,
and a broken routes file keeps the previous routes.
"""
import json
import os
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gateway import Gateway, TokenStore  # noqa: E402

CHECKS = []


def check(name, condition):
    CHECKS.append((name, bool(condition)))
    print(f"{'ok' if condition else 'FAIL'} - {name}")


class FakeBackend:
    def __init__(self, banner):
        self.banner = banner
        self.sock = socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(64)
        self.port = self.sock.getsockname()[1]
        threading.Thread(target=self._loop, daemon=True).start()

    def _loop(self):
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            threading.Thread(target=self._serve, args=(conn,),
                             daemon=True).start()

    def _serve(self, conn):
        try:
            conn.sendall(self.banner + b"\n")
            while True:
                data = conn.recv(4096)
                if not data:
                    break
                conn.sendall(data)
        except OSError:
            pass
        finally:
            conn.close()


def route(port):
    return {"host": "127.0.0.1", "login": port, "char": port, "map": port}


class Client:
    def __init__(self, port):
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        ctx.minimum_version = ssl.TLSVersion.TLSv1_3
        ctx.set_alpn_protocols(["friheim-gw/1"])
        raw = socket.create_connection(("127.0.0.1", port), timeout=5)
        self.conn = ctx.wrap_socket(raw, server_hostname="localhost")
        self.buf = b""

    def line(self):
        while b"\n" not in self.buf:
            chunk = self.conn.recv(4096)
            if not chunk:
                break
            self.buf += chunk
        line, _, self.buf = self.buf.partition(b"\n")
        return line.decode()

    def auth(self, realm, credential):
        self.conn.sendall(f"AUTH {realm} {credential}\n".encode())
        return self.line()

    def close(self):
        try:
            self.conn.close()
        except OSError:
            pass


def write_routes(path, payload):
    with open(path, "w") as f:
        json.dump(payload, f)
    # Guarantee a distinct mtime for the hot-reload check.
    future = time.time() + 2
    os.utime(path, (future, future))


def main():
    tmp = tempfile.mkdtemp(prefix="friheim-bg-proof-")
    cert, key = os.path.join(tmp, "cert.pem"), os.path.join(tmp, "key.pem")
    subprocess.run(
        ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
         "-keyout", key, "-out", cert, "-days", "1",
         "-subj", "/CN=localhost"],
        check=True, capture_output=True)
    blue, green = FakeBackend(b"BLUE"), FakeBackend(b"GREEN")
    routes_file = os.path.join(tmp, "routes.json")
    status_file = os.path.join(tmp, "status.json")
    backends = {"blue": route(blue.port), "green": route(green.port)}
    write_routes(routes_file, {"pure": {"active": "blue",
                                        "backends": backends}})
    store = TokenStore()
    gw = Gateway(cert, key, store=store, routes_file=routes_file,
                 status_file=status_file)
    threading.Thread(
        target=gw.serve_channels,
        args=("127.0.0.1", {"login": 0, "char": 0, "map": 0}),
        daemon=True).start()
    for _ in range(100):
        if len(gw.ports) == 3:
            break
        time.sleep(0.05)
    ports = gw.ports

    # Session 1 starts on blue.
    token1 = store.mint_token(1001, realm="pure")
    c = Client(ports["login"])
    reply = c.auth("pure", token1)
    check("login blue OK", reply.startswith("OK "))
    ticket1 = reply.split()[1]
    check("login splice is blue", c.line() == "BLUE")
    c.close()
    c = Client(ports["char"])
    check("char blue OK", c.auth("pure", ticket1) == "OK")
    check("char splice is blue", c.line() == "BLUE")
    c.close()
    map_blue = Client(ports["map"])
    check("map blue OK", map_blue.auth("pure", ticket1) == "OK")
    check("map splice is blue", map_blue.line() == "BLUE")

    # Flip to green without restarting the gateway.
    write_routes(routes_file, {"pure": {"active": "green",
                                        "backends": backends}})
    token2 = store.mint_token(1002, realm="pure")
    c = Client(ports["login"])
    reply = c.auth("pure", token2)
    check("login after flip OK", reply.startswith("OK "))
    ticket2 = reply.split()[1]
    check("login splice is green", c.line() == "GREEN")
    c.close()
    map_green = Client(ports["map"])
    check("map green OK", map_green.auth("pure", ticket2) == "OK")
    check("map splice is green", map_green.line() == "GREEN")

    # Pre-flip session still routes char to blue.
    c = Client(ports["char"])
    check("old ticket char OK", c.auth("pure", ticket1) == "OK")
    check("old ticket char splice stays blue", c.line() == "BLUE")
    c.close()

    # Same account cannot enter green while blue map session is live.
    token1b = store.mint_token(1001, realm="pure")
    c = Client(ports["login"])
    check("second login same account refused during drain",
          c.auth("pure", token1b) == "ERR account-in-game")
    c.close()

    with open(status_file) as f:
        status = json.load(f)
    pure = status["realms"]["pure"]
    check("status active is green", pure["active"] == "green")
    check("status blue map count 1", pure["backends"]["blue"]["map"] == 1)
    check("status green map count 1",
          pure["backends"]["green"]["map"] == 1)

    # Blue drains when the old session disconnects.
    map_blue.close()
    drained = False
    for _ in range(100):
        with open(status_file) as f:
            status = json.load(f)
        if status["realms"]["pure"]["backends"]["blue"]["total"] == 0:
            drained = True
            break
        time.sleep(0.05)
    check("blue drains to 0", drained)

    token1c = store.mint_token(1001, realm="pure")
    c = Client(ports["login"])
    reply = c.auth("pure", token1c)
    check("account can login green after drain", reply.startswith("OK "))
    check("post-drain splice is green", c.line() == "GREEN")
    c.close()
    map_green.close()

    # Broken routes file keeps previous routes.
    with open(routes_file, "w") as f:
        f.write("{not json")
    future = time.time() + 4
    os.utime(routes_file, (future, future))
    token3 = store.mint_token(1003, realm="pure")
    c = Client(ports["login"])
    reply = c.auth("pure", token3)
    check("broken routes file keeps green", reply.startswith("OK "))
    check("broken routes splice still green", c.line() == "GREEN")
    c.close()

    failed = [name for name, ok in CHECKS if not ok]
    print(f"\n{len(CHECKS) - len(failed)}/{len(CHECKS)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
