{
  const S = window.DotShapes;
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (q, el = document) => el.querySelector(q);
  const $$ = (q, el = document) => [...el.querySelectorAll(q)];

  /* ---------- Nav colour follows the section under it ---------- */
  const nav = $('#nav');
  const lightSections = $$('.flow, .get, .fit, .offer');
  const darkSolid = $$('.problem, .story, .proof, .close');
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

  /* ---------- Dot drawings (wait for Geist so the wordmark is right) ---------- */
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => {
    const heroEl = $('.hero');
    const hero = new Stipple($('#hero-dots'), { count: 7000, ambient: .06 });
    hero.set(S.heroWord, true);
    const onScroll = () => { hero.scatter = Math.min(1, Math.max(0, window.scrollY / (heroEl.offsetHeight * .85))); };
    addEventListener('scroll', onScroll, { passive: true }); onScroll();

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

  /* ---------- How it works: five panels scrolled sideways ---------- */
  const lang = (t, l, hz) => `<div class="logline"><span>${t}</span><span class="tag${hz ? ' hz' : ''}">${l}</span></div>`;
  const FLOW = [
    { t: 'Capture', h: 'Import the logs you already have.', p: 'Point pord at a JSONL or CSV export. It maps your fields, labels each request by language and script, and prices every task in rupees.',
      c: 'pord import logs.jsonl --map mapping.yaml',
      v: `<p class="vt">logs.jsonl → 1,200 traces</p>
        ${lang('"mera refund abhi tak nahi aaya, order 4471"', 'hinglish', 1)}
        ${lang('"Card payment failed twice, please help"', 'en')}
        ${lang('"मेरा पासवर्ड रीसेट नहीं हो रहा"', 'hi', 1)}
        ${lang('"delivery kab tak hogi? bahut late hai"', 'hinglish', 1)}
        <p class="vt" style="margin-top:auto">Traffic by language</p>
        <div class="split"><div style="width:47%;background:var(--bone);color:var(--ink)">en 47%</div><div style="width:33%;background:var(--hazard);color:var(--ink)">hinglish 33%</div><div style="width:20%;background:var(--hz-soft);color:var(--ink)">hi 20%</div></div>` },
    { t: 'Define good', h: 'Write down what a good answer is.', p: 'Your labels and your rules become a versioned eval suite. A held-out set is locked away so no candidate is ever tuned on it.',
      c: 'pord labels --from labels.csv && pord split --seed 7',
      v: `<p class="vt">eval suite v1 · ticket-classification</p>
        <div class="crit"><i>✓</i>Label matches the human label<small>must pass</small></div>
        <div class="crit"><i>✓</i>Label is one of 14 allowed intents<small>must pass</small></div>
        <div class="crit"><i>✓</i>No language worse than baseline<small>tolerance 2 pts</small></div>
        <div class="crit"><i>✓</i>1,197 human labels attached<small>labels.csv</small></div>
        <p class="vt" style="margin-top:auto">Split, grouped by conversation</p>
        <div class="split"><div style="width:70%;background:var(--ink-3)">train 70%</div><div style="width:15%;background:#2a2a2a">val 15%</div><div style="width:15%;background:var(--hazard);color:var(--ink)">held-out</div></div>` },
    { t: 'Cheapest first', h: 'Try the cheap fixes before anything else.', p: 'pord scores your current model, then a better prompt, then open models you can host, including an Indian one. It stops at the first that passes.',
      c: 'pord candidates --config candidates.yaml',
      v: `<p class="vt">Candidates, cheapest effort first</p>
        <div class="rung"><span>1</span><div><b>Prompt fix</b><small>cheaper hosted model · ₹12.40/1k</small></div><em>fails Hindi</em></div>
        <div class="rung"><span>2</span><div><b>Open model, 9B</b><small>your GPU · ₹9.10/1k</small></div><em>fails Hinglish</em></div>
        <div class="rung"><span>3</span><div><b>Indian open model</b><small>your GPU · ₹11.30/1k</small></div><em>fails English</em></div>
        <div class="rung-end">Nothing cheap passed in every language. Training is worth it for this task.</div>` },
    { t: 'Train if needed', h: 'Train a small model on your own work.', p: 'A LoRA adapter on a small open model, trained on your labels. pord records where every example came from and warns before training on frontier-model outputs.',
      c: 'pord train --base Qwen3.5-4B --method lora',
      v: `<p class="vt">Validation loss · held-out untouched</p>
        <svg class="loss" viewBox="0 0 300 120" preserveAspectRatio="none" aria-hidden="true"><polyline points="0,8 30,40 60,62 90,76 120,86 150,92 180,97 210,100 240,102 270,103 300,104" fill="none" stroke="#FF5A1F" stroke-width="2" vector-effect="non-scaling-stroke"/><line x1="0" y1="119" x2="300" y2="119" stroke="rgba(245,241,234,.2)"/></svg>
        <div class="warn"><p>41% of targets came from a frontier model's outputs.</p><p>✓ Trained on your 1,197 human labels instead.</p></div>
        <div class="kv"><span>Adapter</span><span>38 MB</span><span>Base licence</span><span>Apache 2.0</span></div>` },
    { t: 'Ship', h: 'Ship a model you own, and keep the undo.', p: 'You get a report, a bundle you can run anywhere, and a local proxy that moves traffic in stages a named person approves.',
      c: 'pord rollout --stage shadow --by "you"',
      v: `<p class="vt">bundle-ticket-classification-v1/</p>
        <div class="tree"><b>manifest.json</b>   checksums, licences<br><b>model/</b>          adapter weights<br><b>prompt/  schema/  eval/</b><br><b>deploy/</b>         vLLM config<br><b>REPORT.md</b>       the recommendation</div>
        <div class="pills"><span class="done">shadow</span><span class="done">5%</span><span class="now">25%</span><span>50%</span><span>100%</span></div>
        <p class="vt">Undo: pord rollback --task ticket-classification</p>` },
  ];
  const track = $('#flow-track');
  track.innerHTML = FLOW.map((f, i) => `<article class="panel"><div class="panel-t"><p class="pn">${i + 1}</p><h3>${f.h}</h3><p>${f.p}</p><code><b>$</b> ${f.c}</code></div><div class="viz">${f.v}<p class="illus">Illustrative</p></div></article>`).join('');
  const rail = $('#flow-rail');
  rail.innerHTML = FLOW.map((f, i) => `<li><button data-i="${i}"><span>${i + 1}</span>${f.t}<i></i></button></li>`).join('');
  const flow = $('.flow'), rBtns = $$('button', rail), panels = $$('.panel', track);
  const wide = window.matchMedia('(min-width: 1001px)');
  function flowFrame() {
    if (!wide.matches) { track.style.transform = ''; return; }
    const range = flow.offsetHeight - innerHeight;
    const p = Math.min(1, Math.max(0, (window.scrollY - flow.offsetTop) / range));
    const maxX = track.scrollWidth - innerWidth;
    track.style.transform = `translate3d(${-p * maxX}px,0,0)`;
    const f = p * (FLOW.length - 1), k = Math.round(f);
    rBtns.forEach((b, j) => {
      b.classList.toggle('on', j === k);
      $('i', b).style.width = j < k ? 'calc(100% - 24px)' : j === k ? `calc((100% - 24px) * ${Math.min(1, Math.max(.15, 1 - Math.abs(f - k) * 2))})` : '0';
    });
    panels.forEach((pa, j) => { pa.style.opacity = Math.abs(j - f) > 1.2 ? .35 : 1; });
  }
  addEventListener('scroll', flowFrame, { passive: true });
  addEventListener('resize', flowFrame);
  rBtns.forEach((b, i) => b.addEventListener('click', () => {
    const range = flow.offsetHeight - innerHeight;
    window.scrollTo({ top: flow.offsetTop + range * i / (FLOW.length - 1) + 2, behavior: reduce ? 'auto' : 'smooth' });
  }));
  flowFrame();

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
