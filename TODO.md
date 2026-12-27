# Friheim — TODO

Updated: 2026-12-27

> Language rule (Allan, 2026-12-25): Friheim product and repos are
> English-first; translations are generated later from the English
> source. Conversation/memory with Allan stay pt-PT. New entries are
> written in English.

## Now

- [ ] Confirm **Midgard Pure** startup with MariaDB on Podman and test ports 6900, 6121, 5121 and 8888.
- [ ] Collect login/char/map/web logs and fix configuration or entrypoint if needed.
- [ ] Build and test the Linux client.
- [ ] Connect the client to the local server using game data supplied by Allan (compatible `data.grf` and, optionally, `data/`, `System/` and `BGM/`). Do not commit game data.

## Plugin and repo architecture — design, do not implement yet

- [ ] Design the UI plugin architecture and the repository split.
  - `friheim-client`: rustnarok-client fork with only the plugin host.
  - `friheim-ui-sdk`: stable traits and types to register windows, draw, receive input/events and request data from the host.
  - `friheim-market-ui`: Auction House window in its own git repo, consumed as a compiled, versioned crate.
  - `friheim-server`: rAthena fork with authoritative Friheim modules.
  - `friheim-launcher`: distribution and updating of client and plugins.
- [ ] Define the security boundary: a plugin emits intents; it never accesses sockets, credentials or raw game state.
- [ ] Define SDK versioning and compatibility between client, plugins and server protocol.
- [ ] Evaluate a future move to sandboxed WASM plugins, without blocking the first compiled version.
- [ ] Record that the current rustnarok-client add-on is not suitable for UI: it is an external JSON process that only receives coloured NPC chat and replies with whispers.

## Auction House

- [x] Modern Auction House implemented and deployed on Pure/Swift/Storm (2026-12-27): fixed price, buy orders, one storefront per account, stacks, search, claims and price history, with graphical windows in game, in the site panel and in the launcher. Server remains authoritative; vending/autotrade still to disable after Allan confirms the flow.
- [ ] Reuse only the useful base of rAthena's legacy Auction System: escrow, expiry and mail delivery.
- [x] Auction House rules implemented: 20 listings per account, 5% fee, 7-day expiry into claims; equipped, bound and expiring items cannot be listed.
- [ ] Disable vending/autotrade only once the Auction House works.
- [x] Control panel read-only MVP + Argon2id + SSO-first creation implemented and proven locally (isolated stack :18772/:18773, API tests 18/18, E2E login/migration/SSO/anti-merge, patched login-server compiles with libargon2). See `docs/control-panel.md`.
- [ ] Deploy Argon2id to the main server in the documented order (backup → panel-schema.sql → patched login-server → FRIHEIM_PANEL_MIGRATE_LEGACY=1) before any tester/public login; plain text still exists on the main DB until then.
- [ ] Production SSO: Allan creates Google/Discord OAuth apps and stores secrets in vault/env (exact steps in docs/control-panel.md), then wire authorize/callback PKCE behind own domain HTTPS; test provider stays local-only. Facebook out initially.

## Teleporter

- [x] Implemented 2026-12-25 (Allan asked where the agreed warper was):
  Friheim Warper NPC in Prontera (162,181), Izlude (132,147) and
  Izlude_a/c (197,208), all realms. 28 curated destinations: 10 main
  cities, 8 levelling fields, 10 dungeon entrances (outside the
  portal; no interiors/advanced floors/MVP rooms, no WoE castles,
  instances or quest-locked maps). Account-wide discovery unlock via
  OnPCLoadMapEvent + loadevent mapflags (#friheim_warp_unlock bitmask;
  Prontera/Izlude always open), small zeny cost per trip (300-2000z).
  Script: server npc/custom/friheim/warper.txt, loaded from
  npc/scripts_custom.conf. Proven on the isolated AB stack with
  OpenKore (separate account): Izlude->Prontera warp -500z, locked
  cities shown as [locked], entering Geffen unlocked it account-wide.
  Deployed image localhost/friheim-server:warper-20251225 on
  Pure/Swift/Storm, map logs 0 errors.

## Design decisions still open

- [ ] What the optional payment buys, without selling power.
- [ ] Whether credits earned in game can buy power items from the old cash shop.
- [x] EXP/drop booster items: inventory and balancing proposal in
  `docs/exp-drop-items.md` (one earned account-bound pair, manual
  +50% / gum +50% common drops, 30 min, 4+2 per account per week,
  +100% stacking caps, cards/MVP immune to drop boosters, HE/X3/
  Premium/Kafra/VIP rate machinery disabled, credits never buy
  rate), approved by Allan 2026-12-25 14:34 and implemented
  (caps/card immunity in code, gum +50%, 32 banned boosters
  neutralised via db/import, VIP rates 0, weekly claim NPC with
  14-day rental expiry). Remaining: gate the claim behind weekly
  earned content before public launch.
- [ ] Tradability of credits and of items bought with credits.
- [ ] Weekly cap on effective credits, catch-up and difficulty weighting.
- [x] Exact Midgard Pure rates within the Pure 1–5x band. Proposal
  with pros/cons and estimates in `docs/rates-decision.md`
  (Pure 3/3/3 EXP, drops 2x, cards 1x; Swift 10x; Storm 50x),
  approved by Allan 2026-12-25 14:31 and applied to Pure
  (conf/import/battle_conf.txt); Swift/Storm profiles in
  docs/profiles/, Pure first. Allan clarified 2026-12-25 14:28: the bands
  (Pure 1–5x / Swift 6–20x / Storm 50–100x) are Friheim's internal
  design ranges, never a player choice or XP slider — the player
  chooses the server, each server's exact rate is fixed by Friheim
  and the same for everyone. Site copy/news updated accordingly
  (ranges removed from public copy).
- [ ] Target episode/content and degree of closeness to current kRO/iRO.
- [ ] Main language of the server and community. (Product and repos are
  English-first per Allan, 2026-12-25; translations are generated later.)

## Test the launcher from scratch (Allan's request, 2026-12-25 — for later)

- [ ] Step-by-step launcher test guide from a clean install: get the launcher, Setup downloads pinned data (friheim-fetch-data, manifest+hash), Play starts the Rust client, login on the local server.
- [ ] Current blocker: the rpatchur GUI does not start natively on CachyOS without libwebkit2gtk-4.0 (it builds and passes tests in the Ubuntu 22.04 container). Possible paths to evaluate: update web-view→wry/tao (WebKitGTK 4.1), run the GUI in a container with a display, or replace the launcher UI; meanwhile the testable path is the CLI tool the Setup button would run.

## Packaging: only the launcher is installable (Allan's decision, 2026-12-25 — after login verification)

- [ ] The installable pack is the launcher only: Linux Flatpak/AppImage, Windows zip, macOS dmg, never tar.gz. Do not package the client inside the launcher.
- [ ] On first start/Setup, the launcher downloads in parallel (1) the Friheim client binary from the pinned release and (2) the pinned GRFs/data via friheim-fetch-data; it verifies both hashes and only then enables Play.
- [ ] This replaces/adjusts the previous client packaging as a separate download (client Flatpak/AppImage/zip/dmg) — review when executing.

## Self-updating launcher (Allan's design, 2026-12-25 — after verification)

- [ ] Signed release manifest (Ed25519/minisign): version, URLs, sizes and SHA-256 per platform; verification on startup.
- [ ] Parallel download with client/GRF when applicable; staging in a separate folder; a small helper swaps binaries with the launcher closed and relaunches; rollback if the new binary fails to start; never update with the game running; stable/beta channels later (YAGNI).
- [ ] Per format: Flatpak updates via the Flatpak repository; AppImage via AppImageUpdate/zsync or file swap; portable Windows zip via helper (a running exe does not replace itself); macOS dmg via .app swap, with signing/notarisation to handle.
- [ ] Client and data have their own pinned manifests, separate from the launcher.

## Friheim's own UI assets (Allan's decision, 2026-12-25)

- [x] Inventory of the 506 missing UI images + procedural generator + design system in friheim-assets/ui/ (visual clone of the recent UI, original art by code, no copying Gravity assets).
- [x] select_character_ver3 prototype (36 images) generated and installed as a reversible local overlay on the PC. Await Allan's visual approval before pushing.
- [x] Complete own UI skin generated 2026-12-25 (Allan scope: UI elements only): all 506 inventoried images incl. 20 cashemotion + 16 login extras (original login background/window), exact dimensions, states, English labels, in friheim-assets/ui/skin/Friheim (522 images, generator generate_skin.py, preview preview-skin.png). Installed reversibly on PC at game-data/Skin/Friheim; pick Friheim in Esc > Game Settings > Skin, delete folder to undo. Revised 2026-12-25 (Allan: too cartoon/retro; Oxygen-inspired glass, mascot alignment fixed at real client anchors, preview-compare.png + preview-alignment.png) and reinstalled on PC (cartoon version kept as Skin/Friheim-cartoon-backup). Awaiting Allan visual approval before declaring complete/pushing.
- [ ] Lua tables: revalidate the 8 previously missing against System/luafiles514 of the iRO Dec-25-2026 pin (381 files vs 167); minimal/Friheim-authored tables only for systems the server actually offers and that are still missing.
- [x] Version alignment (assessed 2026-12-25, superseded by the 20250402 + iRO Dec-25-2026 pin): previously keep PACKETVER 20220406; pinned data is iRO Dec 2018 (2023 archive), do not align downwards. After gameplay is proven, evaluate a newer data pin (kRO 2024 tested upstream or current iRO) in a reversible A/B test with a new manifest/hash before changing the main pin.

## Maximum version target (Allan, 2026-12-25)
- [x] Reversible A/B (completed 2026-12-25, see PROGRESS.md): server PACKETVER 20250402 (define in src/custom/defines_pre.hpp, obfuscation off kept) + client packetver 20250402 + newest iRO data (iRO-Client-Dec-25-2026) in game-data-next/, without touching the current pin.
- [x] Validate in the A/B (login/char/map/walk/tutorial/OpenKore/UI/hashes proven; Allan's visual test + translation against the new System still missing): login/char/map, walk, tutorial, OpenKore (adapt local serverType), own UI assets (confirm which folders the new data already brings), translation, new hashes/manifest/versions.lock.json.
- [x] Switch the main pin to 20250402 + iRO Dec-25-2026 (approved by Allan 2026-12-25 13:29 and executed: main server rebuilt, game-data/ promoted, 2018 data in game-data-2018/ for rollback, new manifest/lock, OpenKore login/char/map on the main stack; Allan's visual test with run-client.sh and revalidating the translation against the new System still missing); stretch 20260820 only if there is a real gain (today it is just a number, thresholds stop at 20250402).

## Friheim patch server (Allan's decision, 2026-12-25)
- [x] Recommended design accepted: patch server only delivers our files (UI assets, overlays, client/launcher, signed manifests with official URLs+hashes). Never host/redistribute official GRF/System/BGM/zip or delta patches that reconstruct Gravity files.
- [x] Patcher test with a simulated local URL (127.0.0.1:18765, temporary, switched off at the end): friheim-fetch-data downloaded 2.4 GiB in 5s (18.6s total with hash+extraction, 200 files/2.6 GiB), our overlay verified by SHA-256, mkpatch generated a .thor with our files only (433 B), idempotent re-run. rpatchur GUI still blocked on CachyOS without libwebkit2gtk-4.0.
- [x] Launcher auto-update (Allan 2026-12-25, not optional): Flatpak bootstrap + signed payload (Ed25519 manifest, SHA-256 artifacts, staging, health check, rollback, deferred while game runs), proven 0.4.0→0.4.1 and bad-0.4.2 rollback locally. Production hosting/CDN + real release key still pending.
- [x] Periodic game-patch checks (Allan 2026-12-25 15:57 WET): idle launcher checks every 30s; Rust verifies the Ed25519-signed patch manifest, SHA-256 pins and plist agreement before fingerprinting metadata; changed metadata starts the full update; checks are skipped during play/full updates and offline checks back off 60s/120s/240s/5min while keeping Play from the last verified state. Payload 0.4.3 published to the local patch server and proven by isolated 0.4.2→0.4.3 auto-update; workspace tests 43/43.

## Launcher Flatpak + future stack (Allan, 2026-12-25)
- [x] Patcher/launcher in Flatpak: org.friheim.Launcher, GNOME 50 runtime, test bundle Friheim-Launcher.flatpak (2,832,872 B, SHA-256 aa924a86…91114) in ~/Muse-Workspace/ro-vanilla/, user-installed and local smoke/Setup proven; graphical GUI to be confirmed by Allan (muse-runner has no display).
- [x] Stuck dependency raised: web-view 0.7 (webkit2gtk-4.0 removed) -> wry 0.58/tao 0.38 (webkit2gtk-4.1/libsoup-3), external.invoke bridge kept, tests 27/27.
- [ ] Allan tests the GUI against the local patch server: friheim-patch-server (:18767) and friheim-iro-test-mirror (:18768) containers running; flatpak install --user --reinstall ~/Muse-Workspace/ro-vanilla/Friheim-Launcher.flatpak && flatpak run org.friheim.Launcher → automatic flow on open (no Setup button; Repair in Settings) → Play. Bundle 3,077,232 B SHA-256 99ebdd5a744feb81bbacfacde77eead45975a29cc9bf6ff1a7d188cabe3ec645 (rebuilt 2026-12-25 with the English embedded/served page, inline SVG play/check icons, fixed-rate copy — rate set by Friheim, player chooses the server, never an XP slider — and Play starting the client in its own game-data folder; workspace tests 30/30; friheim-launcher master f209646 pushed). Retest: flatpak install --user --reinstall ~/Muse-Workspace/ro-vanilla/Friheim-Launcher.flatpak && flatpak run org.friheim.Launcher (patch server :18767 and test mirror :18768 left running). Served client built with glibc 2.35 (Play GLIBC fixed 2026-12-25); page redesigned navy/teal/gold with CSS tokens to align with the visual identity. Document portal is not needed; muse-shared must be a supplementary group, never primary (cause of the bwrap error 2026-12-25); --no-documents-portal is only a workaround.
- [ ] Launcher Linux AppImage, Windows zip, macOS dmg reusing signed-manifest auto-update; Flatpak bootstrap payload auto-update proven locally (one final manual bootstrap reinstall for pre-bootstrap bundles).
- [ ] Future direction (Allan 13:16): keep raising launcher dependencies and evaluate dropping the webview using a stack equivalent to the Rust client's (winit/wgpu/native Rust UI, crates shared with friheim-client/friheim-ui-sdk). Trade-offs: eliminates WebKitGTK/GTK and the web UI (index_url/patch-server HTML), unifies the design system and packaging with the client, but it is a rewrite of the launcher presentation (window, progress, login, dialogs) and loses reuse of patch-server web pages; do it only when ui-sdk stabilises, keeping the patcher's BLL/DML intact.

- [x] Patch server on Podman (Allan 13:27): launcher/patch-server/ + local container 127.0.0.1:18767, Ed25519 manifest signed outside the container, pin 20250402 + iRO Dec-25-2026, Setup proof inside the Flatpak. Production (hosting/CDN, real key, Flatpak repo) to decide.

## Friheim visual identity (Allan, 2026-12-25 13:49)
- [x] Normative document created: your_files/visual-identity-friheim.md (English source; pt-PT original your_files/identidade-visual-friheim.md superseded 2026-12-25) + copies friheim-assets/brand/visual-identity.md and umbrella docs/visual-identity.md; executable tokens in friheim-assets/brand/tokens.css; launcher preview/mock in your_files/identidade-visual-friheim-preview.png; banner aligned to the palette. No push. Allan approved the identity otherwise on 2026-12-25 14:08 ("de resto estou de acordo"); only the launcher background remains between variant A light and B very dark, close to black — previews your_files/launcher-fundo-claro.png, launcher-fundo-escuro.png and launcher-fundos-comparacao.png, tokens/pages in ro-vanilla/launcher-variants/. Do not change the served background/bundle until Allan chooses.
- [x] Apply it on the launcher/patch-server page (GLIBC/launcher task, to avoid colliding): import tokens.css, automatic flow with no main Setup button, single gold Play, teal progress with numbers, Pure/online badges, discreet Repair/Settings, human errors with collapsed detail. The identity governs launcher/client/site from now on.

## Public exposure / tunnel (Allan, 2026-12-25 13:52)
- [x] Cloudflare Tunnel-style assessment recorded in docs/public-exposure.md: patch HTTP via free Cloudflare Tunnel; arbitrary game TCP is not free on Cloudflare (Spectrum Enterprise), Funnel limited to 443/8443/10000 beta, playit generic TCP Premium ~3–5 USD/month, ngrok small quotas; recommended closed testers with Tailscale sharing+ACL for game ports only and public beta with domain+Cloudflare Tunnel for patch + European VPS ~€6/month for TCP. No accounts/DNS/router changed; test Quick Tunnel not executed without approval (never for the iRO zip mirror or the game).
- [x] Allan's decision (13:53): closed testers first, zero cost. Prepared in docs/closed-testers.md + docs/tailscale-acl-testers.json + docker-compose.testers.yml.example, nothing applied.
- [ ] Allan executes the testers phase: apply the grants ACL (replace allow-all, real login), binding on the Tailscale IP only + UFW tailscale0, verify 22/8888 refuse as a tester, game accounts without GM, invite the first tester by device sharing. Never the :18768 mirror, 0.0.0.0, port-forward, Funnel or full tailnet members.
- [ ] After the testers: public beta decision, domain, VPS/region/ceiling, game on the PC with relay vs migrating to the VPS.
- [ ] Future direction: client as its own Flatpak/AppImage launched by the launcher instead of a loose binary in the launcher sandbox (evaluate; minimal glibc fix already delivered). Distribution client builds must always be in an old-glibc container (docker/Dockerfile.client-build), never on the bleeding-edge host.

## Site + intermediate API (Allan, 2026-12-25 13:54–14:00)
- [x] Static Astro site (visual identity, 7 pages, JS island for status/news only, no Node in production) in a separate repo `admorelli/friheim-site`; ASP.NET Core Minimal APIs C# REST/JSON API (OpenAPI, rate-limit, CORS, validation) in `admorelli/friheim-api`. DB isolated behind the API: site with no DB credentials/network (proven), API with a SELECT-only user on a disposable test DB, 501/manual registration contract. Local Podman proof 127.0.0.1:18770/18771, status online + news, graceful failure without the API, C# tests 10/10. Allan's recorded preference: C# dev, knows PHP, wants widely used tech, hates TypeScript/no Node in services — do not propose Node/TS without a reasonable alternative; Astro accepted.
- [ ] Allan visually approves the site (preview your_files/friheim-site-preview.png + http://127.0.0.1:18770 on the PC) and decides opening online registration (captcha/email, separate write user) and production (domain, Cloudflare Tunnel, API not published, real SELECT-only DB).
- [x] Public repos created and published on 2026-12-25: https://github.com/admorelli/friheim-site main `69df9fa11d544f2f6898485920dbb6451c30405b` and https://github.com/admorelli/friheim-api main `902ba0a72589e18c9638d527fbd2a94da7b1de12` (push via the PC's SSH with the friheim_github key, remote HEAD confirmed with ls-remote).

## Friheim APM harness (Allan, 2026-12-25 14:06)
- [x] Local staging prepared in ~/workspace/friheim-harness/ (24 files, YAML/frontmatter validated, no secrets): activity → APM picks harness → agent/persona → rules/skills → implementation flow; 5 agents (architect, developer, tech-lead, tester, web-dev), 3 shared instructions, 8 friheim-* skills, route-activity prompt, docs/routing.md, consumer apm.yml + restore apm install --frozen examples. No GitHub repo created, no APM installed, no push.
- [ ] Allan approves before creating the repo/installing: name admorelli/friheim-harness, supported targets/harnesses, default v1 agents, initial skills, versioning and pilot consumers (see friheim-harness/docs/decisions-needed.md).
- [x] GitHub Pages prepared/published (Allan 14:08): static site as project site https://admorelli.github.io/friheim-site/ — /friheim-site base by environment (future domain with no code), withBase() links, PUBLIC_FRIHEIM_API_BASE with an "unavailable" fallback without a public API, minimal-permission pages.yml workflow with no secrets, Pages/root/API builds proven locally. friheim-site commits 85fa72c (truncated package-lock fixed) + d11b7d1, push without force. Pages is static site only, never API/DB/patch/Gravity.
- [x] Site UI in English + inline SVG play icon (Allan 14:19): nav/buttons/status/news/rules/FAQ/contact/meta/aria in English, lang=en, routes kept; Play triangle and brand diamond no longer font glyphs (tofu). Pages and root builds proven, preview your_files/friheim-site-preview-en.png, published friheim-site bc5aba8. Launcher variants/preview glyphs also replaced with inline SVG; the real patch-server page on the PC still had ▶/✓ while another task was editing it — that task must swap in the same SVG and translate the launcher UI to English.
- [x] Site light/dark theme (Allan 14:21): semantic tokens (dark near-black default, light #EDF2F7), accessible sun/moon toggle, prefers-color-scheme first visit, persisted choice, no theme flash, AA contrast both themes, gold Play kept. Pages/root builds + container proven, previews your_files/friheim-site-light.png / friheim-site-dark.png, published friheim-site a417e2b.
- [x] GitHub Pages live at https://admorelli.github.io/friheim-site/ (verified 200 on 2026-12-25; deploy runs on push to main). Remaining only if Allan wants: own domain (DNS CNAME admorelli.github.io + repo vars FRIHEIM_SITE_URL/FRIHEIM_BASE_PATH=/) and public API (repo var PUBLIC_FRIHEIM_API_BASE + API CORS for the site origin only).
- [x] Site pendings closed + news published (Allan 14:26 "faz todas essas coisas que estão pendentes" + "publica também nas noticias"): English routes /how-to-play/ /status/ /news/ /rules/ /contact/ with base-aware redirects from the old Portuguese routes (Astro does not prefix redirect destinations with base — destinations built from FRIHEIM_BASE_PATH, proven Pages /friheim-site/... and root /...), shared strings in src/i18n/en.ts consumed by nav/buttons/status/news/theme, English-first rule in site AGENTS.md, Portuguese leftovers cleaned (.env.example, README, api.ts, server.py messages, tokens.css reference; PT scan = only the 5 redirect keys, justified). News "Friheim site is live, launcher readying for closed testers" (2026-12-25) published in friheim-api/news.json (c2f0e1179a4250d29e47af182c2ec3420ca4597d) and as static copy src/data/news.ts so Pages shows it without a public API (API overrides when reachable); no dates promised, registration stays manual. XP-rate clarification (Allan 14:28) applied to copy/news: fixed rate set by Friheim, no public ranges/slider. Builds Pages+root proven VM+PC (7 new routes + 5 redirects 200, zero wrong root links), previews your_files/friheim-home.png + friheim-news.png, published friheim-site c44b86bedcf358d83c2ffc24d8b385818bf329af on top of theme a417e2b, no force-push, remote HEADs confirmed, public Pages deploy verified by curl (new routes/redirects/news 200).

## Language: English-first (Allan, 2026-12-25)
- [x] Friheim product and repos are English-first; translations are generated later from the English source. Staging docs/repos translated and Portuguese filenames renamed (visual-identity, public-exposure, closed-testers, architect agent); conversation/memory with Allan stay pt-PT. Historical PROGRESS.md entries kept in pt-PT under the new English structure; new entries in English.
## Final registry — 2026-12-25 14:26 pendings closed

- [x] Site: English routes (/how-to-play/ /status/ /news/ /rules/ /contact/) with base-aware redirects from the old Portuguese routes, shared strings in src/i18n/en.ts, and the 2026-12-25 news published (friheim-site c44b86b, friheim-api c2f0e11, Pages deploy verified).
- [x] Launcher: workspace build + tests 30/30, English messages/page with inline SVG icons, Play working-directory fix, Flatpak bundle rebuilt (3,077,232 B, SHA-256 99ebdd5a…645) and proven inside the Flatpak; published friheim-launcher master f209646 (588d6f3, 3d928ae, f27e1e3, 14a0b6f, f209646), no force-push.
- [x] Staging published: friheim-assets 67608e2, friheim-ui-sdk 70dd0cd, friheim-market-ui 005a6f4, umbrella friheim dcab2d6, then lock/scripts bumped to launcher f209646 in umbrella 18e91d4 (pushed, remote HEAD confirmed). versions.lock.json identical in the umbrella clone (PC), VM staging (ro-vanilla-public) and PC project (ro-vanilla); setup/verify scripts in sync.
- [x] Fixed rates: public copy everywhere says the exact rate is fixed and set by Friheim, the player chooses the server, never an XP slider/per-player rate; Pure/Swift/Storm ranges are internal design bands only.
- [x] Lock verified against real remotes (git ls-remote, 2026-12-25): client 04704fb, server 3124da6 (rustnarok), launcher f209646, translation df5d706, tools d7e516c (develop), ui-sdk 70dd0cd, market-ui 005a6f4, assets 67608e2, site c44b86b, api c2f0e11, umbrella 18e91d4 — all match versions.lock.json.

### Real pendings remaining

- [ ] Exact rate per server — Allan's decision (proposal in docs/rates-decision.md); copy keeps "rate set by Friheim" until then.
- [ ] Launcher light/dark background — Allan's choice (variants ready, background unchanged).
- [ ] Allan's visual GUI/Play test: flatpak install --user --reinstall ~/Muse-Workspace/ro-vanilla/Friheim-Launcher.flatpak && flatpak run org.friheim.Launcher → automatic flow on open → Play (patch server :18767 and iRO test mirror :18768 left running).
- [ ] Harness repo approval: name admorelli/friheim-harness, supported targets/harnesses, default agents/skills and pilot consumers (friheim-harness/docs/decisions-needed.md); no repo created and no APM installed before approval.
- [ ] Optional: own domain (DNS CNAME + FRIHEIM_SITE_URL/FRIHEIM_BASE_PATH=/) and public API (PUBLIC_FRIHEIM_API_BASE + API CORS for the site origin only).
- [ ] Translation revalidation against the new System (PACKETVER 20250402 / iRO Dec-25-2026 data).

## Distributed swarm / volunteer servers (Allan, 2026-12-25 14:46)
- [x] Assessment recorded in docs/distributed-swarm.md: volunteers may move bytes, never decide state. Safe: signed patch/site/assets mirrors, edge TCP relays (credential caveat until encrypted client channel), read-only status, test capacity. Dangerous: volunteer map/char/login for Pure, central DB write access, AH settlement. Architectures A distribution/relay (do), B federated realms (separate, no transfers, fragmentation), C distributed map servers with central core (do not with volunteers), D isolated Swift/Storm/test instances (later, fenced). Signatures/reproducible builds prove origin, not runtime honesty; hardware owner can lie/fork; TPM/SGX attestation not a realistic answer at our scale. Phased: no swarm for closed testers, mirrors at public beta, known-operator relays after measurement/encryption, realms only with population pressure. Nothing implemented.
- [ ] Allan decides: accept "untrusted nodes move bytes, never decide state" with mirrors first at public beta, or explicitly choose federated realms later knowing fragmentation cost.

## Encrypted client channel (Allan, 2026-12-25 14:55)
- [x] Design + local prototype in docs/encrypted-client-channel.md and gateway/ (stdlib gateway.py, proof.py 15/15 through capturing/tampering relay, Containerfile): TLS 1.3 gateway, ALPN friheim-gw/1, cert pinning, single-use launcher token → char/map ticket, rAthena ports internal-only, client never sees password/MD5. Compared Noise/WireGuard/QUIC; TLS wins because rustls sync wraps existing TcpStream net code. Nothing public, no push.
- [ ] Allan decides: approve TLS gateway shape; gateway as C# service beside API; pin via signed manifest with rotation overlap.
- [ ] Production list in the doc: client rustls + AUTH frame at 3 connect points, ignore advertised char/map addresses, C# gateway with API token validation, launcher token mint, login-server token session without password path, PC E2E + capture check + rotation drill.
- [x] Implemented locally 2026-12-25 (Allan "combinado implementa"): gateway Podman on PC (localhost/friheim-gateway:dev, 127.0.0.1:16901, backend host.containers.internal → real rAthena 6900/6121/5121), Rust client module gateway/client-rust (rustls pinning verifier, AUTH frame, Read+Write stream) built release on PC and logged in through gateway to real login server (ticket issued, garbage probe closed by backend, token replay rejected); untrusted relay capture against real stack: TLSv1.3 + ALPN, 4067 bytes captured, marker/token not leaked. Bootstrap tokens via hash file only for local proof; production mint/validate via API. Client/launcher/API repos untouched (launcher-auth task owns those files).

## Own assets outside the GRFs (Allan, 2026-12-25)
- [x] Assessment + roadmap in docs/own-assets.md: UI loose/loading/icons/effects/audio/fonts replaceable with own quality assets; GRF contents out of scope, bring-your-own-data unchanged. Prototype icons/loading in friheim-assets/prototype/.
- [x] Phase 1: complete Friheim UI skin incl. 20 cashemotion + login/char-select backgrounds generated and installed reversibly (Skin/Friheim); Allan visual approval pending.
- [ ] ~~Phase 2: icon pipeline per category~~ Out of scope (Allan 2026-12-25 15:10 WET: UI elements only); icons-v2 reference only. Was: icon pipeline per category + top-200 hand-polished icons, AH/inventory first. V1 flat prototype rejected by Allan 2026-12-25; v2 painterly 16-icon prototype in friheim-assets/prototype/icons-v2/ (sheet, 24/48/96 recognition test, inventory/hotbar mock, pipeline README) **approved by Allan 2026-12-25 15:08 WET for use in pipeline/assets**. No push without coordination; do not scale to ~30k without a written batch plan.
- [ ] ~~Icons next generation~~ Out of scope (UI only); reference only. Was: icons next generation (Allan 2026-12-25 15:08 WET): more cartoonish/warm/less serious, closer to Ragnarok's mood, no Gravity assets copied; lands as icons-v3/ (Allan called it a later "v2"; renamed to avoid clashing with the approved set). Same 16 categories as prototype first, 24 px silhouette-before-colour gate and fixed batch parameters kept, Allan visual approval before scaling.
- [ ] Phase 3 (only if Allan reopens scope): UI SFX pack; BGM commission only with budget decision.
- [ ] Phase 4 (only if Allan reopens scope): effects by family, readability-tested.

## Cryptography / NIST internal TLS (Allan, 2026-12-25 15:13–15:14)
- [x] Rule recorded in docs/crypto-and-internal-tls.md: no MD5 anywhere, SHA-256 minimum hash, Argon2id passwords, TLS 1.3 on every hop including internal, approved algorithms only, deliberate key generation/storage/rotation/revocation, external MD5/SHA-1 checksums never accepted as proof (pin our own SHA-256).
- [x] fetch-data/patch manifests/lock cleaned 2026-12-25: MD5/SHA-1 fields, verification, marker and deps removed; SHA-256 required; zip built without AES feature (drops transitive sha1/pbkdf2/hmac). Legacy marker rewritten in SHA-256 form.
- [ ] API↔MariaDB: enforce SslMode=VerifyFull in production config, fail closed outside local test stack; MariaDB require_secure_transport=ON.
- [ ] Production hops HTTPS/TLS 1.3: patch server, site↔API same-site, API listener behind TLS/mTLS proxy; gateway↔rAthena co-located loopback or mTLS; rAthena inter-server + DB wrapped (WireGuard/mTLS) before any multi-host deploy; web :8888 loopback-only or disabled.
- [ ] rAthena fork legacy-crypto removal patch after launcher-auth lands: login MD5 modes + client-hash-check + use_MD5_passwords deleted, script md5()→sha256() (zero NPC callers), convert_passwords.sql/config.pl/doc examples deleted, httplib digest MD5 disabled/updated, md5calc deleted; build + OpenKore proof.
- [ ] Key rotation drills: gateway SPKI pin overlap, patch-signing key rotation, inter-server secret per environment; prove old keys fail after revocation.

## Launcher auth + ticket (Allan, 2026-12-25 14:49/14:54)
- [x] Two close buttons fixed (page Exit removed, native close only) and Play always visible (780x640 resizable, 680x560 minimum, scrolling content, fixed Play footer with reason line); previews your_files/launcher-auth-780x640.png + launcher-auth-680x560.png.
- [x] Launcher sign-in via API (Argon2id server-side, session 0600 in sandbox, password never stored/logged/passed to client, legacy `-t:<password>` argv handler removed), sign-out revokes tickets, SSO/device-code noted in UI copy.
- [x] One-time game ticket: API POST /api/auth/game-ticket (SHA-256 at rest, account+session+IP bound, 2 min, one active per account), client SSO packet 0x0825 with empty password field, login-server atomic consume + audit, friheim_ticket_only rejects player password/MD5; proven on isolated stack (accept, replay/password/MD5 rejected). See docs/launcher-auth.md.
- [x] NIST cleanup in fetch-data: archive verified by pinned SHA-256 only, MD5/SHA-1 fields/deps removed, patch manifest 2026-12-25.4 re-signed; Flatpak bundle rebuilt 3,036,752 B SHA-256 2f27202d…9103f and proven inside the sandbox.
- [ ] Deploy Argon2id + ticket-only to the main stack (backup → schema → patched login-server → friheim_ticket_only → migration flag) before testers; client TLS 1.3 gateway dial before public/relay exposure; production API HTTPS + OAuth apps; Allan GUI test + background choice.

## MuhRO inspiration roadmap (Allan, 2026-12-27)

- [x] Comparison and proposed roadmap in
  `docs/muhro-inspiration-roadmap.md`: QoL/guidance, economy, events,
  client and panel patterns worth learning from MuhRO, explicit
  non-copy list (no code/assets/text; no vote/booster power, stat
  costume enchants, alt vending or player-set rates), P0–P3 priorities,
  repo/layer ownership and success measures.
- [ ] P0: Friheim Hall + Workshop NPC grouping, `@lastwarp`/storage
  helpers/`@eventinfo`, level-aware guidance card, AH market
  transparency (last sales, trends, public snapshot API), training
  dummy/DPS and Build Manager v1.
- [ ] Allan decides: turbo policy (input buffer + hold-to-repeat vs
  MuhRO-style turbo/smart-cast), pity refining/grading scope
  (Swift/Storm only proposed), Happy-Hour bonus inside caps, guild
  commission rewards, handbook/planner vs instance fill-in priority.
