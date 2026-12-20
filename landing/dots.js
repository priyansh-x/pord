/* DotField: particles that settle into shapes sampled from an offscreen drawing.
   Shapes are drawn in black (base dots) and pure red (accent dots). */
(function () {
  const DPR = Math.min(window.devicePixelRatio || 1, 2);
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function sample(w, h, step, draw) {
    const c = document.createElement('canvas');
    c.width = w; c.height = h;
    const g = c.getContext('2d', { willReadFrequently: true });
    g.clearRect(0, 0, w, h);
    draw(g, w, h);
    const data = g.getImageData(0, 0, w, h).data;
    const pts = [];
    for (let y = step / 2; y < h; y += step) {
      for (let x = step / 2; x < w; x += step) {
        const i = ((y | 0) * w + (x | 0)) * 4;
        if (data[i + 3] > 120) pts.push({ x, y, a: data[i] > 180 && data[i + 1] < 90 });
      }
    }
    return pts;
  }

  class DotField {
    constructor(canvas, opts) {
      this.c = canvas;
      this.g = canvas.getContext('2d');
      this.o = Object.assign({ base: '#0A0A0A', accent: '#FF5A1F', step: 11, size: 2.1, idle: 0.12, mouse: true }, opts);
      this.p = [];
      this.mx = -9999; this.my = -9999;
      this.visible = true;
      this.shape = null;
      this.resize();
      new ResizeObserver(() => { this.resize(); if (this.shape) this.setShape(this.shape, true); }).observe(canvas);
      if (this.o.mouse) {
        const move = (e) => {
          const r = this.c.getBoundingClientRect();
          const t = e.touches ? e.touches[0] : e;
          this.mx = t.clientX - r.left; this.my = t.clientY - r.top;
        };
        canvas.parentElement.addEventListener('pointermove', move);
        canvas.parentElement.addEventListener('pointerleave', () => { this.mx = this.my = -9999; });
      }
      new IntersectionObserver((en) => { this.visible = en[0].isIntersecting; if (this.visible) this.loop(); }).observe(canvas);
    }
    resize() {
      const r = this.c.getBoundingClientRect();
      this.w = Math.max(10, r.width); this.h = Math.max(10, r.height);
      this.c.width = this.w * DPR; this.c.height = this.h * DPR;
      this.g.setTransform(DPR, 0, 0, DPR, 0, 0);
    }
    setShape(draw, instant) {
      this.shape = draw;
      const step = this.o.step * (this.w < 420 ? 0.85 : 1);
      const pts = sample(Math.round(this.w), Math.round(this.h), step, draw);
      // shuffle so dots travel from varied places
      for (let i = pts.length - 1; i > 0; i--) { const j = (Math.random() * (i + 1)) | 0; [pts[i], pts[j]] = [pts[j], pts[i]]; }
      while (this.p.length < pts.length) {
        this.p.push({ x: Math.random() * this.w, y: Math.random() * this.h, vx: 0, vy: 0, tx: 0, ty: 0, acc: false, on: 0, ton: 0, seed: Math.random() * 6.28 });
      }
      this.p.forEach((d, i) => {
        const t = pts[i];
        if (t) { d.tx = t.x; d.ty = t.y; d.acc = t.a; d.ton = 1; }
        else { d.tx = Math.random() * this.w; d.ty = Math.random() * this.h; d.ton = this.o.idle; d.acc = false; }
        if (instant || reduce) { d.x = d.tx; d.y = d.ty; d.on = d.ton; }
      });
      this.loop();
    }
    loop() {
      if (this.raf || !this.visible) return;
      const tick = (time) => {
        this.raf = null;
        this.frame(time || 0);
        if (this.visible && !reduce) this.raf = requestAnimationFrame(tick);
      };
      this.raf = requestAnimationFrame(tick);
    }
    frame(time) {
      const g = this.g, o = this.o, R = 70;
      g.clearRect(0, 0, this.w, this.h);
      for (const d of this.p) {
        const jx = Math.sin(time * 0.0012 + d.seed) * 0.6;
        const jy = Math.cos(time * 0.001 + d.seed) * 0.6;
        let ax = (d.tx + jx - d.x) * 0.06, ay = (d.ty + jy - d.y) * 0.06;
        const dx = d.x - this.mx, dy = d.y - this.my, dist = Math.hypot(dx, dy);
        if (dist < R && dist > 0.01) { const f = (1 - dist / R) * 6; ax += (dx / dist) * f; ay += (dy / dist) * f; }
        d.vx = (d.vx + ax) * 0.78; d.vy = (d.vy + ay) * 0.78;
        d.x += d.vx; d.y += d.vy;
        d.on += (d.ton - d.on) * 0.08;
        g.globalAlpha = d.on;
        g.fillStyle = d.acc ? o.accent : o.base;
        g.beginPath();
        g.arc(d.x, d.y, d.acc ? o.size * 1.15 : o.size, 0, 6.283);
        g.fill();
      }
      g.globalAlpha = 1;
    }
  }

  /* ---------- Shape library ---------- */
  const K = '#000', A = '#f00';
  const font = (px, w) => `${w || 700} ${px}px Geist, system-ui, sans-serif`;

  const Shapes = {
    rupee(g, w, h) {
      const s = Math.min(w, h);
      g.fillStyle = K; g.font = font(s * 0.78); g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText('₹', w / 2, h / 2 + s * 0.02);
      // rising arrow in accent
      g.strokeStyle = A; g.lineWidth = s * 0.05; g.lineCap = 'square';
      g.beginPath(); g.moveTo(w / 2 + s * 0.24, h / 2 + s * 0.1); g.lineTo(w / 2 + s * 0.4, h / 2 - s * 0.18); g.stroke();
      g.beginPath(); g.moveTo(w / 2 + s * 0.31, h / 2 - s * 0.2); g.lineTo(w / 2 + s * 0.41, h / 2 - s * 0.2); g.lineTo(w / 2 + s * 0.42, h / 2 - s * 0.1); g.stroke();
    },
    chip(g, w, h, check) {
      const s = Math.min(w, h), cx = w / 2, cy = h / 2, b = s * 0.42;
      g.fillStyle = K;
      g.fillRect(cx - b / 2, cy - b / 2, b, b);
      g.clearRect(cx - b / 2 + s * 0.05, cy - b / 2 + s * 0.05, b - s * 0.1, b - s * 0.1);
      const pin = s * 0.035, len = s * 0.11;
      for (let i = 0; i < 4; i++) {
        const o = -b / 2 + b * (i + 0.5) / 4 - pin / 2;
        g.fillRect(cx + o, cy - b / 2 - len, pin, len);
        g.fillRect(cx + o, cy + b / 2, pin, len);
        g.fillRect(cx - b / 2 - len, cy + o, len, pin);
        g.fillRect(cx + b / 2, cy + o, len, pin);
      }
      g.fillStyle = A; g.strokeStyle = A;
      if (check) {
        g.lineWidth = s * 0.05; g.lineCap = 'square';
        g.beginPath(); g.moveTo(cx - b * 0.22, cy); g.lineTo(cx - b * 0.04, cy + b * 0.18); g.lineTo(cx + b * 0.24, cy - b * 0.16); g.stroke();
      } else {
        g.fillRect(cx - b * 0.22, cy - b * 0.22, b * 0.44, b * 0.44);
      }
    },
    word(g, w, h) {
      const s = Math.min(w, h);
      g.fillStyle = K; g.font = font(s * 0.34, 700); g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText('pord', w / 2 - s * 0.03, h / 2);
      g.fillStyle = A; g.beginPath(); g.arc(w / 2 + s * 0.34, h / 2 + s * 0.08, s * 0.035, 0, 6.283); g.fill();
    },
    cloud(g, w, h) {
      const s = Math.min(w, h), cx = w / 2, cy = h / 2 - s * 0.06;
      g.fillStyle = K; g.beginPath();
      [[-0.18, 0.04, 0.14], [0, -0.06, 0.19], [0.19, 0.03, 0.14], [0.02, 0.07, 0.15]].forEach(([x, y, r]) => { g.moveTo(cx + x * s + r * s, cy + y * s); g.arc(cx + x * s, cy + y * s, r * s, 0, 6.283); });
      g.fill();
      g.fillRect(cx - s * 0.32, cy + s * 0.04, s * 0.64, s * 0.14);
      // request lines going up into the cloud
      g.fillStyle = A;
      for (let i = 0; i < 7; i++) { const x = cx - s * 0.3 + i * s * 0.1; g.fillRect(x - 2, cy + s * 0.26, 4, s * 0.2 - (i % 3) * s * 0.04); }
    },
    bars(g, w, h) {
      const s = Math.min(w, h), n = 7, bw = s * 0.08, gap = s * 0.035;
      const x0 = w / 2 - (n * bw + (n - 1) * gap) / 2, base = h / 2 + s * 0.3;
      for (let i = 0; i < n; i++) {
        const bh = s * (0.12 + 0.085 * i + (i > 4 ? 0.04 * (i - 4) : 0));
        g.fillStyle = i === n - 1 ? A : K;
        g.fillRect(x0 + i * (bw + gap), base - bh, bw, bh);
      }
      g.fillStyle = K; g.fillRect(x0 - s * 0.04, base + s * 0.03, n * bw + (n - 1) * gap + s * 0.08, s * 0.012);
    },
    tokens(g, w, h) {
      const s = Math.min(w, h), rows = [1, 1.57, 5.01], cell = s * 0.072, gap = s * 0.022;
      const per = 2, maxCols = 8;
      rows.forEach((m, r) => {
        const count = Math.round(per * m);
        const y0 = h / 2 - s * 0.36 + [0, 0.16, 0.32][r] * s;
        for (let i = 0; i < count; i++) {
          const col = i % maxCols, line = (i / maxCols) | 0;
          g.fillStyle = r === 0 ? K : A;
          g.fillRect(w / 2 - s * 0.37 + col * (cell + gap), y0 + line * (cell + gap), cell, cell);
        }
      });
    },
    question(g, w, h) {
      const s = Math.min(w, h);
      g.fillStyle = K; g.font = font(s * 0.8, 600); g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText('?', w / 2, h / 2 - s * 0.02);
      g.fillStyle = A; g.beginPath(); g.arc(w / 2, h / 2 + s * 0.3, s * 0.05, 0, 6.283); g.fill();
      g.globalCompositeOperation = 'destination-out'; g.fillRect(w / 2 - s * 0.08, h / 2 + s * 0.2, s * 0.16, s * 0.04); g.globalCompositeOperation = 'source-over';
    },
    check(g, w, h) { Shapes.chip(g, w, h, true); },
    field(g, w, h) {
      // sparse diagonal wave for the CTA background
      g.fillStyle = K;
      for (let x = 0; x < w; x += 4) {
        const y = h * 0.8 + Math.sin(x / w * 6.28 * 1.5) * h * 0.1;
        g.fillRect(x, y, 4, h * 0.06);
      }
      g.fillStyle = A;
      for (let x = w * 0.62; x < w; x += 4) { const y = h * 0.8 + Math.sin(x / w * 6.28 * 1.5) * h * 0.1; g.fillRect(x, y + h * 0.08, 4, h * 0.03); }
    },
  };

  window.DotField = DotField;
  window.DotShapes = Shapes;
})();
