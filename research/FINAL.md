# Render study — final report (2026-11-24 → 2026-12-24)

## الخلاصة بالعربي

- **المراجع:** وصلت 3 منشورات فقط، فيها 11 صورة، كلها بين 23 و29 نوفمبر. بعدها لم يصل شيء، فالنتائج مبنية على عينة صغيرة.
- **الاختبارات:** 6 اختبارات، كلها على لقطتك الحجازية من مجلد "فيلا الملكي". كلفت حوالي 255 كريدت.
- **اعتمدت قاعدتين:**
  1. **الشارع الرطب بدون غرق.** الواقعية ارتفعت من 7.5 إلى 8.5، والتصميم ثابت.
  2. **مرحلة المشهد.** خطوة ثالثة بعد الكلاي والمواد، فيها خلفية وهوامش حيّة. الفخامة ارتفعت من 7 إلى 8.5 أو 9.
- **رفضت قاعدة واحدة:** الزجاج العميق، لأن التحسين لم يكن جوهرياً.
- **أهم درس:** موادك وطريقتك في مستوى المراجع. الفرق كان في المشهد حول المبنى وفي الشارع، وليس في تفاصيل مثل الزجاج.
- **السكل المحدّث:** في الملف `dist/clay-rerender.zip`. ارفعه في claude.ai بدل النسخة الحالية إذا لم ترفعه بعد.

---

## 1. Input

| | |
|---|---|
| Posts analysed | 3 (11 images), on 2026-11-23 and 2026-11-29 |
| Sources | iyad.shashtari; two posts with the account name cropped off (unknown-A, unknown-B) |
| Project types | neoclassical stone villa; modern villa in a pine forest; modern two-storey villa |
| Owner's notes | background fill, soft reflections, water reflections, living frame edges, shadows, lighting, crispness and realism of materials |
| Days with no input | 25 of 30 |

The sample is small and all villas, so every adopted rule is backed by one owner-shot test, not a benchmark set. Treat them as strong first rules, not settled law.

## 2. Adopted

Both rules are in `skills/clay-rerender/references/render-library.md`, version 0.3. `clay-rerender` 1.1 reads that library and offers the scene pass.

### B2 — Wet street: damp, not flooded (P16)
- **Evidence:** the dry, textured asphalt of the references, set against the single large mirror puddle in the owner's render (`research/compare/asphalt.md`).
- **Test:** road-only edit of `2eHrakxx…`. The camera held. الواقعية 7.5 → 8.5, design unchanged.
- **Lesson:** never write "patches and seams" for a new street — Seedream turns it into cracks.

### S — Scene pass (P1 living frame + P2 background fill)
- **Evidence:** the owner named both in his notes; seen in all three posts.
- **Test:** a third stage on the finished photograph. الفخامة 7 → 8.5–9.
- **Fixed on v2:**
  - a local context — flat Gulf street, palms over neighbouring parapets, no hills;
  - a camera lock;
  - frame elements kept to the outer tenth of the picture.
- **Still open:** a slight zoom-out of about 10%.

## 3. Rejected

### P4 — Deep glass (interior behind reflections)
- **Result:** الفخامة +1 on 2/2 images, but the owner saw "no substantial improvement".
- **v2 wording failed.** "Reflections lead, interior only below" made the interior dominate even more.
- **Finding:** on Seedream, naming the interior is a switch, not a dial. That is still useful as a choice: reflection look by day, lit-interior look at golden hour.

## 4. Observed, never tested (to study next)

| Pattern | Score | Note |
|---|---|---|
| P3 dappled leaf shadows across the facade | 3 | Conflicts with clay-rerender's rule that keeps dapples on paving and the wall base |
| P5 fixtures lit by day / every fixture at golden hour | 3 | Conflicts with the skill's daylight rule |
| P12 groomed, sculptural planting | 3 | Seen in all three posts |
| P14 crisp material micro-detail and contrast pairing | 3 | The owner named it |
| P15 lifestyle car in the driveway | 3 | All three posts |
| H11 frontal eye-level camera | 3 | |
| P11 contre-jour golden haze vs P13 crisp clear sun | 1–2 | Two moods the owner liked; keep both |

The full tally is in `research/patterns.md`.

## 5. What to study next

1. **Scene pass v3:** remove the slight zoom-out. Try Nano Banana for that pass, or lock the building's pixels.
2. **Light moods:** contre-jour haze against crisp sun on one of the owner's shots.
3. **Dappled shadows on facades (P3):** an A/B against the skill's current rule.
4. **Non-villa references** — interiors, towers — before any rule is called general.
5. **Keep the account name in screenshots,** so the "≥ 2 accounts" check can be verified.

## 6. Housekeeping
- **Credits:** OpenArt went from 1411 at the start to 317 on 2026-11-30. About 255 of that went to tests; the rest was the owner's own work.
- **Gmail:** the `ref-done` label stays on the processed threads.
- **Daily task:** the task "Render research daily" was switched off on 2026-12-24. It is kept, not deleted, so it can be switched on again.
