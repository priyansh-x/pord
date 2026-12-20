(function () {
  const S = window.DotShapes;
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const ready = document.fonts ? document.fonts.ready : Promise.resolve();

  ready.then(() => {
    /* Hero: rupees in, owned model out. */
    const hero = new DotField(document.getElementById('hero-dots'), { base: '#0A0A0A', step: 10, size: 2 });
    const heroSeq = [S.rupee, S.chip, S.word];
    let hi = 0;
    hero.setShape(heroSeq[0], true);
    if (!reduce) setInterval(() => { hi = (hi + 1) % heroSeq.length; hero.setShape(heroSeq[hi]); }, 3600);

    /* Problem story: dots follow the active step. */
    const story = new DotField(document.getElementById('story-dots'), { base: '#F5F1EA', step: 11, size: 2.2, idle: 0.08 });
    const readout = document.getElementById('stage-readout');
    const labels = { cloud: 'calls/day → someone else\'s GPU', bars: '₹ per month, 2026', tokens: 'tokens for the same sentence', question: 'is the cheap model good enough?', check: 'proved on held-out traffic' };
    const steps = [...document.querySelectorAll('.step')];
    story.setShape(S.cloud, true);
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (!e.isIntersecting) return;
        steps.forEach((s) => s.classList.toggle('active', s === e.target));
        const k = e.target.dataset.shape;
        story.setShape(S[k]);
        readout.textContent = labels[k];
      });
    }, { rootMargin: '-45% 0px -45% 0px' });
    steps.forEach((s) => io.observe(s));

    /* CTA background wave. */
    const cta = new DotField(document.getElementById('cta-dots'), { base: 'rgba(245,241,234,0.45)', step: 14, size: 1.6, idle: 0.05 });
    cta.setShape(S.field, true);
  });

  /* Copy buttons */
  document.querySelectorAll('[data-copy]').forEach((b) => {
    b.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(b.dataset.copy); } catch (e) { /* clipboard may be blocked */ }
      const hint = b.querySelector('.copy-hint');
      b.classList.add('copied'); hint.textContent = 'copied';
      setTimeout(() => { b.classList.remove('copied'); hint.textContent = 'copy'; }, 1600);
    });
  });

  /* Workflow terminal. Output is abridged from the demo task. */
  const T = [
    { cmd: 'pord import logs.jsonl --map mapping.yaml',
      out: '<span class="d">reading logs.jsonl</span>\n<span class="ok">✓</span> imported 1,200 traces\n<span class="w">!</span> 3 rows skipped: missing output  <span class="d">(see import-errors.jsonl)</span>\n<span class="d">original records kept for audit</span>',
      ex: 'Point pord at a JSONL or CSV export. A small mapping file says which of your fields hold the prompt, output, model and tokens. Nothing leaves your machine.' },
    { cmd: 'pord profile --task ticket-classification',
      out: 'traces      1,197\nmodels      frontier-model (100%)\nlanguages   en 47%   hinglish 33%   hi 20%\ncost        <span class="c">₹ per 1k requests, by language</span>\n<span class="d">token counts estimated where missing (marked)</span>',
      ex: 'See volume, cost in rupees and the language mix before deciding anything. Romanised Hindi and code-mixed Hinglish are labelled separately from English.' },
    { cmd: 'pord labels --from labels.csv && pord split --seed 7',
      out: '<span class="ok">✓</span> 1,197 human labels attached\nsplit       train 70%   validation 15%   held-out 15%\n<span class="d">grouped by conversation, stratified by language</span>\n<span class="w">!</span> hi held-out is small: treat as indicative',
      ex: 'You decide what a good answer is. pord splits the data so the same conversation never lands in both training and testing, and warns when a language has too few examples.' },
    { cmd: 'pord baseline --task ticket-classification',
      out: 'baseline    quality 0.94   <span class="d">(95% CI 0.92–0.96)</span>\n  en        0.96\n  hinglish  0.94\n  hi        0.89\n<span class="d">eval suite v1 recorded with this run</span>',
      ex: 'Your current model is scored on the held-out set first. Every candidate has to beat this, overall and in every language with enough examples.' },
    { cmd: 'pord candidates --config candidates.yaml',
      out: 'prompt-v2        <span class="d">on current model</span>   scored\nopen-model-9b    <span class="d">local endpoint</span>     scored\nindic-model      <span class="d">local endpoint</span>     scored\n<span class="d">outputs cached; reruns skip finished work</span>',
      ex: 'Cheapest fix first: a better prompt, then existing open models (including an Indian one) served wherever you choose. Each is scored the same way, on the same examples.' },
    { cmd: 'pord train --base Qwen3.5-4B --method lora',
      out: '<span class="w">!</span> provenance: 41% of targets are frontier outputs\n  <span class="d">policy=warn · check your provider terms</span>\n<span class="ok">✓</span> using human labels as targets instead\n<span class="ok">✓</span> adapter saved  <span class="d">validation split only, held-out untouched</span>',
      ex: 'Only if nothing cheaper passes. pord trains a small LoRA adapter on your own data, records where every example came from, and warns before training on frontier-model outputs.' },
    { cmd: 'pord report && pord bundle export --target vllm',
      out: 'recommendation  <span class="c">see report.md</span>\nbundle/\n  manifest.json   <span class="d">checksums, base model licence</span>\n  model/  prompt/  schema/  eval/  deploy/\n  provenance.json  REPORT.md',
      ex: 'The report gives a recommendation, which can be "do not switch". The bundle has everything needed to run the winner on one GPU or in your own cloud, and you keep it.' },
  ];
  const tabs = [...document.querySelectorAll('.loop-steps button')];
  const list = document.querySelector('.loop-steps');
  const body = document.getElementById('term-body');
  const explain = document.getElementById('term-explain');
  let ti = 0, timer = null, typing = null;

  function show(i) {
    ti = i;
    tabs.forEach((t, j) => t.setAttribute('aria-selected', String(j === i)));
    explain.textContent = T[i].ex;
    clearInterval(typing);
    const cmd = T[i].cmd;
    if (reduce) { body.innerHTML = `<span class="c">$</span> ${cmd}\n${T[i].out}`; return; }
    let n = 0;
    typing = setInterval(() => {
      n += 2;
      body.innerHTML = `<span class="c">$</span> ${cmd.slice(0, n)}<span class="d">▍</span>`;
      if (n >= cmd.length) { clearInterval(typing); body.innerHTML = `<span class="c">$</span> ${cmd}\n${T[i].out}`; }
    }, 22);
  }
  function auto() { clearInterval(timer); if (!reduce) timer = setInterval(() => show((ti + 1) % T.length), 5600); }
  tabs.forEach((t, i) => t.addEventListener('click', () => { list.classList.add('paused'); clearInterval(timer); show(i); }));
  new IntersectionObserver((e) => { if (e[0].isIntersecting && !list.classList.contains('paused')) { show(ti); auto(); } else clearInterval(timer); }, { threshold: 0.3 }).observe(document.querySelector('.terminal'));
  show(0);

  /* Report — figures from examples/hinglish-support/results/report.md */
  const R = [
    { id: 'baseline', note: 'current frontier model', cost: '₹3.42 / 1k', base: true,
      all: [0.940, 0.915, 0.960], en: [0.963, 0.931, 0.989], hi: [0.887, 0.812, 0.950], hinglish: [0.939, 0.893, 0.977] },
    { id: 'keyword-rules', note: 'local rule classifier', cost: '₹0.00 / 1k',
      all: [0.613, 0.568, 0.652], en: [0.678, 0.620, 0.741], hi: [0.362, 0.300, 0.438], hinglish: [0.671, 0.587, 0.740] },
    { id: 'smollm-lora', note: '135M + LoRA, CPU smoke run', cost: '₹35.56 / 1k',
      all: [0.032, 0.020, 0.048], en: [0.012, 0.002, 0.030], hi: [0.058, 0.033, 0.083], hinglish: [0.043, 0.013, 0.077] },
    { id: 'smollm-local', note: '135M, no training', cost: '₹35.56 / 1k',
      all: [0.017, 0.006, 0.031], en: [0.019, 0.004, 0.044], hi: [0.008, 0.000, 0.021], hinglish: [0.018, 0.003, 0.043] },
  ];
  const rows = document.getElementById('report-rows');
  rows.innerHTML = R.map((r) => `
    <div class="rrow${r.base ? ' base' : ''}" data-id="${r.id}">
      <div class="rname">${r.id}<small>${r.note}</small></div>
      <div class="rtrack"><div class="rfill"></div><div class="rci"></div></div>
      <div class="rval"><b>0.000</b>${r.cost}</div>
    </div>`).join('');
  function paint(lang) {
    R.forEach((r) => {
      const el = rows.querySelector(`[data-id="${r.id}"]`);
      const [q, lo, hi] = r[lang];
      el.querySelector('.rfill').style.width = (q * 100) + '%';
      const ci = el.querySelector('.rci');
      ci.style.left = (lo * 100) + '%'; ci.style.width = Math.max(0.6, (hi - lo) * 100) + '%';
      ci.style.background = q < 0.08 ? 'var(--ink)' : '';
      el.querySelector('.rval b').textContent = q.toFixed(3);
    });
  }
  document.querySelectorAll('.seg button').forEach((b) => b.addEventListener('click', () => {
    document.querySelectorAll('.seg button').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
    paint(b.dataset.lang);
  }));
  R.forEach((r) => { const el = rows.querySelector(`[data-id="${r.id}"]`); el.querySelector('.rfill').style.width = '0%'; });
  new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { paint('all'); o.disconnect(); } }, { threshold: 0.3 }).observe(rows);

  /* Rollout traffic */
  const cv = document.getElementById('traffic');
  const g = cv.getContext('2d');
  const DPR = Math.min(window.devicePixelRatio || 1, 2);
  let share = 0, W = 0, H = 0;
  const pk = [];
  const log = document.getElementById('rollout-log');
  const msgs = {
    0: 'stage=shadow · approved by "your name" · your model sees a copy of every request; users only see the current model',
    5: 'stage=5% · approved by "your name" · fallback to current model on timeout, error or invalid label',
    25: 'stage=25% · approved by "your name" · fallback rate tracked as a health metric',
    50: 'stage=50% · approved by "your name" · shadow comparisons scored with the same eval suite',
    100: 'stage=100% · approved by "your name" · current model kept warm as fallback',
  };
  function fit() { const r = cv.getBoundingClientRect(); W = r.width; H = r.height; cv.width = W * DPR; cv.height = H * DPR; g.setTransform(DPR, 0, 0, DPR, 0, 0); }
  fit(); new ResizeObserver(fit).observe(cv);
  function spawn() {
    const mine = Math.random() * 100 < share;
    pk.push({ x: 0, lane: mine ? 1 : 0, ghost: false, y: H / 2 });
    if (share === 0) pk.push({ x: 0, lane: 1, ghost: true, y: H / 2 });
  }
  let last = 0, acc = 0;
  function draw(t) {
    const dt = Math.min(50, t - last || 16); last = t; acc += dt;
    if (acc > 70) { spawn(); acc = 0; }
    g.clearRect(0, 0, W, H);
    const split = W * 0.32, laneY = [H * 0.27, H * 0.73];
    g.strokeStyle = 'rgba(10,10,10,.14)'; g.lineWidth = 1;
    [0, 1].forEach((l) => { g.beginPath(); g.moveTo(0, H / 2); g.bezierCurveTo(split * 0.8, H / 2, split, laneY[l], split * 1.4, laneY[l]); g.lineTo(W, laneY[l]); g.stroke(); });
    g.font = '12px "Geist Mono", monospace'; g.fillStyle = 'rgba(10,10,10,.55)';
    g.fillText('requests', 4, H / 2 - 10);
    g.fillText('current model', W - 110, laneY[0] - 12);
    g.fillText(share === 0 ? 'your model (shadow)' : 'your model', W - (share === 0 ? 156 : 90), laneY[1] + 22);
    for (let i = pk.length - 1; i >= 0; i--) {
      const p = pk[i];
      p.x += dt * 0.22;
      const k = Math.min(1, Math.max(0, (p.x - split * 0.6) / (split * 0.8)));
      const e = k * k * (3 - 2 * k);
      p.y = H / 2 + (laneY[p.lane] - H / 2) * e;
      if (p.x > W) { pk.splice(i, 1); continue; }
      g.beginPath(); g.arc(p.x, p.y, 4, 0, 6.283);
      if (p.ghost) { g.strokeStyle = '#FF5A1F'; g.setLineDash([2, 2]); g.stroke(); g.setLineDash([]); }
      else { g.fillStyle = p.lane ? '#FF5A1F' : '#0A0A0A'; g.fill(); }
    }
    requestAnimationFrame(draw);
  }
  requestAnimationFrame(draw);
  const stageBtns = [...document.querySelectorAll('.stages button')];
  function setStage(s) {
    share = s;
    stageBtns.forEach((b) => b.setAttribute('aria-checked', String(+b.dataset.s === s)));
    log.textContent = msgs[s];
  }
  stageBtns.forEach((b) => b.addEventListener('click', () => setStage(+b.dataset.s)));
  document.getElementById('rollback').addEventListener('click', () => {
    setStage(0);
    log.textContent = 'rollback · by "your name" · all traffic for ticket-classification returned to the previous route in one step';
  });
  setStage(0);
})();
