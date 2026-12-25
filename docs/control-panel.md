# Friheim — control panel + site login (audit and design, 2026-12-25)

Allan's request: a control panel with login tied to the website, following
the visual identity, including the Auction House — and an honest answer to
"what do we already have close to ready?".

## Audit: what is actually close to ready

| Piece | State | Evidence |
|---|---|---|
| Website | **Ready** (public, static) | Astro, English-first, light/dark identity themes, GitHub Pages live at `admorelli.github.io/friheim-site`, 7 pages |
| Intermediate API | **Ready for public read-only** | ASP.NET Core C# REST: `/healthz`, `/api/status`, `/api/news`, rate-limit, restricted CORS, OpenAPI, tests; DB isolated behind it, SELECT-only user, proven locally |
| Registration | **Local testers** | `POST /api/register` creates the global account without SSO in local mode (honeypot + rate limit, honest captcha placeholder, immediate sign-in); see docs/global-account.md |
| Game accounts/characters | **Working in game** | rAthena `login`/`char` tables, login/char/map proven, tutorial gameplay proven via OpenKore on a separate test account |
| rAthena web-server :8888 | **Running, not a panel** | Serves client-facing web features (emblems/configs); localhost-only; never expose it as the panel backend |
| Legacy Auction House | **Foundation only** | `int_auction.cpp`, `auction` table, NPCs, escrow/mail; feature off by default, no client window, bid/buyout model — not the Friheim AH |
| Market UI / UI SDK | **Architecture only** | Repos with README/AGENTS; no plugin host, no window, no packets yet |
| Launcher/patch server | **Working locally** | Automatic update flow, signed manifest, Play; page served by patch server |
| Credits / manual+gum allowance | **Policy decided, not built** | Rates 3/10/50 and allowance 4+2/week approved 2026-12-25; implementation in progress separately |

**Critical finding:** `use_MD5_passwords: no` in
`server/conf/login_athena.conf` — game passwords are currently stored
**in plain text** in the `login` table. Acceptable only for a local
test server with throwaway accounts. No public login, panel or
registration may open before this is fixed (see divergences).

## Divergences required to use the API for login/panel

1. **One account, two doors.** The game account *is* the site account —
   no parallel user database to drift. The API authenticates against the
   rAthena `login` table and issues its own session; the game client
   keeps logging in through the login-server.
2. **Password hashing migration (blocking).** rAthena supports MD5
   storage (`use_MD5_passwords: yes`), which is still weak. Target:
   API-side Argon2id/bcrypt hashes in a Friheim-owned table, with the
   login-server patched (server is authoritative and ours to fork) to
   verify against it, or a transitional dual-verify that rehashes on
   first successful login. Plain text must be gone before any tester
   uses a password they care about; until then, tester passwords are
   generated throwaways and the guide says so.
3. **Sessions.** API-issued, httpOnly + Secure + SameSite cookies on our
   own domain (Pages project site cannot set cookies for an API on
   another origin cleanly — panel needs the own domain or a same-site
   subdomain, e.g. `panel.<domain>` + `api.<domain>`). Short access
   lifetime, rotating refresh, server-side revocation, device list.
4. **Account recovery and 2FA.** Email verification on registration,
   password reset by signed expiring link, optional TOTP 2FA. Email is
   also the GDPR contact channel; store the minimum, document retention.
5. **Abuse controls.** Per-IP and per-account rate limits on login,
   captcha on registration/reset, lockout with backoff (rAthena already
   has dynamic IP ban for game login — mirror, don't duplicate),
   audit log of panel actions (who, what, when; never passwords/tokens).
6. **Database privileges.** Three API users, never one: SELECT-only
   (status/rankings), panel-read (own account/characters), panel-write
   (strict stored procedures or narrow grants for register, password
   change, AH actions). DB ports never published; API is the only door.
7. **Exposure path.** Closed testers: panel local/Tailscale only.
   Beta: own domain, site + API behind Cloudflare Tunnel/VPS HTTPS,
   WAF/rate-limit at the edge, Swagger off or behind Access, kill-switch.
   GitHub Pages stays for the static site; the panel is an authenticated
   app served same-site with the API, sharing the identity tokens.
8. **Privacy/GDPR.** Privacy notice in English, data export/delete for
   the site account, clear statement of what is logged and for how
   long, no third-party trackers.

## Panel MVP (visual identity, English-first, light/dark)

- **Login / register / reset** — gold primary action, human errors,
  technical detail collapsed, no account-existence oracle.
- **Dashboard** — account status, server status, characters (name,
  class, level, map, last seen), credits balance and weekly
  manual/gum allowance with reset time.
- **Security** — change password, email, 2FA, active sessions, revoke.
- **Support** — link/placeholder for tickets in MVP; real tickets later.
- **Auction House section, prepared but honest** — storefront per
  account, listings, buy orders and price history appear only when the
  authoritative server supports them; before that the section explains
  the AH is coming and shows nothing fake. Read-only AH (browse/search)
  can ship before write AH (list/buy) because reads cannot dupe items.

## Architecture and contracts

```
browser -> panel (static Astro app, identity tokens, same-site)
        -> friheim-api (C# REST, sessions, rate-limit, audit)
        -> MariaDB (least-privilege users) + game server (authoritative)
```

Endpoints (contract-first, OpenAPI): `POST /api/auth/login|logout|register|reset`,
`GET /api/me`, `GET /api/me/characters`, `GET /api/me/credits`,
`POST /api/me/password|email|2fa`, `GET /api/ah/listings|orders|history`,
later `POST /api/ah/listings|orders|buy`. Every write is validated and
executed server-side; the panel sends intentions, never state.

AH data model (server-owned): `ah_listing` (account, item, stack,
price, expiry, state), `ah_order` (buy orders), `ah_escrow` (items/zeny
held), `ah_history` (completed sales for price history). Escrow moves
are transactional; mail delivery reuses the legacy base. Anti-fraud:
no self-buying to fake history, price sanity bands, rate limits,
full audit trail, GM review queue for outliers.

## Phases

1. **Closed testers (now):** manual accounts, generated passwords,
   panel design only; fix password storage.
2. **Panel read-only:** login + dashboard + characters + credits view,
   local/Tailscale, separate test account proof.
3. **Beta registration:** email verification, captcha, reset, 2FA.
4. **AH read-only:** browse/search/history in panel and in game.
5. **AH write:** list/buy/orders with escrow, then disable vending.

## Decision needed from Allan

Approve: one account for game+site, Argon2id migration as the blocking
first step, panel read-only before registration opens, and AH section
prepared-but-honest until the server supports it.

## Implemented locally (2026-12-25, Allan approved the MVP)

Read-only panel + Argon2id migration + SSO-first creation, proven on
an isolated local stack (site :18772, API :18773, throwaway MariaDB;
main game stack untouched, nothing public):

- **Argon2id**: PHC hashes (`m=19456,t=2,p=1`, OWASP minimum, 16-byte
  salt) in `friheim_account_auth` — `login.user_pass` is varchar(32)
  and cannot hold them. API hashes/verifies in C# (Konscious);
  login-server patched minimally (`account.hpp` hash field,
  `account.cpp` LEFT JOIN, `login.cpp` `argon2id_verify` via
  libargon2, `-largon2`, Dockerfile `libargon2-dev`/`libargon2-1`).
  Migrated accounts fail closed for client MD5 password encryption.
  Cross-proof: libargon2 hash verified by the API and API-created
  hash verified by libargon2; patched login-server compiles and
  links libargon2 in a Debian build container. **Not yet deployed**
  to the main server — deploy order: backup DB → apply
  `friheim-api/db/panel-schema.sql` → deploy patched login-server →
  set `FRIHEIM_PANEL_MIGRATE_LEGACY=1` → accounts migrate on first
  panel login (plain text blanked) → rollback is the DB backup plus
  the previous server image. In-game account creation stays off
  (`new_account: no`) so no new plain-text rows appear.
- **Panel**: `/panel/` on the site (identity, light/dark, English),
  login/logout, dashboard (account, characters, credits=null honest,
  weekly allowance 4+2), sessions list, AH section honest 501.
  Sessions: random token, SHA-256 at rest, httpOnly SameSite=Lax
  cookie (Secure behind HTTPS), CSRF header, per-IP+account login
  throttle (10 fails → 15 min), audit table, no account-existence
  oracle, dummy-hash timing. Site proxy forwards cookie/Set-Cookie;
  CSP now allows Astro inline scripts by computed SHA-256 hashes.
- **Proof**: API tests 18/18; E2E via site proxy — wrong password
  401, Argon2id login 200 + cookie, me/characters/credits/sessions,
  AH 501, no-cookie 401, legacy login migrates and second login
  verifies Argon2id, DB shows empty `user_pass` + Argon2id hashes,
  audit events recorded, site container cannot resolve the DB.

## SSO (Google/Discord optional, Facebook out — Allan 2026-12-25)

Worth it as convenience, never as the only credential: password/
Argon2id account first, SSO as optional linked identities after.
Multiple credentials per account are safe only with these rules:
OIDC/OAuth2 Authorization Code + PKCE, minimal scopes
(`openid email profile` / `identify email`), identity keyed by
`(issuer, subject)` unique in `friheim_account_identity`, linking
only from an authenticated session with re-authentication, **never
auto-merge by email** (verified email ≠ ownership of the game
account), unlink only while a password/2FA or another identity
remains, recovery via email + password, audit + rate-limit on every
auth event, client secrets only in vault/environment.

SSO-first creation is implemented locally behind a test provider
(`FRIHEIM_SSO_TEST_PROVIDER=1`, local stack only): consented claims
create a 30-minute single-use pending identity
(`friheim_pending_identity`, expired rows deleted), the completion
form pre-fills only consented data and requires unique username,
email, rules acceptance and honeypot (production: Turnstile captcha
verified server-side); password optional at creation but required
before game login/AH write. Duplicate email is refused with
"sign in and link instead" — proven E2E, as are pending reuse (410)
and anti-merge (409). Real Google/Discord start answers 501 until
configured; no public SSO login is exposed.

### Allan's exact steps when production SSO is wanted

1. Google Cloud Console → create project → OAuth consent screen
   (external, app name Friheim, support email) → Credentials →
   OAuth client ID (Web application) → authorized redirect URI
   `https://<domain>/api/auth/sso/google/callback`.
2. Discord Developer Portal → New Application "Friheim" → OAuth2 →
   redirect `https://<domain>/api/auth/sso/discord/callback`,
   scopes `identify email`.
3. Store each client secret in the secure vault / server environment
   (`FRIHEIM_GOOGLE_CLIENT_SECRET`, `FRIHEIM_DISCORD_CLIENT_SECRET`;
   client IDs as `FRIHEIM_GOOGLE_CLIENT_ID` /
   `FRIHEIM_DISCORD_CLIENT_ID`) — never in git, never in chat.
4. Then we wire authorize/callback (code + PKCE, state, nonce,
   server-side exchange), keep the test provider off, and only open
   it behind the own domain with HTTPS + WAF/rate-limit.
