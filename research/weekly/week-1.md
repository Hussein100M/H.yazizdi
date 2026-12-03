# Week 1 — 2026-11-24 → 2026-12-03

## Input
- References: 3 posts / 11 images (2026-11-23, 2026-11-29). Nothing new since 2026-11-29.
- Sources: iyad.shashtari plus two posts with the account name cropped off (unknown-A, unknown-B).
- Benchmark `#bench` images: none. Tests used the owner's own "فيلا الملكي" shots instead.

## Tested and decided (all on 2026-11-29, see `trial-2026-11-29.md`)
| Pattern | Result | Owner's decision |
|---|---|---|
| P4 deep glass (interior behind reflections) | الفخامة +1 on 2/2 images, but reflections weaker; v2 failed | **Not adopted** — "no substantial improvement" |
| P16 wet street, damp not flooded | الواقعية 7.5 → 8.5, design unchanged, camera held | **Adopted** → render-library B2 |
| P1 + P2 scene pass (background fill + living frame) | الفخامة 7 → 8.5–9; slight camera zoom-out remains | **Adopted** → render-library S |

Skill state: `clay-rerender` 1.1 and render library 0.3. Package: `dist/clay-rerender.zip`. Upload status unknown — ask the owner.

## Candidates this week
None new. Every pattern at score ≥ 4 has already been tested. Closest to the threshold (score 3): P3 dappled shadows on facades, P5 lights on by day, P12 sculptural planting, P14 material crispness and contrast, P15 lifestyle car, H11 frontal eye-level camera. **No A/B was run and no credits were spent.**

## Lesson of the week
Sentence-level tweaks to details (glass) give detail-sized changes on a strong pipeline. The big gains come from the **scene** around the building and the **street surface**: they are what separated the owner's renders from his references.

## Next week
- Scene pass v3: stop the slight zoom-out — try Nano Banana for that pass, or lock the villa's pixels explicitly.
- Light moods test (P11 contre-jour haze vs P13 crisp sun) once one of them reaches the threshold, or earlier if the owner asks.
- More references, with the account name visible, including non-villa projects.

Balance: 317 OpenArt credits (2026-11-30).
