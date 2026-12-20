/* Stipple: thousands of fine dots that settle into shapes drawn offscreen.
   Shapes draw in black (base dots) and pure red (accent dots). */
(function () {
  const DPR = Math.min(window.devicePixelRatio || 1, 2);
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function pixels(w, h, draw) {
    const c = document.createElement('canvas');
    c.width = w; c.height = h;
    const g = c.getContext('2d', { willReadFrequently: true });
    draw(g, w, h);
    const d = g.getImageData(0, 0, w, h).data;
    const base = [], acc = [];
    for (let y = 0; y < h; y += 2) {
      for (let x = 0; x < w; x += 2) {
        const i = (y * w + x) * 4;
        if (d[i + 3] > 100) (d[i] > 160 && d[i + 1] < 90 ? acc : base).push(x, y);
      }
    }
    return { base, acc };
  }

  class Stipple {
    constructor(canvas, opts) {
      this.c = canvas;
      this.g = canvas.getContext('2d');
      this.o = Object.assign({ color: '245,241,234', accent: '255,90,31', count: 4000, ambient: 0.05, mouse: true }, opts);
      this.p = [];
      this.mx = this.my = -9999;
      this.visible = true;
      this.resize();
      const ro = new ResizeObserver(() => { const w = this.w; this.resize(); if (this.draw && Math.abs(w - this.w) > 2) this.set(this.draw, true); });
      ro.observe(canvas);
      if (this.o.mouse) {
        const host = canvas.parentElement;
        host.addEventListener('pointermove', (e) => { const r = canvas.getBoundingClientRect(); this.mx = e.clientX - r.left; this.my = e.clientY - r.top; });
        host.addEventListener('pointerleave', () => { this.mx = this.my = -9999; });
      }
      const io = new IntersectionObserver((en) => { this.visible = en[0].isIntersecting; if (this.visible) this.run(); });
      io.observe(canvas);
    }
    resize() {
      const r = this.c.getBoundingClientRect();
      this.w = Math.max(10, Math.round(r.width)); this.h = Math.max(10, Math.round(r.height));
      this.c.width = this.w * DPR; this.c.height = this.h * DPR;
      this.g.setTransform(DPR, 0, 0, DPR, 0, 0);
    }
    set(draw, instant) {
      this.draw = draw;
      const { base, acc } = pixels(this.w, this.h, draw);
      const nb = base.length / 2, na = acc.length / 2, tot = nb + na || 1;
      const n = Math.round(this.o.count * Math.min(1.4, Math.max(.5, this.w / 600)));
      while (this.p.length < n) this.p.push({ x: Math.random() * this.w, y: Math.random() * this.h, vx: 0, vy: 0, z: Math.random(), s: Math.random() * 6.28, a: 0, ox: Math.random() * 2 - 1, oy: Math.random() * 1.6 - .3 });
      this.p.length = n;
      for (const d of this.p) {
        if (Math.random() < this.o.ambient || tot < 2) {
          d.tx = Math.random() * this.w; d.ty = Math.random() * this.h; d.acc = false; d.ta = .18;
        } else {
          const useAcc = Math.random() < na / tot;
          const arr = useAcc ? acc : base, k = (Math.random() * (arr.length / 2) | 0) * 2;
          d.tx = arr[k] + Math.random() * 2; d.ty = arr[k + 1] + Math.random() * 2; d.acc = useAcc; d.ta = 1;
        }
        if (instant || reduce) { d.x = d.tx; d.y = d.ty; d.a = d.ta; }
      }
      this.run();
    }
    run() {
      if (this.raf || !this.visible) return;
      const tick = (t) => { this.raf = null; this.frame(t); if (this.visible && !reduce) this.raf = requestAnimationFrame(tick); };
      this.raf = requestAnimationFrame(tick);
    }
    frame(t) {
      const g = this.g, R = 80, o = this.o;
      g.clearRect(0, 0, this.w, this.h);
      const time = (t || 0) * .001, sc = this.scatter || 0, far = this.h * .7 * sc * sc;
      const cb = `rgba(${o.color},`, ca = `rgba(${o.accent},`;
      for (const d of this.p) {
        const wob = 1.4 * d.z;
        const tx = d.tx + Math.sin(time * .9 + d.s + d.ty * .015) * wob + d.ox * far * (.4 + d.z);
        const ty = d.ty + Math.cos(time * .7 + d.s + d.tx * .015) * wob + d.oy * far * (.4 + d.z);
        let ax = (tx - d.x) * .045, ay = (ty - d.y) * .045;
        const dx = d.x - this.mx, dy = d.y - this.my, q = dx * dx + dy * dy;
        if (q < R * R && q > .01) { const dist = Math.sqrt(q), f = (1 - dist / R) * 5; ax += dx / dist * f; ay += dy / dist * f; }
        d.vx = (d.vx + ax) * .8; d.vy = (d.vy + ay) * .8;
        d.x += d.vx; d.y += d.vy;
        d.a += (d.ta - d.a) * .06;
        const sz = .7 + d.z * 1.15;
        g.fillStyle = (d.acc ? ca : cb) + (d.a * (.35 + .65 * d.z) * (1 - sc * .8)).toFixed(3) + ')';
        g.fillRect(d.x, d.y, sz, sz);
      }
    }
  }

  /* Small dot-matrix icons from bitmaps: '#' base, '*' accent, '.' faint. */
  function icon(canvas, rows, base, accent) {
    const s = canvas.clientWidth || 40, g = canvas.getContext('2d');
    canvas.width = canvas.height = s * DPR; g.setTransform(DPR, 0, 0, DPR, 0, 0);
    const n = rows.length, cell = s / n;
    rows.forEach((r, y) => [...r].forEach((ch, x) => {
      g.fillStyle = ch === '*' ? accent : ch === '#' ? base : 'rgba(128,128,128,.18)';
      g.beginPath(); g.arc(x * cell + cell / 2, y * cell + cell / 2, ch === '.' ? cell * .14 : cell * .34, 0, 6.283); g.fill();
    }));
  }

  /* Shapes */
  const K = '#000', A = '#f00';
  const Shapes = {
    cloud(g, w, h) {
      const s = Math.min(w, h), cx = w / 2, cy = h * .42;
      g.fillStyle = K; g.beginPath();
      [[-.2, .05, .15], [-.03, -.07, .2], [.17, -.01, .16], [.29, .07, .1], [-.32, .1, .09]].forEach(([x, y, r]) => { g.moveTo(cx + x * s + r * s, cy + y * s); g.arc(cx + x * s, cy + y * s, r * s, 0, 6.283); });
      g.fill();
      g.fillRect(cx - s * .36, cy + s * .04, s * .69, s * .15);
      g.fillStyle = A;
      for (let i = 0; i < 11; i++) {
        const x = cx - s * .3 + i * s * .06, len = s * (.12 + ((i * 37) % 7) * .025);
        g.fillRect(x, cy + s * .24, s * .012, len);
      }
    },
    proved(g, w, h) {
      const s = Math.min(w, h), cx = w / 2, cy = h * .45;
      g.strokeStyle = K; g.lineWidth = s * .07;
      g.beginPath(); g.arc(cx, cy, s * .3, 0, 6.283); g.stroke();
      g.strokeStyle = A; g.lineWidth = s * .075; g.lineCap = 'round'; g.lineJoin = 'round';
      g.beginPath(); g.moveTo(cx - s * .14, cy + s * .01); g.lineTo(cx - s * .03, cy + s * .12); g.lineTo(cx + s * .16, cy - s * .1); g.stroke();
    },
    chip(g, w, h) {
      const s = Math.min(w, h), cx = w / 2, cy = h * .45, b = s * .44;
      g.fillStyle = K; g.fillRect(cx - b / 2, cy - b / 2, b, b);
      g.clearRect(cx - b / 2 + s * .045, cy - b / 2 + s * .045, b - s * .09, b - s * .09);
      const pin = s * .03, len = s * .1;
      for (let i = 0; i < 5; i++) {
        const o = -b / 2 + b * (i + .5) / 5 - pin / 2;
        g.fillRect(cx + o, cy - b / 2 - len, pin, len); g.fillRect(cx + o, cy + b / 2, pin, len);
        g.fillRect(cx - b / 2 - len, cy + o, len, pin); g.fillRect(cx + b / 2, cy + o, len, pin);
      }
      g.fillStyle = A; g.fillRect(cx - b * .23, cy - b * .23, b * .46, b * .46);
    },
    heroWord(g, w, h) {
      const s = Math.min(w * .34, h * .44);
      g.fillStyle = K; g.font = `600 ${s}px Geist, system-ui, sans-serif`; g.textBaseline = 'alphabetic'; g.textAlign = 'left';
      const tw = g.measureText('pord').width, dot = s * .075, x = (w - tw - dot * 3) / 2, y = h * (w < 700 ? .42 : .5);
      g.fillText('pord', x, y);
      g.fillStyle = A; g.beginPath(); g.arc(x + tw + dot * 1.4, y - dot, dot, 0, 6.283); g.fill();
    },
    word(g, w, h) {
      const s = Math.min(w * .42, h * .9);
      g.fillStyle = K; g.font = `600 ${s}px Geist, system-ui, sans-serif`; g.textBaseline = 'alphabetic'; g.textAlign = 'center';
      const tw = g.measureText('pord').width, x = w / 2 - s * .08, y = h * .52;
      g.fillText('pord', x, y);
      g.fillStyle = A; g.beginPath(); g.arc(x + tw / 2 + s * .1, y - s * .06, s * .065, 0, 6.283); g.fill();
    },
  };

  window.Stipple = Stipple;
  window.DotIcon = icon;
  window.DotShapes = Shapes;
})();
