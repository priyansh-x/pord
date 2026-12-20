{
  const S = window.DotShapes;
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (q, el = document) => el.querySelector(q);
  const $$ = (q, el = document) => [...el.querySelectorAll(q)];

  /* ---------- Nav colour follows the section under it ---------- */
  const nav = $('#nav');
  const lightSections = $$('.proof, .get, .fit, .offer');
  const darkSolid = $$('.problem, .story, .flow, .close');
  const navIO = new IntersectionObserver(() => {
    const y = 34;
    const under = (els) => els.some((el) => { const r = el.getBoundingClientRect(); return r.top <= y && r.bottom >= y; });
    nav.classList.toggle('light', under(lightSections));
    nav.classList.toggle('solid', !under(lightSections) && (under(darkSolid) || window.scrollY > 40));
  }, { threshold: Array.from({ length: 21 }, (_, i) => i / 20) });
  [...lightSections, ...darkSolid, $('.hero')].forEach((el) => navIO.observe(el));
  addEventListener('scroll', () => { if (window.scrollY < 40) nav.classList.remove('solid'); }, { passive: true });

  /* ---------- Copy buttons ---------- */
  $$('[data-copy]').forEach((b) => b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(b.dataset.copy); } catch (e) { /* blocked */ }
    const em = $('em', b); b.classList.add('copied'); em.textContent = 'Copied';
    setTimeout(() => { b.classList.remove('copied'); em.textContent = 'Copy'; }, 1600);
  }));

  /* ---------- Animated scenes ---------- */
  const heroScene = new HeroScene($('#hero-scene'), { src: $('#hs-src'), cloud: $('#hs-cloud'), chip: $('#hs-chip'), bill: $('#hs-bill'), share: $('#hs-share') });
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => {
    const close = new Stipple($('#close-dots'), { count: 4200, ambient: .06 });
    close.set((g, w, h) => { g.save(); g.translate(w * (w < 700 ? 0 : .24), -h * .2); S.chip(g, w, h * .78); g.restore(); }, true);
  });

  /* ---------- Story: stages drive the pinned screen ---------- */
  const stages = $$('.stage');
  const screens = $$('.screen');
  const tabs = $$('.stage-tabs button');
  let current = -1;

  // Screen 0: spend chart
  const months = [['Jul', 38], ['Aug', 46], ['Sep', 55], ['Oct', 66], ['Nov', 81], ['Dec', 100]];
  const chart = $('#spend-chart');
  chart.innerHTML = months.map(([m]) => `<div><span>${m}</span></div>`).join('');

  // Screen 1: eval matrix (illustrative numbers)
  const M = [
    ['Current model', 'rented frontier API', [.95, .91, .93], 42.10, 'base'],
    ['Prompt fix', 'cheaper hosted model', [.93, .84, .86], 12.40],
    ['Open model, 9B', 'your GPU', [.94, .83, .88], 9.10],
    ['Indian open model', 'your GPU', [.92, .90, .87], 11.30],
    ['Small model + LoRA', 'trained on your labels', [.95, .91, .93], 5.80, 'best'],
  ];
  const mx = $('#matrix');
  mx.innerHTML = ['Candidate', 'English', 'Hindi', 'Hinglish', '₹/1k'].map((h) => `<div class="mh">${h}</div>`).join('') +
    M.map(([n, sub, q, c, tag]) => {
      const base = M[0][2];
      const cells = q.map((v, k) => {
        const cls = tag === 'base' ? 'pass' : tag === 'best' ? 'best' : (v >= base[k] - .02 ? 'pass' : 'fail');
        return `<div class="cell ${cls}">${v.toFixed(2)}</div>`;
      }).join('');
      return `<div class="mn">${n}<small>${sub}</small></div>${cells}<div class="cell ${tag === 'best' ? 'best' : 'pass'}">${c.toFixed(2)}</div>`;
    }).join('');
  const verdict = $('#matrix-verdict');

  // Screen 2: ramp
  const R = [['Shadow', 'copy'], ['Canary', '5%'], ['Ramp', '25%'], ['Ramp', '50%'], ['Full', '100%']];
  $('#ramp').innerHTML = R.map(([a, b], k) => `<div class="${k < 3 ? 'done' : k === 3 ? 'now' : ''}">${a}<b>${b}</b></div>`).join('');

  let cellTimer = null;
  function activate(k) {
    if (k === current) return;
    current = k;
    stages.forEach((s, j) => s.classList.toggle('on', j === k));
    screens.forEach((s, j) => s.classList.toggle('on', j === k));
    tabs.forEach((t, j) => t.setAttribute('aria-selected', String(j === k)));
    if (k === 0) $$('div', chart).forEach((b, j) => { b.style.height = '0'; setTimeout(() => { b.style.height = months[j][1] + '%'; }, 60 + j * 90); });
    if (k === 1) {
      clearTimeout(cellTimer);
      const cells = $$('.cell', mx);
      cells.forEach((c) => c.classList.remove('in'));
      verdict.textContent = 'Scoring candidates on held-out examples…';
      let j = 0;
      const next = () => {
        if (j < cells.length) { cells[j++].classList.add('in'); cellTimer = setTimeout(next, reduce ? 0 : 55); }
        else verdict.textContent = 'Small model + LoRA matches the current model in every language at 1/7 the cost. Recommend: start in shadow.';
      };
      next();
    }
  }
  const stageIO = new IntersectionObserver((en) => en.forEach((e) => { if (e.isIntersecting) activate(+e.target.dataset.stage); }), { rootMargin: '-45% 0px -45% 0px' });
  stages.forEach((s) => stageIO.observe(s));
  tabs.forEach((t) => t.addEventListener('click', () => stages[+t.dataset.go].scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'center' })));
  activate(0);
  // Small screens: copy each finished mockup under its stage text.
  screens.forEach((sc, k) => {
    const box = document.createElement('div');
    box.className = 'inline-screen';
    const copy = sc.cloneNode(true);
    copy.removeAttribute('data-screen'); copy.classList.add('on');
    copy.querySelectorAll('[id]').forEach((el) => el.removeAttribute('id'));
    if (k === 0) copy.querySelectorAll('.spend-chart div').forEach((b, j) => { b.style.height = months[j][1] + '%'; });
    if (k === 1) copy.querySelector('.verdict-strip span:last-child').textContent = 'Small model + LoRA matches the current model in every language at 1/7 the cost. Recommend: start in shadow.';
    box.appendChild(copy);
    stages[k].appendChild(box);
  });

  /* ---------- How it works: one pinned dot animation ---------- */
  const FLOW = [
    ['Capture', 'Import the logs you already have. pord labels every request by language and prices each task in rupees.', 'pord import logs.jsonl --map mapping.yaml'],
    ['Define good', 'Your labels become the test. A held-out set is locked away, so no candidate is ever tuned on it.', 'pord split --seed 7'],
    ['Cheapest first', 'Cheaper options are scored on the held-out set, language by language. Any language that slips is a fail.', 'pord candidates --config candidates.yaml'],
    ['Train if needed', 'When nothing cheap passes, pord trains a small model on your own labels, and checks it on data it never saw.', 'pord train --base Qwen3.5-4B --method lora'],
    ['Ship with rollback', 'Traffic moves to your model in stages a person approves, with fallback on any error and a one-command undo.', 'pord rollout --stage shadow --by "you"'],
  ];
  const fl = $('#flow-steps');
  fl.innerHTML = FLOW.map(([t, d, c], i) => `<li><button data-i="${i}"><span class="n">${i + 1}</span><strong>${t}</strong><span class="more"><div><p>${d}</p><code><b>$</b> ${c}</code><span class="prog"><i></i></span></div></span></button></li>`).join('');
  const fBtns = $$('button', fl);
  const flowEl = $('.flow');
  const scene = new FlowScene($('#flow-scene'));
  const fsN = $('#fs-n'), fsT = $('#fs-t'), fsHint = $('#fs-hint');
  // Snap points, one per step, so a flick of the wheel settles on the next step.
  const snaps = FLOW.map(() => { const s = document.createElement('div'); s.className = 'flow-snap'; flowEl.appendChild(s); return s; });
  const placeSnaps = () => {
    const range = flowEl.offsetHeight - innerHeight;
    snaps.forEach((s, i) => { s.style.top = (range * (i + .5) / FLOW.length + 72) + 'px'; });
  };
  placeSnaps(); addEventListener('resize', placeSnaps);
  let fk = -1;
  function flowScroll() {
    const range = flowEl.offsetHeight - innerHeight;
    const p = (window.scrollY - flowEl.offsetTop) / range;
    const pos = Math.min(FLOW.length - .001, Math.max(0, p * FLOW.length));
    const k = Math.floor(pos);
    if (k !== fk && p > -0.35) {
      fk = k; scene.go(k);
      fBtns.forEach((b, j) => b.classList.toggle('on', j === k));
      fsN.textContent = String(k + 1).padStart(2, '0') + ' / 05';
      fsT.textContent = FLOW[k][0];
    }
    fBtns.forEach((b, j) => b.style.setProperty('--p', j < k ? 1 : j > k ? 0 : (pos - k).toFixed(3)));
    fsHint.classList.toggle('gone', p > .08 || p < -0.35);
  }
  addEventListener('scroll', flowScroll, { passive: true });
  fBtns.forEach((b, i) => b.addEventListener('click', () => {
    const range = flowEl.offsetHeight - innerHeight;
    window.scrollTo({ top: flowEl.offsetTop + range * (i + .5) / FLOW.length, behavior: reduce ? 'auto' : 'smooth' });
  }));
  fBtns[0].classList.add('on');
  flowScroll();

  /* ---------- Proof: figures from examples/hinglish-support/results/report.md ---------- */
  const REP = [
    { id: 'baseline', note: 'Current frontier model', cost: '₹3.42 / 1k', base: true,
      all: [.940, .915, .960], en: [.963, .931, .989], hi: [.887, .812, .950], hinglish: [.939, .893, .977] },
    { id: 'keyword-rules', note: 'Local rule classifier', cost: '₹0.00 / 1k',
      all: [.613, .568, .652], en: [.678, .620, .741], hi: [.362, .300, .438], hinglish: [.671, .587, .740] },
    { id: 'smollm-lora', note: '135M + LoRA, CPU smoke run', cost: '₹35.56 / 1k',
      all: [.032, .020, .048], en: [.012, .002, .030], hi: [.058, .033, .083], hinglish: [.043, .013, .077] },
    { id: 'smollm-local', note: '135M, untrained', cost: '₹35.56 / 1k',
      all: [.017, .006, .031], en: [.019, .004, .044], hi: [.008, .000, .021], hinglish: [.018, .003, .043] },
  ];
  const rows = $('#report-rows');
  rows.innerHTML = REP.map((r) => `<div class="rrow${r.base ? ' base' : ''}" data-id="${r.id}"><div class="rname">${r.id}<small>${r.note}</small></div><div class="rtrack"><div class="rfill"></div><div class="rci"></div></div><div class="rval"><b>–</b>${r.cost}</div></div>`).join('');
  function paint(lang) {
    REP.forEach((r) => {
      const el = $(`[data-id="${r.id}"]`, rows), [q, lo, hi] = r[lang];
      $('.rfill', el).style.width = q * 100 + '%';
      const ci = $('.rci', el); ci.style.left = lo * 100 + '%'; ci.style.width = Math.max(.6, (hi - lo) * 100) + '%';
      ci.style.background = q < .08 ? 'var(--ink)' : '';
      $('.rval b', el).textContent = q.toFixed(3);
    });
  }
  $$('.seg button').forEach((b) => b.addEventListener('click', () => { $$('.seg button').forEach((x) => x.setAttribute('aria-pressed', String(x === b))); paint(b.dataset.lang); }));
  const repIO = new IntersectionObserver((e) => { if (e[0].isIntersecting) { paint('all'); repIO.disconnect(); } }, { threshold: .3 });
  repIO.observe(rows);

  /* ---------- What you keep ---------- */
  const GET = [
    ['A report you can trust', 'Quality per language with sample sizes and intervals, cost per 1,000 requests in rupees, latency on named hardware, and a plain recommendation.',
      ['.......', '.####..', '.#....*', '.###..*', '.#...**', '.#####.', '.......']],
    ['An eval suite for each task', 'Your definition of good as versioned files: exact checks, schemas, rubric judges and human labels. Reuse it every time models change.',
      ['.......', '.#.#.#.', '.......', '.#.*.#.', '.......', '.#.#.#.', '.......']],
    ['A bundle you own', 'Adapter or model reference, prompt, schema, deploy configs, checksums and licence notes. Runs on one GPU, in your cloud, or on a laptop to test.',
      ['.......', '.#####.', '.#***#.', '.#***#.', '.#***#.', '.#####.', '.......']],
    ['Training data provenance', 'Every example records where it came from. pord warns, or blocks, before training on frontier-model outputs.',
      ['...#...', '..#.#..', '.#...#.', '#..*..#', '.#...#.', '..#.#..', '...#...']],
    ['A rollout you can undo', 'A local proxy for shadow, 5, 25, 50 and 100 percent, automatic fallback on errors, and one-command rollback. Each stage records who approved it.',
      ['.......', '.#.....', '.##....', '.###**.', '.##....', '.#.....', '.......']],
    ['Nothing leaves your machine', 'No account, no telemetry, and an offline mode that refuses any network call you did not configure.',
      ['.......', '..###..', '.#...#.', '.#####.', '.##*##.', '.#####.', '.......']],
  ];
  const gg = $('#get-grid');
  gg.innerHTML = GET.map(([t, d]) => `<article><canvas></canvas><h3>${t}</h3><p>${d}</p></article>`).join('');
  $$('canvas', gg).forEach((c, i) => window.DotIcon(c, GET[i][2], '#0A0A0A', '#FF5A1F'));
}
