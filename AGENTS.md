# Friheim (umbrella) — agent guide

Friheim is a family of Ragnarok Online Renewal servers: free, no pay-to-win,
close to kRO. Paces: **Pure**, **Swift**, **Storm** — the 1–5x / 6–20x /
50–100x figures are internal design bands only. Each server's exact rate
is set by Friheim and fixed for everyone; players choose a server, never
an XP rate (no slider, no per-player choice). Player-facing copy says
"rate set by Friheim" until an exact rate is decided.
The first server is **Midgard Pure**. This repository is the umbrella: it owns
the design, the version lock, the self-hosting setup (Docker/Podman Compose +
MariaDB) and the player-facing overview. It contains no game code of its own.

**Language rule (Allan, 2026-12-25):** Friheim product and repos are
English-first; translations are generated later from the English source.
Conversation/memory with Allan stay pt-PT; do not write new product or
repo text in Portuguese.

## Boundaries

Belongs here: `README.md`, `docs/design.md`, `TODO.md`, `CHECKLIST.md`,
`versions.lock.json`, `scripts/setup.sh`, `scripts/verify-versions.sh`,
`docker/` (server image + entrypoint), `docker-compose.yml`, `.env.example`,
Friheim-owned branding under `assets/`.

Does not belong here (each lives in its own `admorelli/` repository):

- Client code and player packaging → `friheim-client` (fork of rustnarok-client).
- Server code → `friheim-server` (fork of rAthena, branch `rustnarok`).
- Patcher/launcher → `friheim-launcher` (fork of rpatchur).
- GRF/SPR/ACT tooling → `friheim-tools` (fork of ro-toolkit).
- English translation data → `friheim-translation` (fork of ROenglishRE).
- Plugin SDK / Auction House window → `friheim-ui-sdk`, `friheim-market-ui`
  (architecture TODO only; do not implement yet).
- Friheim-owned assets, config templates, patches → `friheim-assets`.
- Official game data (GRFs, BGM, `game-data/`): **never committed anywhere**.
  It is player-supplied; only its source, size and hash get locked.

`scripts/setup.sh` clones the components into `client/`, `server/`,
`launcher/`, `tools/`, `plugins/` — those checkouts are git-ignored here.
Never edit component code "from" this repo; change it in its own repo, then
bump the lock here.

## versions.lock.json rules

- `versions.lock.json` is the single source of truth for component versions:
  repo, branch, pinned commit, `PACKETVER` (20250402), runtime image digest
  and the locked game-data source/hash once verified.
- A component change is only "in Friheim" once its commit is pinned here.
  Keep `scripts/setup.sh` and `scripts/verify-versions.sh` in sync with the
  lock in the same commit — they currently hard-code the same commits.
- Never float a component on a branch head for a release/self-host build.

## Layered architecture (project-wide, enforced here by review)

Every Friheim component follows Presentation → BLL → DML, dependencies only
downward, no layer skipping, no cycles:

- **Presentation** — UI windows, CLI, launcher screens: rendering + input
  only, no business rules.
- **BLL** — domain rules, decisions, validation. On the server this layer is
  authoritative: the client and UI plugins only emit intents; they never
  decide items, zeny, fees, escrow or trade outcomes.
- **DML** — GRF/files, network/protocol, SQL/database, downloads: no UI, no
  domain rules.
- Support tools (mkpatch, fetch-data, setup/verify scripts, codegen) stay
  separate, reusable and uncoupled from Presentation.

When a design note or TODO in this repo proposes a feature, state which repo
and which layer owns each part before anyone implements it.

## Decided rules (do not relitigate silently)

- No pay-to-win: cash-shop style credits are earned through gameplay.
- Auction House replaces alt vending (one storefront per account, offline
  sales, buy orders); vending/autotrade is disabled only once it works.
- Teleporter is the stock rAthena Warper adapted for Friheim: towns,
  first field/dungeon map only and Eden Group HQ, priced in zeny. A
  destination opens when EITHER the character meets its base level OR
  the account has visited it. No guild castles/dungeons, instances or
  special-area shortcuts.
- Server is authoritative; UI plugins get no socket, no credentials, no raw
  game state — intents only, translated by the client host.
- Downloads are pinned by manifest + hash; official data is never committed.
- No server release download: self-hosting is git + README + Compose.
- Player client downloads: Flatpak/AppImage (Linux), zip (Windows), dmg
  (macOS). Never tar.gz.

## Realm change workflow (Allan, 2026-12-25)

Classify every feature by the lowest realm tier it belongs to, then
implement it there first and merge it upward:

- **Base/shared features** (Pure + Swift + Storm): implement and test on
  **Pure first**, then merge the same change into Swift and Storm.
- **Mid/high features** (Swift + Storm, not Pure): implement and test on
  **Swift first**, then merge the same change into Storm. Do not add them
  to Pure.
- **High-only features** (Storm only): implement directly on **Storm**.
  Do not merge them down into Swift or Pure.

This applies to server content/NPCs, client, launcher, site/API and
shared configuration. A feature is not done when it only works on its
first realm if the rule above says it must merge upward. Do not
implement the same behaviour separately per realm or copy it by hand:
Friheim uses one shared codebase/binary per component, with realm
selection through deployment/profile configuration and explicit feature
gates for mid/high or high-only behaviour.

Realm-only exceptions stay in profile/deployment configuration: exact
EXP/drop/card rates, `multi_level_up: yes` on Swift/Storm only, realm
name, ports, database/secrets, and launch gating (Swift with demand,
Storm only with PvP/WoE ready). Characters/economy remain isolated.

Branch/merge rules:

- The canonical shared/Pure line is the component main branch
  (`rustnarok` for friheim-server). Swift/Storm profile branches, when
  they exist, contain only profile/deployment deltas and merge from the
  canonical line; they are never a second implementation of shared code.
- Merge upward only: Pure -> Swift -> Storm for base features, and
  Swift -> Storm for mid/high features. High-only work stays on the
  Storm profile/gate and is never merged down.
- When merging, preserve `conf/import/profiles/swift-battle_conf.txt` and
  `storm-battle_conf.txt`; resolve conflicts in favour of the shared
  change plus the documented realm exceptions, never by dropping a
  profile. Verify the profile diff contains only intended exception keys.
- Deploy/smoke-test in merge order (Pure -> Swift -> Storm, or Swift ->
  Storm for mid/high) and check shared NPCs (including Eden/warper
  destinations), feature gates, rates and realm isolation before calling
  the change complete.

## YAGNI and reuse

- Prefer config, extension points, plugins and Friheim-owned modules over
  patching upstream cores (rustnarok-client, rAthena, rpatchur, ro-toolkit,
  ROenglishRE). Every upstream patch must be justified, minimal and easy to
  rebase; no speculative abstractions.
- Reuse versioned Friheim crates/modules (e.g. `friheim-ui-sdk`, a future
  shared crate) instead of copying code between repos. Create a shared crate
  only at the second real use. In Cargo workspaces, inherit
  `workspace.dependencies`, lints and edition where it fits.
- Small, readable changes; small focused commits; no secrets in git
  (`.env` stays local, only `.env.example` is committed).

## Verification

```bash
./scripts/setup.sh            # clone/update components at locked commits
./scripts/verify-versions.sh  # assert checkouts match versions.lock.json
cp .env.example .env          # then edit passwords + PUBLIC_HOST
docker compose up --build -d  # or podman compose; ports 6900/6121/5121/8888
docker compose ps && docker compose logs -f server
```

Keep local testing bound to `127.0.0.1` (`PUBLIC_HOST=127.0.0.1`) unless
deliberately exposing the server. Default credentials in `.env.example` are
for local development only.

## Working agreements

- Keep `TODO.md`/`CHECKLIST.md` current; record cross-repo progress in the
  project `PROGRESS.md` log as work happens, not at the end.
- On long tasks, report status at milestones, roughly every 5 minutes, and
  say plainly when something finishes or fails.
- Do not push or publish releases unless explicitly asked.

## Future work: shared AI harness (APM) — not yet

Planned, not implemented: a shared AI-agent harness for all Friheim repos
via APM (Microsoft Agent Package Manager), proposed repo
`admorelli/friheim-harness`, with primitives under
`.apm/{skills,instructions,agents,prompts,hooks}/`, an `apm.yml` manifest
plus `apm.lock.yaml` lockfile per repo, restored with `apm install --frozen`.
Until that exists, this `AGENTS.md` (and each component repo's) is the
source of truth. Do not create the harness repo or install APM unless
explicitly asked; design is tracked in the umbrella `TODO.md`.
