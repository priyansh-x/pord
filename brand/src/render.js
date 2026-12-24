// Rasterise logo SVGs to PNG and render social images. Run from anywhere: node brand/src/render.js
const { chromium } = require(require.resolve('playwright', { paths: [process.cwd(), __dirname + '/../../video'] }));
const fs = require('fs'), path = require('path');
const B = path.resolve(__dirname, '..');
const FONTS = path.resolve(__dirname, '../../video/node_modules/@fontsource');
const font = (fam, file, w) => `@font-face{font-family:${fam};font-weight:${w};src:url(file://${FONTS}/${file})}`;
const CSS = font('Geist', 'geist-sans/files/geist-sans-latin-400-normal.woff2', 400) + font('Geist', 'geist-sans/files/geist-sans-latin-500-normal.woff2', 500) +
  font('Geist', 'geist-sans/files/geist-sans-latin-600-normal.woff2', 600) + font('GM', 'geist-mono/files/geist-mono-latin-400-normal.woff2', 400) +
  `*{margin:0;box-sizing:border-box}body{font-family:Geist,Inter,sans-serif;-webkit-font-smoothing:antialiased}
   .mono{font-family:GM,monospace}`;
const svg = n => 'file://' + path.join(B, 'logo', n);
const INK = '#0A0A0A', BONE = '#F5F1EA', HZ = '#FF5A1F';

// deterministic dot field: the held-out grid from the launch video
function dots(cols, rows, gap, r, seed, hzShare = .06) {
  let s = seed, o = '';
  const rnd = () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296;
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
    const h = rnd() < hzShare; o += `<circle cx="${i * gap + gap / 2}" cy="${j * gap + gap / 2}" r="${h ? r * 1.35 : r}" fill="${h ? HZ : 'rgba(245,241,234,.5)'}"/>`;
  }
  return `<svg width="${cols * gap}" height="${rows * gap}">${o}</svg>`;
}
const SOCIAL = {
  'og-image-1200x630': [1200, 630, `
    <div style="width:1200px;height:630px;background:${INK};color:${BONE};position:relative;padding:72px 80px">
      <img src="${svg('pord-wordmark-bone.svg')}" style="height:54px">
      <div style="position:absolute;left:80px;bottom:150px;font-size:76px;font-weight:500;letter-spacing:-.045em;line-height:1.02">Own your intelligence.<br><span style="color:rgba(245,241,234,.4)">Stop renting it.</span></div>
      <div class="mono" style="position:absolute;left:80px;bottom:72px;font-size:22px;color:rgba(245,241,234,.55)">local-first · no account · your logs never leave your machine</div>
      <div style="position:absolute;right:72px;top:72px">${dots(10, 8, 34, 6, 7)}</div>
    </div>`],
  'x-header-1500x500': [1500, 500, `
    <div style="width:1500px;height:500px;background:${INK};color:${BONE};position:relative">
      <div style="position:absolute;left:110px;top:120px;font-size:72px;font-weight:500;letter-spacing:-.045em;line-height:1.02">Own your intelligence.<br><span style="color:rgba(245,241,234,.4)">Stop renting it.</span></div>
      <div style="position:absolute;right:80px;top:70px">${dots(11, 10, 34, 6, 11)}</div>
    </div>`],
  'linkedin-banner-1584x396': [1584, 396, `
    <div style="width:1584px;height:396px;background:${INK};color:${BONE};position:relative">
      <div style="position:absolute;left:420px;top:110px;font-size:64px;font-weight:500;letter-spacing:-.045em;line-height:1.02">Own your intelligence.<br><span style="color:rgba(245,241,234,.4)">Stop renting it.</span></div>
      <div style="position:absolute;right:72px;top:62px">${dots(10, 8, 34, 6, 13)}</div>
    </div>`],
  'square-post-1080': [1080, 1080, `
    <div style="width:1080px;height:1080px;background:${HZ};color:${INK};position:relative;padding:88px">
      <img src="${svg('pord-wordmark-on-hazard.svg')}" style="height:64px">
      <div style="position:absolute;left:88px;bottom:200px;font-size:104px;font-weight:500;letter-spacing:-.05em;line-height:1">Could a smaller model do this work?</div>
      <div style="position:absolute;left:88px;bottom:96px;font-size:40px;font-weight:500;color:rgba(10,10,10,.72)">pord tells you. Even when the answer is no.</div>
    </div>`],
  'brand-sheet-1920x1080': [1920, 1080, `
    <div style="width:1920px;height:1080px;background:${BONE};color:${INK};display:grid;grid-template-columns:1.25fr 1fr;gap:0">
      <div style="padding:80px;display:grid;grid-template-rows:auto 1fr 1fr;gap:28px">
        <div class="mono" style="font-size:20px;color:${HZ}">pord · brand assets</div>
        <div style="background:${BONE};border:2px solid rgba(10,10,10,.12);display:grid;place-items:center"><img src="${svg('pord-wordmark-ink.svg')}" style="height:150px"></div>
        <div style="display:grid;grid-template-columns:2fr 1fr 1fr;gap:28px">
          <div style="background:${INK};display:grid;place-items:center"><img src="${svg('pord-wordmark-bone.svg')}" style="height:96px"></div>
          <div style="background:${INK};display:grid;place-items:center"><img src="${svg('pord-app-icon.svg')}" style="height:150px;border-radius:33px"></div>
          <div style="background:${HZ};display:grid;place-items:center"><img src="${svg('pord-mark-on-hazard.svg')}" style="height:170px"></div>
        </div>
      </div>
      <div style="background:${INK};color:${BONE};padding:80px;display:flex;flex-direction:column;gap:40px">
        <div class="mono" style="font-size:20px;color:rgba(245,241,234,.5)">colour</div>
        ${[['Ink', INK, '10 10 10', BONE, 'rgba(245,241,234,.2)'], ['Bone', BONE, '245 241 234', INK, 'transparent'], ['Hazard', HZ, '255 90 31', INK, 'transparent']].map(([n, c, rgb, t, b]) =>
          `<div style="display:flex;align-items:center;gap:28px"><div style="width:120px;height:120px;background:${c};border:2px solid ${b}"></div><div><div style="font-size:40px;font-weight:500;letter-spacing:-.03em">${n}</div><div class="mono" style="font-size:22px;color:rgba(245,241,234,.6)">${c} · rgb ${rgb}</div></div></div>`).join('')}
        <div class="mono" style="font-size:20px;color:rgba(245,241,234,.5);margin-top:16px">type</div>
        <div style="font-size:64px;font-weight:500;letter-spacing:-.04em;line-height:1">Geist</div>
        <div class="mono" style="font-size:36px;margin-top:-20px">Geist Mono</div>
        <div style="font-size:22px;color:rgba(245,241,234,.6);margin-top:auto">Hazard is the only accent. Use it for one thing per frame: the dot, the number, the verdict.</div>
      </div>
    </div>`],
};
(async () => {
  const br = await chromium.launch(); const pg = await br.newPage();
  const shot = async (html, w, h, out, transparent) => {
    await pg.setViewportSize({ width: w, height: h });
    await pg.setContent(`<!DOCTYPE html><html><head><style>${CSS}html,body{background:transparent}</style></head><body>${html}</body></html>`);
    await pg.goto('about:blank').catch(() => {});
    const f = path.join(B, 'tmp.html'); fs.writeFileSync(f, `<!DOCTYPE html><html><head><style>${CSS}html,body{background:transparent}</style></head><body>${html}</body></html>`);
    await pg.goto('file://' + f); await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(100);
    fs.mkdirSync(path.dirname(out), { recursive: true });
    await pg.screenshot({ path: out, omitBackground: !!transparent, clip: { x: 0, y: 0, width: w, height: h } });
  };
  // logos -> png
  const logos = fs.readdirSync(path.join(B, 'logo')).filter(f => f.endsWith('.svg'));
  for (const f of logos) {
    const s = fs.readFileSync(path.join(B, 'logo', f), 'utf8'); const vb = s.match(/viewBox="([^"]+)"/)[1].split(' ').map(Number);
    const ar = vb[2] / vb[3]; const base = f.replace('.svg', '');
    const sizes = ar > 1.2 ? [[800, 'w800'], [2000, 'w2000']] : (f.includes('dot') ? [[512, '512']] : [[180, '180'], [512, '512'], [1024, '1024']]);
    for (const [W, tag] of sizes) {
      const w = W, h = Math.round(W / ar);
      await shot(`<img src="${svg(f)}" style="width:${w}px;height:${h}px;display:block">`, w, h, path.join(B, 'png', `${base}-${tag}.png`), true);
    }
  }
  // favicon sizes
  for (const n of [16, 32, 48, 192]) await shot(`<img src="${svg('pord-icon-dark.svg')}" style="width:${n}px;height:${n}px;display:block">`, n, n, path.join(B, 'favicon', `favicon-${n}.png`), true);
  await shot(`<img src="${svg('pord-app-icon.svg')}" style="width:180px;height:180px;display:block">`, 180, 180, path.join(B, 'favicon', 'apple-touch-icon.png'), true);
  await shot(`<img src="${svg('pord-icon-dark.svg')}" style="width:800px;height:800px;display:block">`, 800, 800, path.join(B, 'social', 'profile-picture-800.png'), false);
  for (const [name, [w, h, html]] of Object.entries(SOCIAL)) await shot(html, w, h, path.join(B, 'social', name + '.png'), false);
  fs.unlinkSync(path.join(B, 'tmp.html'));
  await br.close(); console.log('done');
})();
