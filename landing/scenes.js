/* Two animated dot scenes:
   HeroScene: requests stream from your product to a rented model, then move to your own.
   FlowScene: 720 logged requests, shown as dots, travel through pord's five steps. */
(function () {
  const DPR = Math.min(window.devicePixelRatio || 1, 2);
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const RGB = { bone: '245,241,234', hz: '255,90,31', soft: '255,190,153', dim: '245,241,234' };
  const rand = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

  function fit(c) {
    const r = c.getBoundingClientRect();
    const w = Math.max(10, Math.round(r.width)), h = Math.max(10, Math.round(r.height));
    c.width = w * DPR; c.height = h * DPR;
    const g = c.getContext('2d'); g.setTransform(DPR, 0, 0, DPR, 0, 0);
    return { w, h, g };
  }
  // Sample n points from a drawing: black = base, pure red = accent.
  function sample(w, h, n, draw) {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    const g = c.getContext('2d', { willReadFrequently: true });
    draw(g);
    const d = g.getImageData(0, 0, w, h).data, all = [];
    for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) {
      const i = (y * w + x) * 4;
      if (d[i + 3] > 100) all.push([x, y, d[i] > 160 && d[i + 1] < 90]);
    }
    const out = [];
    for (let k = 0; k < n && all.length; k++) {
      const p = all[(Math.random() * all.length) | 0];
      out.push({ x: p[0] + Math.random() * 2, y: p[1] + Math.random() * 2, a: p[2], z: Math.random(), s: Math.random() * 6.28 });
    }
    return out;
  }
  function cloudPath(g, cx, cy, r) {
    g.beginPath();
    [[-1.05, .25, .72], [-.2, -.35, 1], [.85, -.05, .8], [1.5, .38, .5], [-1.7, .5, .45]].forEach(([x, y, k]) => {
      g.moveTo(cx + x * r + k * r, cy + y * r); g.arc(cx + x * r, cy + y * r, k * r, 0, 6.283);
    });
    g.rect(cx - 1.85 * r, cy + .2 * r, 3.55 * r, .75 * r);
  }
  function chipPath(g, cx, cy, b, core) {
    g.fillStyle = '#000';
    g.fillRect(cx - b / 2, cy - b / 2, b, b);
    g.clearRect(cx - b / 2 + b * .1, cy - b / 2 + b * .1, b * .8, b * .8);
    const pin = b * .07, len = b * .2;
    for (let i = 0; i < 4; i++) {
      const o = -b / 2 + b * (i + .5) / 4 - pin / 2;
      g.fillRect(cx + o, cy - b / 2 - len, pin, len); g.fillRect(cx + o, cy + b / 2, pin, len);
      g.fillRect(cx - b / 2 - len, cy + o, len, pin); g.fillRect(cx + b / 2, cy + o, len, pin);
    }
    if (core) { g.fillStyle = '#f00'; g.fillRect(cx - b * .25, cy - b * .25, b * .5, b * .5); }
  }
  function loop(self) {
    const io = new IntersectionObserver((e) => { self.visible = e[0].isIntersecting; if (self.visible) run(); });
    io.observe(self.c);
    function run() {
      if (self.raf) return;
      const tick = (t) => { self.raf = null; self.frame(t / 1000); if (self.visible && !reduce) self.raf = requestAnimationFrame(tick); };
      self.raf = requestAnimationFrame(tick);
    }
    const ro = new ResizeObserver(() => { self.layout(); run(); });
    ro.observe(self.c);
  }

  /* ---------------- Hero ---------------- */
  class HeroScene {
    constructor(canvas, ui) {
      this.c = canvas; this.ui = ui; this.req = []; this.sh = 0; this.last = 0; this.acc = 0;
      this.mx = this.my = -9999;
      const host = canvas.closest('section') || canvas.parentElement;
      host.addEventListener('pointermove', (e) => { const r = canvas.getBoundingClientRect(); this.mx = e.clientX - r.left; this.my = e.clientY - r.top; });
      host.addEventListener('pointerleave', () => { this.mx = this.my = -9999; });
      loop(this);
    }
    layout() {
      const { w, h, g } = fit(this.c); this.w = w; this.h = h; this.g = g;
      const narrow = w < 560, s = Math.min(w, h);
      // Three shapes of the same visual size (about 0.24 of the short side).
      const U = s * (narrow ? .27 : .24);
      this.src = { x: w * (narrow ? .17 : .16), y: h * .5 };
      this.cloud = { x: w * .72, y: h * .24 };
      this.chip = { x: w * .72, y: h * .74 };
      const cr = U / 3.4, cb = U / 1.45, sb = U * .82;
      const k = narrow ? .6 : 1;
      this.cloudPts = sample(w, h, 2000 * k, (q) => { q.fillStyle = '#000'; cloudPath(q, this.cloud.x, this.cloud.y, cr); q.fill(); });
      this.chipPts = sample(w, h, 1700 * k, (q) => chipPath(q, this.chip.x, this.chip.y, cb, true));
      this.srcPts = sample(w, h, 1300 * k, (q) => {
        // an app window: frame, title bar, three lines of content
        q.fillStyle = '#000'; const x = this.src.x - sb / 2, y = this.src.y - sb * .4, W = sb, H = sb * .8;
        q.fillRect(x, y, W, H); q.clearRect(x + W * .06, y + H * .2, W * .88, H * .74);
        for (let i = 0; i < 3; i++) q.fillRect(x + W * .16, y + H * (.36 + i * .17), W * (.62 - i * .14), H * .07);
      });
      this.amb = Array.from({ length: narrow ? 90 : 170 }, () => ({ x: Math.random() * w, y: Math.random() * h, z: Math.random() * .6, s: Math.random() * 6.28, a: false, amb: true }));
      for (const set of [this.cloudPts, this.chipPts, this.srcPts, this.amb]) for (const p of set) {
        p.tx = p.x; p.ty = p.y; p.vx = p.vy = 0;
        if (!reduce) { p.x = Math.random() * w; p.y = Math.random() * h; }
      }
      this.endCloud = { x: this.cloud.x - cr * 1.9, y: this.cloud.y + cr * .55 };
      this.endChip = { x: this.chip.x - cb * .72, y: this.chip.y };
      this.startPt = { x: this.src.x + sb * .56, y: this.src.y };
      const pct = (p) => [(p.x / w * 100).toFixed(2) + '%', (p.y / h * 100).toFixed(2) + '%'];
      const place = (el, p, dy) => { const [l, t] = pct({ x: p.x, y: p.y + dy }); el.style.left = l; el.style.top = t; };
      place(this.ui.src, this.src, sb * .4 + 16);
      place(this.ui.cloud, this.cloud, cr * 1.05 + 14);
      place(this.ui.chip, this.chip, cb * .5 + cb * .2 + 16);
    }
    target(t) {
      const u = t % 18;
      if (u < 4) return 0;
      if (u < 6.5) return .05;
      if (u < 9) return .25;
      if (u < 11.5) return .5;
      if (u < 17) return .82;
      return 0;
    }
    frame(t) {
      const g = this.g, w = this.w, h = this.h; if (!g) return;
      const dt = Math.min(.05, t - (this.last || t)); this.last = t;
      const goal = reduce ? .82 : this.target(t);
      this.sh += (goal - this.sh) * (goal < this.sh - .3 ? .2 : .035);
      g.clearRect(0, 0, w, h);
      const R = 80, mx = this.mx, my = this.my;
      const draw = (pts, alpha, col, acol) => {
        for (const p of pts) {
          // spring to a wobbling home, pushed away by the pointer (same feel as the closing chip)
          const wob = p.amb ? 10 : 1.4 * p.z;
          const tx = p.tx + Math.sin(t * (p.amb ? .25 : .9) + p.s + p.ty * .015) * wob, ty = p.ty + Math.cos(t * (p.amb ? .2 : .7) + p.s + p.tx * .015) * wob;
          let ax = (tx - p.x) * .045, ay = (ty - p.y) * .045;
          const dx = p.x - mx, dy = p.y - my, q = dx * dx + dy * dy;
          if (q < R * R && q > .01) { const d = Math.sqrt(q), f = (1 - d / R) * 5; ax += dx / d * f; ay += dy / d * f; }
          p.vx = (p.vx + ax) * .8; p.vy = (p.vy + ay) * .8; p.x += p.vx; p.y += p.vy;
          g.fillStyle = `rgba(${p.a ? acol : col},${(alpha * (.35 + .65 * p.z)).toFixed(3)})`;
          const sz = .7 + p.z * 1.15; g.fillRect(p.x, p.y, sz, sz);
        }
      };
      draw(this.amb, .22, RGB.bone, RGB.bone);
      draw(this.cloudPts, .9 - .55 * this.sh, RGB.bone, RGB.bone);
      draw(this.chipPts, .3 + .7 * Math.min(1, this.sh * 1.6), RGB.bone, RGB.hz);
      draw(this.srcPts, .9, RGB.bone, RGB.bone);
      // requests
      this.acc += dt * 46;
      while (this.acc > 1) { this.acc--; this.req.push({ t: 0, r: Math.random() < this.sh ? 1 : 0, v: .38 + Math.random() * .18, o: (Math.random() - .5) * 26 }); }
      const S = this.startPt;
      for (let i = this.req.length - 1; i >= 0; i--) {
        const q = this.req[i]; q.t += dt * q.v;
        if (q.t >= 1) { this.req.splice(i, 1); continue; }
        const E = q.r ? this.endChip : this.endCloud;
        const cx = (S.x + E.x) / 2, cy = S.y + q.o;
        for (let k = 0; k < 4; k++) {
          const tt = Math.max(0, q.t - k * .018), m = 1 - tt;
          const x = m * m * S.x + 2 * m * tt * cx + tt * tt * E.x, y = m * m * S.y + 2 * m * tt * cy + tt * tt * E.y;
          g.fillStyle = `rgba(${q.r ? RGB.hz : RGB.bone},${(.9 - k * .25) * Math.min(1, q.t * 8)})`;
          const sz = 2.4 - k * .4; g.fillRect(x - sz / 2, y - sz / 2, sz, sz);
        }
      }
      const bill = Math.round(418000 * (1 - .86 * this.sh) / 1000) * 1000;
      this.ui.bill.textContent = '₹' + bill.toLocaleString('en-IN');
      this.ui.share.textContent = Math.round(this.sh * 100) + '%';
    }
  }

  /* ---------------- Flow ---------------- */
  const N = 720, LANG = (i) => (i < 338 ? 0 : i < 576 ? 1 : 2);
  const LCOL = [RGB.bone, RGB.hz, RGB.soft];
  const LNAME = ['English', 'Hinglish', 'Hindi'];
  // Split: 70 / 15 / 15, stratified by language.
  const SPLIT = Array.from({ length: N }, (_, i) => { const r = rand(i + 7); return r < .7 ? 0 : r < .85 ? 1 : 2; });
  const CANDS = [
    ['Current model', 'rented · ₹42.10/1k', [.95, .93, .91], 'baseline'],
    ['Prompt fix', 'hosted · ₹12.40/1k', [.93, .92, .82], 'fails Hindi'],
    ['Open model 9B', 'your GPU · ₹9.10/1k', [.94, .84, .9], 'fails Hinglish'],
    ['Indian open model', 'your GPU · ₹11.30/1k', [.86, .92, .9], 'fails English'],
  ];
  const PERM = Array.from({ length: N }, (_, i) => i).sort((a, b) => rand(a + 99) - rand(b + 99));
  const RANK = []; PERM.forEach((p, k) => { RANK[p] = k; });

  class FlowScene {
    constructor(canvas) {
      this.c = canvas; this.step = -1; this.stepT = 0; this.last = 0;
      this.p = Array.from({ length: N }, (_, i) => ({ x: -40 - rand(i) * 300, y: 0, vx: 0, vy: 0, l: LANG(i), sp: SPLIT[i], d: rand(i + 3) }));
      loop(this);
    }
    layout() {
      const { w, h, g } = fit(this.c); this.w = w; this.h = h; this.g = g;
      this.narrow = w < 560;
      this.cc = this.narrow ? { x: w * .5, y: h * .4, b: w * .34 } : { x: w * .38, y: h * .5, b: Math.min(w, h) * .26 };
      this.chipPts = sample(w, h, 1400, (q) => chipPath(q, this.cc.x, this.cc.y, this.cc.b, true));
      if (this.step < 0) this.p.forEach((d) => { d.y = h * (.2 + d.d * .6); });
      this.targets();
    }
    go(k, t) { if (k === this.step) return; this.step = k; this.stepT = t ?? this.last; this.targets(); }
    targets() {
      const w = this.w, h = this.h; if (!w) return;
      const k = Math.max(0, this.step), P = this.p, m = Math.max(18, w * .05);
      this.labels = [];
      const grid = (idx, cols, x0, y0, s) => idx.forEach((i, j) => { P[i].tx = x0 + Math.floor(j / Math.ceil(idx.length / cols)) * s; P[i].ty = y0 + (j % Math.ceil(idx.length / cols)) * s; });
      const byLang = (arr) => arr.sort((a, b) => P[a].l - P[b].l || a - b);
      const all = byLang(P.map((_, i) => i));
      P.forEach((d) => { d.ta = 1; d.col = LCOL[d.l]; d.ghost = false; });
      this.r = 2;
      if (k === 0 || k === 4) {
        const nw = this.narrow, cols = nw ? 24 : 36, rows = nw ? 30 : 20, s = Math.min((w - 2 * m) / cols, (h * (nw ? .7 : .62)) / rows);
        const x0 = (w - (cols - 1) * s) / 2, y0 = (h - (rows - 1) * s) / 2 + h * .03;
        this.r = Math.min(4, Math.max(1.4, s * .24));
        if (k === 0) {
          grid(all, cols, x0, y0, s);
          let start = 0;
          [338, 238, 144].forEach((n, l) => {
            const lx = x0 + Math.floor(start / rows) * s;
            this.labels.push({ x: nw ? x0 + l * (w - 2 * m) / 3 : lx, y: y0 - 18, t: nw ? `${LNAME[l]}` : `${LNAME[l]} ${Math.round(n / N * 100)}%`, c: LCOL[l] });
            start += n;
          });
          this.labels.push({ x: x0, y: y0 + rows * s + 14, t: '720 logged requests, labelled by language', c: RGB.bone, a: .5 });
        } else {
          grid(PERM.slice(), cols, x0, y0, s);
          this.grid4 = { x0, y0, s, cols, rows };
        }
      } else if (k === 1) {
        const groups = [0, 1, 2].map((sp) => byLang(P.map((_, i) => i).filter((i) => P[i].sp === sp)));
        const nw = this.narrow, rows = nw ? 30 : 18, colsOf = groups.map((gp) => Math.ceil(gp.length / rows)), gap = 2;
        const total = colsOf.reduce((a, b) => a + b, 0) + gap * 2;
        const s = Math.min((w - 2 * m - 40) / total, (h * .6) / rows);
        this.r = Math.min(4, Math.max(1.4, s * .24));
        let x = (w - (total - 1) * s) / 2; const y0 = (h - (rows - 1) * s) / 2 + h * .03;
        const names = ['Train', 'Val', 'Held-out'];
        const pct = (n) => (nw ? '' : ` ${Math.round(n / N * 100)}%`);
        groups.forEach((gp, j) => {
          grid(gp, colsOf[j], x, y0, s);
          this.labels.push({ x, y: y0 - 18, t: `${names[j]}${pct(gp.length)}`, c: j === 2 ? RGB.hz : RGB.bone });
          if (j === 2) this.labels.push({ x, y: y0 + rows * s + 14, t: 'locked', c: RGB.hz });
          if (j === 2) this.box = { x: x - s * .8, y: y0 - s * .8, w: (colsOf[j] - 1) * s + s * 1.6, h: (rows - 1) * s + s * 1.6 };
          x += (colsOf[j] + gap) * s;
        });
        this.labels.push({ x: (w - (total - 1) * s) / 2, y: y0 + rows * s + (nw ? 40 : 14), t: 'Grouped by conversation, so nothing leaks into the test', c: RGB.bone, a: .5 });
      } else if (k === 2) {
        const nw = this.narrow, per = N / 4, rows = 4, cols = per / rows, lab = nw ? 0 : Math.min(170, w * .3), right = nw ? 0 : Math.min(120, w * .22);
        const s = Math.min((w - 2 * m - lab - right) / cols, h * .7 / (4 * rows + 9));
        const x0 = m + lab, gapY = nw ? 44 : s * 3.2, H4 = rows * s + gapY;
        this.r = Math.min(3.2, Math.max(1.3, s * .3));
        const y00 = (h - (4 * H4 - gapY)) / 2 + (nw ? 16 : 0);
        this.rows = [];
        CANDS.forEach((cd, r) => {
          const idx = byLang(PERM.slice(r * per, (r + 1) * per));
          const y0 = y00 + r * H4;
          grid(idx, cols, x0, y0, s);
          // light a share of each language segment equal to its score
          const seg = [0, 1, 2].map((l) => idx.filter((i) => P[i].l === l));
          seg.forEach((sg, l) => sg.forEach((i, j) => { P[i].lit = j / sg.length < cd[2][l]; P[i].row = r; P[i].ord = idx.indexOf(i) / idx.length; }));
          if (nw) {
            this.labels.push({ x: m, y: y0 - 26, t: cd[0], c: RGB.bone });
            this.labels.push({ x: m, y: y0 - 11, t: `${cd[1].split(' · ')[1]} · ${cd[3]}`, c: r === 0 ? RGB.bone : RGB.hz, a: r === 0 ? .5 : 1 });
          } else {
            this.labels.push({ x: m, y: y0 + s * .6, t: cd[0], c: RGB.bone });
            this.labels.push({ x: m, y: y0 + s * 2.6, t: cd[1], c: RGB.bone, a: .45 });
            this.labels.push({ x: x0 + cols * s + 10, y: y0 + s * 1.6, t: cd[3], c: r === 0 ? RGB.bone : RGB.hz, a: r === 0 ? .5 : 1 });
          }
        });
      } else if (k === 3) {
        const train = P.map((_, i) => i).filter((i) => P[i].sp === 0);
        const rest = byLang(P.map((_, i) => i).filter((i) => P[i].sp !== 0));
        const step3 = Math.max(1, Math.floor(this.chipPts.length / train.length));
        train.forEach((i, j) => { const c = this.chipPts[(j * step3) % this.chipPts.length]; P[i].tx = c.x; P[i].ty = c.y; P[i].core = c.a; });
        this.r = 2.1;
        const nw = this.narrow, rows = nw ? 8 : 18, cols = Math.ceil(rest.length / rows), s = nw ? Math.min((w - 2 * m) / cols, 9) : Math.min(h * .55 / rows, 9);
        const x0 = nw ? (w - (cols - 1) * s) / 2 : w * .78 - (cols * s) / 2, y0 = nw ? h * .79 : (h - (rows - 1) * s) / 2;
        grid(rest, cols, x0, y0, s);
        const { x: cx, y: cy, b } = this.cc;
        this.labels.push({ x: nw ? m : cx - b / 2, y: cy - b / 2 - b * .2 - 14, t: nw ? 'Small model + LoRA, on the train split' : 'Small model + LoRA, trained on the train split', c: RGB.bone });
        this.labels.push({ x: nw ? m : cx - b / 2, y: cy + b / 2 + b * .2 + 22, t: '0.95 / 0.93 / 0.91 at ₹5.80 per 1k', c: RGB.hz });
        this.labels.push({ x: x0, y: y0 - 18, t: 'Held-out, untouched', c: RGB.bone, a: .5 });
      }
    }
    frame(t) {
      const g = this.g, w = this.w, h = this.h; if (!g) return;
      this.last = t;
      const k = this.step, since = t - this.stepT;
      g.clearRect(0, 0, w, h);
      // rollout stages for step 5
      let share = 0, stage = 'Shadow';
      if (k === 4) {
        const u = reduce ? 9 : since % 11;
        const st = [[0, 'Shadow: your model answers a copy, users see the current one'], [2.2, '5% of live traffic · approved by Ananya'], [4.2, '25% · approved by Ananya'], [6.2, '50% · approved by Rohan'], [8.2, '100% · rented model kept as fallback']];
        const vals = [0, .05, .25, .5, 1];
        st.forEach(([at, txt], j) => { if (u >= at) { share = vals[j]; stage = txt; } });
      }
      for (let i = 0; i < N; i++) {
        const d = this.p[i];
        const delay = k === 0 ? d.d * .9 : d.d * .35;
        if (since > delay || reduce) {
          d.vx = (d.vx + (d.tx - d.x) * .07) * .76; d.vy = (d.vy + (d.ty - d.y) * .07) * .76;
          d.x += d.vx; d.y += d.vy;
        }
        let col = d.col, a = .95, sz = this.r * 2;
        if (k === 2) {
          const sweep = Math.min(1, Math.max(0, (since - .5 - d.row * .25) * .9));
          const on = d.ord < sweep;
          a = on ? (d.lit ? 1 : .14) : .3;
          if (on && !d.lit) col = RGB.hz;
          if (!on) col = RGB.bone;
        } else if (k === 3) {
          if (d.sp === 0) { col = d.core ? RGB.hz : RGB.bone; a = .95; } else { a = .35; sz = 3; }
        } else if (k === 4) {
          const mine = RANK[i] / N < share;
          col = mine ? RGB.hz : RGB.bone; a = mine ? 1 : .5;
          if (share === 0 && RANK[i] % 3 === 0) { g.strokeStyle = `rgba(${RGB.hz},.6)`; g.lineWidth = 1; g.beginPath(); g.arc(d.x, d.y, this.r + 2.5, 0, 6.283); g.stroke(); }
        }
        g.fillStyle = `rgba(${col},${a})`;
        g.beginPath(); g.arc(d.x, d.y, sz / 2, 0, 6.283); g.fill();
      }
      if (k === 1 && this.box) {
        g.strokeStyle = `rgba(${RGB.hz},.8)`; g.setLineDash([4, 4]); g.lineWidth = 1;
        g.strokeRect(this.box.x, this.box.y, this.box.w, this.box.h); g.setLineDash([]);
      }
      g.font = `${this.narrow ? 11 : 12}px "Geist Mono", ui-monospace, monospace`; g.textBaseline = 'middle';
      const fade = Math.min(1, since * 2);
      const text = (t, x, y) => {
        const maxW = w - x - Math.max(14, w * .04); let line = '', yy = y;
        for (const word of t.split(' ')) {
          const tryL = line ? line + ' ' + word : word;
          if (line && g.measureText(tryL).width > maxW) { g.fillText(line, x, yy); line = word; yy += 15; } else line = tryL;
        }
        g.fillText(line, x, yy);
      };
      for (const L of this.labels || []) { g.fillStyle = `rgba(${L.c},${(L.a ?? .9) * fade})`; text(L.t, L.x, L.y); }
      if (k === 4 && this.grid4) {
        const { x0, y0, s, rows } = this.grid4;
        g.fillStyle = `rgba(${RGB.hz},${fade})`; text(stage, x0, y0 - 18 - (this.narrow && g.measureText(stage).width > w - x0 - 14 ? 15 : 0));
        g.fillStyle = `rgba(${RGB.bone},${.5 * fade})`; text('Each dot is a live request. Undo any stage: pord rollback', x0, y0 + rows * s + 14);
      }
    }
  }

  window.HeroScene = HeroScene;
  window.FlowScene = FlowScene;
})();
