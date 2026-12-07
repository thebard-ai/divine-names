// Start a server first:  cd site && python3 -m http.server 8765
// Optional: PLAYWRIGHT_PATH (module path) and CHROME_PATH (browser binary).
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright');
(async () => {
  const b = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined, args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: 1440, height: 1000 } });
  const errs = [];
  p.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
  const t0 = Date.now();
  await p.goto('http://localhost:8765/index.html');
  await p.waitForSelector('.prow', { timeout: 30000 });
  console.log('load ms', Date.now() - t0, '| scope:', await p.$eval('#scope', e => e.innerText));
  console.log('chips:', await p.$$eval('#famchips button', bs => bs.map(b => b.innerText.replace(/\s+/g, ' ')).join(' | ')));
  console.log('voices:', await p.$$eval('#voicechips button', bs => bs.map(b => b.innerText.replace(/\s+/g, ' ')).join(' | ')));
  await p.waitForTimeout(400); await p.screenshot({ path: 's5_map.png' });
  const go = async h => { const t = Date.now(); await p.evaluate(x => { location.hash = x; }, h); await p.waitForTimeout(500); return Date.now() - t; };
  for (const h of ['switches', 'voices', 'revelations', 'britot', 'pairs', 'tester', 'claims']) { await go(h); }
  await go('revelations'); await p.screenshot({ path: 's5_rev.png' });
  console.log('lanes:', await p.$$eval('.panel table tbody tr', rs => rs.map(r => r.innerText.replace(/\s+/g, ' '))));
  console.log('rest:', await p.$eval('.rv:last-of-type', e => e.innerText.replace(/\s+/g, ' ').slice(0, 400)));
  await go('britot'); await p.screenshot({ path: 's5_brit.png' });
  console.log('brit:', await p.$$eval('section.panel:first-of-type tbody tr', rs => rs.slice(8).map(r => r.innerText.replace(/\s+/g, ' ').slice(0, 170))));
  console.log('self:', await p.$eval('section.panel:nth-of-type(3) .tally', e => e.innerText.replace(/\s+/g, ' ')), await p.$eval('section.panel:nth-of-type(3) p.note', e => e.innerText));
  console.log('know:', await p.$$eval('section.panel:nth-of-type(4) tbody tr', rs => rs.map(r => r.innerText.replace(/\s+/g, ' '))));
  await go('pairs'); await p.click('[data-act="pair"][data-id="dibrot"]'); await p.waitForTimeout(300);
  console.log('dibrot:', await p.$$eval('.side .tally', es => es.map(e => e.innerText.replace(/\s+/g, ' '))));
  await go('map'); const t1 = Date.now(); await p.click('#unitseg button[data-u="par"]'); await p.waitForTimeout(200); await p.click('#unitseg button[data-u="ps"]'); await p.waitForTimeout(200); console.log('toggle ms', Date.now() - t1);
  const vi = await p.evaluate(() => VIDX['4.5.6']); await p.click('.chunk i[data-v="' + vi + '"]'); await p.waitForTimeout(200); await p.click('#reader .vs.foc mark.nm'); await p.waitForTimeout(200);
  console.log('Deut 5:6 card:', await p.$eval('.card', e => e.innerText.replace(/\s+/g, ' ').slice(0, 200)));
  await p.setViewportSize({ width: 390, height: 800 }); await p.waitForTimeout(200);
  for (const h of ['map', 'revelations', 'britot']) { await go(h); console.log(h, 'mobile scrollWidth', await p.evaluate(() => document.documentElement.scrollWidth)); }
  // Regression checks for full-Tanakh range parsing, sc==='P' self-naming, and revPart sections
  const reg = await p.evaluate(() => {
    const r = parseRanges('Gen 7:16b; Ex 3:1-4:17; 1Sam 17:37-47; Isa 40:1-11; Ps 14; דברי הימים א׳ ט״ז:ח׳-כ״ב; ישעיהו מ:א-יא');
    const selfCount = G.filter(g => sacred(g) && isSelf(g)).length;
    const revL = revInfo(REV.find(x => x.id === 'l21')); // Ezek 37:6 should be in god, not hum
    return { ranges: r.length, selfCount, ezek37God: revL.god.length, ezek37Hum: revL.hum.length };
  });
  console.log('regression:', JSON.stringify(reg));
  if (reg.ranges !== 7) errs.push('Expected 7 parsed ranges, got ' + reg.ranges);
  if (reg.selfCount !== 225) errs.push('Expected 225 self-namings across Tanakh, got ' + reg.selfCount);
  if (reg.ezek37God === 0) errs.push('Expected Ezek 37 revelation to classify sc===P under god');
  await go('revelations');
  const revRests = await p.$$eval('.rv .rvh .rf', es => es.map(e => e.innerText.trim()).filter(t => t.includes('השאר')));
  console.log('revRests:', JSON.stringify(revRests));
  if (revRests.filter(t => t.includes('ביהושע עד מלכים')).length !== 1) errs.push('Duplicate Former Prophets השאר block: ' + JSON.stringify(revRests));
  console.log('errors:', JSON.stringify(errs));
  await b.close();
  if (errs.length) process.exit(1);
})();
