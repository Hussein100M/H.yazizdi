# REF.md: measurements of reference.mp4

Source: 720x1280, 30 fps, 243 frames (8.1 s), AAC stereo. The edit plays on a program monitor
inside an editing app on a desk monitor. It was measured after undoing the perspective.

## How it was measured
- **Monitor tracking:** ORB features + RANSAC homography per frame, relative to frame 30.
  - The screen content and the top captions were masked out, so only the bezel, UI chrome and desk drive the track.
- **Program monitor corners at f30** (720x1280 px): TL (259,381), TR (516,379), BR (535,841), BL (235,842).
- **Drift:** the corners move by a slow push/drift of up to ~1.4 px/frame.
  - Raw track 2nd difference: 2.12 px. After Gaussian smoothing (σ 2.2, window 13): 0.24 px.
  - The smoothed corners drive the framed version.
- **Rectification:** every frame was warped to 540x960 (`cv2.warpPerspective`) and read for positions, colours and timing.
- **Positions:** shares of the 9:16 edit frame (x of width, y of height).

## Beats (frame numbers @30 fps)
| Scene | Frames | Events |
|---|---|---|
| S1 opener | 0–61 | footage blur→sharp 0–6; chip slides in 3–6; lead word 1 @6, word 2 @12; serif payoff lands 15–18; pill turns into a light streak circling the card 33–57; camera push-in 33–57; blur dissolve 57–63 |
| S2 counter | 61–99 | card fades up 61–66; number counts 24@66, 18@69, 13@72, 9@75, 6@78, 4@81, 3@84, 2@87, 1@90, 0@93 (eases out, 9…2 shown in accent); line words @69/72/75 |
| S3 sphere | 99–144 | hard cut 99; glow 99, sphere 102, ring 105–111; dots form a word 111–126; line 1 @129, accent italic word @132; zoom-out 135–177 |
| S4 cards | 144–183 | 5 glass cards fan out 144, 147, 150, 151, 153; white inverted flash 160–167; burst of small cards 168; hold to 180; blur dissolve 183 |
| S5 close | 183–242 | footage sharp by 192; lead words @195, @201; payoff lands 204–210; dot pops 213; coin pops 219–222; hold to end |

## Layout (shares of frame)
- **S1**
  - Tall glass card: x 0.20–0.77, top y 0.125, bottom below frame; radius ≈ 0.06 W.
  - Pill: centre (0.48, 0.155), width ≈ 0.11 W.
  - Lead-in: y 0.25. Payoff: centred, y ≈ 0.29, width ≈ 0.37 W.
  - Chip: x 0.13–0.29, y 0.335–0.375.
- **S2**
  - Counter card: x 0.17–0.78, y 0.32–0.67, radius ≈ 0.10 W.
  - Number: centre y 0.485, cap height ≈ 0.07 H. Line: y 0.59.
- **S3 (f135)**
  - Sphere: d ≈ 0.46 W, centre (0.48, 0.50). Ring: d ≈ 0.58 W.
  - Text lines: y 0.20 and 0.24.
- **S4 (f177):** 5 big cards around the sphere at ~0.26 W wide. Small cards (~0.10–0.15 W) fill the gaps.
- **S5 (f228)**
  - Coin: centre (0.17, 0.21), d 0.11 W. Dot: (0.26, 0.245).
  - Payoff: x 0.33–0.83, y 0.22–0.31.

## Type
- **Lead-ins:** light geometric sans, ~2.3% H, white.
- **Payoffs:** heavy high-contrast serif, ~7.5% H (S1) / ~9% H (S5).
  - The S3 accent word is a bold italic serif in the accent colour.
- **Counter:** light sans, tabular figures, ~12% H.
- **Card tags:** accent pill with a dark label; card label in a small light sans.

## Colour (sampled, sRGB)
| Element | Value |
|---|---|
| Pill | #E49C66 |
| Sphere midtone | #CD753A |
| Coin | #D88956 |
| Dot | #C5724A |
| Counter background | #081012 |
| Counter card fill | #162027 |
| Counter border | #865F4D → #A79181 (thin copper) |
| Sphere scene bg | #2E3C47 (top) → #081113 (bottom) |
| Glass interior vs outside (S1) | #50463B vs #1B2125 |

All the accents sit in one hue band (≈ 20–25°), so the copy uses one accent: **#D9773F**.

## Curves
- **Pops:** 0 → 1.08 → 1.0 over 5–7 frames (back-out).
- **Glass:** opacity 0→1 with blur ~12 px → 0 over 5–6 frames.
- **Payoff land:** scale 1.15 → 1, blur 18 → 0, 6–7 frames, power3.out.
- **Counter:** ease-out, with the steps listed above.
- **Zoom-out S3/S4:** power2.inOut.

## Audio (onsets, frames)
1, 6, 14, 16, 19, 56, 61, 66, 78, 89, 91, 93, 99, 105, 108, 113, 131, 137, 142, 145, 149, 157, 162, 167, 172, 180, 184, 192, 203, 216, 218, 222.

Integrated loudness −14.1 LUFS.
