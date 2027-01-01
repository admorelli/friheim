# Friheim — growth P0/P1 branches index (umbrella)

Status: coordination index only. Listing a branch here does not merge
it, approve it, or promise it to players. **No branch in this index is
merged without Allan's explicit approval for that branch.** At most
three umbrella growth fronts run in parallel; a fourth waits.

This index exists so parallel strategy branches do not collide, get
merged in a sane order, or get announced before they are real. Update
it in the same commit that adds, renames, or retires a branch below —
a stale index is worse than none.

## 1. Branches

| # | Branch | Repo | Theme | Priority | State | Depends on |
|---|---|---|---|---|---|---|
| 1 | `growth/gateway-volunteers` | `admorelli/friheim` (umbrella) | Volunteer gateways strategy: a few curated gateways, tiers, opt-in/probation, caps, cosmetic-only rewards, security/privacy, kill switch/failover, pilot phases (`docs/gateway-volunteers.md`) | P1 (strategy; no implementation) | Pushed, awaiting Allan's review — **not merged** | `docs/distributed-swarm.md`, `docs/blue-green.md`, `docs/crypto-and-internal-tls.md` (already on `main`) |
| 2 | _(slot — fill when opened)_ | umbrella | _(theme)_ | P0/P1 | Not opened | — |
| 3 | _(slot — fill when opened)_ | umbrella | _(theme)_ | P0/P1 | Not opened | — |

Rules for this table:

- One row per branch, with repo, theme in one line, priority, honest
  state (`not opened` / `in progress` / `pushed, awaiting review` /
  `approved, ready to merge` / `merged <hash>` / `shelved`), and real
  dependencies. Do not invent branch names for work that has not
  started; empty slots stay empty.
- Strategy/docs branches and implementation branches are labelled as
  such. A strategy branch merging means "this is our written plan",
  never "this feature exists".
- If a front spans component repos (client/server/launcher/site/api),
  list every branch in its row or in linked sub-rows; the umbrella row
  is the coordination point, not a substitute for the component work.
- Verify branch existence against the remote (`git ls-remote`) before
  updating state; a local branch is not a pushed branch.

## 2. Merge order

Merge in dependency order, one branch at a time, re-checking `main`
between merges. Suggested order for growth work:

1. **Foundations first:** anything other branches cite or build on
   (shared design rules, security/crypto constraints, realm/profile
   configuration) merges before the branches that assume it.
2. **P0 before P1** within the same theme, unless Allan reorders.
   P1 strategy may be written in parallel but does not jump the merge
   queue ahead of P0 work it depends on.
3. **Docs/strategy before implementation** of the same theme: the
   written decision lands first, so implementation reviews can cite
   it instead of relitigating it.
4. **Component before umbrella repin:** client/server/launcher/site/
   api changes merge in their own repos first; the umbrella
   `versions.lock.json` repin that makes them "in Friheim" comes
   after (§4), never before the component commit exists on its remote.
5. **One merge, one verification:** after each merge, confirm `main`
   builds/passes its checks and the merged document still matches
   reality (links, branch names, states in this index). Then update
   this index's state column in a follow-up commit if needed.

Conflicts between growth branches are resolved by Allan's decision on
the underlying question, recorded in the affected document — not by
whichever branch merges first silently winning.

For the current index: `growth/gateway-volunteers` has no unmerged
dependencies and can merge whenever Allan approves it, in any order
relative to future P0/P1 fronts, because it is strategy-only and
touches no code, lockfile, or player-facing copy.

## 3. News after merge (not before)

- **No news for unmerged work.** A pushed branch, a strategy document,
  or a pilot plan is not announced to players as a feature. At most,
  devlog-style "we are designing X" copy, clearly labelled as design,
  and only with Allan's approval of the exact text.
- After a branch merges, news copy states what actually landed:
  merged strategy = "plan published"; merged implementation = what
  players can now do, where, and from which version. Never announce
  the next phase as if it shipped with this one.
- News goes through the normal channels (site news / API `news.json`
  and launcher news, kept in sync) in English first, per the
  English-first rule. Draft text is shown to Allan before publishing.
- If a merged item is later shelved or reversed, publish a correction
  with the same prominence. Quietly deleting news is not an option.

## 4. Repin after merge

- Merging an umbrella docs/strategy branch (like
  `growth/gateway-volunteers`) needs **no repin**: no component
  version changed, so `versions.lock.json`, `scripts/setup.sh`, and
  `scripts/verify-versions.sh` stay untouched.
- When a growth front includes component changes, the sequence is:
  1. Component branch merges in its own repo; remote HEAD verified
     (`git ls-remote`), not just local state.
  2. Umbrella repin commit updates `versions.lock.json` **and** the
     hard-coded commits in `scripts/setup.sh` /
     `scripts/verify-versions.sh` in the same commit.
  3. `./scripts/verify-versions.sh` passes against the new pins.
  4. Only then is the change "in Friheim" and eligible for news (§3)
     or a patch/launcher release.
- Never float a component on a branch head for a release or self-host
  build, and never repin to a commit that exists only locally.
- Realm order still applies to anything player-facing: Pure first,
  then Swift, then Storm for base/shared work (see `AGENTS.md`).
  A growth branch does not exempt itself from the realm flow.

## 5. Closing a front

A growth front is closed when one of these is recorded here and in
its document: merged (with hash), shelved by Allan (with reason), or
superseded by a named successor branch. Closing frees one of the
three parallel umbrella slots. Branches are deleted only after merge
or an explicit shelve decision — never to tidy up unreviewed work.
