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
  // Regression checks for full-Tanakh range parsing, sc==='P' self-naming, revPart sections, AY split, deep links, Jump to pasuk, and override export/import
  const reg = await p.evaluate(() => {
    const r = parseRanges('Gen 7:16b; Ex 3:1-4:17; 1Sam 17:37-47; Isa 40:1-11; Ps 14; דברי הימים א׳ ט״ז:ח׳-כ״ב; ישעיהו מ:א-יא; שמות ו ג');
    const selfCount = G.filter(g => sacred(g) && isSelf(g)).length;
    const revL = revInfo(REV.find(x => x.id === 'l21')); // Ezek 37:6 should be in god, not hum
    const ayCount = G.filter(g => fam(g) === 'AY').length;
    const aCount = G.filter(g => fam(g) === 'A').length;
    // Test Jump to pasuk
    const jumped = jumpTo('שמות ו ג');
    const jumpRef = V[S.focus] ? BOOK_EN[V[S.focus].b] + '.' + V[S.focus].c + '.' + V[S.focus].v : '';
    const jumpHash = location.hash;
    // Test override import/export/reset round-trip
    const imported = importOverridesData({ overrides: [{ ref: 'Gen 18:3', i: 1, sc: 'U', s: 'C' }] });
    const exported = buildOverridesPayload();
    store.ov = {}; save(); G.forEach(g => { g.sc = g.sc0; g.s = g.s0; }); render();
    return { ranges: r.length, selfCount, ezek37God: revL.god.length, ayCount, aCount, jumped, jumpRef, jumpHash, imported, exportedCount: exported.count, exportedRef: exported.overrides[0] && exported.overrides[0].ref };
  });
  console.log('regression:', JSON.stringify(reg));
  if (reg.ranges !== 8) errs.push('Expected 8 parsed ranges, got ' + reg.ranges);
  if (reg.selfCount !== 225) errs.push('Expected 225 self-namings across Tanakh, got ' + reg.selfCount);
  if (reg.ezek37God === 0) errs.push('Expected Ezek 37 revelation to classify sc===P under god');
  if (reg.ayCount !== 306 || reg.aCount !== 139) errs.push('Expected AY=306 and A=139, got ' + reg.ayCount + '/' + reg.aCount);
  if (!reg.jumped || reg.jumpRef !== 'Ex.6.3' || !reg.jumpHash.includes('v=Ex.6.3')) errs.push('Jump/URL sync failed: ' + JSON.stringify(reg));
  if (reg.imported !== 1 || reg.exportedCount !== 1 || reg.exportedRef !== 'Gen 18:3') errs.push('Override export/import failed: ' + JSON.stringify(reg));
  // Test deep-link URL loading via hashchange
  await p.evaluate(() => { location.hash = '#voices?c=lat&s=free&vt=aud&v=Isa.40.1'; });
  await p.waitForTimeout(300);
  const dl = await p.evaluate(() => ({ view: S.view, corpus: S.corpus, slot: S.slot, vtab: S.vtab, focus: BOOK_EN[V[S.focus].b] + '.' + V[S.focus].c + '.' + V[S.focus].v }));
  console.log('deeplink:', JSON.stringify(dl));
  if (dl.view !== 'voices' || dl.corpus !== 'lat' || dl.slot !== 'free' || dl.vtab !== 'aud' || dl.focus !== 'Isa.40.1') errs.push('Deep link restore failed: ' + JSON.stringify(dl));
  await p.evaluate(() => { location.hash = '#revelations'; });
  await p.waitForTimeout(300);
  const revRests = await p.$$eval('.rv .rvh .rf', es => es.map(e => e.innerText.trim()).filter(t => t.includes('השאר')));
  console.log('revRests:', JSON.stringify(revRests));
  if (revRests.filter(t => t.includes('ביהושע עד מלכים')).length !== 1) errs.push('Duplicate Former Prophets השאר block: ' + JSON.stringify(revRests));
  // Test consolidated Claims Tested (1..13, no gaps, controls section, legacy t27->c1 alias, and Show all 1,812 cases)
  await p.evaluate(() => { location.hash = '#claims?cl=t27&co=t27'; });
  await p.waitForTimeout(300);
  const clm = await p.evaluate(() => ({
    nums: TESTS.map(t => t.n),
    groups: [TESTS.filter(t => t.group === 'names').length, TESTS.filter(t => t.group === 'controls').length],
    counts: Object.fromEntries(TESTS.filter(t => t.items && t.items.length).map(t => [t.id, t.items.length])),
    claimFocus: S.claimFocus,
    c1Open: !!S.cOpen.c1,
    controlsHeading: !!document.getElementById('claims-controls'),
    c1Tables: document.querySelectorAll('#claim-c1 table').length,
    c4Tables: document.querySelectorAll('#claim-c4 table').length,
    c10Tables: document.querySelectorAll('#claim-c10 table').length,
    shownBefore: document.querySelectorAll('#claim-c1 .occ .row').length,
    hasShowAll: !!document.querySelector('#claim-c1 [data-act="claimall"]')
  }));
  await p.click('#claim-c1 [data-act="claimall"]');
  await p.waitForTimeout(200);
  clm.shownAfter = await p.$$eval('#claim-c1 .occ .row', rs => rs.length);
  console.log('claims:', JSON.stringify(clm));
  if (JSON.stringify(clm.nums) !== JSON.stringify([1,2,3,4,5,6,7,8,9,10,11,12,13])) errs.push('Expected claim numbers 1..13, got ' + JSON.stringify(clm.nums));
  if (clm.groups[0] !== 9 || clm.groups[1] !== 4 || !clm.controlsHeading) errs.push('Expected 9 names + 4 controls with controls heading: ' + JSON.stringify(clm));
  if (clm.counts.c1 !== 1812 || clm.counts.c2 !== 100 || clm.counts.c4 !== 348 || clm.counts.c6 !== 194 || clm.counts.c10 !== 1233 || clm.counts.c11 !== 446) errs.push('Unexpected consolidated claim item counts: ' + JSON.stringify(clm.counts));
  if (clm.claimFocus !== 'c1' || !clm.c1Open || clm.c1Tables !== 2 || clm.c4Tables !== 2 || clm.c10Tables !== 2) errs.push('Legacy alias or multi-table rendering failed: ' + JSON.stringify(clm));
  if (clm.shownBefore !== 1000 || !clm.hasShowAll || clm.shownAfter !== 1812) errs.push('Show all >1,000 items failed: ' + JSON.stringify(clm));
  console.log('errors:', JSON.stringify(errs));
  await b.close();
  if (errs.length) process.exit(1);
})();
