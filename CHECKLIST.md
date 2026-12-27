# Friheim — checklist to first login

Status on 2026-12-25.

## Done

- [x] Concept defined: Renewal close to kRO, no pay-to-win, optional payment without subscription
- [x] Family name and first server: Friheim — Midgard Pure
- [x] Paces defined: Pure/Swift/Storm (1–5x / 6–20x / 50–100x are internal design bands; exact rate per server is set by Friheim and fixed for everyone, never chosen by the player)
- [x] Design decisions: Auction House replaces alt vending; limited teleporter with unlock; soft anti-abuse
- [x] Public repositories created/forked: friheim, friheim-client, friheim-server, friheim-launcher, friheim-tools, friheim-translation, friheim-ui-sdk, friheim-market-ui, friheim-assets
- [x] Umbrella published with README, TODO, design and Docker Compose; no server release
- [x] Our assets published in friheim-assets, with no Gravity data
- [x] Plugins created as architecture/TODO repos, no implementation yet
- [x] Versions locked in versions.lock.json: client/server/launcher/translation/tools commits, PACKETVER 20250402, Rust toolchain and MariaDB digest
- [x] Server built as a Linux Docker/Podman image
- [x] MariaDB + server started locally on the PC
- [x] Local ports verified open: 6900 login, 6121 char, 5121 map, 8888 web
- [x] Rust client built in release on the PC
- [x] Local clientinfo.xml created for 127.0.0.1:6900, PACKETVER 20250402
- [x] English Renewal translation wired locally in data/ + System/
- [x] Local run-client.sh script prepared
- [x] Client packaging defined without tar.gz: Linux Flatpak + AppImage, Windows zip, macOS dmg

## Missing for first login

- [x] Obtain known archived iRO data (archive.org global_ragnarok_clients, Oct 2023) via friheim-fetch-data
- [x] Record in versions.lock.json the source/size/SHA-256 of the archive and of the 4 GRFs (data/event/sdata/cdata)
- [x] Extract GRFs to game-data/ on the PC (our DATA.INI: 0=event.grf, 1=data.grf)
- [x] Official BGM extracted to game-data/BGM (172 mp3)
- [x] Create local test account on the server (local GM)
- [x] Start the client with run-client.sh (Allan, 2026-12-25)
- [x] Reaches the login window without crashing
- [ ] Log in with the test account (1st attempt: server closed due to inter-server password; fixed, to retry)
- [ ] Confirm Midgard Pure server selection
- [ ] Create/select a character
- [ ] Enter the map and confirm basic movement/chat
- [ ] Record the result, logs and any crash

## After first login

- [x] Server release removed; downloads are client-only
- [x] friheim-fetch-data tool in the launcher downloads data pinned by manifest+hash (Setup); Friheim patches still to do
- [ ] Design and implement friheim-ui-sdk
- [x] Auction House + friheim-market-ui implemented and deployed (2026-12-27): authoritative server escrow/buy orders/claims/history and graphical windows in game, site panel and launcher; Allan visual/functional confirmation pending
- [ ] Implement the limited teleporter
- [ ] Close the economic model: optional payment, credits, caps and tradability

- [x] Main pin 20250402 + iRO Dec-25-2026 (2026-12-25): main server rebuilt, game-data/ promoted, new friheim-fetch-data manifest and versions.lock.json (zip 4,638,411,635 B, data.grf 4,880,805,413 B), 2018 data archived locally for rollback, OpenKore login/char/map proven on the main stack.
- [ ] Allan's visual test of the main client (run-client.sh) and revalidate the translation against the new System; 20 cashemotion images missing.
