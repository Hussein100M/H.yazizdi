# Render library — what makes a render read as a real, luxurious photograph

**Version 0.3 (2026-11-29) — two rules adopted by the owner: wet asphalt (B2) and the scene pass (S).**
Rules enter this file only after they recur in the owner's references, pass an A/B test on the benchmark, and are approved by the owner (see `skills/CHANGELOG.md`).

## How clay-rerender uses this file

Read it on every run. Apply the adopted general rules, plus those under the project's type in section T, to the slots they name, inside the sentences the skill already writes. The user's words, the attached images and the skill's own rules come first; a rule here never adds an element the design lacks, and never overrides a reference image the user attached.

## A — Lit clay

### A1 Sun and time of day
_No adopted rules yet._

### A2 Artificial lighting
_No adopted rules yet._

### A3 Sky and air
_No adopted rules yet._

### A4 People (count, placement, pose)
_No adopted rules yet._

## B — Materials pass

### B1 Materials lexicon (by element)
_No adopted rules yet._

### B2 Reflections and water
- **Wet street: damp, not flooded** (P16 · tested 2026-11-29 · adopted by the owner 2026-11-29). When the street is wet, write it like this rather than as one large mirror:
  > the road is damp after a light rain, not flooded: smooth, well-kept dark grey asphalt with its fine aggregate clearly visible, a little darker and with a soft satin sheen where it is wet, lighter and drier along the wheel paths, with no cracks; a little grit and a few fallen leaves lie along the kerb, and the lane markings are crisp but not brand new. One medium puddle in a low spot in front of the building mirrors it darker and a little softer than the real thing, broken by faint ripples, with the aggregate showing through at its thin edges; two or three small puddles sit elsewhere, about a quarter of the road in all. [While the sun is up:] the lanterns show in the wet asphalt only as faint, soft amber streaks.

  Why: a single large, perfect mirror puddle is the thing that gives a wet-street render away. Never write "patches and seams" for a new street; Seedream reads them as cracks.

### B3 People's dress
_No adopted rules yet._

### B4 Plants (in place only — more planting goes to landscape-enhancement-passes)
_No adopted rules yet._

### B5 Grade
_No adopted rules yet._

## S — Scene pass (a third stage, after the materials pass)

Adopted by the owner 2026-11-29 (P1 living frame + P2 background fill; first trial in `research/weekly/trial-2026-11-29.md`). It is the largest visual gain found so far: the references the owner picks differ from his renders less in the building than in what surrounds it.

Run it on the finished photograph (one image), Seedream 5 Pro 2K or Nano Banana, only after the photograph has passed the review. It never touches the building.

```
@[photo] is a finished architectural photograph and the exact guide for the building, its geometry, openings, materials, light, shadows, street, cars and people. Keep the same camera position, lens and crop: the building keeps its exact size and place in the frame, nothing is zoomed out or re-framed. Change only what surrounds it. Background: behind and beside the building, [the empty sky and plain neighbouring blocks] give way to a mature, layered setting true to the place — [for a Gulf residential street: the parapets and walls of neighbouring villas with date palms, Washingtonia palms and a few dense green trees rising over them, on flat ground, no hills] — so the sky shows only in gaps; each layer further back is a little lighter, warmer and lower in contrast in a soft haze, lit by the same sun from the same direction. Frame: only within the outer tenth of the picture, real elements close to the camera in soft focus and slightly darker than the building — [palm fronds or leafy branches across the top corners, a low bed of shrubs in one bottom corner] — never in front of the building. The [street] mirrors the new trees along with the building. Everything else stays exactly as in @[photo].
```

Watch: camera drift (the first trial zoomed out), a background foreign to the place (the first trial drew a tropical hillside), a frame element so heavy it takes a strip of the picture.

## T — By project type

Rules that hold for one type only. Each sub-section is opened when its first rule is adopted: villa (by style), residential tower, office and commercial, hospitality, interior (by room), masterplan and aerial, landscape.

_No adopted rules yet._

## R — Luxury score (الفخامة /10), rubric v0

Used in the weekly A/B review next to مطابقة التصميم and الواقعية. v0 is a starting point; it is rewritten from what the owner's picks show.

| Check | 2 — strong | 1 — partly | 0 — missing |
|---|---|---|---|
| Light | Directional light that models the forms and shows the materials' texture | Correct but flat in places | Flat, even CG light |
| Materials | Stone, metal and timber read as real and costly: variation, sheen, joints | Mostly real, one surface plastic or chalky | Plastic, chalky or flat-painted |
| Calm | Uncluttered; people and objects few and placed with intent | Slightly busy | Crowded or random |
| Landscape | Mature, groomed and in scale with the building | Thin or young in places | Sparse, cloned or pasted |
| Finish | Clean warm whites, controlled colour, open shadows | Slightly off (cast, crushed blacks) | Oversaturated or muddy |

Total out of 10. A result that loses design fidelity scores 0 here as well.
