// Draws each text item to a transparent PNG with headless Chromium, which
// shapes Devanagari and Telugu correctly. Input: a JSON job file.
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');

const here = __dirname;
const font = (f) => 'data:font/woff2;base64,' + fs.readFileSync(path.join(here, 'fonts', f)).toString('base64');
const job = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const esc = (s) => s.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

const html = `<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:L;font-weight:700;src:url(${font('noto-sans-latin-700-normal.woff2')})}
@font-face{font-family:D;font-weight:700;src:url(${font('noto-sans-devanagari-devanagari-700-normal.woff2')})}
@font-face{font-family:M;src:url(${font('noto-sans-math-math-400-normal.woff2')})}
@font-face{font-family:T;font-weight:700;src:url(${font('noto-sans-telugu-telugu-700-normal.woff2')})}
html,body{margin:0;background:transparent}
.t{display:inline-block;padding:24px 32px;font:700 ${job.size}px/1.35 L,D,T,M;white-space:pre;}
</style>${job.items.map((it, i) => `<div><span class="t" id="i${i}" style="color:${it.color}">${esc(it.text)}</span></div>`).join('')}`;

(async () => {
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 3840, height: 1200 }, deviceScaleFactor: 1 });
await page.setContent(html);
const missing = await page.evaluate(async () => {
  // Fonts load lazily, so ask for each one by name before checking it.
  const want = [['L', 'A3'], ['D', 'क'], ['T', 'త'], ['M', '√']];
  await Promise.all(want.map(([fam, sample]) => document.fonts.load(`${fam === 'M' ? 400 : 700} 40px ${fam}`, sample)));
  await document.fonts.ready;
  return want.filter(([fam]) => ![...document.fonts].some((f) => f.family === fam && f.status === 'loaded'))
    .map(([fam]) => fam);
});
if (missing.length) throw new Error('fonts not loaded: ' + missing.join(', '));
for (let i = 0; i < job.items.length; i++) {
  fs.mkdirSync(path.dirname(job.items[i].out), { recursive: true });
  await page.locator(`#i${i}`).screenshot({ path: job.items[i].out, omitBackground: true });
}
await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
