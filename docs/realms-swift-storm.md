# Friheim realms — Swift and Storm

Status: implemented 2026-12-25 (Allan). Pure remains the public-first
realm; Swift opens with demand, Storm only with PvP/WoE ready
(docs/rates-decision.md). Both stacks run locally for testing and are
not announced to players yet.

## Rates (exact, fixed by Friheim)

| Realm | Base/job/quest EXP | Common/heal/use/equip drops | Cards | MVP card |
|---|---:|---:|---:|---:|
| Pure | 3x | 2x | 1x | 1x |
| Swift | 10x | 5x | 3x | 1x |
| Storm | 50x | 10x | 5x | 1x |

One server binary for every realm. The container entrypoint selects
the profile with `FRIHEIM_PROFILE=pure|swift|storm` and copies
`conf/import/profiles/<realm>-battle_conf.txt` (friheim-server repo)
over `conf/import/battle_conf.txt`. Pure keeps its committed
battle_conf untouched. Booster caps (+100% EXP/drop), card immunity,
the earned weekly allowance and VIP-rate-off are code/config shared
by all realms and apply unchanged.

## Isolation

Each realm is its own compose stack with its own MariaDB database and
volumes, its own login/char/map/web ports and its own server name:

| Realm | Name | Login | Char | Map | Web | Database |
|---|---|---:|---:|---:|---:|---|
| Pure | Midgard Pure | 6900 | 6121 | 5121 | 8888 | ragnarok |
| Swift | Midgard Swift | 26900 | 26121 | 25121 | 28888 | friheim_swift |
| Storm | Midgard Storm | 36900 | 36121 | 35121 | 38888 | friheim_storm |

Ports bind to 127.0.0.1 only. Secrets live in `.env.swift` /
`.env.storm` (mode 600, never committed).

**No transfers between realms, ever** — and none are possible by
construction: characters, items and zeny exist only inside one
realm's database. There is no transfer tooling and none will be
added for faster-to-slower moves.

One launcher, one client (Allan, 2026-12-25): the launcher Play view
selects Pure/Swift/Storm, sign-in and panel talk to that realm's API
(Pure 18773, Swift 18774, Storm 18775), Play mints the ticket in that
realm's database and starts the shared client with
RUSTNAROK_CLIENT_SERVER pointing at that realm's login server.
Accounts and characters are isolated per realm: a Swift account does
not exist on Pure or Storm (verified locally: Swift login 200,
Storm/Pure 401, Swift game ticket issued). Sessions are stored per
realm in the launcher sandbox.

## Run

```sh
podman compose -p friheim-swift --env-file .env.swift -f docker-compose.swift.yml up -d
podman compose -p friheim-storm --env-file .env.storm -f docker-compose.storm.yml up -d
```

The realm database init also applies the panel/Argon2id schema
(`docker/realm-init/05-panel-schema.sql`, copied from friheim-api) so ticket-only
login works the same as Pure. Inter-server passwords must stay at 16 characters: longer values are
refused by the login-server char authentication (verified locally).
Registration stays closed
(`new_account: no`, `friheim_ticket_only: yes`).
