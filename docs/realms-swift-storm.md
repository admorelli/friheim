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

## Shared change workflow

Allan's permanent rule (2026-12-25): classify a feature by the lowest
realm tier it belongs to, implement it there first, then merge upward.

- **Base/shared (Pure + Swift + Storm):** implement/test on Pure, then
  merge into Swift and Storm.
- **Mid/high (Swift + Storm only):** implement/test on Swift, then merge
  into Storm. Never add these to Pure.
- **High-only (Storm only):** implement directly on Storm. Never merge
  these down into Swift or Pure.

Shared NPCs/content (for example Eden access and Friheim Warper
destinations), client/launcher behaviour and site/API behaviour must not
be forked per realm. The current model is one shared server
binary/image; the entrypoint selects the realm profile, and mid/high or
high-only behaviour is controlled by explicit profile/feature gates.

Only profile/deployment exceptions may differ: exact rates,
`multi_level_up: yes` on Swift/Storm (not Pure), realm name, ports,
database/secrets and launch gating. The canonical shared/Pure line is
the component main branch (`rustnarok` for friheim-server); any
Swift/Storm profile branch contains only profile/deployment deltas and
merges from that line. Merge upward only, preserve both profile files,
and verify their diff contains only intended exception keys. Deploy and
smoke-test in merge order, including shared NPCs, Eden/warper, feature
gates, rates and isolation, before marking work complete.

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

One launcher, one client, one global account (Allan, 2026-12-25):
sign-in happens once against the global account API (Pure instance,
18773); the launcher Play view selects Pure/Swift/Storm after
sign-in, Play mints the ticket in that realm's database and starts
the shared client with RUSTNAROK_CLIENT_SERVER pointing at that
realm's login server. Realm APIs (Swift 18774, Storm 18775) serve
status/news only and answer auth with 410. Characters and economy
stay isolated per realm; see docs/global-account.md. Sessions are stored per
realm in the launcher sandbox.

## Run

```sh
podman compose -p friheim-swift --env-file .env.swift -f docker-compose.swift.yml up -d
podman compose -p friheim-storm --env-file .env.storm -f docker-compose.storm.yml up -d
```

> `--env-file` is mandatory: without it compose loads Pure's `.env`.
> Realm variables are prefixed (`SWIFT_*`/`STORM_*`) so that mistake
> fails closed instead of crash-looping login/char on database
> `Access denied` (seen 2026-12-25 in the launcher as a Storm/Swift
> connection failure).

The realm database init also applies the panel/Argon2id schema
(`docker/realm-init/05-panel-schema.sql`, copied from friheim-api) so ticket-only
login works the same as Pure. Inter-server passwords must stay at 16 characters: longer values are
refused by the login-server char authentication (verified locally).
Registration stays closed
(`new_account: no`, `friheim_ticket_only: yes`).

## Web site and panel (local)

One site for all three realms: `docker-compose.web.yml` publishes
only `127.0.0.1:18780` (site + `/panel/` with a Pure/Swift/Storm
selector) and proxies `/api/<realm>/*` same-origin to each realm API
over the dedicated `friheim-web` network (Pure by stable
container name `friheim-main-api`; Swift/Storm aliases `api-swift`,
`api-storm`). Panel cookies are renamed per realm by the
proxy, so sessions coexist on one origin. Databases stay off that
network with no published ports. Start commands are in the compose
file header.
