# Friheim global account — one sign-in, realm chosen before the ticket

Status: implemented locally 2026-12-25 (Allan, 17:07 WET: "o login
server não é o mesmo?" → "exatamente o que quero" for a single
shared login with realm selection before the ticket, characters
isolated per realm).

## Model

- **One Friheim account** for launcher, site and panel. Identity,
  Argon2id hash, panel sessions and SSO identities
  (`friheim_account_identity`, issuer+subject, never email) live
  once in the global account database — the home/Pure realm
  database (`ragnarok`). SSO therefore stays global: a future
  Google/Discord sign-in lands on the same account and realm entry
  works with or without a password.
- **Realm is chosen after sign-in, before the ticket exists.** The
  launcher/site keep one session; switching Pure/Swift/Storm never
  signs out. Play asks the global API for a ticket with
  `{"realm":"swift"}` and starts the one client against that
  realm's login server.
- **Characters and economy stay isolated.** Each realm keeps its
  own database. Entering a non-home realm provisions a shadow
  `login` row there (same userid/group/slots, empty `user_pass`, no
  password hash — realm login-servers are ticket-only) linked from
  `friheim_realm_account` in the global database. If the userid
  already exists in that realm without a mapping, provisioning
  refuses with `409 realm_account_conflict` — never hijack or
  auto-merge.
- **Tickets cannot cross realms.** The two-minute single-use ticket
  is minted in the selected realm's database only, bound to that
  realm's account id and the global session hash. Another realm's
  login-server has no row to consume. Logout revokes unused
  tickets in every realm.

## API contract

Only one API instance is the account API
(`FRIHEIM_AUTH_MODE=global`, the Pure instance on 18773 locally;
site proxy `/api/pure/*`). Realm APIs run
`FRIHEIM_AUTH_MODE=disabled`: status/news only, auth/panel routes
answer `410 use_global_account` honestly.

- `POST /api/auth/login` — once, global. Response lists the realms.
- `GET /api/me` — account + realm summaries
  (`id`, `name`, `provisioned`, `characters`, `available`).
- `GET /api/me/realms` — the summaries alone.
- `GET /api/me/characters?realm=swift` — that realm's characters
  only; not provisioned yet is an empty list.
- `POST /api/auth/game-ticket` `{"realm":"pure|swift|storm"}` —
  no body means the home realm (older launchers). Unknown realm is
  `400 unknown_realm`.
- `POST /api/auth/logout` — session + unused tickets everywhere.

The global instance reaches the other realm databases through
`FRIHEIM_REALMS_JSON` (environment only, never committed):
`[{"id":"swift","name":"Midgard Swift","databaseUrl":"Server=..."}]`.
Schema: `friheim-api/db/global-account-schema.sql` (the API also
creates the mapping table idempotently on first use).

## Local stack notes (2026-12-25)

- Image `localhost/friheim-api:global-account` on all three APIs;
  Swift/Storm compose files set `FRIHEIM_AUTH_MODE=disabled`.
- `friheim-main-api` is a manual container (18773) on
  `ro-vanilla_default` + `friheim-web` (stable DNS name
  `friheim-main-api`; no manual `api-pure` alias) +
  `friheim-swift_default` + `friheim-storm_default`. Its database
  and game hosts are pinned to the Pure container names
  (`ro-vanilla_db_1`, `ro-vanilla_server_1`): the `db`/`server`
  service names exist on every realm network and DNS round-robins
  between realms, which breaks login with a 503. When recreating
  it, preserve the env (including `FRIHEIM_REALMS_JSON` built from
  `.env.swift`/`.env.storm`) and reconnect all four networks.
- Allan's account was migrated without any password exposure: the
  Argon2id hash stays in the global database; shadow rows
  `allan` (group 99, 9 slots, empty password, no hash) were
  provisioned in Swift (account 2000002) and Storm (2000000) and
  linked in `friheim_realm_account`. Backups:
  `backups/db-{pure,swift,storm}-pre-global-account-*.sql`.
- Verified with a disposable global test account: one login,
  summaries before provisioning, Swift ticket present only in the
  Swift database (Pure/Storm zero), shadow with empty password and
  no auth row, Storm ticket likewise, unknown realm 400, realm API
  login 410 with status 200, logout revoking unused tickets in all
  realms, test account deleted everywhere afterwards.

## Registration without SSO

Implemented locally 2026-12-25 (Allan, 17:23 WET: "cria ele pf"
after asking how to create an account without SSO). The site panel
(http://127.0.0.1:18780/panel/) and the launcher Account view both
create the one global account with username, email, character sex
and password; SSO stays optional and explicit.

- `POST /api/register` on the global API only (realm APIs answer
  `410 use_global_account`); `GET /api/register/config` tells the UI
  the mode. Argon2id hash in `friheim_account_auth`,
  `login.user_pass` empty, group 0, 9 character slots, immediate
  session (site cookie / launcher session file), realm shadows
  provisioned on first entry as usual.
- Validation: username 4-23 (reserved names refused), email within
  the `login.email` varchar(39) limit, password 10+ and not the
  username or a common choice, rules acceptance required, duplicate
  username/email `409`. `login` is MyISAM, so check-then-insert is
  serialised with a named lock and a failed hash insert deletes the
  just-created row.
- `FRIHEIM_REGISTRATION_MODE`: `closed` by default (`501`), `local`
  on the testers stack (honeypot, minimum fill time, 5 attempts per
  IP per hour, honest captcha placeholder in the UI — no fake
  widget), `public` only with a Turnstile secret
  (`FRIHEIM_CAPTCHA_SECRET`) verified server-side and failing closed
  without it. Public opening still needs the captcha widget wired
  in site/launcher plus a real email sender.
- Email verification is prepared, not faked:
  `friheim_email_verification` records the pending address and
  `POST /api/auth/verify-email` checks a single-use token hash, but
  no mail is sent yet (`emailVerificationSent: false`) and local
  testers are not blocked on it.
- Local proof 2026-12-25: disposable account registered through the
  site proxy (201, pending verification, placeholder captcha),
  honeypot/too-fast/weak-password 400, duplicate 409, dashboard
  session and Swift ticket worked, logout + password login worked,
  wrong password 401, account and Swift shadow deleted afterwards.
  Launcher payload 0.4.7 (Ubuntu 22.04 container, GLIBC 2.34)
  published on the local patch server; self-update 0.4.6 -> 0.4.7
  proven in an isolated data dir. API image
  `localhost/friheim-api:registration` on all three APIs; the Pure
  container runs `FRIHEIM_REGISTRATION_MODE=local` (previous
  container kept stopped as `friheim-main-api-pre-registration`).
