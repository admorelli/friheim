# Friheim own assets outside the GRFs — assessment and roadmap

Date: 2026-12-25. Scope clarified by Allan: **not** replacing the GRFs or
the game data inside them. This covers only assets we can own outside the
GRFs — loose UI, icons, loading/login, launcher/site/client chrome,
effects and audio where applicable — at good quality and sufficiently
different from Gravity's, not a disguised clone. Bring-your-own-data for
the GRFs stays exactly as it is.

## Boundary

Maps, character/monster/NPC sprites, equipment visuals and most in-world
textures live inside the player's GRF. Replacing those is a different,
multi-year project (animated sprite sets per class/monster, map geometry
with collision/quest/script compatibility) and is out of scope here.
Everything below is loose/overlay/client-side, where our client and
launcher already decide what renders.

## Inventory (our data, approximate)

| Category | Scale | Format today | Gameplay dependency | Trade-dress risk if copied |
|---|---|---|---|---|
| Loose UI images | 506 inventoried missing-UI images (434 BMP / 72 TGA); 486 now ship in the Dec-25-2026 data, 20 `cashemotion` still missing | BMP/TGA, magenta transparency | High — windows, buttons, states | Medium: layout is functional, art/silhouette is not |
| Item icons | ~30k items in server DBs (equip ~13k, etc ~10k, usable ~7k); icons referenced per item | BMP in GRF, loose override possible | Medium — recognition in inventory/AH | Medium-high per icon, low per generic category |
| Skill icons | ~1.8k skills in `skill_db.yml` | BMP in GRF, loose override possible | Medium — hotbar recognition | Medium |
| Loading/login/char-select | Tens of screens | TGA/BMP loose | Low | High if composition copied; we already diverged |
| Launcher/site/panel | Ours already | HTML/CSS/SVG | None | None — identity approved |
| Effects (skill/hit/UI feedback) | Hundreds in GRF; client-side particles ours | SPR/ACT + client code | Low-medium | Low if shapes/palette original |
| BGM/SFX | 172 MP3 in old data; current BGM in player data | MP3/WAV | None | High if melodies copied; zero if composed |
| Fonts | Client-rendered text | TTF | Medium — legibility | Low with open fonts (Inter etc.) |

## Verdict per category

- **UI loose — yes, now.** Already proven: procedural generator +
  design system produced the 36-image char-select set that rendered
  in-game. Extend to a full Friheim UI skin in our navy/teal/gold
  identity, generated from tokens, states included. Effort: days to a
  few weeks of pipeline work, no artist dependency for the base set;
  a commissioned polish pass later if wanted.
- **Loading/login — yes, now.** Fully ours, zero gameplay coupling.
  Prototype loading mock generated with this assessment.
- **Launcher/site/panel — done.** Already own assets under the approved
  identity; keep diverging, never borrow game art for marketing.
- **Item/skill icons — yes, phased.** 30k icons is not an art problem,
  it is a pipeline problem: procedural/template generation per category
  (weapon/armour/consumable/card/gem category templates) covers the
  long tail; hand-polish the ~200 icons players actually see daily
  (potions, manuals, gums, cards, currency). Allan rejected the flat
  geometric v1 prototype as ugly; v2 direction is painterly materials
  with bold silhouettes (see Prototype below).
  Risk to manage: recognition — players must still tell a potion from a
  scroll at 24px. Distinct silhouette + colour coding, tested at size.
- **Effects — yes, selectively.** Client-side particles/UI feedback in
  our palette are cheap and safe. Skill effects that telegraph danger
  must stay readable; replace by family, not one by one.
- **Audio — yes, commissioned/generated.** Original BGM loop set and UI
  SFX are a known freelance market; never rearrange Gravity melodies.
  Effort: budget decision, not engineering. Until then, player data
  provides BGM locally and we ship none.
- **Fonts — yes.** Open fonts only, bundled with client/launcher.

## Sufficiently different — how

1. Own art direction: painterly materials under one top-left light,
   navy/teal/gold accents on natural material colours, diamond motif,
   Inter type. No copied silhouettes, palettes, compositions or
   character likenesses.
2. Generate from code/templates where possible — provenance is clean
   and reproducible, and the generator is the asset.
3. Own names/lore in our copy where the server allows it; functional
   layout (a button is a button) is not expression, artwork is.
4. Keep a provenance log per asset set (generator/commit or commission
   contract). This reduces risk; it is not legal advice and does not
   replace a lawyer before public launch.

## Phases by impact/risk

Scope clarified by Allan on 2026-12-25 15:10 WET: **UI elements only**.
Item/skill icon replacement is out of scope; icons-v2 stays an approved
direction reference. Login/character-select backgrounds are in scope
(added 15:11 WET).

1. **UI skin complete** (incl. 20 `cashemotion`) + login/char-select
   backgrounds — generated 2026-12-25, installed reversibly on the PC as
   `Skin/Friheim`, awaiting Allan's visual approval.
2. ~~Icon pipeline~~ — out of scope per Allan; reference only.
3. **Audio**: UI SFX pack, then BGM commission if budget approved.
4. **Effects by family**, readability-tested.
5. Reassess only then whether any in-GRF category is worth touching.

## Prototype

V1 (`friheim-assets/prototype/`): 8 flat category icons + loading mock.
Allan rejected the icons on 2026-12-25 ("como prototipo vale, mas está
orrendo") — flat clip-art is not the Friheim quality bar.

V2 (`friheim-assets/prototype/icons-v2/`): 16 painterly icons (12 items,
4 skills), transparent 256 px masters, 24/48/96 px exports with fixed
small-size enhancement, recognition sheet at true size and an
inventory/hotbar mock. Art direction, batch pipeline, fixed parameters
and known limits are in `icons-v2/README.md`. **Approved by Allan on
2026-12-25 15:08 WET for use in the pipeline/assets** ("gostei dos
icones, pode usar"); no push without coordination, and approval is not a
blank cheque to scale to ~30k without a batch plan.

Next generation (Allan, same decision): closer to Ragnarok's mood —
more cartoonish, warmer, less serious — without copying Gravity assets.
Lands as `icons-v3/` to avoid clashing with the approved v2 name.
Prototype the same 16 categories first, keep the 24 px silhouette gate
and fixed-parameter batch discipline, and get Allan's visual approval
before scaling.
