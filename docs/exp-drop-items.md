# Friheim — EXP and drop booster items: inventory and balancing proposal

Status: **approved by Allan 2026-12-25 14:34 and implemented**
(caps + card immunity in server code, gum +50% and banned boosters
neutralised in db/import/item_db.yml, VIP rates 0, weekly claim NPC
npc/custom/friheim/boosters.txt; earn source still to gate).
Assumes the rates Allan liked in `docs/rates-decision.md`: Pure 3x EXP /
2x drops / 1x cards, Swift 10x / 5x / 3x, Storm 50x / 10x / 5x,
MVP cards 1x everywhere. English-first; translations later.

## The short answer

Keep exactly one familiar pair, earned by playing, account-bound,
capped weekly, never sold for money and never bought with credits:

- **Battle Manual: +50% base and job EXP for 30 minutes.**
- **Bubble Gum: +50% common drop chance for 30 minutes** (halved from
  the official +100%, and it must not touch cards, boss or MVP drops).

Everything stronger or longer — HE, X3, Premium, Kafra Buff, VIP —
is disabled. Personal EXP bonuses cap at **+100% total**, personal
drop bonuses at **+100% total**, on every server. Credits never buy
rate; that is the line that keeps "free, no pay-to-win" true.

## What exists in our tables (local facts, verified 2026-12-25)

Source: `server/db/re/item_db_usable.yml`, `item_db_equip.yml`,
`conf/battle/player.conf`, `npc/re/quests/eden/eden_iro.txt`,
`src/map/pc.cpp` (`pc_calcexp`), `src/map/mob.cpp` (drop formula).
Durations below are the script values; `1800000` ms = 30 min.

### Consumable EXP boosters (`SC_EXPBOOST` / `SC_JEXPBOOST`)

| ID | Item | Effect | Duration | Bound? |
|---:|---|---|---|---|
| 12208 | Battle Manual | +50% EXP | 30 min | yes |
| 12263 | Field Manual | +50% EXP | 30 min | yes |
| 14532 | Field Manual 25% | +25% EXP | 30 min | yes |
| 14533 | Field Manual 100% | +100% EXP | 60 min | yes |
| 12312 | Thick Battle Manual | +50% EXP | 60 min | **no** |
| 12411 | HE Battle Manual | +200% EXP | 15 min | **no** |
| 14545 | Field Manual 300% (X3) | +300% EXP | 30 min | yes |
| 12872 | Battle Manual Limit | +60% EXP | 60 min | yes |
| 12705 | Noble Nameplate | +100% EXP | 30 min | yes |
| 100351/100352 | Core / Real Combat Manual | +100% EXP | 15 / 60 min | **no** |
| 101474/101475 | Booster (Advanced) Combat Manual | +100% / +200% | 60 min | yes |
| 100081 | Advanced Combat Manual | +200% EXP | 60 min | yes |
| 14592 / 9862 | JOB Battle Manual | +50% job EXP | 30 min | yes |
| 14606 / 12766 | JOB Battle Manual / Reward Job BM25 | +25% job EXP | 30 min | yes |
| 14765 | Limited Edition JOB Battle Manual | +35% job EXP | 60 min | yes |

Plus dozens of boxes/packages that unpack into the above, several
tradable, and regional duplicates (F/E/C/EC prefixes).

### Consumable drop boosters (`SC_ITEMBOOST`)

| ID | Item | Effect | Duration | Bound? |
|---:|---|---|---|---|
| 12210 / 12264 | Bubble Gum | +100% drop | 30 min | yes |
| 12562 | Bubble Gum Plus | +100% drop | 60 min | yes |
| 12412 | HE Bubble Gum | +200% drop | 15 min | **no** |
| 101947 | [Achievement] Bubble Gum | +100% drop | 30 min | yes |

### Combined / long-duration / VIP

- **Premium Manual (22614):** +50% EXP and +100% drop for **2.4 hours**
  (`8640000` ms), bound. **Comp_Battle_Bubble (22979):** same pair,
  30 min. **Kafra Buff (100913/100914/100949/101238):**
  `SC_PERIOD_PLUSEXP_2ND` +50% EXP and `SC_PERIOD_RECEIVEITEM_2ND`
  +50% drop for 1 or 7 days — note the "1 Hour" variant actually
  scripts 24 hours; a data bug we would inherit.
- **VIP config is live by default:** `vip_base_exp_increase: 50`,
  `vip_job_exp_increase: 50`, `vip_drop_increase: 50`, and
  `vip_bm_increase: 2` adds half the manual bonus again for VIPs.
  Nobody is VIP today, but the machinery is one flag from P2W.
- **Eden exchanger NPC** trades 2 manuals → 1 HE, 4 HE → 1 X3,
  3 Thick → 2 X3: an official escalator to +300%.

### Equipment, cards and party

- `bExpAddRace` gear is common: many +5/+10% pieces, several +20%
  (Mother Heart 2885, Cheer Scarf 5796, Green Apple Ring 28412),
  Experience Shadow Weapon (24770) stacking to ~+37% at high refine,
  and one outlier: **Bubblegum headgear (5394) +100% EXP**.
- `bDropAddRace` gear: mostly +5/+10%, **Lucky Clip (2742) +50%**,
  Costume Mini Tentacle +7% drop / +20% EXP. Specific-item drop
  bonuses (`bAddMonsterDropItem`, e.g. meat, herbs, ores) are
  everywhere and mostly harmless flavour.
- VIP-gated gear bonuses (`vip_status(...)` checks) exist in dozens
  of items. Party EXP bonus is +25% per additional attacker, max 12
  (`exp_bonus_attacker`), and guild EXP tax is separate.

### How stacking actually works in our code (important)

Bonuses are **additive percentage points on top of the server rate**,
not multiplicative with each other — but they multiply the server
rate. In `pc_calcexp`: equipment race/class EXP + `SC_EXPBOOST` +
period buff + VIP all sum into one `bonus%`, applied to base EXP
**and job EXP** (a Battle Manual boosts job too; a JOB manual then
adds on top for job only). Quest EXP also receives the manual bonus.
In the drop formula: equipment drop-add + `SC_ITEMBOOST` + period
buff + VIP sum into `drop_rate_bonus`, applied to **every drop
including cards and MVP cards**, capped only at 90% absolute chance.

Worst case today, if sources were open: Pure 3x with X3 manual
(+300), Kafra (+50), VIP (+50 + half manual) and +20 gear ≈
**+570% → 20x effective on a "3x vanilla" server**, and Bubble Gum
+100% doubles the 1x card rate we deliberately protected. The items
are not the problem; uncapped stacking and paid sources are.

External reference (not local fact): on iRO/kRO these items are
cash-shop staples, which is exactly the model Friheim rejects.

## Risks

- **Pay-to-win by the back door:** any purchasable or credit-bought
  booster sells rate. Even "earned" boosters become P2W if tradable,
  because zeny/AH converts money-adjacent wealth into rate.
- **Card/MVP erosion:** drop boosters currently multiply card chance,
  undoing the rates decision (Pure cards 1x, MVP 1x everywhere).
- **Inflation:** gum time is farm output; +100% drop on tradable loot
  is a zeny faucet pointed at the Auction House.
- **Bots:** booster windows reward scripted uptime; long durations
  (2.4h Premium, 7-day Kafra) are bot-shaped. Short, capped,
  account-bound windows are not.
- **FOMO:** daily-login boosters punish absence. Weekly earnable
  allowance with expiry measured in weeks does not.
- **Server identity:** the same +50% manual is a nudge on Storm and
  a third of the whole rate on Pure; caps must be percentage-based,
  identical on all three, so identity survives.

## Balancing proposal (closed, numbers exact)

1. **One pair only.** Battle Manual 12208 (+50% base+job, 30 min)
   and a Friheim Bubble Gum at **+50% common drops, 30 min**.
   JOB-only manuals are retired: the manual already boosts job, so
   they only exist to stack. All HE/X3/Thick/Premium/Kafra/Booster/
   Limit variants and their boxes are removed from every source
   (drops, quests, NPC shops, exchanger, attendance, achievements);
   the Eden exchanger NPC is disabled.
2. **Earned, bound, capped.** Boosters come only from content
   (weekly quests, instances, achievements — difficulty-weighted,
   same philosophy as credits). Account-bound, no drop/trade/sell/
   AH, 14-day expiry. Earnable allowance: **4 manuals + 2 gums per
   account per week** (2h EXP, 1h drop) — enough to plan a session
   around, never enough to live in. No real-money sale, **no credit
   price**: credits never buy rate.
3. **Hard stacking caps, server-authoritative:** personal EXP bonus
   (manual + equipment + event) ≤ **+100%**; personal drop bonus
   ≤ **+100%**. Server rate events (+50% weekends) count toward the
   EXP cap. Party bonus stays outside the cap — it rewards grouping,
   not items.
4. **Cards protected:** `SC_ITEMBOOST`, period buffs and
   `bDropAddRace` do not apply to card, boss-card or MVP-card drops.
   Specific-item gear bonuses (meat/herbs/ores) stay as flavour.
5. **VIP machinery off:** `vip_base/job_exp_increase`,
   `vip_drop_increase`, `vip_bm_increase` set to 0 and VIP-gated
   gear bonuses audited; if supporter perks ever exist, they are
   cosmetic. Outlier gear normalised: Bubblegum headgear +100% →
   +10% EXP, Lucky Clip +50% → +10% drop, shadow weapon capped by
   the global +100% anyway.
6. **Transparency:** site/launcher publish the exact rule — server
   rate, manual/gum effects, weekly allowance, caps, "never sold".

### Effective rates under the proposal

| Server | Base | With manual | At +100% cap | Common drops | With gum | At cap | Cards |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pure | 3x | 4.5x | 6x | 2x | 3x | 4x | 1x always |
| Swift | 10x | 15x | 20x | 5x | 7.5x | 10x | 3x always |
| Storm | 50x | 75x | 100x | 10x | 15x | 20x | 5x always |

A Pure player using every manual still levels slower than an
unboosted Swift player, and cards never move: server identity and
the no-P2W promise both survive boosters.

## Implementation later (after Allan decides)

- Config: VIP increases to 0; item-source audit removing every
  booster ID above except 12208 and the new gum from drops/quests/
  shops/boxes/attendance; exchanger NPC disabled; bound flags on.
- Code (server-authoritative, minimal diff): cap summed bonus in
  `pc_calcexp` at +100; in the drop formula cap at +100 and skip
  item/period/race drop bonuses for card/boss/MVP drop types.
  Unit tests for cap, card exclusion and quest-EXP behaviour.
- Weekly allowance as account quest/achievement rewards with expiry;
  metrics for testers: booster uptime share, EXP share while boosted,
  zeny created during gum windows, AH price movement, survey on FOMO.
- Adjust criteria in advance: if boosted EXP share exceeds ~25% of
  total or gum-window zeny share exceeds ~20%, cut allowance first
  (4→2 manuals), never raise caps. If nobody uses them, the
  allowance is too stingy or expiry too short — fix that, not power.

## Decisions asked of Allan

1. One earned pair only (manual +50% / gum +50%, 30 min), everything
   stronger disabled — agreed?
2. Allowance 4 manuals + 2 gums per account per week, bound, 14-day
   expiry, never sold for money or credits — agreed?
3. Caps +100% EXP / +100% drop, cards and MVP cards immune to drop
   boosters, VIP rate machinery off — agreed?
