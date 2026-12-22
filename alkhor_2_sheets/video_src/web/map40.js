// 40-second cut: new time -> old time, piecewise linear; own captions.
const T4 = window.TL40, D40 = 40.0; window.DUR = D40;
const W = T4.map((s, i) => [i ? s.start - .25 : 0, i < T4.length - 1 ? T4[i + 1].start - .25 : D40]);
// old-time segments per new scene, with the share of the scene each takes
const SEG = [
  [[0.6, 14.0, 1]],
  [[17.6, 29.6, 1]],
  [[31.2, 40.5, .45], [47.0, 58.5, .55]],
  [[74.5, 91.4, 1]],
  [[93.0, 101.6, .62], [102.6, 107.4, .38]],
  [[112.6, 124.8, .56], [134.6, 142.76, .44]]];
function oldT(t) {
  let i = W.findIndex(w => t < w[1]); if (i < 0) i = W.length - 1;
  const [a, b] = W[i]; let f = Math.min(1, Math.max(0, (t - a) / (b - a)));
  for (const [x, y, sh] of SEG[i]) { if (f <= sh + 1e-9) return x + (y - x) * (f / sh); f -= sh; }
  const l = SEG[i][SEG[i].length - 1]; return l[1];
}
const render0 = window.render;
window.render = function (t) {
  render0(oldT(t));
  const cap = document.getElementById('cap'); let cur = null;
  for (const s of T4) if (t >= s.start - .1 && t < s.start + s.dur + .55) cur = s;
  if (cur) {
    const k = Math.min(1, Math.max(0, (t - cur.start + .1) / .3)), e = 1 - Math.pow(1 - k, 3);
    const out = Math.min(1, Math.max(0, (cur.start + cur.dur + .55 - t) / .25));
    cap.textContent = cur.cap; cap.style.opacity = Math.min(e, out);
    cap.style.transform = `translateX(-50%) translateY(${(1 - e) * 14}px) scale(${.96 + .04 * e})`;
    cap.style.fontSize = '42px';
  } else cap.style.opacity = 0;
};
