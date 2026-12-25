# Friheim — TODO

Updated: 2026-12-25

> Language rule (Allan, 2026-12-25): Friheim product and repos are
> English-first; translations are generated later from the English source.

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

- [ ] Design the modern Auction House that replaces alt vending: fixed price, buy orders, one storefront per account, stacks, search and price history.
- [ ] Reuse only the useful base of rAthena's legacy Auction System: escrow, expiry and mail delivery.
- [ ] Define per-account limits, zeny fees, listing duration and rules for account-bound items.
- [ ] Disable vending/autotrade only once the Auction House works.

## Teleporter

- [ ] Curate the list of main cities.
- [ ] Curate dungeon entrances, without interiors, advanced floors or MVP rooms.
- [ ] Curate common levelling fields.
- [ ] Implement account-wide discovery unlock.
- [ ] Define the zeny cost by distance/level.
- [ ] Block shortcuts to WoE, instances, quest maps and unmet access requirements.

## Design decisions still open

- [ ] What the optional payment buys, without selling power.
- [ ] Whether credits earned in game can buy power items from the old cash shop.
- [ ] Tradability of credits and of items bought with credits.
- [ ] Weekly cap on effective credits, catch-up and difficulty weighting.
- [ ] Exact Midgard Pure rate, chosen by Friheim within the internal Pure 1–5x design band and then fixed for everyone on the server (Allan, 2026-12-25: ranges are our design choice, not the player's; no XP slider/per-player rate). Until decided, player-facing copy says "rate set by Friheim".
- [ ] Target episode/content and degree of closeness to current kRO/iRO.
- [ ] Main language of the server and community. (Product and repos are
  English-first per Allan, 2026-12-25; translations are generated later.)

## Shared AI harness (future, do not execute yet)

- [ ] Create a shared AI harness repository for the Friheim repos (proposed name: `admorelli/friheim-harness`), managed via APM (Microsoft Agent Package Manager).
- [ ] Local skills/instructions in a dedicated `.apm/{skills,instructions,agents,prompts,hooks}/` directory in each repo.
- [ ] APM manifest and lockfile in each repo — `apm.yml` and `apm.lock.yaml` files (official APM format) — for reproducible restore with `apm install --frozen`.
- [ ] Only after Allan decides: create the repo and install/configure APM. Until then, each repo's AGENTS.md is the source of rules.

## Visual mods / QoL (evaluate later, do not implement yet)

- [ ] Evaluate facilitating GrayGRF-style visual/QoL mods (grey maps, fewer effects, GPU savings).
- [ ] Weigh performance/accessibility benefit vs competitive advantage (visibility in PvP/WoE).
- [ ] Define an allowlist policy for visual mods in the client/launcher, with verified integrity (hash/manifest).
- [ ] Distinguish allowed visual QoL from cheating; do not download/apply third-party GRFs without a decision.

## Local server / entrypoint

- [ ] Entrypoint/Compose must seed/align the inter-server account `s1` in the DB with `INTER_PASSWORD` (and limit the password to <=24 chars): on 2026-12-25 the DB had the default `p1` and a generated 32-char password was rejected, causing "server closed" on first login.

## Test the launcher from scratch (Allan, 2026-12-25 — later)

- [ ] Step-by-step launcher test from a clean install: get the launcher, Setup downloads pinned data (friheim-fetch-data, manifest+hash), Play starts the Rust client, log in to the local server.
- [ ] Current blocker: the rpatchur GUI does not start natively on CachyOS without libwebkit2gtk-4.0 (it compiles and passes tests in the Ubuntu 22.04 container). Options to evaluate: update web-view→wry/tao (WebKitGTK 4.1), run the GUI in a container with a display, or replace the launcher UI; meanwhile the testable path is the CLI tool the Setup button would run.

## Packaging: only the launcher is installable (Allan, 2026-12-25 — after login verification)

- [ ] The installable pack is the launcher only: Flatpak/AppImage (Linux), zip (Windows), dmg (macOS), never tar.gz. Do not bundle the client inside the launcher.
- [ ] On first run/Setup, the launcher downloads in parallel (1) the Friheim client binary from the pinned release and (2) the pinned GRF/data via friheim-fetch-data; it verifies both hashes and only then enables Play.
- [ ] This replaces/adjusts the earlier client packaging as a separate download (client Flatpak/AppImage/zip/dmg) — revisit when implementing.

## Self-updating launcher (Allan's design, 2026-12-25 — after verification)

- [ ] Signed release manifest (Ed25519/minisign): version, URLs, sizes and SHA-256 per platform; verified at startup.
- [ ] Parallel download with client/GRF where applicable; staging in a separate folder; a small helper swaps binaries with the launcher closed and relaunches; rollback if the new binary fails to start; never update while the game is running; stable/beta channels later (YAGNI).
- [ ] Per format: Flatpak updates via the Flatpak repository; AppImage via AppImageUpdate/zsync or file swap; portable Windows zip via helper (a running exe cannot replace itself); macOS dmg via .app swap, with signing/notarisation to handle.
- [ ] Client and data have their own pinned manifests, separate from the launcher's.

## Friheim-owned UI assets (Allan, 2026-12-25)

- [x] Inventory of the 506 missing UI images + procedural generator + design system in friheim-assets/ui/ (visual clone of the recent UI, original art by code, no Gravity assets copied).
- [x] select_character_ver3 prototype (36 images) generated and installed as a reversible local overlay on the PC. Await Allan's visual approval before push.
- [ ] Generate make_character_ver2 (124), then basic_interface/statuswnd/inventory/menu_icon (46), navigation_interface3 (113), refining_renewal/grade_enchant/itemreform (121) and the remaining smaller folders (53+2), measuring dimensions in the client layout per folder.
- [ ] Missing Lua tables (8): minimal Friheim-authored tables per system the server actually offers; do not generate as art.
- [x] Version alignment (assessed 2026-12-25, superseded by the 20250402 + iRO Dec-25-2026 pin): previously keep PACKETVER 20220406 with pinned Dec-2018 iRO data (2023 archive); after proven gameplay, evaluate a newer data pin in a reversible A/B test with a new manifest/hash before switching the main pin.

## Maximum version target (Allan, 2026-12-25)

- [x] Reversible A/B (done 2026-12-25, see PROGRESS.md): server PACKETVER 20250402 (define in src/custom/defines_pre.hpp, obfuscation off kept) + client packetver 20250402 + newest iRO data (iRO-Client-Dec-25-2026) in game-data-next/, without touching the then-current pin.
- [x] Validate in the A/B (login/char/map/walk/tutorial/OpenKore/UI/hashes proven; Allan's visual test + translation against the new System still pending).
- [x] Switch the main pin to 20250402 + iRO Dec-25-2026 (approved by Allan 2026-12-25 13:29 and executed: main server rebuilt, game-data/ promoted, 2018 data in game-data-2018/ for rollback, new manifest/lock, OpenKore login/char/map on the main stack; Allan's visual test with run-client.sh and translation revalidation against the new System still pending); stretch 20260820 only if there is real gain (today it is just a number, thresholds stop at 20250402).

## Friheim patch server (Allan, 2026-12-25)

- [x] Recommended design accepted: the patch server only serves our own files (UI assets, overlays, client/launcher, signed manifests with official URLs+hashes). Never host/redistribute official GRF/System/BGM/zip or delta patches that reconstruct Gravity files.
- [x] Patcher test with a simulated local URL (127.0.0.1:18765, temporary, switched off at the end): friheim-fetch-data downloaded 2.4 GiB in 5s (18.6s total with hash+extraction, 200 files/2.6 GiB), our overlay verified by SHA-256, mkpatch generated a .thor with only our files (433 B), re-run idempotent. The rpatchur GUI remains blocked on CachyOS without libwebkit2gtk-4.0.
- [ ] Production: signed Ed25519/minisign manifest, stable/beta channels, rollback, launcher auto-update with helper, hosting/CDN for our files only.

## Launcher Flatpak + future stack (Allan, 2026-12-25)

- [x] Patcher/launcher in Flatpak: org.friheim.Launcher, GNOME 50 runtime, test bundle Friheim-Launcher.flatpak (2,832,872 B, SHA-256 aa924a86…91114) in ~/Muse-Workspace/ro-vanilla/, user-installed with smoke/Setup proven locally; graphical GUI still to confirm by Allan (muse-runner has no display).
- [x] Pinned dependency raised: web-view 0.7 (webkit2gtk-4.0 removed) -> wry 0.58/tao 0.38 (webkit2gtk-4.1/libsoup-3), external.invoke bridge kept, tests 27/27.
- [ ] Allan to test the GUI against the local patch server: friheim-patch-server (:18767) and friheim-iro-test-mirror (:18768) containers running; flatpak install --user --reinstall ~/Muse-Workspace/ro-vanilla/Friheim-Launcher.flatpak && flatpak run org.friheim.Launcher → Setup (applies .thor + client/data) → Play. Bundle 2.9 MB SHA-256 f9ecec66…adb67e. Document portal is not required; muse-shared must be a supplementary group, never primary (cause of the 2026-12-25 bwrap error); --no-documents-portal is only a workaround.
- [ ] AppImage (Linux), zip (Windows), dmg (macOS) for the launcher; auto-update: Flatpak via a remote Friheim repo (a side-loaded bundle does not auto-update), other formats via signed manifest+helper+rollback.
- [ ] Future direction (Allan 13:16): keep raising launcher dependencies and evaluate dropping the webview for a stack equivalent to the Rust client's (winit/wgpu/native Rust UI, crates shared with friheim-client/friheim-ui-sdk). Trade-offs: removes WebKitGTK/GTK and the web UI (index_url/patch-server HTML), unifies the design system and packaging with the client, but it is a rewrite of the launcher presentation (window, progress, login, dialogs) and loses reuse of patch-server web pages; do it only when the ui-sdk stabilises, keeping the patcher's BLL/DML intact.
- [x] Patch server in Podman (Allan 13:27): launcher/patch-server/ + local container 127.0.0.1:18767, Ed25519-signed manifest outside the container, 20250402 + iRO Dec-25-2026 pin, Setup proven inside the Flatpak. Production (hosting/CDN, real key, Flatpak repo) still to decide.
