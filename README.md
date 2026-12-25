<p align="center">
  <img src="assets/banner.svg" alt="Friheim — Midgard Pure" width="920">
</p>

<p align="center">
  <a href="https://github.com/admorelli/friheim-client/releases"><img alt="Releases" src="https://img.shields.io/github/v/release/admorelli/friheim?include_prereleases&sort=semver"></a>
  <a href="https://github.com/admorelli/friheim/actions"><img alt="Build" src="https://img.shields.io/github/actions/workflow/status/admorelli/friheim/release.yml?branch=main"></a>
  <img alt="Docker" src="https://img.shields.io/badge/server-Docker%20Linux-2496ED">
  <img alt="No pay to win" src="https://img.shields.io/badge/pay--to--win-none-success">
</p>

# Friheim — Midgard Pure

A public, open development project for a Ragnarok Online server that aims to offer a **vanilla experience close to kRO**, with one deliberate difference: **no pay-to-win**.

Cash-shop style credits are earned consistently through gameplay, distributed globally across content and weighted by difficulty. Payment is optional and is not a subscription. The design goal is simple: playing the game is the way to progress.

Friheim is a family of servers by pace: **Pure** (Vanilla), **Swift** (Mid) and **Storm** (High). The first server is **Midgard Pure**. Each server's exact rate is set by Friheim and fixed for everyone on that server — players choose a server, never an XP rate.

> Status: early development. The server is packaged as a Docker image with Linux binaries; the native Rust client, launcher and tools are tracked as upstream repositories below.

## Highlights

- **Vanilla-first design** — close to kRO, frozen and audited rather than chasing every update blindly.
- **No pay-to-win** — credits come from content, weighted by difficulty, with anti-abuse limits.
- **Auction House instead of alt vending** — one storefront per account, offline sales and buy orders.
- **Limited teleporter** — main cities, dungeon entrances and curated common fields, unlocked by discovery.
- **Soft anti-abuse** — English-only exception form, multiple warnings, progressive temporary bans, permanent ban only for repeat abuse.
- **Native Linux client path** — Rust client for Windows, macOS and Linux.
- **Docker server delivery** — login, char, map and web servers compiled as Linux binaries in a container image.

## Realm development flow

Friheim features are classified by the lowest realm tier they belong to
and merged upward only:

| Feature tier | Implement/test first | Then merge into | Never add to |
|---|---|---|---|
| Base/shared | Pure | Swift, then Storm | — |
| Mid/high | Swift | Storm | Pure |
| High-only | Storm | — | Pure, Swift |

One shared codebase/binary per component serves every realm. Realm
differences are profile/deployment configuration and explicit feature
gates only: exact rates, `multi_level_up` on Swift/Storm, realm name,
ports, database/secrets and launch gating. See
[docs/realms-swift-storm.md](docs/realms-swift-storm.md) and `AGENTS.md`.

## Repositories

| Component | Repository | Branch | Role |
|---|---|---|---|
| Client | [admorelli/friheim-client](https://github.com/admorelli/friheim-client) | `main` | Native Rust client |
| Server | [admorelli/friheim-server](https://github.com/admorelli/friheim-server) | `rustnarok` | rAthena compatible with the client, PACKETVER 20250402 |
| Launcher | [admorelli/friheim-launcher](https://github.com/admorelli/friheim-launcher) | `master` | Cross-platform patcher/launcher base |
| Translation | [admorelli/friheim-translation](https://github.com/admorelli/friheim-translation) | `master` | English translation for kRO Renewal |
| Tools | [admorelli/friheim-tools](https://github.com/admorelli/friheim-tools) | `develop` | GRF/SPR/ACT tools |
| UI SDK | [admorelli/friheim-ui-sdk](https://github.com/admorelli/friheim-ui-sdk) | `main` | Plugin SDK — architecture TODO |
| Market UI | [admorelli/friheim-market-ui](https://github.com/admorelli/friheim-market-ui) | `main` | Auction House UI plugin — architecture TODO |
| Assets | [admorelli/friheim-assets](https://github.com/admorelli/friheim-assets) | `main` | Friheim-owned branding, config templates and patches; no Gravity data |

Component versions are locked in [versions.lock.json](versions.lock.json). Game data is player-supplied and never committed or hosted by Friheim; the pinned source is iRO Dec-25-2026 (PACKETVER 20250402), fetched by `friheim-fetch-data` and verified against the hashes in the lock.

## Run your own server

There is no server release download. Clone the git repositories and build it yourself:

```bash
git clone https://github.com/admorelli/friheim.git
cd friheim
./scripts/setup.sh
cp .env.example .env
# Edit .env: change passwords and PUBLIC_HOST
docker compose up --build -d
docker compose ps
docker compose logs -f server
```

`scripts/setup.sh` clones the locked component versions from `versions.lock.json`: client, server, launcher, translation, tools and plugins.

Ports: login `6900`, char `6121`, map `5121`, web `8888`.

For local testing, keep `PUBLIC_HOST=127.0.0.1`. For other players, set `PUBLIC_HOST` to the public IP or hostname of the Docker host.

Default credentials in `.env.example` are for local development only. Change them before any public exposure.

## Client data

The Rust client needs game data supplied by the player, such as a compatible official `data.grf` and optionally `data/`, `System/` and `BGM/`. Game assets are not included in this repository.

Minimal `data/clientinfo.xml`:

```xml
<?xml version="1.0" encoding="euc-kr" ?>
<clientinfo>
  <connection>
    <display>Friheim — Midgard Pure</display>
    <address>127.0.0.1</address>
    <port>6900</port>
    <packetver>20250402</packetver>
  </connection>
</clientinfo>
```

## Downloads

Player downloads live in the client repository releases: Linux Flatpak/AppImage, Windows zip and macOS dmg.

The server is not released as a player download. It runs from this repository with Docker Compose, or from the server source in friheim-server.

## Design

See [docs/design.md](docs/design.md) for the current design notes, [docs/visual-identity.md](docs/visual-identity.md) for the normative visual identity and [TODO.md](TODO.md) for pending work and open decisions.

Friheim product and repos are English-first; translations are generated later from the English source.

## Disclaimer

This is a fan-made development project. It is not affiliated with Gravity. No copyrighted game assets are distributed here.
