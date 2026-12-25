# Friheim — XP and drop rates decision

Status: **approved by Allan 2026-12-25 14:31 and implemented on
Midgard Pure the same day** (server conf/import/battle_conf.txt;
Swift/Storm profiles in docs/profiles/, not loaded).

> English-first; translations are generated later from the English source.

## The rule

The bands Pure 1–5x, Swift 6–20x and Storm 50–100x are **internal
design bands**. Friheim chooses one exact rate per server, fixed for
everyone on that server. Players choose a server, never an XP rate:
there is no slider and no per-player rate choice (Allan, 2026-12-25).

## Recommendation

| Server | Base EXP | Job EXP | Quest EXP | Common/heal/use/equip drops | Card drops | MVP card |
|---|---:|---:|---:|---:|---:|---:|
| **Pure** | **3x** | **3x** | **3x** | **2x** | **1x** | **1x** |
| **Swift** | **10x** | **10x** | **10x** | **5x** | **3x** | **1x** |
| **Storm** | **50x** | **50x** | **50x** | **10x** | **5x** | **1x** |

In rAthena config terms (`conf/battle/exp.conf`, `conf/battle/drops.conf`,
100 = 1x): Pure `base_exp_rate/job_exp_rate/quest_exp_rate: 300`,
`item_rate_common/heal/use/equip: 200`, `item_rate_card*: 100`;
Swift 1000 / 500 / 300; Storm 5000 / 1000 / 500, MVP card always 100.

Why these numbers, in one line each:

- **Pure 3x** keeps the journey but cuts the official long tail to a
  season-sized goal for a casual player (see estimates below). 1x is a
  statement few finish; 5x starts to erase the early game and blurs
  into Swift.
- **Swift 10x** is unambiguously "mid": a character reaches endgame in
  weeks of casual play, parties and instances still matter, and it is
  clearly distinct from Pure (3.3x faster) and Storm (5x slower).
- **Storm 50x** is for build testing, PvP/WoE readiness and players
  with little time. 100x halves an already short climb and burns
  content and economy for no extra identity.

## Facts from our own server files

Verified 2026-12-25 in `server/db/re/job_exp.yml` (Renewal tables,
PACKETVER 20250402 pin). Total base EXP to reach a level, transcendent/
3rd-class table:

| Milestone | Total base EXP required |
|---|---:|
| Level 99 | 17,336,113 |
| Level 175 | 4,185,919,062 |
| Level 200 | 15,863,645,988 |
| Level 275 (4th class table) | 7,082,324,463,230 |

Two consequences:

1. The climb is dominated by 150→200 (about 97% of the EXP to 200 is
   after level 99). Early-game speed is almost irrelevant to total
   time; the rate decision is really about the long tail.
2. Level 275 needs roughly 446x the EXP of level 200 in this table.
   No rate in our bands makes 275 a casual goal; treat 200/4th-class
   entry as the practical endgame milestone and 275 as a long-term
   prestige goal, or revisit the 200+ table separately. Do not raise
   the whole server rate to chase 275.

Config before this decision was all 1x; Pure now runs 300/300/300
EXP, 200 common drops, 100 cards/MVP (`zeny_from_mobs: no` stays). There is no direct zeny
multiplier in rAthena: zeny enters mainly by selling loot to NPCs, so
the drop rate *is* the zeny faucet. That is the main reason drops
should grow more slowly than EXP.

## Time estimates (estimates, not official data)

No official kRO/iRO "hours to level" figure exists. The model below is
ours, anchored on a published third-party model and stated so Allan
can challenge the assumptions:

- Anchor: ArionRO's EXP-curve model (killing only, good map, no
  boosts/quests, 300–800 kills/hour by bracket) estimates about
  20h to 98, 80h to 150 and 240h to 199 at 1x **with a raised early
  EXP table** (1.5–2.5x more EXP required early, 1.1–1.25x mid).
  Dividing those bands back to the official table gives roughly
  **8h to 99, 61h to 150, 221h to 200** of focused good-map killing
  at 1x. Source: https://ro.arionword.com/wiki/mechanics/exp-curve
- The same model warns an average map takes 2–3x longer. Real casual
  play (travel, shopping, deaths, chatting, suboptimal maps) is
  modelled here as **2–3x the focused figure**. Quests, Eden/bounty
  boards, instances and parties pull the other way and are not in
  either number.
- Time scales as 1/rate only for the killing portion. Fixed overheads
  (job changes, quests with travel, gearing) do not scale, so high
  rates save less than the table suggests at the top end.

Focused killing hours (casual range in brackets), model above:

| Rate | To 99 | To 150 | To 200 |
|---:|---:|---:|---:|
| 1x | 8 (16–24) | 61 (122–183) | 221 (442–663) |
| 2x | 4 (8–12) | 31 (61–92) | 111 (221–332) |
| **3x** | **2.7 (5–8)** | **20 (41–61)** | **74 (147–221)** |
| 5x | 1.6 (3–5) | 12 (24–37) | 44 (88–133) |
| 6x | 1.3 (3–4) | 10 (20–31) | 37 (74–110) |
| **10x** | **0.8 (2–3)** | **6 (12–18)** | **22 (44–66)** |
| 15x | 0.5 | 4 (8–12) | 15 (29–44) |
| 20x | 0.4 | 3 (6–9) | 11 (22–33) |
| **50x** | **0.2** | **1.2 (2–4)** | **4.4 (9–13)** |
| 75x | 0.1 | 0.8 | 2.9 (6–9) |
| 100x | 0.1 | 0.6 | 2.2 (4–7) |

Reading: at Pure 3x, a casual player at 10h/week reaches 200 in
about 15–22 weeks — one season. At 2x it is 22–33 weeks; at 1x,
44–66 weeks, i.e. most casual players never arrive and the server
top end belongs to grinders and bots. At Swift 10x, 200 takes
4–7 casual weeks. At Storm 50x, 200 is a long weekend; the game
becomes gear, cards and PvP, which is the point of Storm.

## Options per server, pros and cons

### Pure (band 1–5x)

- **1x — official pace.** Pros: maximum prestige, quests/instances/
  parties keep full value, slowest economy inflation, strongest
  "vanilla close to kRO" claim. Cons: casual attrition before 175,
  huge advantage to bots/multi-account farming and to players with
  unlimited time, thin endgame population for instances/WoE, testers
  cannot reach endgame content to test it.
- **2x — gentle.** Pros: still clearly vanilla, halves the tail.
  Cons: 200 still 5–8 casual months; marketing-wise "2x" reads as
  barely different from official-with-events.
- **3x — recommended.** Pros: season-sized casual goal, early game
  still takes days not minutes, party/instance EXP stays meaningful,
  distinct from Swift. Cons: purists may call it non-vanilla; needs
  quest EXP to match (below) or quests die.
- **5x — fast vanilla.** Pros: very accessible, alt-friendly.
  Cons: 1–99 in an evening erases tutorial/Eden pacing, overlaps
  Swift's low end (6x) so the family loses a step, economy fills
  faster than sinks if drops follow.

### Swift (band 6–20x)

- **6x.** Pros: closest to Pure, gentle mid. Cons: only 2x Pure 3x —
  players ask why a separate server exists; fragments population for
  little identity gain.
- **10x — recommended.** Pros: round, marketable, endgame in weeks,
  still slow enough for guild progression and a real market. Cons:
  cards/gear become the bottleneck unless drops rise (hence 5x/3x).
- **15–20x.** Pros: alt armies and build variety flourish. Cons:
  approaches Storm, levelling content becomes a corridor, bot farm
  output per hour scales with the rate.

### Storm (band 50–100x)

- **50x — recommended.** Pros: max level fast, focus shifts to gear/
  cards/PvP as intended, economy still has friction. Cons: levelling
  party play mostly pointless; must be sold honestly as such.
- **75x.** Pros: slightly faster alts. Cons: no identity difference
  from 50x anyone can feel; non-round number.
- **100x.** Pros: instant gratification, easiest marketing. Cons:
  content burn in days, drop/zeny flood if drops follow, retention
  depends entirely on PvP/events we have not built yet.

## Should base/job/quest/drop/zeny move together?

- **Job = base.** If base outruns job, characters hit level gates
  without skills; if job outruns base, skill points idle. Equal rates
  keep the official base/job rhythm at every speed.
- **Quest = base/job.** Quest EXP is fixed amounts; at 3x mob EXP and
  1x quest EXP, Eden/bounty/story quests become traps and everyone
  grinds. Equal quest rate keeps quests the efficient *and* the
  intended path. Watch repeatable turn-ins: they scale too, so audit
  the best repeatable quest per bracket during tester phase.
- **Drops slower than EXP.** EXP is personal and capped by level;
  drops are tradable, farmable and inflate the Auction House. A card
  at official 0.01% takes ~10,000 kills in expectation; 2x → 5,000,
  3x → ~3,333, 5x → 2,000, 10x → 1,000. Pure keeping cards at 1x
  preserves card prestige and AH value; Swift 3x / Storm 5x stop
  cards being the wall after levels stop being one. MVP cards stay
  1x everywhere: they are server-history items, not farm output.
  Consider rAthena's logarithmic drops later if common drops flood
  while rares stay dry; not needed at launch (YAGNI).
- **Zeny has no multiplier** (`zeny_from_mobs: no` stays). The faucet
  is NPC loot sales, driven by drop rate; sinks are AH fees,
  teleporter fees, refining and consumables. Keeping Pure drops at
  2x while EXP is 3x means players level slightly faster than they
  get rich — gear progression, not level, becomes the pacing item,
  which is healthy for a no-pay-to-win market.

## Cross-cutting effects

- **Party/guild:** higher rates shrink the level window where partying
  is needed, but Renewal party EXP bonus (`exp_bonus_attacker: 25`)
  still rewards grouping at any rate. Pure 3x preserves party
  levelling; Storm should get its social glue from WoE/instances,
  not levelling.
- **Bots/farm:** bot output scales with rate and drops, not with
  fun. Lower drop/card rates than EXP, account-bound credits and the
  soft anti-abuse ladder matter more than the EXP number. Storm
  needs the strictest farm monitoring because everything converts to
  market value fastest there.
- **Retention:** casual players churn when the next milestone is
  months away (1–2x Pure) and also when there is nothing left to
  chase (100x Storm without PvP/events). The recommended trio puts
  a milestone weeks away at every pace.
- **Fragmentation:** three servers split a small population three
  ways — instances, WoE and the AH all need critical mass. Launch
  **Pure only**; open Swift when Pure has a waiting population or a
  proven overflow, Storm only with PvP/WoE content ready. Same
  account, separate characters/economies per server; no transfers
  from faster to slower servers, ever.
- **Events:** temporary rate events (+50% EXP weekends) work as
  celebration on Pure/Swift precisely because the base rate is
  fixed and known. Events must never multiply cash-shop credits,
  and the weekly effective-credit cap stays rate-independent, or
  Storm/event farming becomes the credit meta and breaks no-P2W.
- **Credits/no pay-to-win:** rates must not be sellable. No VIP EXP
  bonus (`vip_base/job_exp_increase` stays unused), no paid rate
  boosters. If payment buys anything, it is cosmetics/support, per
  the recorded recommendation in design.md.
- **Maintenance:** one rate per server is one config block; the cost
  is balance attention on repeatable quests and drop tables at
  Swift/Storm. Changing a live server's rate after launch devalues
  existing characters' time — treat the launch rate as permanent,
  adjustable only upward via events.

## Tester validation before fixing the number

Closed testers start on Pure at the recommended 3/3/3, drops 2x,
cards 1x. Measure, per character: time to 99/150/175 (median and
75th percentile), quest vs grind EXP share, party EXP share, deaths
per level band, zeny created (NPC sales) vs sunk (AH/teleporter/
refine fees), AH listings and card drops, D7/D28 return, and a
one-question pace survey ("too slow / right / too fast").

Change criteria, decided in advance: if median casual time to 150
projects beyond ~8 weeks at tester pace, or "too slow" exceeds 40%
of responses, raise Pure to 4–5x **before** public launch. If median
time to 99 is under one evening and quest share collapses, drop to
2x. After public launch the rate is frozen; only events move it.

## Decision asked of Allan

1. Pure 3/3/3 EXP, drops 2x, cards 1x — or 2x / 5x instead?
2. Swift 10x and Storm 50x as the family steps, opened later, Pure
   first — agreed?
3. MVP cards 1x on every server, no paid/VIP rate boosters ever —
   agreed?
