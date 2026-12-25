# Friheim — site + intermediate API (2026-12-25)

Allan's request: a site following the visual identity, without exposing
the database to the site. His final technology decisions: **Astro** for
the site (acceptable; Node in build only, static production),
**ASP.NET Core Minimal APIs in C#** for the API (C# dev, knows PHP,
wants widely used tech; **no Node/TypeScript in services, hates
TypeScript** — do not propose Node/TS again without a reasonable
alternative). REST/JSON, no public gRPC. Two separate repos:
`admorelli/friheim-site` and `admorelli/friheim-api`.

Language: Friheim product and repos are English-first; translations are
generated later from the English source (Allan, 2026-12-25). Site copy
is written in English first.

## Architecture

```
browser -> friheim-site (static Astro, /api/* proxy)
        -> friheim-api (C# Minimal APIs, rate-limit, CORS, OpenAPI)
        -> MariaDB (SELECT-only user) + TCP probe to the game
```

- The site is only on the `frontend` network: **it neither resolves nor
  reaches the DB** (proven: DNS `db-test` fails inside the site
  container), and has no DB credentials or drivers.
- The API joins `frontend` + `backend` (internal, no published DB
  ports) and, in the local stack, the game network only for the status
  probe.
- API DB user: `SELECT` only on the status/rankings tables/columns.
  Future registration: a separate, strict write user, captcha/email
  verification, rAthena-compatible hash.
- Secrets via environment only (local `.env` 600, never committed);
  logs without secrets; DB errors never leak (count becomes `null`).

## Endpoints

`GET /healthz`, `GET /api/status`, `GET /api/news`,
`POST /api/register` (contract: validates and replies 501, manual
registration in the testers phase), `GET /swagger` (disable in
production or behind Access: `FRIHEIM_OPENAPI=0`).

## Local proof (2026-12-25, Allan's PC, 127.0.0.1 only)

- Site `http://127.0.0.1:18770` — 7 pages 200 (home, how to play,
  status, news, rules, FAQ, contact), navy/teal/gold identity.
- API `http://127.0.0.1:18771` — status via the site proxy:
  `online:true` (login/char/map), `playersOnline:2` from the
  **disposable test DB** (seed), not real players; news served;
  invalid registration 400, valid 501; Swagger 200; C# tests 10/10.
- API stopped: site stays 200 and `/api/status` replies an honest 502;
  the page shows "Status unavailable", never invented numbers.
- CORS: a foreign origin receives no `Access-Control-Allow-Origin`.

Lessons: ports published on the host's `127.0.0.1` are not reachable
from inside rootless containers via the gateway — the API probes the
game on the server's Podman network (`FRIHEIM_GAME_HOST=server`
locally; production points at the real host). Files copied into an
image need permissions readable by the container user
(`COPY --chmod=644`).

## Production (after the closed testers)

Domain + Cloudflare Tunnel HTTPS for site/patch, API not published
(only via the site proxy), WAF/rate-limit at the edge, real DB only on
the backend network with a SELECT-only user, encrypted backups,
captcha/email if registration opens, documented kill-switch. See
`docs/public-exposure.md` and `docs/closed-testers.md`.

## GitHub Pages (Allan, 2026-12-25 14:08 — asked whether the static site can live on github.io)

Yes: the static site lives on GitHub Pages as a project site
`https://admorelli.github.io/friheim-site/`. Prepared and published in
`admorelli/friheim-site` main `d11b7d1` (+ `85fa72c` fixes a truncated
`package-lock.json`/invalid JSON in the initial commit, which made
`npm ci` fail on a clean clone):

- `astro.config.mjs`: `site`/`base` by environment, Pages default
  (`https://admorelli.github.io` + `/friheim-site`); future own domain
  with no code: `FRIHEIM_SITE_URL=https://<domain>`,
  `FRIHEIM_BASE_PATH=/` (repo variables). Internal links via
  `withBase()` (`src/lib/paths.ts`); the local container forces base
  `/` and keeps the same-origin `/api/*` proxy.
- `.github/workflows/pages.yml`: build from `main` + Pages deploy,
  minimal permissions (`contents: read`, `pages: write`,
  `id-token: <redacted in source>` — Allan still needs to set
  Settings → Pages → Source: GitHub Actions and re-run the workflow;
  until then the deploy fails and nothing is published.
- No `/api` proxy on Pages: `PUBLIC_FRIHEIM_API_BASE` (build-time,
  public, never a secret) — workflow default `none` → status/news show
  an honest "unavailable" with no doomed request. With a future public
  API: repo variable `https://api.<domain>` and API CORS
  (`FRIHEIM_CORS_ORIGINS`) for the site origin only
  (`https://admorelli.github.io`, origin without path). DB stays
  isolated behind the API; manual/501 registration until a safe public
  API (captcha/email, separate write user).
- Limits: Pages is static site only — never API/DB/patch downloads/
  Gravity data; public repo; own domain/HTTPS later (Settings → Pages
  + DNS CNAME to `admorelli.github.io`).
- Local proof: Pages build (7 pages, every href/src under
  `/friheim-site/`, zero root-absolute, served under the subpath with
  200 on the 7 pages+favicon+CSS), root/container build (`/` links,
  same-origin `/api/status` fetch) and a build with a fictitious public
  API (base embedded in the bundle). Workflow/Pages status not verified
  due to the GitHub public API rate limit in that session.
