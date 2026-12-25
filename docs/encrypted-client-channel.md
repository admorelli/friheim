# Friheim — encrypted client channel (design + prototype, 2026-12-25)

Allan's ask: end-to-end encryption in the client too, without
complicating everything. MD5 passwords are unacceptable; login moves
to the launcher (password only launcher → API over HTTPS, Argon2id
server-side), the game client never sees a password, and entry is by
short single-use token.

## What "end-to-end" honestly means here

Client ↔ Friheim gateway, TLS 1.3, certificate pinned in the
launcher/client. Relays, mirrors, ISPs and swarm volunteers see only
ciphertext and metadata (IPs, timing, sizes). The gateway splices
plaintext to rAthena on the internal network only — the game server
must read packets to be authoritative, so encryption cannot extend
inside it. rAthena's packet obfuscation is camouflage, not
encryption, and is not relied on.

## Options compared

| Option | Client work | Server work | NAT/relay | Keys | Verdict |
|---|---|---|---|---|---|
| **TLS 1.3 gateway** | `rustls` sync API wraps the existing `TcpStream` code; one crate | Small gateway service (C#, same stack as API) in front of internal ports | Plain TCP, any relay forwards it | Self-signed or ACME cert + SPKI pin in signed manifest | **Do this** |
| Noise Protocol | `snow` crate + own framing/handshake state | Own gateway, own session logic | Plain TCP | Static keys, pinning natural | Elegant, but we would own more crypto plumbing and debugging for no player-visible gain |
| WireGuard | Kernel/userspace tunnel per player, keys per account | VPN endpoint, IP allocation, abuse surface | UDP, NAT traversal work | Per-player keys to issue/revoke | A VPN is not a game channel; too much operation, exposes network semantics we do not want |
| QUIC | `quinn` async rewrite of sync net code | QUIC gateway, UDP | UDP blocked/throttled on some networks, relay harder | TLS certs again | Multiplexing we do not need; biggest client change, worst relay story |

TLS wins because the client is already synchronous TCP: `rustls`
`StreamOwned` presents Read/Write over the socket, so `net.rs`
changes at connect points, not in packet logic. Latency cost is one
extra handshake RTT per channel (login/char/map) and negligible
per-packet overhead; gameplay packets are small and infrequent
compared to TLS record capacity.

## Recommended shape (minimum)

```
launcher --HTTPS--> API (Argon2id, SSO) --mints--> single-use token (60 s)
client   --TLS1.3 pinned--> [untrusted relay?] --> gateway --internal--> rAthena 6900/6121/5121
```

1. Launcher authenticates; API mints a single-use token bound to
   account + device, ~60 s TTL. Password never leaves the
   launcher→API HTTPS leg; client never receives it.
2. Client opens TLS 1.3 to the gateway (ALPN `friheim-gw/1`), pins
   the gateway SPKI from the signed patch manifest (two pins during
   rotation), sends `AUTH login <token>` as the first line inside
   TLS. Gateway consumes the token (replay = reject), returns a
   session ticket (~2 min) for char/map channels, then splices raw
   rAthena bytes to the internal login port.
3. Char/map connections repeat TLS + `AUTH char|map <ticket>`. The
   server-advertised char/map IP:port in login packets is ignored
   for routing — the client always dials the gateway; this also
   removes the classic "server tells client to connect elsewhere"
   hole.
4. rAthena ports bind internal/localhost only, never public.
   Plaintext fallback is off in production builds; a dev flag may
   allow localhost plaintext for OpenKore testing, never shipped
   enabled. OpenKore keeps working against internal ports locally;
   it is a test tool, not a player path.
5. Gateway is a small C# service beside the API (Allan's stack,
   shared token validation/audit/rate-limit), Podman rootless,
   one public TCP port. Rate-limit auth frames per IP/account,
   audit token mint/consume/reject, no packet logging.

## Keys, pinning, rotation

- Gateway keypair generated on the server, private key never in git
  or image; cert self-signed is fine because trust comes from the
  pin, not a CA. ACME/Let's Encrypt also works and gives browser-
  style validation as a second signal, but pinning is the control.
- SPKI SHA-256 pin(s) ship in the signed patch manifest (Ed25519,
  already the patch design) and in the client build as bootstrap.
  Rotation: publish new pin alongside old → deploy new key →
  drop old pin next manifest. Revocation = manifest update;
  emergency = launcher refuses stale manifests past a max age.
- Anti-MITM: pin mismatch aborts before any auth bytes; TLS 1.3
  only, no downgrade; token single-use + short TTL bounds replay
  even if a token leaks; ticket bound to account, short TTL.
- Privacy: relays/ISPs see IPs, timing and sizes, not content,
  account or packets. Gateway sees player IP (needed for abuse
  handling); log retention short and documented.

## Prototype proof (2026-12-25, local, nothing public)

`gateway/` in this repo: stdlib-Python gateway + `proof.py` through
a capturing/tampering untrusted relay against fake backends.
15/15 checks: TLS 1.3 + ALPN, login token → ticket, char ticket,
exact packet round-trip, relay capture contains no token, ticket,
packet marker or password, token replay rejected, wrong pin
rejected, tampered stream fails closed with backend receiving
nothing, plaintext to the gateway port rejected. Containerfile
included for Podman on Allan's PC; not run there yet (no container
daemon in the VM session), and not pushed.

## All game traffic through gateway channel ports (Allan, 2026-12-25)

Allan clarified at 18:06 WET: everything passes through the TLS
gateway; login/char/map may have separate gateway ports, and the realm
backend stays hidden. The gateway service therefore exposes three
player-facing listeners — login `16901`, char `16902`, map `16903` by
default — sharing one certificate/pin. The port supplies the channel.
Inside TLS the client sends only `AUTH <realm> <credential>`; realm is
not in DNS/SNI and no backend host or port is sent to the client.

The launcher's realm selection is already bound to the game ticket,
because the global API mints it only in the selected realm's database.
On the login gateway port, the gateway asks the global API to validate
and claim that realm ticket for one route without consuming it, then
splices to that realm's hidden internal login backend; the
login-server still consumes the ticket from the unchanged SSO packet.
The gateway returns a two-minute route ticket bound to realm +
account. Char and map reconnect to their gateway ports with that
ticket, and the client ignores advertised char/map addresses.
Cross-realm game/route tickets and explicit wrong-channel frames fail
closed. Only the three gateway ports are player-facing game endpoints;
realm login/char/map/web/database ports stay internal.

Implemented in staging `gateway/`: three channel listeners, realm
routing table, realm-bound local validator, production HTTP validator
contract, Rust gateway-endpoint/frame shape, internal compose shape,
and a nine-hidden-backend proof (3 realms × login/char/map) through
untrusted relays, 44/44.

Live on Allan's PC the same day: the global API gained
`POST /internal/gateway/validate-game-ticket` (bearer secret from the
environment, atomic `gateway_claimed_at` claim in the selected
realm's database, ticket still consumed by that realm's
login-server), and the gateway container runs on the three realm
networks plus the web/API network, publishing only
127.0.0.1:16901/16902/16903 locally. A disposable-account proof went
register -> ticket -> gateway login (replay rejected) -> char ->
make/select character -> map for Pure, Swift and Storm, ignoring the
advertised char/map addresses; the account was deleted afterwards.
The pin the client verifies is the SHA-256 of the gateway
certificate DER (current + next during rotation), delivered by the
launcher config today and the signed manifest in production.

## Remaining to production (exact list)

1. Client: add `rustls` + pin verifier, gateway dial + AUTH frame
   at the three connect points in `net.rs`, ignore advertised
   char/map addresses, token handoff from launcher (env/pipe, never
   argv/logs), dev-only localhost plaintext flag.
2. Gateway: C# service, token validation against API/DB (replace
   prototype in-memory store), rate-limit/audit, compose service,
   rAthena ports internal-only in production compose.
3. Launcher: HTTPS auth + token mint flow (in progress in the
   launcher-auth task), pin delivery via signed manifest.
4. Login-server: accept token-authenticated sessions without
   password/MD5 path for players (Argon2id account work already
   designed in control-panel.md); decide how gateway asserts
   account identity to login-server (internal mTLS or shared
   secret on internal network only).
5. Test: OpenKore stays internal; add gateway E2E with real stack
   on the PC, packet capture check, rotation drill.

Rollback at every stage: gateway is additive; internal ports and
localhost dev flow keep working until production cutover flips
bind addresses and the client build flag.
