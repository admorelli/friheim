# Blue/green deploys — no restart disconnects a player

Decision (Allan, 2026-12-26): *"can we put the new one beside the old
and stop traffic to the old one? once it has 0 chars on it then we
take it down."* Yes — that is now how server updates deploy.

## How it works

Each realm (Pure/Swift/Storm) has two backend generations, **blue**
and **green**. A generation is one server container (login+char+map)
on the realm's internal network, sharing the realm database, with no
published ports. The TLS gateway is the only entry point.

1. `scripts/blue-green-deploy.sh deploy <realm> <image>` starts the
   inactive generation beside the active one and waits until its
   map-server reports ready and login/char/map answer.
2. It flips the gateway routes file (`gateway/.local/blue-green/
   routes.json`) atomically. The gateway hot-reloads it within ~2 s —
   the gateway itself never restarts, so spliced in-game connections
   are untouched.
3. New logins go to the new generation. The route ticket minted at
   login is bound to that generation, so char/map for a session that
   started before the flip keep going to the old generation.
4. The gateway counts live splices per realm/generation/channel in
   `status.json`. The script waits until the old generation reaches
   **0**, then stops and removes its container and drops it from the
   routes file. On drain timeout it leaves the old generation
   running and says so; finish later with `drain <realm>`. It never
   kills a backend that still has players.

## Safety during the drain

- Both generations share the realm database. rAthena's online checks
  are in-memory per login/char server and do not cross generations,
  so the gateway refuses a second in-game session for the same
  account on the other generation (`ERR account-in-game`) while a
  map session is live. The player logs out of the old generation
  first, then Play lands on the new one.
- Players on different generations cannot see or party-chat with
  each other (different map-servers) until the old one drains.
  Guild storage opened simultaneously on both generations is the
  known residual risk; the drain window is normally minutes.
- **Do not deploy during WoE**: both map-servers would run castle
  timers against the same database.
- A broken routes file never replaces working routes; the gateway
  logs and keeps serving the previous generation.
- If the new generation does not become ready, it is removed and
  routes are untouched — the old generation never stopped serving.
- Rollback while the old generation still runs:
  `scripts/blue-green-deploy.sh rollback <realm>` flips routes back;
  sessions on the new generation drain the same way. After the old
  generation is removed, rollback is deploying the previous image.

## Commands

```bash
scripts/blue-green-deploy.sh bootstrap   # one-time, at 0 players online
scripts/blue-green-deploy.sh deploy pure localhost/friheim-server:<tag>
scripts/blue-green-deploy.sh deploy swift localhost/friheim-server:<tag>
scripts/blue-green-deploy.sh deploy storm localhost/friheim-server:<tag>
scripts/blue-green-deploy.sh status
scripts/blue-green-deploy.sh drain pure  # finish a timed-out drain
scripts/blue-green-deploy.sh rollback pure
```

Deploy order stays Pure → Swift → Storm (feature flow rule). The
script also updates the realm compose file's image tag (without
recreating anything) so the recorded stack matches what runs.

## Bootstrap note

The first gateway with hot-reloadable routes had to replace the old
gateway container once; that restart is the last disruptive one and
the script refuses to do it while players are online. The gateway
certificate (and therefore the client pin) is unchanged.

Native peer draining (rAthena, slice 1, 2026-12-27): each login/char/map
process also knows its generation and state (`active`/`draining`/`empty`)
plus its session count, via the optional `peer_handoff_enabled` config
(off by default upstream; the Friheim entrypoint enables it). After a
route flip the deploy script writes `draining` to the old generation's
peer state files: its login/char servers refuse fresh logins, existing
sessions continue untouched (including returning to character select),
and each process rewrites `log/peer-<role>-status.txt` once per second.
The gateway remains the edge — TLS, account tickets, realm routing and
the splice count that decides when the old container may stop. Moving
live sessions between peers is a later slice.

Proof: `gateway/blue_green_proof.py` (21 checks: flip without
restart, generation-bound char/map, account-in-game guard, status
counts, drain to 0, broken routes file) plus the existing
`gateway/proof.py` (44 checks).
