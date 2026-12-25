# Friheim TLS gateway (prototype)

Encrypted client channel without complicating everything: TLS 1.3
gateway in front of the rAthena login/char/map ports, which stay on
the internal network only. Design and rationale:
`../docs/encrypted-client-channel.md`.

- `gateway.py` — stdlib-only prototype gateway. First line inside
  TLS: `AUTH <login|char|map> <credential>`; login takes the
  single-use launcher token and returns a short session ticket for
  char/map; after that, raw rAthena bytes are spliced to the internal
  port. The game password never reaches client or gateway.
- `proof.py` — self-contained proof through an untrusted relay:
  TLS 1.3, ALPN, cert pinning, token single-use/replay, ticket
  channels, relay capture contains no token/ticket/packet plaintext,
  tampering fails closed, plaintext to the gateway port rejected.
  Run: `python3 proof.py` (15/15 on 2026-12-25).
- `Containerfile` — Podman image for Allan's PC. Needs
  `FRIHEIM_GW_CERT` / `FRIHEIM_GW_KEY` mounted read-only and
  `FRIHEIM_GW_BACKEND` pointing at the internal server host.
  Token minting/validation against the API is production work; the
  prototype store is in-memory with the same semantics.
