// Pinterest pin renderer for The Q Journal (qj) and Florida Home Finds (fhf).
// Usage: node render.js <batch.json> <outdir> [id1,id2]  (run from ~/pins so node_modules/@fontsource resolves)
// Each batch item: {id, tpl: "qj-photo"|"qj-list"|"qj-chart"|"qj-vs"|"fhf-product", ...fields}
// Output: <outdir>/<id>.jpg at 1000x1500. Images are local paths (file://) relative to the batch file.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const FONT_DIR = path.join(__dirname, 'node_modules', '@fontsource');
function face(family, pkg, file, weight) {
  const p = path.join(FONT_DIR, pkg, 'files', file);
  if (!fs.existsSync(p)) return '';
  const b64 = fs.readFileSync(p).toString('base64');
  return `@font-face{font-family:'${family}';src:url(data:font/woff2;base64,${b64}) format('woff2');font-weight:${weight};}`;
}
const FONTS = [
  face('Marcellus', 'marcellus', 'marcellus-latin-400-normal.woff2', 400),
  face('Hanken Grotesk', 'hanken-grotesk', 'hanken-grotesk-latin-400-normal.woff2', 400),
  face('Hanken Grotesk', 'hanken-grotesk', 'hanken-grotesk-latin-600-normal.woff2', 600),
  face('DM Mono', 'dm-mono', 'dm-mono-latin-400-normal.woff2', 400),
  face('Gelasio', 'gelasio', 'gelasio-latin-600-normal.woff2', 600),
  face('Gelasio', 'gelasio', 'gelasio-latin-500-normal.woff2', 500),
  face('DM Sans', 'dm-sans', 'dm-sans-latin-400-normal.woff2', 400),
  face('DM Sans', 'dm-sans', 'dm-sans-latin-600-normal.woff2', 600),
  face('DM Sans', 'dm-sans', 'dm-sans-latin-700-normal.woff2', 700),
].join('\n');

const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const img = (base, p) => 'data:image/' + (p.endsWith('.png') ? 'png' : 'jpeg') + ';base64,' + fs.readFileSync(path.resolve(base, p)).toString('base64');

const QJ = `
:root{--navy:#14202e;--ink:#1a1f26;--brass:#b08d57;--brass-l:#d6b984;--stone:#e8e3db;--muted-d:#a9b3bf;--line-d:#2b3a4d}
body{margin:0;width:1000px;height:1500px;background:var(--navy);color:#fff;font-family:'Hanken Grotesk',sans-serif;overflow:hidden}
.kick{font-family:'DM Mono',monospace;font-size:24px;letter-spacing:.22em;text-transform:uppercase;color:var(--brass-l)}
.h{font-family:'Marcellus',serif;font-weight:400;line-height:1.08;margin:0}
.foot{position:absolute;left:70px;right:70px;bottom:62px;display:flex;justify-content:space-between;align-items:center;font-size:24px}
.foot .b{font-family:'DM Mono',monospace;letter-spacing:.18em;color:var(--muted-d)}
.foot .r{color:var(--brass-l);font-weight:600}
`;

function qjFoot(cta) { return `<div class="foot"><span class="b">THE Q JOURNAL</span><span class="r">${esc(cta || 'Read the guide')} &rarr;</span></div>`; }

const T = {
  'qj-photo': (d, base) => `<style>${QJ}
    .ph{position:absolute;left:0;top:0;width:1000px;height:930px;background:url(${img(base, d.photo)}) center/cover}
    .panel{position:absolute;left:0;right:0;top:870px;bottom:0;background:var(--navy)}
    .rule{position:absolute;left:70px;right:70px;top:870px;height:3px;background:var(--brass)}
    .txt{position:absolute;left:70px;right:70px;top:930px}
    .h{font-size:${d.size || 104}px;margin-top:26px}</style>
    <div class="ph" style="background-position:${d.pos || 'center'}"></div><div class="panel"></div><div class="rule"></div>
    <div class="txt"><div class="kick">${esc(d.kicker)}</div><h1 class="h">${esc(d.headline)}</h1></div>${qjFoot(d.cta)}`,

  'qj-list': (d, base) => `<style>${QJ}
    .ph{position:absolute;left:0;top:0;width:1000px;height:420px;background:url(${img(base, d.photo)}) center/cover}
    .ph:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(20,32,46,0) 40%,var(--navy))}
    .txt{position:absolute;left:70px;right:70px;top:400px}
    .h{font-size:${d.size || 76}px;margin:22px 0 34px}
    .it{display:flex;gap:26px;padding:22px 0;border-top:1px solid var(--line-d)}
    .n{font-family:'Marcellus',serif;font-size:46px;color:var(--brass-l);width:48px;flex:none;line-height:1}
    .t b{display:block;font-size:31px;font-weight:600;margin-bottom:6px}
    .t span{font-size:25px;color:var(--muted-d);line-height:1.35}</style>
    <div class="ph" style="background-position:${d.pos || 'center'}"></div>
    <div class="txt"><div class="kick">${esc(d.kicker)}</div><h1 class="h">${esc(d.headline)}</h1>
    ${d.items.map((it, i) => `<div class="it"><div class="n">${i + 1}</div><div class="t"><b>${esc(it[0])}</b><span>${esc(it[1])}</span></div></div>`).join('')}
    </div>${qjFoot(d.cta)}`,

  'qj-chart': (d, base) => `<style>${QJ}
    .ph{position:absolute;left:0;top:0;width:1000px;height:460px;background:${d.photo ? `url(${img(base, d.photo)}) center/cover` : 'none'}}
    .ph:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(20,32,46,0) 40%,var(--navy))}
    .txt{position:absolute;left:70px;right:70px;top:${d.photo ? 420 : 120}px}
    .h{font-size:${d.size || 96}px;margin:26px 0 20px}
    .sub{font-size:30px;color:var(--muted-d);line-height:1.4;margin-bottom:56px}
    .row{margin-bottom:44px}
    .lab{display:flex;justify-content:space-between;font-size:30px;margin-bottom:16px}
    .lab b{font-weight:600}.lab span{font-family:'DM Mono',monospace;color:var(--brass-l)}
    .bar{height:64px;background:var(--line-d);border-radius:4px;overflow:hidden}
    .bar i{display:block;height:100%;background:linear-gradient(90deg,var(--brass),var(--brass-l))}
    .note{font-size:23px;color:var(--muted-d);margin-top:20px;line-height:1.4}</style>
    <div class="ph" style="background-position:${d.pos || 'center'}"></div><div class="txt"><div class="kick">${esc(d.kicker)}</div><h1 class="h">${esc(d.headline)}</h1><div class="sub">${esc(d.sub)}</div>
    ${d.rows.map(r => `<div class="row"><div class="lab"><b>${esc(r[0])}</b><span>${esc(r[1])}</span></div><div class="bar"><i style="width:${r[2]}%"></i></div></div>`).join('')}
    <div class="note">${esc(d.note)}</div></div>${qjFoot(d.cta)}`,

  'qj-vs': (d, base) => `<style>${QJ}
    .ph{position:absolute;left:0;top:0;width:1000px;height:640px;background:url(${img(base, d.photo)}) center/cover}
    .ph:after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(20,32,46,0) 45%,var(--navy))}
    .top{position:absolute;left:70px;right:70px;top:590px}
    .h{font-size:${d.size || 84}px;margin:20px 0 0}
    .cols{position:absolute;left:70px;right:70px;top:${d.colsTop || 880}px;display:grid;grid-template-columns:1fr 1fr;gap:28px}
    .c{border:1px solid var(--line-d);padding:34px 32px;border-radius:6px}
    .c.alt{background:var(--stone);color:var(--ink);border-color:var(--stone)}
    .c h3{font-family:'Marcellus',serif;font-weight:400;font-size:60px;margin:0 0 22px}
    .c p{font-size:29px;line-height:1.38;margin:0 0 18px}
    .c.alt p{color:#3c3a36}.c p b{font-weight:600}</style>
    <div class="ph" style="background-position:${d.pos || 'center'}"></div>
    <div class="top"><div class="kick">${esc(d.kicker)}</div><h1 class="h">${esc(d.headline)}</h1></div>
    <div class="cols">${[d.a, d.b].map((c, i) => `<div class="c ${i ? 'alt' : ''}"><h3>${esc(c.title)}</h3>${c.lines.map(l => `<p>${esc(l)}</p>`).join('')}</div>`).join('')}</div>${qjFoot(d.cta)}`,

  'fhf-product': (d, base) => `<style>
    :root{--g:#1E3A2F;--c:#F5EFE4;--a:#D9922E}
    body{margin:0;width:1000px;height:1500px;background:var(--c);font-family:'DM Sans',sans-serif;overflow:hidden;color:var(--g)}
    .hd{position:absolute;left:60px;right:60px;top:42px;display:flex;justify-content:space-between;font-size:22px;letter-spacing:.2em;font-weight:600}
    .hd span:last-child{letter-spacing:.05em;font-weight:400;color:#6b6a63}
    .card{position:absolute;left:60px;right:60px;top:100px;height:780px;background:#fff;border-radius:18px;display:flex;align-items:center;justify-content:center;overflow:hidden}
    .card img{max-width:92%;max-height:92%;object-fit:contain}
    .pn{position:absolute;left:0;right:0;top:940px;bottom:0;background:var(--g);color:var(--c);padding:52px 60px 0}
    .k{color:var(--a);font-size:23px;letter-spacing:.2em;font-weight:600;text-transform:uppercase}
    h1{font-family:'Gelasio',serif;font-weight:600;font-size:${d.size || 66}px;line-height:1.12;margin:18px 0 22px}
    .p{font-size:26px;line-height:1.4;opacity:.95}.p b{font-weight:700}
    .ft{position:absolute;left:60px;right:60px;bottom:48px;display:flex;justify-content:space-between;align-items:center;font-size:23px}
    .btn{background:var(--a);color:var(--g);font-weight:700;padding:16px 34px;border-radius:40px;font-size:25px}</style>
    <div class="hd"><span>FLORIDA HOME FINDS</span><span>#ad</span></div>
    <div class="card"><img src="${img(base, d.photo)}"></div>
    <div class="pn"><div class="k">${esc(d.kicker)}</div><h1>${esc(d.headline)}</h1><div class="p"><b>${esc(d.product)}</b> ${esc(d.blurb)}</div>
    <div class="ft"><span>${esc(d.priceLine)}</span><span class="btn">See it &rarr;</span></div></div>`,
};

(async () => {
  const [batchPath, outDir, only] = process.argv.slice(2);
  const base = path.dirname(path.resolve(batchPath));
  let items = JSON.parse(fs.readFileSync(batchPath, 'utf8'));
  if (only) items = items.filter(d => only.split(',').includes(d.id));
  fs.mkdirSync(outDir, { recursive: true });
  const HS = '/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
  const browser = await chromium.launch({ executablePath: fs.existsSync(HS) ? HS : undefined });
  const page = await browser.newPage({ viewport: { width: 1000, height: 1500 } });
  for (const d of items) {
    const html = `<!doctype html><html><head><meta charset="utf-8"><style>${FONTS}</style></head><body>${T[d.tpl](d, base)}</body></html>`;
    await page.setContent(html, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    const png = path.join(outDir, d.id + '.png');
    await page.screenshot({ path: png, clip: { x: 0, y: 0, width: 1000, height: 1500 } });
    console.log('rendered', d.id);
  }
  await browser.close();
})();
