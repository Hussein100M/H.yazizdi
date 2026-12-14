# DIFF.md: copy vs reference, worst first

Each beat was compared side by side: rectified reference on the left, my render on the right
(`stills/compare_ref_vs_mine.jpg`, `side_by_side_edit.mp4`, `side_by_side_framed.mp4`;
these hold reference frames, so they stay local and are not in the repo).

## Remaining differences (worst first)
1. **Subject.**
   - The reference has a live video of a person.
   - Mine uses still photos of the shop's sofa, with a slow push-in and blur dissolves for movement.
   - The glass card sits behind the sofa, using the sofa mask, the same way it sits behind the person.
   - Only fixable with a real clip.
2. **Type.**
   - The reference serif is Latin. Mine is Amiri Bold / Bold Italic, because the lines are Arabic.
   - The light sans is Tajawal 300/400.
   - Proportions follow the reference: lead-in ≈ 2.3% H, payoff ≈ 7.5–12% H.
   - Arabic serif words are shorter and taller, so «تفاعلية» is a little narrower than «Surging».
3. **Flash in S4.**
   - The reference flash has red/cyan glitch bars.
   - I kept the white inverted flash but left out the coloured bars, to hold the brief's single accent colour.
4. **Small card burst.** The reference has ~18 small cards; mine has 12. Fewer cards keep every label readable and the burst passes the no-overlap check.
5. **Sphere entrance.** The reference scales up in place. Mine rises 260 px while scaling .55 → 1, so the "whoosh" has a direction. The final position and size match (d ≈ 0.46 W).
6. **Counter unit.** The reference counts a percentage («3%»). Mine counts plain photos (24 → 0), because the line is «صورة لكل طلب». The step frames match exactly.
7. **Bokeh in S3.** Mine is slightly denser than the reference.
8. **Accent colour.**
   - The reference accents drift between #C5724A and #E49C66.
   - Mine is one value, #D9773F, everywhere (see qc/colour.txt).

## Fixed during comparison
| Issue | Fix |
|---|---|
| Counter started at f63 with a smooth curve, off the reference steps | lookup of the measured steps (24@66 … 0@93) |
| Scenes appeared at wrong times (frames converted to seconds twice) | show/hide take raw frame numbers |
| Chip read «لون 32+» (bidi) | number in its own LTR span |
| Sphere too small (d 0.40 W) | radius 1.25 → 1.4 (d ≈ 0.46 W) |
| 24 overlaps in QC (lead-in vs payoff, ring vs cards, line 1 vs line 2) | line-height 1.2, re-spaced lines, ring 600 px, earlier/stronger zoom-out, cards placed outside a 250 px radius → 0 overlaps |
| Counter border too faint | full-opacity accent border |
| Pill had a light gradient (#F0A06A), a second orange | flat accent + thin inner highlight |
| S5 dot floated away from the payoff | dot moved next to the full stop; payoff raised off the sofa |
| Framed timecode off by 2 frames | timecode = frame − 2 (00:00:00:28 at f30, as in the reference) |

## Checks (qc/)
- **Overlap** (`tools/qc_overlap.js`): no two elements touch at 12 test frames, except the glass card behind the subject.
- **Words** (`tools/qc_words.js`): every on-screen word across all 243 frames is in `assets/lines.txt`, and every line is shown. Framed texts were checked separately.
- **Colour** (`tools/qc_colour.py`):
  - Pill, counter digit and border, italic word, tags and dot = #D9773F (ΔE 0.0).
  - Coin ΔE 1.2 (radial shading).
  - The 3D sphere is lit, so it varies around the same hue.
- **Jitter** (`tools/jitter.py`):
  - Frame-difference spikes only at the cuts (f62, f99, f161–168, f184).
  - Monitor drift max 1.39 px/frame, max acceleration 0.61 px/frame², no jerks.
- **Loudness:** −13.8 LUFS after AAC (target −14).
