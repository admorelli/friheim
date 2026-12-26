# Friheim TLS gateway — three channel ports, hidden realm backends

Everything game-facing passes through the TLS gateway. It has three
player-facing listeners, one per channel, and routes each realm to
hidden internal backends:

| Client connects to | Gateway default | Backend selected inside TLS |
|---|---:|---|
| login gateway | 16901 | Pure/Swift/Storm login |
| char gateway | 16902 | Pure/Swift/Storm char |
| map gateway | 16903 | Pure/Swift/Storm map |

Clients know only the gateway host, these three ports, the pinned
certificate and the selected realm id. They never receive realm
backend hosts or ports. Realm login/char/map/web ports and databases
stay internal and publish no host ports. Design rationale:
`../docs/encrypted-client-channel.md`.

## Flow

1. Launcher signs in once to the global account API.
2. Player selects a realm; Play asks the API for a game ticket for
   that realm. The ticket exists only in that realm's database.
3. Client opens TLS 1.3 to the **login gateway port**, verifies the
   pinned certificate, and sends inside TLS:

   ```text
   AUTH <pure|swift|storm> <game-ticket>
   ```

   The port supplies the channel; realm is not in DNS, SNI or a
   backend address.
4. Gateway asks the global API to validate and claim that ticket for
   one route **without consuming it**. It replies `OK <route-ticket>`
   and splices the stream to the selected realm's hidden login
   backend. The client then sends the unchanged SSO packet; that
   realm's login-server atomically consumes the game ticket.
5. Char reconnects to the **char gateway port** and map to the **map
   gateway port**, each with `AUTH <realm> <route-ticket>`. The route
   ticket is bound to realm + account for two minutes. Advertised
   char/map IP/port values are ignored for routing.

Cross-realm game and route tickets are rejected. A game ticket can
claim only one gateway route. An explicit legacy frame naming the
wrong channel for a port is rejected. The password never reaches the
client or gateway.

## Files

- `gateway.py` — stdlib-only gateway, three channel listeners, realm
  routing table, local realm-bound ticket store, and production
  `HttpTicketValidator`.
- `proof.py` — nine fake hidden backends (3 realms × login/char/map)
  behind three gateway ports and untrusted relays. Exact routing,
  separate/hidden ports, wrong-channel, cross-realm and replay
  rejection, TLS 1.3/ALPN/pinning, relay confidentiality, tamper
  failure and plaintext rejection. Run `python3 proof.py`
  (44/44 on 2026-12-25).
- `client-rust/` — rustls pinned-client shape for `friheim-client`:
  caller selects the gateway address by channel, then
  `connect_gateway(..., realm, channel, credential)` sends only
  `AUTH <realm> <credential>`.
- `Containerfile` — Podman image exposing 16901/16902/16903. Mount
  cert/key read-only and set internal routes/API validator below.
- `docker-compose.gateway.yml` — local/internal deployment shape:
  only the three gateway ports are published, on loopback by default.

## Configuration

```sh
FRIHEIM_GW_LOGIN_PORT=16901
FRIHEIM_GW_CHAR_PORT=16902
FRIHEIM_GW_MAP_PORT=16903
FRIHEIM_GW_CERT=/run/secrets/gateway-cert.pem
FRIHEIM_GW_KEY=/run/secrets/gateway-key.pem
FRIHEIM_GW_REALMS_JSON='{
  "pure":{"host":"pure-server","login":6900,"char":6121,"map":5121},
  "swift":{"host":"swift-server","login":26900,"char":26121,"map":25121},
  "storm":{"host":"storm-server","login":36900,"char":36121,"map":35121}
}'
FRIHEIM_GW_VALIDATE_URL=https://api-internal/internal/gateway/validate-game-ticket
FRIHEIM_GW_VALIDATE_SECRET_FILE=/run/secrets/gateway-api-secret
```

`FRIHEIM_GW_REALMS_JSON` is gateway-only configuration. Without it,
local defaults route to loopback Pure 6900/6121/5121, Swift
26900/26121/25121 and Storm 36900/36121/35121. Without a validation
URL, the in-memory store is local-proof only; production must set the
API validator. `FRIHEIM_GW_SINGLE_PORT=1` keeps the legacy one-listener
migration mode and is not the production shape.

## Required API endpoint

`POST /internal/gateway/validate-game-ticket`, internal network only,
gateway-authenticated (mTLS target; bearer secret bootstrap):

```json
{"realm":"swift","ticket":"...","peerIp":"203.0.113.7"}
```

It checks the SHA-256 ticket hash in the selected realm DB, expiry,
`used_at IS NULL`, account/session/IP policy, then atomically claims
one gateway route without marking the game ticket used. Success:

```json
{"accountId":2000002,"realm":"swift","expiresAt":"..."}
```

Invalid, expired, used, wrong-realm or already-claimed tickets fail
closed. Audit realm/account/result, never the ticket value.

## Client/launcher integration contract

- Launcher config carries one gateway host, login/char/map gateway
  ports and current/next certificate SHA-256 pins from the signed
  manifest. It carries no realm backend host/port.
- Play still mints the ticket for the selected realm, then passes the
  client only realm + gateway endpoints + pin by environment/config
  and username/ticket/realm by the existing 0600 ticket file. No
  password, ticket or route ticket in argv/logs.
- Client stores the route ticket in memory only, uses the char/map
  gateway ports, and ignores advertised backend addresses. Plaintext
  direct mode is an explicit localhost development switch, never a
  production fallback.
- Production publishes only gateway 16901/16902/16903 for game traffic
  (plus site/API/patch HTTPS). The gateway joins each realm's internal
  network with unambiguous backend aliases; realm stacks publish no
  login/char/map/web/database host ports.

## Blue/green backends (zero-downtime deploys)

Each realm route may name two backend generations and which is
active:

```json
{"pure": {"active": "green",
          "backends": {"blue":  {"host": "friheim-pure-blue",
                                 "login": 6900, "char": 6121, "map": 5121},
                       "green": {"host": "friheim-pure-green",
                                 "login": 6900, "char": 6121, "map": 5121}}}}
```

With `FRIHEIM_GW_ROUTES_FILE` set, the gateway hot-reloads that file
(~2 s poll, atomic replace by the deploy script); flipping `active`
never restarts the gateway, so in-game splices are untouched. New
logins go to the active generation; the route ticket is bound to the
generation the login started on, so char/map stay there until the
session ends. `FRIHEIM_GW_STATUS_FILE` reports live splices per
realm/generation/channel — the deploy script waits for the old
generation to reach 0 before stopping it. While a map session is
live on one generation, the same account is refused a new login
that would enter the game on the other (`ERR account-in-game`):
both generations share the realm database during the drain and
rAthena's online checks do not cross generations. Runbook:
`../docs/blue-green.md`; proof: `python3 blue_green_proof.py`
(21/21 on 2026-12-26). Deploy with
`../scripts/blue-green-deploy.sh`.
