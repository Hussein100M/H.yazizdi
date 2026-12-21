// Deterministic motion: render(t) draws the frame at time t (seconds).
const NS = 'http://www.w3.org/2000/svg';
const $ = id => document.getElementById(id);
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const io = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const oc = x => 1 - Math.pow(1 - x, 3);
const ob = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const P = (t, a, b) => cl((t - a) / (b - a));
const IO = (t, a, b) => io(P(t, a, b));
const OC = (t, a, b) => oc(P(t, a, b));
const OB = (t, a, b) => ob(P(t, a, b));
const lerp = (a, b, k) => a + (b - a) * k;
const ar = n => String(n).replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[d]);
function el(tag, attrs = {}, parent) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
function div(html, style, parent) { const d = document.createElement('div'); if (style) d.style.cssText = style; d.innerHTML = html; if (parent) parent.appendChild(d); return d; }
const pts = Q => Q.map(p => p[0].toFixed(3) + ',' + p[1].toFixed(3)).join(' ');

const G = window.GEO, TL = window.TL, ROOMS = window.ROOMS;
const S = {}; TL.forEach((x, i) => S[i + 1] = x);
const at = (i, f) => S[i].start + S[i].dur * f;
const DUR = TL[TL.length - 1].end; window.DUR = DUR;
const PW = G.plan.w, PH = G.plan.h;

const COL = { wall: '#e8eef8', col: '#e8eef8', open: '#60c3ff', furn: '#7186ab', misc: '#3c4b68' };
const LC = { 'E-SOCKETS': '#ffb703', 'E-SWITCHES': '#fb8500', 'E-LIGHTS': '#ffe66d', 'E-FANS': '#ff6b6b', 'E-AC': '#ffd166', 'E-DATA': '#f4a261', 'E-DB': '#ff4d6d',
  'P-DRAIN': '#34d399', 'P-WATER': '#38bdf8', 'P-FIXTURE': '#a5f3fc', 'P-FLOORDRAIN': '#6ee7b7', 'P-MANHOLE': '#10b981', 'P-AREA': '#5b6b86',
  'T-TAG': '#c084fc', 'AC-INDOOR': '#5eead4', 'AC-OUTDOOR': '#2dd4bf' };
const SW = { wall: 2.3, col: 2.3, open: 1.8, furn: 1.1, misc: 1 };

// ---------- builders ----------
function addGeo(parent, g, cats, opts = {}) {
  const out = {};
  for (const c of cats) {
    if (!g[c]) continue;
    const grp = el('g', { fill: 'none', stroke: opts.color || COL[c], 'stroke-width': (opts.sw || SW[c]), 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, parent);
    out[c] = { g: grp, list: g[c].map(Q => ({ e: el('polyline', { points: pts(Q), 'vector-effect': 'non-scaling-stroke' }, grp), Q })) };
  }
  return out;
}
function addItems(parent, items, opts = {}) {
  return items.map(it => {
    const color = it.t === 'dim' ? '#f472b6' : (LC[it.layer] || '#ffffff');
    const g = el('g', { fill: 'none', stroke: color, 'stroke-width': opts.sw || 1.8, 'stroke-linecap': 'round' }, parent);
    let c = it.c;
    if (it.t === 'circle') { el('circle', { cx: it.c[0], cy: it.c[1], r: it.r, 'vector-effect': 'non-scaling-stroke' }, g); }
    else (it.p || []).forEach(Q => el('polyline', { points: pts(Q), 'vector-effect': 'non-scaling-stroke' }, g));
    if (it.layer === 'P-AREA') g.setAttribute('stroke-dasharray', '6 5');
    if (it.t === 'dim') {
      const Q = it.p[0]; c = [(Q[0][0] + Q[1][0]) / 2, (Q[0][1] + Q[1][1]) / 2];
      if (opts.text !== false) {
        const tx = el('text', { x: it.tc[0], y: it.tc[1], 'font-size': .24, fill: '#fbcfe8', stroke: 'none', 'text-anchor': 'middle', 'dominant-baseline': 'central', 'font-family': 'JetBrains Mono' }, g);
        if (it.o === 'V') tx.setAttribute('transform', `rotate(-90 ${it.tc[0]} ${it.tc[1]})`);
        tx.textContent = it.v.toFixed(2);
      }
    }
    if (!c && it.p) { const a = it.p.flat(); c = [(Math.min(...a.map(p => p[0])) + Math.max(...a.map(p => p[0]))) / 2, (Math.min(...a.map(p => p[1])) + Math.max(...a.map(p => p[1]))) / 2]; }
    return { it, g, c, color };
  });
}
function miniSVG(kind, w, h) {
  const box = kind === 'te' ? [-1.7, -1.3, G.te.w + .2, G.te.h + .2] : [-.3, -.3, PW + .6, PH + .6];
  const s = el('svg', { width: w, height: h, viewBox: box.join(' ') });
  const root = el('g', { transform: kind === 'te' ? 'translate(-1.6 -1.2)' : '' }, s);
  const base = el('g', { transform: kind === 'te' ? 'translate(1.6 1.2)' : '' }, root);
  addGeo(base, G.plan.g, ['misc'], { sw: .8 });
  addGeo(base, G.plan.g, ['wall', 'open'], { sw: 1.2 });
  if (kind !== 'te') { const f = addGeo(base, kind === 'plan' ? G.plan.g : G[kind].g, ['furn'], { sw: .7 }); if (f.furn) f.furn.g.setAttribute('opacity', kind === 'plan' ? .9 : .35); }
  if (kind !== 'plan') { const it = addItems(root, G[kind].items, { sw: 1.3, text: false }); if (kind === 'te') root.querySelectorAll('g').forEach(() => 0); }
  return s;
}

// ---------- main plan ----------
const cam = $('cam');
const L = {};
L.misc = addGeo(el('g', {}, cam), G.plan.g, ['misc']).misc;
L.furnG = el('g', {}, cam); L.furn = addGeo(L.furnG, G.plan.g, ['furn']).furn;
L.rooms = el('g', {}, cam);
L.wall = addGeo(el('g', {}, cam), G.plan.g, ['wall']).wall;
L.open = addGeo(el('g', {}, cam), G.plan.g, ['open']).open;
// scan highlight copy
L.scanG = el('g', { 'clip-path': 'url(#scanclip)', filter: 'url(#glow)' }, cam);
addGeo(L.scanG, G.plan.g, ['furn'], { color: '#93c5fd', sw: 1.2 });
addGeo(L.scanG, G.plan.g, ['wall'], { color: '#38bdf8', sw: 2.8 });
addGeo(L.scanG, G.plan.g, ['open'], { color: '#fbbf24', sw: 2.2 });
L.beam = el('g', {}, cam);
const beamLine = el('line', { x1: 0, y1: -1, x2: 0, y2: PH + 1, stroke: '#7dd3fc', 'stroke-width': 3, 'vector-effect': 'non-scaling-stroke', filter: 'url(#glow)' }, L.beam);
const beamBand = el('rect', { x: 0, y: -1, width: 1.4, height: PH + 2, fill: 'url(#bg1)' }, L.beam);
{ const d = document.querySelector('defs'); const lg = el('linearGradient', { id: 'bg1', x1: 0, x2: 1, y1: 0, y2: 0 }, d); el('stop', { offset: 0, 'stop-color': '#38bdf8', 'stop-opacity': .0 }, lg); el('stop', { offset: 1, 'stop-color': '#38bdf8', 'stop-opacity': .28 }, lg); }
// sheet item layers
L.elG = el('g', {}, cam); L.el = addItems(L.elG, G.el.items);
L.plG = el('g', {}, cam); L.pl = addItems(L.plG, G.pl.items);
L.teG = el('g', { transform: 'translate(-1.6 -1.2)' }, cam);
L.temisc = addGeo(L.teG, G.te.g, ['misc'], { color: '#a78bfa', sw: 1 }).misc;
L.te = addItems(L.teG, G.te.items, { sw: 1.3 });
L.acG = el('g', {}, cam); L.ac = addItems(L.acG, G.ac.items, { sw: 2 });
L.pulse = el('g', { fill: 'none', stroke: '#5eead4', 'stroke-width': 2 }, cam);
L.ac.forEach(a => { a.rings = [0, 1, 2].map(() => el('circle', { cx: a.c[0], cy: a.c[1], r: .1, 'vector-effect': 'non-scaling-stroke' }, L.pulse)); });
L.rays = el('g', {}, cam);

// lengths and stagger orders
function prep(list, order) {
  list.forEach(o => { o.L = o.e.getTotalLength() || .01; o.e.style.strokeDasharray = o.L; });
  const ks = list.map(order); const mn = Math.min(...ks), mx = Math.max(...ks);
  list.forEach((o, i) => o.k = (ks[i] - mn) / (mx - mn || 1));
}
const cen = Q => [Q.reduce((s, p) => s + p[0], 0) / Q.length, Q.reduce((s, p) => s + p[1], 0) / Q.length];
const rad = o => { const c = cen(o.Q); return Math.hypot(c[0] - PW / 2, c[1] - PH / 2); };
prep(L.wall.list, rad); prep(L.open.list, rad); prep(L.misc.list, rad); prep(L.temisc.list, o => cen(o.Q)[0]);
L.furn.list.forEach(o => o.k = 1 - cen(o.Q)[0] / PW);
const orderItems = (arr, f) => { const ks = arr.map(f); const mn = Math.min(...ks), mx = Math.max(...ks); arr.forEach((a, i) => a.k = (ks[i] - mn) / (mx - mn || 1)); };
orderItems(L.el, a => Math.hypot(a.c[0] - PW / 2, a.c[1] - PH / 2));
orderItems(L.pl, a => a.c ? a.c[0] : 0);
orderItems(L.te, a => a.c ? Math.hypot(a.c[0] - 10, a.c[1] - 9) : 0);
L.pl.forEach(a => { if (a.it.t === 'line') a.g.querySelectorAll('polyline').forEach(p => { a.len = p.getTotalLength(); p.style.strokeDasharray = a.len; a.pl = p; }); });
L.te.forEach(a => { if (a.it.t === 'dim') { const p = a.g.querySelector('polyline'); a.len = p.getTotalLength(); p.style.strokeDasharray = a.len; a.pl = p; a.tx = a.g.querySelector('text'); } });

// rooms
const RL = {};
for (const k in ROOMS) {
  const [x, y, w, h] = ROOMS[k];
  const g = el('g', { opacity: 0 }, L.rooms);
  const r = el('rect', { x, y, width: w, height: h, rx: .12, fill: '#38bdf8', 'fill-opacity': .16, stroke: '#38bdf8', 'stroke-width': 2, 'vector-effect': 'non-scaling-stroke' }, g);
  const t = el('text', { x: x + w / 2, y: y + h / 2, 'font-size': .5, 'font-weight': 800, fill: '#e6f6ff', 'text-anchor': 'middle', 'dominant-baseline': 'central', 'font-family': 'Cairo' }, g);
  RL[k] = { g, r, t, c: [x + w / 2, y + h / 2] };
}
RL.bath.t.textContent = 'حمام'; RL.store.t.textContent = 'مخزن';
['living', 'dining', 'bed', 'kitchen'].forEach(k => { RL[k].t.textContent = ''; RL[k].fan = el('g', { transform: `translate(${RL[k].c[0]} ${RL[k].c[1]})` }, RL[k].g); el('circle', { r: .55, fill: 'none', stroke: '#ff6b6b', 'stroke-width': 2.2, 'vector-effect': 'non-scaling-stroke' }, RL[k].fan); for (let i = 0; i < 3; i++) el('path', { d: 'M0 0 L.42 -.12 L.42 .12 Z', fill: '#ff6b6b', transform: `rotate(${i * 120})` }, RL[k].fan); });

// rays
const wallSegs = []; G.plan.g.wall.forEach(Q => { for (let i = 0; i < Q.length - 1; i++) wallSegs.push([Q[i], Q[i + 1]]); });
function ray(p, dx, dy) {
  let best = 1e9;
  for (const [a, b] of wallSegs) {
    const ex = b[0] - a[0], ey = b[1] - a[1], den = dx * ey - dy * ex; if (Math.abs(den) < 1e-9) continue;
    const t = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / den, u = ((a[0] - p[0]) * dy - (a[1] - p[1]) * dx) / den;
    if (t > .03 && u >= 0 && u <= 1 && t < best) best = t;
  }
  return best;
}
function nearest(arr, layer, pt) { let b = null, bd = 1e9; arr.forEach(a => { if (a.it.layer !== layer) return; const d = Math.hypot(a.c[0] - pt[0], a.c[1] - pt[1]); if (d < bd) { bd = d; b = a; } }); return b; }
const TGT = [nearest(L.el, 'E-FANS', RL.dining.c), nearest(L.el, 'E-LIGHTS', RL.bed.c), nearest(L.el, 'E-FANS', [RL.living.c[0] - 2, RL.living.c[1]])];
TGT.forEach(tg => {
  tg.rg = el('g', { opacity: 0 }, L.rays);
  tg.rays = [[1, 0], [-1, 0], [0, 1], [0, -1]].map(([dx, dy]) => {
    const d = ray(tg.c, dx, dy);
    const ln = el('line', { x1: tg.c[0], y1: tg.c[1], x2: tg.c[0], y2: tg.c[1], stroke: '#38bdf8', 'stroke-width': 1.6, 'stroke-dasharray': '5 4', 'vector-effect': 'non-scaling-stroke' }, tg.rg);
    const hit = el('circle', { r: .09, fill: '#38bdf8', cx: tg.c[0] + dx * d, cy: tg.c[1] + dy * d, opacity: 0 }, tg.rg);
    const lx = tg.c[0] + dx * d / 2 + (dy ? .32 : 0), ly = tg.c[1] + dy * d / 2 - (dx ? .22 : 0);
    const tx = el('text', { x: lx, y: ly, 'font-size': .3, fill: '#bae6fd', 'text-anchor': 'middle', 'font-family': 'JetBrains Mono', opacity: 0 }, tg.rg);
    tx.textContent = d.toFixed(2);
    if (d > 9) { ln.style.display = 'none'; hit.style.display = 'none'; tx.style.display = 'none'; }
    return { dx, dy, d: Math.min(d, 9), ln, hit, tx };
  });
  tg.cross = el('g', { stroke: '#7dd3fc', 'stroke-width': 2, 'vector-effect': 'non-scaling-stroke' }, tg.rg);
  el('circle', { cx: tg.c[0], cy: tg.c[1], r: .22, fill: 'none', 'vector-effect': 'non-scaling-stroke' }, tg.cross);
});

// ---------- HTML parts ----------
const over = $('over');
// S1 chips
['كهرباء', 'صرف وتغذية', 'تنفيذي', 'تكييف'].forEach((n, i) => div(n, '', $('s1chips')).className = 'chip on');
const s1chips = [...$('s1chips').children];
// S2 refs
const REFS = [['ref_el', 'كهرباء'], ['ref_pl_zoom', 'صرف وتغذية'], ['ref_det', 'تفاصيل الحمامات'], ['ref_ac', 'تكييف']];
const refEls = REFS.map(([f, n], i) => { const d = div(`<img src="img/${f}.png"><div class="reftag">✓ ${n}</div>`, `right:${(i % 2) * 330}px;top:${Math.floor(i / 2) * 250}px`, $('s2refs')); d.className = 'refthumb'; return d; });
// S3 counters
const CNT = [['5646', 'خط'], ['1695', 'قوس'], ['833', 'رمز (بلوك)'], ['522', 'نص'], ['404', 'بُعد'], ['61', 'طبقة']];
const cntEls = CNT.map(([n, l]) => { const d = div(`<div class="counter mono" style="font-size:60px">0</div><div class="lbl" style="font-size:26px">${l}</div>`, 'opacity:0', $('s3counts')); return { d, n: +n, v: d.firstChild }; });
// S4 questions
const QS = [['أي اللوحات تريد؟', ['كهرباء', 'صرف وتغذية', 'تنفيذي', 'تكييف']], ['ما وظيفة الغرف الفارغة؟', ['الصغيرة: حمام', 'الأخرى: مخزن']], ['أين توضع المراوح؟', ['الصالة', 'غرفة الطعام', 'غرفة النوم', 'المطبخ']]];
const qEls = QS.map(([q, cs]) => { const d = div(`<div class="q">${q}</div>`, 'margin-bottom:26px;opacity:0', $('s4q')); const chips = cs.map(c => { const x = div(c, '', d); x.className = 'chip'; return x; }); return { d, chips }; });
// S5 bullets
const B5 = ['نسخة من مخطط الفرش، والأثاث بالرمادي', 'الرموز من بلوكات المرجع نفسه', 'كل موقع من إحداثيات الجدران'];
const b5 = B5.map((b, i) => div(`<span style="display:inline-block;width:40px;height:40px;border-radius:50%;background:#132544;color:#38bdf8;text-align:center;line-height:40px;font-weight:800;margin-left:16px">${ar(i + 1)}</span>${b}`, 'font-size:30px;font-weight:600;margin-bottom:22px;opacity:0', $('s5b')));
const symPanel = div('', 'margin-top:26px;display:flex;gap:16px;flex-wrap:wrap;opacity:0', $('s5b'));
['E-SOCKETS', 'E-SWITCHES', 'E-LIGHTS', 'E-FANS', 'E-AC', 'E-DB'].forEach(ly => {
  const a = L.el.find(x => x.it.layer === ly); if (!a) return;
  const xs = a.it.p.flat(); const x0 = Math.min(...xs.map(p => p[0])), x1 = Math.max(...xs.map(p => p[0])), y0 = Math.min(...xs.map(p => p[1])), y1 = Math.max(...xs.map(p => p[1]));
  const m = Math.max(x1 - x0, y1 - y0) * .25 + .05;
  const box = div('', 'width:82px;height:82px;border-radius:14px;background:#0f1b33;border:1px solid #2a3a58;display:flex;align-items:center;justify-content:center', symPanel);
  const s = el('svg', { width: 60, height: 60, viewBox: `${x0 - m} ${y0 - m} ${x1 - x0 + 2 * m} ${y1 - y0 + 2 * m}` }); box.appendChild(s);
  a.it.p.forEach(Q => el('polyline', { points: pts(Q), fill: 'none', stroke: LC[ly], 'stroke-width': 2, 'vector-effect': 'non-scaling-stroke' }, s));
});
const symBoxes = [...symPanel.children];
// S6 cards
const C6 = [['٠٢', 'لوحة الكهرباء', ['مقابس ومفاتيح على الجدران', '٥ مراوح في منتصف الغرف', 'إنارة ولوحة توزيع'], '#ffb703'],
  ['٠٣ + ٠٥', 'الصرف والتغذية', ['٤ صفايات و٣ غرف تفتيش', 'مواسير صرف وتغذية', 'تفصيلتان مكبّرتان للحمامات'], '#34d399'],
  ['٠٤', 'اللوحة التنفيذية', ['أبعاد خارجية بأربعة مستويات', 'محاور وأبعاد لكل غرفة', 'جداول الأبواب والنوافذ'], '#f472b6'],
  ['٠٦', 'لوحة التكييف', ['وحدتان ١٫٥ طن للصالة', 'وحدة ١ طن للطعام وأخرى للنوم', 'أماكن الوحدات الخارجية'], '#5eead4']];
const c6 = C6.map(([n, t, bs, c]) => { const d = div(`<div style="font-size:32px;font-weight:800;color:${c}">${n}</div><div class="head" style="font-size:56px;margin:2px 0 22px">${t}</div>` + bs.map(b => `<div style="font-size:28px;color:#c3cfe0;margin-bottom:12px"><span style="color:${c};margin-left:12px">●</span>${b}</div>`).join(''), 'position:absolute;right:120px;top:200px;width:620px;opacity:0', $('s6cards')); return d; });
// S7 rows
const R7 = [['رموز الكهرباء على الجدران', 46], ['المراوح في منتصف الغرف', 5], ['مقبس ومفتاح لكل مكيف', 4], ['الصفايات الأرضية', 4], ['نهايات مواسير الصرف', 7], ['نصوص الأبعاد', 165], ['سلاسل الأبعاد', 165], ['تغطية المحاور', 27]];
const r7 = R7.map(([n, v]) => { const d = div(`<span>${n}</span><span style="display:flex;align-items:center;gap:14px"><span class="mono" style="color:#94a3b8">${v}</span><span class="tick">✓</span></span>`, 'opacity:0', $('s7rows')); d.className = 'row'; return d; });
const KINDS = [['el', 'كهرباء'], ['pl', 'صرف وتغذية'], ['te', 'تنفيذي'], ['ac', 'تكييف']];
const m7 = KINDS.map(([k, n], i) => { const d = div(`<div class="t">${n}</div>`, `left:${180 + i * 400}px;top:330px;width:360px;height:300px;opacity:0`, $('s7minis')); d.className = 'minicard'; d.insertBefore(miniSVG(k, 360, 300), d.firstChild); return d; });
// S8
const cv = $('acadcanvas');
const fur = div('', 'position:absolute;left:40px;top:40px;width:330px;height:270px;border:1px solid #3a4150;opacity:.95', cv); fur.appendChild(miniSVG('plan', 330, 270));
div('مخطط الفرش', 'position:absolute;left:40px;top:316px;width:330px;text-align:center;font-size:19px;color:#8b95a8', cv);
const refBox = div('', 'position:absolute;right:30px;top:40px;width:250px;height:420px;border:1px dashed #3a4150;border-radius:8px', cv);
div('المراجع', 'position:absolute;right:30px;top:466px;width:250px;text-align:center;font-size:19px;color:#8b95a8', cv);
REFS.forEach(([f], i) => { const d = div(`<img src="img/${f}.png" style="width:100%;height:100%;object-fit:contain;filter:invert(1) hue-rotate(180deg) brightness(.8)">`, `position:absolute;left:12px;top:${12 + i * 100}px;width:226px;height:90px`, refBox); });
const AK = [['el', '02'], ['pl', '03'], ['te', '04'], ['pl', '05'], ['ac', '06']];
const m8 = AK.map(([k, n], i) => { const d = div(`<div class="mono" style="position:absolute;bottom:2px;left:6px;font-size:15px;color:#9aa6ba">${n}</div>`, `position:absolute;left:${400 + (i % 3) * 270}px;top:${40 + Math.floor(i / 3) * 250}px;width:250px;height:220px;border:1px solid #4b5568;background:#161b25;opacity:0`, cv); d.insertBefore(miniSVG(k, 250, 205), d.firstChild); return d; });
const cmd = $('acadcmd');
const dlg = $('acaddlg'); ['alkhor_2_sheets/', 'README.md', 'all.scr'].forEach((f, i) => div(f, 'padding:8px 12px;border-radius:6px', $('dlgrows')));
const dlgRows = [...$('dlgrows').children];
const cursor = $('cursor');
// S9
const g9 = KINDS.map(([k, n], i) => { const d = div(`<div class="t">${n}</div>`, `left:${105 + i * 435}px;top:290px;width:405px;height:440px;opacity:0`, $('s9grid')); d.className = 'minicard'; d.insertBefore(miniSVG(k, 405, 400), d.firstChild); return d; });
// tracker
const STEPS = ['تجهيز الملف', 'القراءة', 'الأسئلة', 'بناء اللوحات', 'المراجعة', 'التثبيت'];
const TW = 1740;
const stepEls = STEPS.map((s, i) => { const d = div(`<span class="dot mono">${i + 1}</span><span>${s}</span>`, `right:${i * TW / 5}px`, $('tracker')); d.className = 'step'; return d; });

// captions
const CAPS = []; TL.forEach((s, i) => {
  const parts = [];
  s.cap.match(/[^.؟!]+[.؟!]?/g).map(x => x.trim()).filter(Boolean).forEach(sen => {
    if (sen.length <= 62) { parts.push(sen); return; }
    const bits = sen.split(/(?<=،)\s*/); let cur = '';
    bits.forEach(b => { if (cur && (cur + ' ' + b).length > 58) { parts.push(cur); cur = b; } else cur = cur ? cur + ' ' + b : b; });
    if (cur) parts.push(cur);
  });
  const tot = parts.reduce((a, p) => a + p.length, 0); let acc = 0;
  parts.forEach(p => { const a = s.start + s.dur * acc / tot; acc += p.length; CAPS.push({ a: a - .15, b: s.start + s.dur * acc / tot, txt: p, last: false, se: s.end }); });
  CAPS[CAPS.length - 1].last = true;
});

// ---------- camera ----------
// key: [t, fx, fy, s, sx, sy]
const C0 = [PW / 2, PH / 2];
const K = [
  [0, C0[0], C0[1], 50, 960, 540], [S[1].start + 7.2, C0[0], C0[1], 50, 960, 540], [S[1].start + 9.4, C0[0], C0[1], 46, 600, 560],
  [S[2].start - .3, C0[0], C0[1], 46, 600, 560], [S[2].start + 1.4, C0[0], C0[1], 38, 560, 552],
  [S[4].start - .2, C0[0], C0[1], 38, 560, 552], [S[4].start + 1.2, C0[0], C0[1], 45, 600, 548],
  [S[5].start - .2, C0[0], C0[1], 45, 600, 548], [S[5].start + 1.2, C0[0], C0[1], 52, 650, 545],
  [79.6, C0[0], C0[1], 52, 650, 545], [80.9, 12.4, 3.6, 120, 650, 520], [83.2, 12.4, 3.6, 120, 650, 520], [84.4, 9.3, 7.8, 40, 650, 530],
  [88.2, 9.3, 7.8, 40, 650, 530], [89.2, C0[0], C0[1], 52, 650, 545],
  [S[7].start + .2, C0[0], C0[1], 52, 650, 545], [S[7].start + 1.4, C0[0], C0[1], 42, 560, 550],
  [999, C0[0], C0[1], 42, 560, 550]];
function camAt(t) {
  let i = 0; while (i < K.length - 2 && K[i + 1][0] <= t) i++;
  const a = K[i], b = K[i + 1]; const k = io(P(t, a[0], b[0]));
  // interpolate scale geometrically for a smooth zoom
  const s = Math.exp(lerp(Math.log(a[3]), Math.log(b[3]), k));
  return [lerp(a[1], b[1], k), lerp(a[2], b[2], k), s, lerp(a[4], b[4], k), lerp(a[5], b[5], k)];
}

// ---------- render ----------
function sceneVis(i, t, fi = .7, fo = .6) {
  const a = S[i].start - (i === 1 ? 0 : .25), b = S[i].end + .25;
  return Math.min(OC(t, a, a + fi), 1 - IO(t, b - fo, b));
}
function drawList(list, t, a, b, spread = .7) {
  const span = b - a; for (const o of list) { const p = P(t, a + o.k * spread * span, a + (o.k * spread + (1 - spread)) * span); o.e.style.strokeDashoffset = o.L * (1 - io(p)); }
}
function pop(a, k) { const s = Math.max(ob(k), 0.0001); a.g.setAttribute('transform', `translate(${a.c[0]} ${a.c[1]}) scale(${s}) translate(${-a.c[0]} ${-a.c[1]})`); a.g.style.opacity = cl(k * 3); }

function render(t) {
  // background drift
  $('grid').style.transform = `translate(${-(t * 6) % 120}px, ${-(t * 3) % 120}px)`;
  // camera
  const [fx, fy, s, sx, sy] = camAt(t);
  cam.setAttribute('transform', `translate(${sx - fx * s} ${sy - fy * s}) scale(${s})`);
  const planVis = 1 - IO(t, S[7].start + 9.6, S[7].start + 11);
  $('plan').style.opacity = planVis;

  // plan build-up (S1)
  drawList(L.wall.list, t, 1.0, 6.6); drawList(L.open.list, t, 3.6, 7.4); drawList(L.misc.list, t, 4.6, 8.4);
  L.misc.g.parentNode.style.opacity = .55;
  // furniture
  let furnOp = 0; L.furn.list.forEach(o => { o.e.style.opacity = OC(t, 6.2 + o.k * 2.2, 7.2 + o.k * 2.2); });
  furnOp = 1;
  furnOp = lerp(furnOp, .32, IO(t, at(5, .05), at(5, .3)));      // copy is grayed
  furnOp = lerp(furnOp, 0, IO(t, 83.6, 84.4)); furnOp = lerp(furnOp, .32, IO(t, 88.0, 88.8));
  L.furnG.style.opacity = furnOp;

  // scan (S3)
  const sp = IO(t, S[3].start + .6, S[3].start + 6.8); const sx0 = PW + .5 - sp * (PW + 1.5);
  $('scanrect').setAttribute('x', sx0); $('scanrect').setAttribute('width', PW + 2 - sx0 + 1);
  L.scanG.style.opacity = (t > S[3].start + .5) ? 1 - IO(t, S[3].end - 2.5, S[3].end - .5) : 0;
  L.beam.setAttribute('transform', `translate(${sx0} 0)`); beamBand.setAttribute('x', 0);
  L.beam.style.opacity = Math.min(OC(t, S[3].start + .4, S[3].start + .8), 1 - IO(t, S[3].start + 6.6, S[3].start + 7.2));

  // rooms (S4)
  const rq = (k, a) => Math.min(OC(t, a, a + .5), 1 - IO(t, S[4].end - .6, S[4].end + .2));
  for (const k in RL) RL[k].g.style.opacity = 0;
  RL.bath.g.style.opacity = rq('bath', at(4, .6)); RL.store.g.style.opacity = rq('store', at(4, .68));
  ['living', 'dining', 'bed', 'kitchen'].forEach((k, i) => { const v = rq(k, at(4, .8 + i * .045)); RL[k].g.style.opacity = v; RL[k].fan.setAttribute('transform', `translate(${RL[k].c[0]} ${RL[k].c[1]}) rotate(${t * 140}) scale(${ob(P(t, at(4, .8 + i * .045), at(4, .8 + i * .045) + .6)) || .001})`); });

  // rays + electrical symbols (S5 -> S6)
  const r0 = at(5, .6);
  TGT.forEach((tg, j) => {
    const a = r0 + j * 1.5;
    tg.rg.style.opacity = Math.min(OC(t, a, a + .3), 1 - IO(t, a + 1.6, a + 2.2));
    tg.rays.forEach(r => {
      const k = OC(t, a + .1, a + .7);
      r.ln.setAttribute('x2', tg.c[0] + r.dx * r.d * k); r.ln.setAttribute('y2', tg.c[1] + r.dy * r.d * k);
      r.hit.setAttribute('opacity', P(t, a + .65, a + .75)); r.tx.setAttribute('opacity', OC(t, a + .7, a + 1));
    });
  });
  const elEnd = S[6].start + 1.8;
  L.el.forEach(a => {
    const ti = TGT.indexOf(a); let k;
    if (ti >= 0) k = P(t, r0 + ti * 1.5 + 1.0, r0 + ti * 1.5 + 1.6);
    else { const st = lerp(r0 + 4.6, elEnd - .5, a.k); k = P(t, st, st + .5); }
    pop(a, k);
  });
  const elFade = 1 - IO(t, 78.9, 79.5) + IO(t, S[7].start + .4, S[7].start + 1.2) * .9;
  L.elG.style.opacity = cl(elFade);

  // plumbing
  const plOn = Math.min(OC(t, 79.0, 79.4), 1 - IO(t, 83.6, 84.2)) + IO(t, S[7].start + .4, S[7].start + 1.2) * .9;
  L.plG.style.opacity = cl(plOn);
  L.pl.forEach(a => {
    if (a.pl) { const st = lerp(79.3, 81.0, a.k); a.pl.style.strokeDashoffset = a.len * (1 - io(P(t, st, st + .7))); }
    else pop(a, P(t, lerp(79.6, 81.2, a.k), lerp(79.6, 81.2, a.k) + .5));
  });
  // executive
  L.teG.style.opacity = Math.min(OC(t, 84.0, 84.4), 1 - IO(t, 88.0, 88.6));
  drawList(L.temisc.list, t, 84.2, 85.6);
  L.te.forEach(a => {
    if (a.pl) { const st = lerp(84.3, 86.6, a.k); const k = io(P(t, st, st + .6)); a.pl.style.strokeDashoffset = a.len * (1 - k); if (a.tx) a.tx.style.opacity = P(t, st + .4, st + .8); }
    else pop(a, P(t, lerp(85.4, 87.2, a.k), lerp(85.4, 87.2, a.k) + .5));
  });
  // AC
  const acOn = OC(t, 88.4, 88.8) - IO(t, S[7].start + .2, S[7].start + .6) * .1;
  L.acG.style.opacity = cl(acOn); L.pulse.style.opacity = Math.min(OC(t, 89.2, 89.6), 1 - IO(t, S[6].end - .3, S[6].end + .3));
  L.ac.forEach((a, i) => { pop(a, P(t, 88.6 + i * .25, 89.2 + i * .25)); a.rings.forEach((r, j) => { const ph = ((t - 89 - j * .6 - i * .2) / 1.8) % 1; const q = ph < 0 ? 0 : ph; r.setAttribute('r', .2 + q * 1.4); r.setAttribute('opacity', (1 - q) * .8); }); });
  if (t > S[7].start + .6) L.ac.forEach(a => a.g.style.opacity = .9);

  // review sweep: items turn green as the line passes
  const rv = P(t, S[7].start + 1.5, S[7].start + 9.0);
  const gx = PW + .5 - rv * (PW + 1);
  if (t > S[7].start) [...L.el, ...L.pl, ...L.ac].forEach(a => a.g.setAttribute('stroke', (rv > 0 && a.c && a.c[0] > gx) ? '#4ade80' : a.color));
  else [...L.el, ...L.pl, ...L.ac].forEach(a => a.g.setAttribute('stroke', a.color));

  // ---- scenes ----
  for (let i = 1; i <= 9; i++) $('sc' + i).style.opacity = sceneVis(i, t);
  // S1
  const t1 = $('s1t'); const v1 = OC(t, S[1].start + 7.8, S[1].start + 9.6);
  t1.style.opacity = v1; t1.style.transform = `translateX(${(1 - v1) * -60}px)`;
  s1chips.forEach((c, i) => { const k = OB(t, S[1].start + 10.6 + i * .35, S[1].start + 11.2 + i * .35); c.style.opacity = cl(k); c.style.transform = `translateY(${(1 - k) * 20}px)`; });
  $('s1s').style.opacity = OC(t, S[1].start + 9, S[1].start + 10);
  // S2
  const f2 = OC(t, S[2].start - .2, S[2].start + 1.2); $('s2frame').style.opacity = f2; $('s2frame').style.transform = `scale(${.96 + .04 * f2})`;
  refEls.forEach((r, i) => { const k = OC(t, at(2, .45) + i * .3, at(2, .45) + i * .3 + .7); r.style.opacity = k; r.style.transform = `translateX(${(1 - k) * 80}px)`; });
  const sv = OB(t, at(2, .86), at(2, .86) + .6); $('s2save').style.opacity = cl(sv); $('s2save').style.transform = `scale(${.8 + .2 * sv})`;
  // S2 refs live on into S3 (tags appear)
  $('sc2').style.opacity = Math.min(OC(t, S[2].start - .25, S[2].start + .45), 1 - IO(t, S[3].end - .35, S[3].end + .25));
  const h2 = 1 - IO(t, S[2].end - .6, S[2].end); $('s2h').style.opacity = h2; $('s2save').style.opacity = Math.min(cl(sv), h2);
  const k3 = IO(t, S[3].start - .2, S[3].start + .9); $('s2refs').style.transform = `translateY(${k3 * 250}px) scale(${1 - .45 * k3})`;
  refEls.forEach((r, i) => { r.lastChild.style.opacity = OC(t, at(3, .55) + i * .45, at(3, .55) + i * .45 + .4); });
  // S3
  cntEls.forEach((c, i) => { const a = S[3].start + .8 + i * .3; const k = OC(t, a, a + .5); c.d.style.opacity = k; c.d.style.transform = `translateY(${(1 - k) * 20}px)`; c.v.textContent = Math.round(c.n * OC(t, a, a + 4.5)); });
  // S4
  qEls.forEach((q, i) => { const a = [at(4, .05), at(4, .45), at(4, .74)][i]; const k = OC(t, a, a + .6); q.d.style.opacity = k; q.d.style.transform = `translateY(${(1 - k) * 24}px)`; });
  qEls[0].chips.forEach((c, j) => c.classList.toggle('on', t > at(4, .5) + j * .35));
  qEls[1].chips.forEach((c, j) => c.classList.toggle('on', t > at(4, .6) + j * .5));
  qEls[2].chips.forEach((c, j) => c.classList.toggle('on', t > at(4, .8) + j * .045 * S[4].dur));
  const c4 = OC(t, S[4].start - .1, S[4].start + .8); $('s4card').style.transform = `translateX(${(1 - c4) * 80}px)`;
  // S5
  b5.forEach((b, i) => { const a = [at(5, .02), at(5, .38), at(5, .6)][i]; const k = OC(t, a, a + .6); b.style.opacity = k; b.style.transform = `translateX(${(1 - k) * 40}px)`; });
  const sp5 = OC(t, at(5, .42), at(5, .42) + .6); symPanel.style.opacity = sp5;
  symBoxes.forEach((b, i) => { const k = OB(t, at(5, .42) + i * .15, at(5, .42) + i * .15 + .5); b.style.transform = `scale(${cl(k, 0, 2)})`; });
  // S6 cards
  const w6 = [[S[6].start - .2, 79.1], [79.1, 84.1], [84.1, 88.2], [88.2, S[6].end + .4]];
  c6.forEach((c, i) => { const [a, b] = w6[i]; const k = Math.min(OC(t, a, a + .6), 1 - IO(t, b - .4, b)); c.style.opacity = k; c.style.transform = `translateX(${(1 - OC(t, a, a + .6)) * 60 - IO(t, b - .4, b) * 60}px)`; });
  // S7
  const c7 = Math.min(OC(t, S[7].start, S[7].start + .8), 1 - IO(t, at(7, .6), at(7, .6) + .6)); $('s7card').style.opacity = c7; $('s7card').style.transform = `translateX(${(1 - OC(t, S[7].start, S[7].start + .8)) * 80 + IO(t, at(7, .6), at(7, .6) + .6) * 80}px)`;
  $('s7n').textContent = Math.round(1152 * IO(t, S[7].start + 1.5, S[7].start + 9));
  r7.forEach((r, i) => { const a = S[7].start + 1.5 + i * .8; const k = OC(t, a, a + .4); r.style.opacity = k; r.style.transform = `translateX(${(1 - k) * 30}px)`; });
  const z7 = OB(t, S[7].start + 9.1, S[7].start + 9.7); $('s7z').style.opacity = cl(z7); $('s7z').style.transform = `scale(${.6 + .4 * z7})`;
  const fl = IO(t, at(7, .8), at(7, .8) + 1.2);
  m7.forEach((m, i) => {
    const a = at(7, .62) + i * .2; const k = OC(t, a, a + .6);
    m.style.opacity = Math.min(k, 1 - fl);
    const dx = (960 - (180 + i * 400 + 180)) * fl, dy = (330 + 110 - 480) * fl;
    m.style.transform = `translate(${dx}px, ${(1 - k) * 40 - dy}px) scale(${1 - .75 * fl})`;
  });
  const fi7 = OB(t, at(7, .8) + .9, at(7, .8) + 1.6); $('s7file').style.opacity = cl(fi7); $('s7file').style.transform = `scale(${.5 + .5 * fi7})`;
  // S8
  const ac = OC(t, S[8].start - .1, S[8].start + 1); $('acad').style.transform = `translateY(${(1 - ac) * 60}px) scale(${.96 + .04 * ac})`;
  const typeA = at(8, .2), typeB = typeA + 1.3, enter = typeB + .3;
  const lines = ['Command:', 'Command:'];
  const typed = 'SCRIPT'.slice(0, Math.floor(6 * P(t, typeA, typeB) + .0001));
  const blink = (Math.floor(t * 2) % 2) ? '' : '▍';
  const dOpen = enter + .3, dClick = dOpen + 1.9, dClose = dClick + .5;
  const prints = [0, 1, 2, 3, 4].map(i => dClose + .8 + i * 1.15);
  if (t < enter) lines.push('Command: <span style="color:#f1f5fb">' + typed + '</span>' + blink);
  else {
    lines.push('Command: <span style="color:#f1f5fb">SCRIPT</span>');
    if (t > dClose) lines.push('Enter script file name: <span style="color:#7dd3fc">all.scr</span>');
    prints.forEach((p, i) => { if (t > p) lines.push(`<span style="color:#4ade80">SHEET DONE - missing items: 0</span>  <span style="color:#64748b">(${AK[i][1]})</span>`); });
    if (t > prints[4] + .6) lines.push('Command: ' + blink);
  }
  cmd.innerHTML = lines.slice(-5).join('<br>');
  const dv = Math.min(OB(t, dOpen, dOpen + .4), 1 - IO(t, dClose - .2, dClose));
  dlg.style.opacity = cl(dv); dlg.style.transform = `scale(${.9 + .1 * cl(dv)})`;
  dlgRows.forEach((r, i) => { r.style.background = (i === 2 && t > dOpen + 1.2) ? (t > dClick ? '#2563eb' : 'rgba(37,99,235,.35)') : 'transparent'; r.style.color = (i === 2 && t > dClick) ? '#fff' : ''; });
  const cp = IO(t, dOpen + .3, dOpen + 1.3);
  const cx = lerp(1300, 560, cp), cy = lerp(620, 170 + 44 + 14 + 2 * 42 + 20, cp);
  cursor.style.transform = `translate(${cx}px, ${cy}px) scale(${t > dClick && t < dClick + .15 ? .85 : 1})`;
  cursor.style.opacity = Math.min(OC(t, dOpen, dOpen + .3), 1 - IO(t, dClose, dClose + .3));
  m8.forEach((m, i) => { const k = OB(t, prints[i] - .3, prints[i] + .3); m.style.opacity = cl(k * 2); m.style.transform = `scale(${.85 + .15 * cl(k, 0, 1.2)})`; });
  const sv8 = Math.min(OB(t, at(8, .86), at(8, .86) + .6), 1 - IO(t, S[8].end - .7, S[8].end - .2)); $('s8save').style.opacity = cl(sv8); $('s8save').style.transform = `translateX(-50%) scale(${.8 + .2 * sv8})`;
  // S9
  const fp = IO(t, S[9].start + .4, at(9, .42));
  const fxp = lerp(250, 1260, fp), fyp = lerp(420, 390, fp) - Math.sin(fp * Math.PI) * 160;
  $('s9file').style.transform = `translate(${fxp}px, ${fyp}px) scale(${1 - .45 * IO(t, at(9, .36), at(9, .44))})`;
  $('s9file').style.opacity = 1 - IO(t, at(9, .4), at(9, .45));
  const ring = $('s9ring'); const pul = P(t, at(9, .42), at(9, .55)); ring.style.boxShadow = `0 0 0 ${pul * 40}px rgba(56,189,248,${.35 * (1 - pul)}), 0 0 60px rgba(56,189,248,.35)`;
  ring.firstElementChild.style.transform = `rotate(${t * 40}deg)`;
  $('s9r2').style.opacity = OC(t, at(9, .3), at(9, .4));
  $('s9agent').style.opacity = OC(t, S[9].start, S[9].start + .6);
  const sw9 = IO(t, at(9, .55), at(9, .55) + .8);
  $('s9a').style.opacity = 1 - sw9; $('s9b').style.opacity = sw9;
  g9.forEach((g, i) => { const a = at(9, .58) + i * .2; const k = OC(t, a, a + .7); g.style.opacity = k; g.style.transform = `translateY(${(1 - k) * 50}px)`; });
  // final fade
  $('stage').style.filter = `brightness(${1 - IO(t, DUR - 1.2, DUR)})`;

  // tracker
  const tv = Math.min(OC(t, S[2].start - .2, S[2].start + .8), 1 - IO(t, S[9].start + 6, S[9].start + 6.8));
  $('tracker').style.opacity = tv;
  const keyIdx = [[S[2].start, 0], [S[3].start, 1], [S[4].start, 2], [S[5].start, 3], [S[7].start, 4], [S[8].start, 5], [S[9].start, 6]];
  let pos = 0, act = -1; keyIdx.forEach(([a, k], j) => { const e = IO(t, a - .2, a + .8); if (t > a - .2) { act = Math.min(k, 5); } if (j > 0) pos += e * (Math.min(k, 5) - Math.min(keyIdx[j - 1][1], 5)); });
  $('trackfill').style.width = (pos * TW / 5) + 'px';
  stepEls.forEach((s, i) => {
    const on = i === act && t < S[9].start, done = i < act || t >= S[9].start;
    s.style.color = on ? '#e6f6ff' : done ? '#7dd3fc' : '#5d6f8c';
    const d = s.firstChild; d.style.borderColor = on || done ? '#38bdf8' : '#34445f'; d.style.background = on ? '#38bdf8' : done ? '#0e2a44' : '#0b1426'; d.style.color = on ? '#05101f' : '';
    d.textContent = done ? '✓' : String(i + 1);
  });

  // captions
  const cap = $('cap'); let cur = null;
  for (const c of CAPS) if (t >= c.a && t < (c.last ? c.se - .35 : c.b)) cur = c;
  if (cur) { const k = OC(t, cur.a, cur.a + .35); cap.textContent = cur.txt; cap.style.opacity = Math.min(k, cur.last ? 1 - IO(t, cur.se - .7, cur.se - .35) : 1); cap.style.transform = `translateX(-50%) translateY(${(1 - k) * 12}px)`; }
  else cap.style.opacity = 0;
}
window.render = render;
render(0);
