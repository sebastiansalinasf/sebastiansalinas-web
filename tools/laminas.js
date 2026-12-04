// Uso: node laminas.js <spec.json> <carpeta_salida>
// Genera láminas 1080x1350 (formato vertical de carrusel de Instagram) con la identidad del sitio.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const [, , specPath, outDir] = process.argv;
const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
fs.mkdirSync(outDir, { recursive: true });
const F = path.join(__dirname, 'node_modules/@fontsource');
const font = (fam, file, w) => `@font-face{font-family:'${fam}';font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(F, file)).toString('base64')}) format('woff2');}`;
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const rich = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');

const css = `
${font('Cormorant', 'cormorant-garamond/files/cormorant-garamond-latin-500-normal.woff2', 500)}
${font('Cormorant', 'cormorant-garamond/files/cormorant-garamond-latin-600-normal.woff2', 600)}
${font('Inter', 'inter/files/inter-latin-400-normal.woff2', 400)}
${font('Inter', 'inter/files/inter-latin-500-normal.woff2', 500)}
${font('Inter', 'inter/files/inter-latin-600-normal.woff2', 600)}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;font-family:Inter,sans-serif;color:#0B1F3A;background:#F7F5F1;overflow:hidden}
.s{position:relative;width:1080px;height:1350px;padding:96px 92px 120px;display:flex;flex-direction:column}
.dark{background:#0B1F3A;color:#F7F5F1}
.eyebrow{font-size:26px;letter-spacing:.18em;text-transform:uppercase;font-weight:600;color:#B87333}
.dark .eyebrow{color:#D9A877}
.rule{width:96px;height:4px;background:#B87333;margin:34px 0 40px}
h1{font-family:Cormorant,serif;font-weight:600;font-size:104px;line-height:1.02}
h2{font-family:Cormorant,serif;font-weight:600;font-size:76px;line-height:1.05}
p.lead{font-size:38px;line-height:1.45;margin-top:40px;color:#13294B}
.dark p.lead{color:#E8ECF1}
ul{list-style:none;margin-top:12px}
li{font-size:38px;line-height:1.42;padding:22px 0 22px 58px;position:relative;border-bottom:1px solid #E8ECF1}
li:last-child{border-bottom:none}
li::before{content:'';position:absolute;left:4px;top:38px;width:22px;height:22px;background:#B87333;border-radius:3px}
.check li::before{content:'✓';background:none;color:#B87333;font-weight:600;font-size:38px;top:18px}
b{font-weight:600}
.stat{font-family:Cormorant,serif;font-weight:600;font-size:240px;line-height:1;color:#B87333;margin-top:10px}
.box{border:2px solid rgba(184,115,51,.45);border-radius:28px;padding:44px 48px;margin-top:44px;background:#fff;font-size:36px;line-height:1.45}
.dark .box{background:transparent;color:#E8ECF1}
.foot{position:absolute;left:92px;right:92px;bottom:56px;display:flex;justify-content:space-between;font-size:22px;letter-spacing:.08em;color:#6B7A8F}
.dark .foot{color:#AEB8C5}
.grow{flex:1}
.small{font-size:24px;line-height:1.5;color:#6B7A8F;font-style:italic}
.dark .small{color:#AEB8C5}
.cta{font-family:Cormorant,serif;font-size:64px;font-weight:600;margin-top:34px;color:#D9A877}
`;

function slideHtml(s, i, n) {
  const foot = `<div class="foot"><span>SEBASTIANSALINAS.CL</span><span>${i + 1} / ${n}</span></div>`;
  let inner = '';
  if (s.type === 'cover') {
    inner = `<div class="eyebrow">${esc(s.eyebrow)}</div><div class="grow"></div><h1>${rich(s.title)}</h1><div class="rule"></div><p class="lead">${rich(s.subtitle)}</p><div style="height:60px"></div>`;
  } else if (s.type === 'stat') {
    inner = `<div class="eyebrow">${esc(s.eyebrow)}</div><div class="rule"></div><h2>${rich(s.title)}</h2><div class="stat">${esc(s.stat)}</div><p class="lead">${rich(s.text)}</p>${s.box ? `<div class="box">${rich(s.box)}</div>` : ''}`;
  } else if (s.type === 'close') {
    inner = `<div class="eyebrow">${esc(s.eyebrow)}</div><div class="rule"></div><h2>${rich(s.title)}</h2><p class="lead">${rich(s.text)}</p><div class="cta">${esc(s.cta)}</div><div class="grow"></div><p class="small">${esc(s.disclaimer)}</p>`;
  } else {
    inner = `<div class="eyebrow">${esc(s.eyebrow)}</div><div class="rule"></div><h2>${rich(s.title)}</h2>${s.text ? `<p class="lead">${rich(s.text)}</p>` : ''}${s.bullets ? `<ul class="${s.type === 'checklist' ? 'check' : ''}">${s.bullets.map(b => `<li>${rich(b)}</li>`).join('')}</ul>` : ''}${s.box ? `<div class="box">${rich(s.box)}</div>` : ''}`;
  }
  if (!['cover','close'].includes(s.type)) inner = `<div style="margin:auto 0">${inner}</div>`;
  return `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body><div class="s ${s.dark ? 'dark' : ''}">${inner}${foot}</div></body></html>`;
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  const n = spec.slides.length;
  for (let i = 0; i < n; i++) {
    await page.setContent(slideHtml(spec.slides[i], i, n), { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    const overflow = await page.evaluate(() => { const s = document.querySelector('.s'); return s.scrollHeight > 1350; });
    if (overflow) console.warn(`AVISO: la lámina ${i + 1} se desborda`);
    const f = path.join(outDir, `${spec.slug}-${String(i + 1).padStart(2, '0')}.png`);
    await page.screenshot({ path: f });
    console.log(f);
  }
  await browser.close();
})();
