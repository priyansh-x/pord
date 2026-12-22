/* Case studies section. Every figure comes from a file under case-studies/ on the research branch:
   support: case-studies/sources/cursor-support-intent-benchmark-2026-12-21.md (Cursor's 42-system run)
   massive: case-studies/massive-hindi/results/reports/report.md and report-untuned-haiku-baseline.md */
(function () {
  const REPO = 'https://github.com/priyansh-x/pord/blob/claude/practical-dirac-6bo2q7/case-studies/';
  const CASES = {
    support: {
      tab: 'Support tickets',
      langs: [['all', 'All'], ['en', 'English'], ['hi', 'Hindi'], ['hinglish', 'Hinglish']],
      verdict: 'Do not switch',
      line: '42 models tried. Four matched the quality of the model in use today, and each one was stopped by something other than quality.',
      question: 'Can a cheaper model sort customer support messages into 10 types as well as Google\'s Gemini 3.5 Flash-Lite?',
      facts: [['300', 'held-out tickets'], ['3', 'languages: English, Hindi, Hinglish'], ['42', 'models scored'], ['32', 'more on the list, not run (no GPU, quota, gated)']],
      who: 'Run by Cursor on a local CPU, a Colab T4 GPU and Google\'s hosted API.',
      rows: [{"id": "gemini-3.5-flash-lite", "where": "Hosted · Google", "all": 0.94, "mp": 0.92, "en": 0.963, "hi": 0.8875, "hinglish": 0.9388, "cost": "₹3.42", "lat": "747.49", "why": "base", "note": "The model in use today, hosted by Google."}, {"id": "bharat-tiny-v1-fused", "where": "Local CPU", "all": 0.0517, "mp": 0.0333, "en": 0.0669, "hi": 0.0083, "hinglish": 0.0561, "cost": "₹35.56", "lat": "2345.12", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "bharat-tiny-v2", "where": "Local CPU", "all": 0.0217, "mp": 0.0133, "en": 0.044, "hi": 0.0, "hinglish": 0.0026, "cost": "₹35.56", "lat": "2420.73", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "bharat-tiny-v3", "where": "Local CPU", "all": 0.0525, "mp": 0.04, "en": 0.037, "hi": 0.0792, "hinglish": 0.0587, "cost": "₹35.56", "lat": "2761.54", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "falcon3-1b", "where": "Local CPU", "all": 0.5142, "mp": 0.3567, "en": 0.5352, "hi": 0.3542, "hinglish": 0.5816, "cost": "₹35.56", "lat": "1054.59", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more. Licence also unclear."}, {"id": "falcon3-3b", "where": "Local CPU", "all": 0.735, "mp": 0.6467, "en": 0.7676, "hi": 0.4875, "hinglish": 0.8393, "cost": "₹35.56", "lat": "796.6", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more. Licence also unclear."}, {"id": "gemini-3.1-flash-lite", "where": "Hosted · Google", "all": 0.945, "mp": 0.9267, "en": 0.963, "hi": 0.8875, "hinglish": 0.9541, "cost": "₹2.61", "lat": "519.3", "why": "licence", "note": "Matched quality and cost less. Stopped only because Pord reads \"Gemini API terms\" as an unclear licence."}, {"id": "gemma-4-26b-a4b-it", "where": "Hosted · Google", "all": 0.96, "mp": 0.9467, "en": 0.9736, "hi": 0.9375, "hinglish": 0.9541, "cost": "no price", "lat": "671.06", "why": "price", "note": "Matched quality. Google publishes no paid price for Gemma 4, so cost cannot be compared."}, {"id": "gemma-4-31b-it", "where": "Hosted · Google", "all": 0.965, "mp": 0.9533, "en": 0.9789, "hi": 0.9375, "hinglish": 0.9617, "cost": "no price", "lat": "50687.45", "why": "price", "note": "Matched quality, but about 51 s per request. No paid price, so cost cannot be compared."}, {"id": "gemma-4-e2b", "where": "Local CPU", "all": 0.8975, "mp": 0.8633, "en": 0.9366, "hi": 0.7875, "hinglish": 0.9082, "cost": "₹35.56", "lat": "645.3", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "granite-3.3-2b", "where": "Local CPU", "all": 0.7592, "mp": 0.6867, "en": 0.7782, "hi": 0.7083, "hinglish": 0.7628, "cost": "₹35.56", "lat": "820.42", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "granite-4.0-1b", "where": "Local CPU", "all": 0.7617, "mp": 0.6867, "en": 0.7676, "hi": 0.7083, "hinglish": 0.7857, "cost": "₹35.56", "lat": "1103.01", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "granite-4.0-h-1b", "where": "Local CPU", "all": 0.44, "mp": 0.2533, "en": 0.4665, "hi": 0.4, "hinglish": 0.426, "cost": "₹35.56", "lat": "1418.19", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "granite-4.0-h-350m", "where": "Local CPU", "all": 0.4067, "mp": 0.22, "en": 0.419, "hi": 0.3333, "hinglish": 0.4337, "cost": "₹35.56", "lat": "800.13", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "granite-4.0-h-micro", "where": "Local CPU", "all": 0.86, "mp": 0.8133, "en": 0.8838, "hi": 0.775, "hinglish": 0.8776, "cost": "₹35.56", "lat": "1573.4", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "granite-4.0-micro", "where": "Local CPU", "all": 0.82, "mp": 0.76, "en": 0.831, "hi": 0.775, "hinglish": 0.8316, "cost": "₹35.56", "lat": "833.12", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "granite-4.2-3b", "where": "Local CPU", "all": 0.7325, "mp": 0.6433, "en": 0.7465, "hi": 0.5875, "hinglish": 0.801, "cost": "₹35.56", "lat": "1040.43", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "keyword-rules", "where": "Local CPU", "all": 0.6125, "mp": 0.4833, "en": 0.6778, "hi": 0.3625, "hinglish": 0.6709, "cost": "₹0.00", "lat": "0.01", "why": "quality", "note": "Free, but worse in every language."}, {"id": "minicpm5-1b", "where": "Local CPU", "all": 0.4242, "mp": 0.25, "en": 0.4489, "hi": 0.3792, "hinglish": 0.4158, "cost": "₹35.56", "lat": "680.81", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "ministral-3-3b", "where": "Local CPU", "all": 0.7875, "mp": 0.7167, "en": 0.8204, "hi": 0.7875, "hinglish": 0.7398, "cost": "₹35.56", "lat": "1014.74", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "navarasa-2b", "where": "Local CPU", "all": 0.0567, "mp": 0.04, "en": 0.0176, "hi": 0.0708, "hinglish": 0.1046, "cost": "₹35.56", "lat": "3586.94", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more. Licence also unclear."}, {"id": "phi-3-mini", "where": "Local CPU", "all": 0.7467, "mp": 0.6933, "en": 0.7852, "hi": 0.5833, "hinglish": 0.7908, "cost": "₹35.56", "lat": "1184.29", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "phi-3.5-mini", "where": "Local CPU", "all": 0.8008, "mp": 0.74, "en": 0.8134, "hi": 0.675, "hinglish": 0.8597, "cost": "₹35.56", "lat": "1255.02", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "phi-4-mini", "where": "Local CPU", "all": 0.8192, "mp": 0.76, "en": 0.8398, "hi": 0.7625, "hinglish": 0.824, "cost": "₹35.56", "lat": "869.14", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "qwen-0.5b", "where": "Local CPU", "all": 0.5275, "mp": 0.3733, "en": 0.5739, "hi": 0.3875, "hinglish": 0.5459, "cost": "₹35.56", "lat": "399.23", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "qwen-1.5b", "where": "Local CPU", "all": 0.7683, "mp": 0.6933, "en": 0.7852, "hi": 0.6, "hinglish": 0.8469, "cost": "₹35.56", "lat": "975.56", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "qwen2.5-3b", "where": "Local CPU", "all": 0.8325, "mp": 0.7767, "en": 0.8627, "hi": 0.75, "hinglish": 0.8393, "cost": "₹35.56", "lat": "745.38", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more. Licence restricts commercial use."}, {"id": "qwen2.5-coder-1.5b", "where": "Local CPU", "all": 0.675, "mp": 0.57, "en": 0.7183, "hi": 0.425, "hinglish": 0.7653, "cost": "₹35.56", "lat": "900.3", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "qwen3-0.6b", "where": "Local CPU", "all": 0.3, "mp": 0.0667, "en": 0.3239, "hi": 0.3125, "hinglish": 0.2577, "cost": "₹35.56", "lat": "411.21", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "qwen3-1.7b", "where": "Local CPU", "all": 0.635, "mp": 0.5133, "en": 0.6514, "hi": 0.575, "hinglish": 0.648, "cost": "₹35.56", "lat": "1075.7", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "qwen3-4b", "where": "Colab T4 GPU", "all": 0.82, "mp": 0.76, "en": 0.8363, "hi": 0.7125, "hinglish": 0.8622, "cost": "₹35.56", "lat": "not measured", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "qwen3-8b-4bit", "where": "Colab T4 GPU", "all": 0.8425, "mp": 0.79, "en": 0.8363, "hi": 0.8125, "hinglish": 0.8699, "cost": "₹35.56", "lat": "not measured", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "qwen3-8b-lora", "where": "Colab T4 GPU", "all": 0.9625, "mp": 0.95, "en": 0.963, "hi": 0.95, "hinglish": 0.9694, "cost": "₹35.56", "lat": "not measured", "why": "cost", "note": "Matched or beat quality in every language after fine-tuning. Costs more on the default GPU price table."}, {"id": "qwen3.5-0.8b", "where": "Local CPU", "all": 0.6233, "mp": 0.5, "en": 0.6602, "hi": 0.5375, "hinglish": 0.6224, "cost": "₹35.56", "lat": "669.17", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "qwen3.5-2b", "where": "Local CPU", "all": 0.795, "mp": 0.7267, "en": 0.868, "hi": 0.6375, "hinglish": 0.7857, "cost": "₹35.56", "lat": "768.43", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "sarvam-1", "where": "Local CPU", "all": 0.4408, "mp": 0.3167, "en": 0.4401, "hi": 0.4292, "hinglish": 0.449, "cost": "₹35.56", "lat": "2771.16", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more. Licence restricts commercial use."}, {"id": "sarvam-2b-v0.5", "where": "Local CPU", "all": 0.0, "mp": 0.0, "en": 0.0, "hi": 0.0, "hinglish": 0.0, "cost": "₹35.56", "lat": "3779.08", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more. Licence restricts commercial use."}, {"id": "smollm-1.7b", "where": "Local CPU", "all": 0.4792, "mp": 0.3133, "en": 0.5176, "hi": 0.3125, "hinglish": 0.5255, "cost": "₹35.56", "lat": "1263.56", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "smollm-360m", "where": "Local CPU", "all": 0.2842, "mp": 0.1133, "en": 0.2764, "hi": 0.325, "hinglish": 0.2704, "cost": "₹35.56", "lat": "507.79", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "smollm-local", "where": "Local CPU", "all": 0.0167, "mp": 0.01, "en": 0.0194, "hi": 0.0083, "hinglish": 0.0179, "cost": "₹35.56", "lat": "325.71", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "smollm3-3b", "where": "Local CPU", "all": 0.7817, "mp": 0.71, "en": 0.7975, "hi": 0.675, "hinglish": 0.824, "cost": "₹35.56", "lat": "894.79", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}, {"id": "tinyllama-1.1b", "where": "Local CPU", "all": 0.0075, "mp": 0.0, "en": 0.007, "hi": 0.0125, "hinglish": 0.0051, "cost": "₹35.56", "lat": "1793.09", "why": "quality", "note": "Worse than the baseline beyond 2 points in every language, and costs more."}],
      learn: [
        ['Fact', 'No small model off the shelf came close. The best one on a laptop CPU, Gemma 4 E2B, scored 0.898 against 0.940.'],
        ['Fact', 'Fine-tuning worked. Qwen3-8B went from 0.843 to 0.963, at or above the baseline in every language. It still failed: serving it on a GPU costs about 10 times more per request on pord\'s default price table.'],
        ['Fact', 'Indian open models did worst here: sarvam-1 0.441, Navarasa 0.057, Bharat-Tiny 0.052 or less.'],
        ['Opinion', 'Gemini 3.1 Flash-Lite passed every number and was stopped by a licence label the current model already shares. That check is probably too strict.'],
      ],
      example: { text: 'Duplicate checkout ho gaya, extra order dispatch se pehle rok do.', gloss: 'Hinglish: "A duplicate checkout happened, stop the extra order before dispatch."', gold: 'cancel_order',
        answers: [['Qwen3-4B', 'order_delay'], ['Qwen3-8B, 4-bit', 'order_delay'], ['Qwen3-8B + LoRA', 'cancel_order']] },
      caveat: 'Synthetic practice data, not a startup\'s traffic. Its labels were written by a model and no person has checked them, which by itself blocks a switch under pord\'s rules.',
      link: 'support-intent.md',
    },
    massive: {
      tab: 'Voice assistant',
      langs: [['all', 'All'], ['en', 'English'], ['hi', 'Hindi']],
      verdict: 'Do not switch',
      line: 'Every cheaper option was more than 2 points worse in both languages. With a weaker baseline, pord would have said the opposite.',
      question: 'Can a cheaper model sort voice-assistant requests into 60 intents as well as Claude Haiku 5.5 shown 10 similar solved examples?',
      facts: [['5,948', 'held-out requests'], ['2', 'languages: English, Hindi'], ['6', 'candidates scored'], ['4', 'fine-tuning runs still to come']],
      who: 'Run by the research session on a cloud CPU and through Claude Code, and on a Colab T4 GPU.',
      rows: [
        { id: 'Haiku 5.5 + 10 examples', where: 'Hosted · Anthropic', all: .879, en: .885, hi: .873, cost: '₹18.43', lat: '479', why: 'base', note: 'The baseline. Each request shows Claude the 10 most similar training examples.' },
        { id: 'e5-small classifier', where: 'CPU', all: .848, en: .858, hi: .838, cost: '₹0', lat: '12', why: 'quality', note: 'Small embedding model plus a classifier trained on 22,557 labelled examples. About 40 times faster, 3.1 points worse.' },
        { id: 'Character n-gram classifier', where: 'CPU', all: .828, en: .836, hi: .819, cost: '₹0', lat: '0.5', why: 'quality', note: 'Plain text-pattern classifier. Under 1 ms a request, 5.1 points worse.' },
        { id: 'Haiku 5.5, no examples', where: 'Hosted · Anthropic', all: .724, en: .704, hi: .744, cost: '₹17.98', lat: '830', why: 'trap', note: 'The same model without examples. Used as the baseline, it made pord say "switch to the n-gram classifier". Not a candidate.' },
        { id: 'Qwen3-8B, forced labels', where: 'Colab T4 GPU', all: .696, en: .735, hi: .657, cost: '₹35.56', lat: '655', why: 'quality', note: 'Forced to output a valid label. Removed all 56 malformed answers, added 0.3 points.' },
        { id: 'Qwen3-8B, 4-bit', where: 'Colab T4 GPU', all: .693, en: .733, hi: .654, cost: '₹35.56', lat: '618', why: 'quality', note: 'Open model, not trained on this task. 18.6 points worse, weakest in Hindi, and costs more.' },
        { id: 'Qwen3-4B, forced labels', where: 'Colab T4 GPU', all: .615, en: .667, hi: .563, cost: '₹35.56', lat: '319', why: 'quality', note: 'Decoding forced to output a valid label. That removed all 154 malformed answers but added only 0.4 points.' },
        { id: 'Qwen3-4B', where: 'Colab T4 GPU', all: .611, en: .663, hi: .559, cost: '₹35.56', lat: '316', why: 'quality', note: 'Open model, not trained on this task. 154 of its answers were not a valid label.' },
      ],
      learn: [
        ['Fact', 'Tuning the baseline flipped the verdict. Haiku without examples scored 0.724, and pord said switch. With 10 examples it scored 0.879, and pord said do not switch.'],
        ['Fact', 'A tiny classifier trained on labelled examples beat 4B and 8B general models by 13 to 24 points, at a fraction of the cost.'],
        ['Fact', 'Hindi was weaker than English for every cheaper option, by up to 10 points.'],
        ['Opinion', 'Before trusting any "switch" verdict, tune the model you are switching away from. Otherwise the cheap option only beats a weak prompt.'],
      ],
      example: { text: 'olly मुझे जी. एम. टी. में समय बताओ', gloss: 'Hindi: "olly, tell me the time in GMT."', gold: 'datetime_convert',
        answers: [['Haiku, no examples', 'datetime_query'], ['Character n-gram', 'datetime_query'], ['e5-small classifier', 'datetime_query'], ['Haiku + 10 examples', 'datetime_convert']] },
      caveat: 'A public practice set (Amazon MASSIVE, human labels), not a startup\'s traffic. The four fine-tuning runs are still to come.',
      link: 'massive-hindi.md',
    },
  };

  const $ = (s, r = document) => r.querySelector(s);
  const root = $('#cases');
  if (!root) return;
  const panel = $('.c-panel', root);
  let cur = 'support', lang = 'all', showAll = false, open = null;
  const WHY = { base: 'Baseline', quality: 'Fell short', cost: 'Matched · costs more', price: 'Matched · no price', licence: 'Matched · licence', trap: 'Untuned baseline' };

  function render() {
    const c = CASES[cur];
    if (!c.langs.some(([k]) => k === lang)) lang = 'all';
    const base = c.rows.find((r) => r.why === 'base');
    const b = base[lang];
    let rows = c.rows.filter((r) => r.why !== 'base').sort((x, y) => y[lang] - x[lang]);
    const many = rows.length > 10;
    if (many && !showAll) rows = rows.slice(0, 9);
    rows = [base, ...rows];
    const gap = (d) => { const p = Math.round(d * 1000) / 10; return (p > 0 ? '+' : p < 0 ? '−' : '±') + Math.abs(p).toFixed(1) + ' pts'; };
    const lo = 0, sc = (v) => (v - lo) * 100;
    panel.innerHTML = `
      <div class="c-top">
        <div class="c-verdict"><span class="vdot"></span><div><h3>${c.verdict}</h3><p>${c.line}</p></div></div>
        <p class="c-q"><b>The question.</b> ${c.question}</p>
      </div>
      <div class="c-facts">${c.facts.map(([n, t]) => `<div><b>${n}</b><span>${t}</span></div>`).join('')}</div>
      <div class="c-board">
        <div class="c-board-top">
          <div>
            <p class="c-label">Accuracy on held-out data</p>
            <p class="c-legend"><i class="lg-base"></i>Baseline <i class="lg-band"></i>Within 2 points: passes on quality <i class="lg-match"></i>Matched quality <i class="lg-short"></i>Fell short</p>
          </div>
          <div class="seg" role="group" aria-label="Language">${c.langs.map(([k, t]) => `<button data-l="${k}" aria-pressed="${k === lang}">${t}</button>`).join('')}</div>
        </div>
        <div class="c-rows" style="--b:${sc(b)}%;--t:${sc(b - .02)}%">
          ${rows.map((r) => `
          <button class="c-row ${r.why}${open === r.id ? ' open' : ''}" data-id="${r.id}" aria-expanded="${open === r.id}">
            <span class="c-name">${r.id}<small>${r.where}</small></span>
            <span class="c-track"><span class="c-band"></span><span class="c-fill" style="width:${sc(r[lang])}%"></span><span class="c-mark"></span></span>
            <span class="c-val"><b>${r[lang].toFixed(3)}</b>${r.why === 'base' ? 'baseline' : gap(r[lang] - b)} · ${r.cost}</span>
            <span class="c-tag">${WHY[r.why]}</span>
            <span class="c-note">${r.note}${r.lat && r.lat !== 'not measured' ? ` Typical response time: ${(+r.lat).toLocaleString('en-IN', { maximumFractionDigits: 1 })} ms.` : ''}</span>
          </button>`).join('')}
        </div>
        ${many ? `<button class="c-more">${showAll ? 'Show the top 10' : `Show all ${c.rows.length} models`}</button>` : ''}
        <p class="c-hint">Tap a row to see why it passed or failed. The orange line is the baseline; pts is the gap to it in percentage points. Cost is in rupees per 1,000 requests.</p>
      </div>
      <div class="c-two">
        <div class="c-learn"><p class="c-label">What we learned</p>${c.learn.map(([k, t]) => `<p><em class="k-${k.toLowerCase()}">${k}</em>${t}</p>`).join('')}</div>
        <div class="c-ex">
          <p class="c-label">One real example</p>
          <blockquote>${c.example.text}</blockquote>
          <p class="c-gloss">${c.example.gloss}</p>
          <p class="c-gold">Correct answer: <code>${c.example.gold}</code></p>
          <ul>${c.example.answers.map(([m, a]) => `<li class="${a === c.example.gold ? 'ok' : 'no'}"><span>${m}</span><code>${a}</code><i>${a === c.example.gold ? '✓' : '✗'}</i></li>`).join('')}</ul>
          <p class="c-small">One row picked to show a disagreement. It is not the overall result.</p>
        </div>
      </div>
      <div class="c-foot"><p><b>Read this as:</b> ${c.caveat} ${c.who}</p><a class="btn btn-ink" href="${REPO}${c.link}">Read the full study</a></div>`;
  }

  root.addEventListener('click', (e) => {
    const t = e.target.closest('button');
    if (!t) return;
    if (t.dataset.case) { cur = t.dataset.case; open = null; showAll = false; root.querySelectorAll('.c-tabs button').forEach((x) => x.setAttribute('aria-selected', String(x === t))); }
    else if (t.dataset.l) lang = t.dataset.l;
    else if (t.classList.contains('c-more')) { showAll = !showAll; render(); $('.c-board', root).scrollIntoView({ block: 'start' }); return; }
    else if (t.dataset.id) open = open === t.dataset.id ? null : t.dataset.id;
    else return;
    render();
  });
  render();
})();
