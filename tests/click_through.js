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
  await p.evaluate(() => window.WORDS_READY);
  console.log('wordsReady ms', Date.now() - t0);
  await p.waitForTimeout(400); await p.screenshot({ path: 's5_map.png' });
const startOk = await p.evaluate(() => ({
  hasStrip: !!document.querySelector('#startstrip'),
  cards: document.querySelectorAll('#startstrip .startcard').length,
}));
if (!startOk.hasStrip || startOk.cards !== 5) throw new Error('Start strip failed: ' + JSON.stringify(startOk));
await p.click('#startstrip [data-act="starthide"]');
await p.waitForTimeout(150);
if (await p.evaluate(() => !!document.querySelector('#startstrip'))) throw new Error('Start strip did not hide');
await p.click('[data-act="startshow"]');
await p.waitForTimeout(150);
if (!(await p.evaluate(() => !!document.querySelector('#startstrip')))) throw new Error('Start strip did not re-open');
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
  for (const [pid, expCounts] of [['eved', [0, 2, 3]], ['shmita', [0, 5, 8]], ['moadim', [5, 37, 12, 18]]]) {
    await p.click('[data-act="pair"][data-id="' + pid + '"]'); await p.waitForTimeout(200);
    const got = await p.$$eval('.side .tally', es => es.map(e => Array.from(e.querySelectorAll('.chip .n')).reduce((a, x) => a + (+x.innerText), 0)));
    console.log(pid + ':', JSON.stringify(got));
    if (JSON.stringify(got) !== JSON.stringify(expCounts)) errs.push('Expected ' + pid + ' counts ' + JSON.stringify(expCounts) + ', got ' + JSON.stringify(got));
  }
  await go('map');
  const mapDom = await p.evaluate(() => ({ canvases: document.querySelectorAll('canvas.pcan').length, chunks: document.querySelectorAll('.chunk i').length }));
  console.log('mapDom:', JSON.stringify(mapDom));
  if (mapDom.canvases !== 88 || mapDom.chunks !== 0) errs.push('Expected 88 canvas.pcan and 0 .chunk i: ' + JSON.stringify(mapDom));
  const t1 = Date.now(); await p.click('#unitseg button[data-u="par"]'); await p.waitForTimeout(200); await p.click('#unitseg button[data-u="ps"]'); await p.waitForTimeout(200); console.log('toggle ms', Date.now() - t1);
  const pt = await p.evaluate(() => mapCellClientPoint(VIDX['4.5.6']));
  if (!pt) errs.push('mapCellClientPoint(4.5.6) returned null');
  else {
    await p.mouse.move(pt.x, pt.y); await p.waitForTimeout(100);
    const tipTxt = await p.$eval('#tip', e => e.style.display === 'block' ? e.innerText : '');
    if (!tipTxt.includes('דברים ה, ו')) errs.push('Canvas hover tip mismatch: ' + JSON.stringify(tipTxt));
    await p.mouse.click(pt.x, pt.y); await p.waitForTimeout(200); await p.click('#reader .vs.foc mark.nm'); await p.waitForTimeout(200);
  }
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
    // Test Hebrew search
    const s1Ok = jumpTo('אהיה אשר אהיה');
    const searchMatch1 = { ok: s1Ok, ref: V[S.focus] ? BOOK_EN[V[S.focus].b] + '.' + V[S.focus].c + '.' + V[S.focus].v : '', hits: S.search ? S.search.hits.length : 0, drawer: !!document.querySelector('#rsearch') };
    const s2Ok = jumpTo('ארון ברית ה׳');
    const searchMatch2 = { ok: s2Ok, hits: S.search ? S.search.hits.length : 0 };
    const s3Ok = jumpTo('סנה משה');
    const searchMatch3 = { ok: s3Ok, ref: V[S.focus] ? BOOK_EN[V[S.focus].b] + '.' + V[S.focus].c + '.' + V[S.focus].v : '', hits: S.search ? S.search.hits.length : 0, coOnly: !!(S.search && S.search.coOnly) };
    S.search = null; renderReader();
    // Test Jump to pasuk
    const jumped = jumpTo('שמות ו ג');
    const jumpRef = V[S.focus] ? BOOK_EN[V[S.focus].b] + '.' + V[S.focus].c + '.' + V[S.focus].v : '';
    const jumpHash = location.hash;
    // Test override import/export/reset round-trip
    const imported = importOverridesData({ overrides: [{ ref: 'Gen 18:3', i: 1, sc: 'U', s: 'C' }] });
    const exported = buildOverridesPayload();
    store.ov = {}; save(); G.forEach(g => { g.sc = g.sc0; g.s = g.s0; }); render();
    return { ranges: r.length, selfCount, ezek37God: revL.god.length, ayCount, aCount, searchMatch1, searchMatch2, searchMatch3, jumped, jumpRef, jumpHash, imported, exportedCount: exported.count, exportedRef: exported.overrides[0] && exported.overrides[0].ref };
  });
  console.log('regression:', JSON.stringify(reg));
  if (reg.ranges !== 8) errs.push('Expected 8 parsed ranges, got ' + reg.ranges);
  if (reg.selfCount !== 225) errs.push('Expected 225 self-namings across Tanakh, got ' + reg.selfCount);
  if (reg.ezek37God === 0) errs.push('Expected Ezek 37 revelation to classify sc===P under god');
  if (reg.ayCount !== 306 || reg.aCount !== 139) errs.push('Expected AY=306 and A=139, got ' + reg.ayCount + '/' + reg.aCount);
  if (!reg.searchMatch1.ok || reg.searchMatch1.ref !== 'Ex.3.14' || reg.searchMatch1.hits !== 1 || !reg.searchMatch1.drawer) errs.push('Search match 1 failed: ' + JSON.stringify(reg.searchMatch1));
  if (!reg.searchMatch2.ok || reg.searchMatch2.hits !== 30) errs.push('Search match 2 failed: ' + JSON.stringify(reg.searchMatch2));
  if (!reg.searchMatch3.ok || reg.searchMatch3.ref !== 'Ex.3.3' || reg.searchMatch3.hits !== 2 || !reg.searchMatch3.coOnly) errs.push('Search match 3 failed: ' + JSON.stringify(reg.searchMatch3));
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
    c3Tables: document.querySelectorAll('#claim-c3 table').length,
    c4Tables: document.querySelectorAll('#claim-c4 table').length,
    c5Tables: document.querySelectorAll('#claim-c5 table').length,
    c8Tables: document.querySelectorAll('#claim-c8 table').length,
    c10Tables: document.querySelectorAll('#claim-c10 table').length,
    shownBefore: document.querySelectorAll('#claim-c1 .occ .row').length,
    hasShowAll: !!document.querySelector('#claim-c1 [data-act="claimall"]'),
    c2Blind: ((document.querySelector('#claim-c2') || {}).innerText || '').includes('kappa 0.88'),
    c10Blind: ((document.querySelector('#claim-c10') || {}).innerText || '').includes('kappa 0.91')
  }));
  await p.click('#claim-c1 [data-act="claimall"]');
  await p.waitForTimeout(200);
  clm.shownAfter = await p.$$eval('#claim-c1 .occ .row', rs => rs.length);
  console.log('claims:', JSON.stringify(clm));
  if (JSON.stringify(clm.nums) !== JSON.stringify([1,2,3,4,5,6,7,8,9,10,11,12,13])) errs.push('Expected claim numbers 1..13, got ' + JSON.stringify(clm.nums));
  if (clm.groups[0] !== 9 || clm.groups[1] !== 4 || !clm.controlsHeading) errs.push('Expected 9 names + 4 controls with controls heading: ' + JSON.stringify(clm));
  if (clm.counts.c1 !== 1812 || clm.counts.c2 !== 100 || clm.counts.c3 !== 370 || clm.counts.c4 !== 348 || clm.counts.c5 !== 48 || clm.counts.c6 !== 194 || clm.counts.c10 !== 1233 || clm.counts.c11 !== 446) errs.push('Unexpected consolidated claim item counts: ' + JSON.stringify(clm.counts));
  if (clm.claimFocus !== 'c1' || !clm.c1Open || clm.c1Tables !== 2 || clm.c3Tables !== 2 || clm.c4Tables !== 2 || clm.c5Tables !== 2 || clm.c8Tables !== 2 || clm.c10Tables !== 2) errs.push('Legacy alias or multi-table rendering failed: ' + JSON.stringify(clm));
  if (clm.shownBefore !== 1000 || !clm.hasShowAll || clm.shownAfter !== 1812) errs.push('Show all >1,000 items failed: ' + JSON.stringify(clm));
  if (!clm.c2Blind || !clm.c10Blind) errs.push('Missing blind second-reader kappa note in claims: ' + JSON.stringify(clm));
  // Test BHSA phrase-function syntax across all 39 books (vocative, direct objects, non-adjacent Subj, Ps 121:5, construct isolation)
  await p.evaluate(() => { location.hash = '#revelations'; });
  await p.waitForTimeout(300);
  const bhsa = await p.evaluate(() => {
    const at = (bk, ch, vr, idx) => {
      const vi = VIDX[BOOK_EN.indexOf(bk) + '.' + ch + '.' + vr];
      const gs = GV[vi].map(id => G[id]);
      const g = gs[idx];
      return g ? { r: g.r, vb: g.vb >= 0 ? L[g.vb][0] : null, hd: g.hd >= 0 ? L[g.hd][0] : null } : null;
    };
    const torahRest = Array.from(document.querySelectorAll('.panel .rv')).find(el => el.innerText.includes('משמות ו׳ עד סוף התורה, השאר'));
    return {
      gen15_8: at('Gen', 15, 8, 0),
      ex18_15: at('Ex', 18, 15, 0),
      ex33_7: at('Ex', 33, 7, 0),
      ex19_19: at('Ex', 19, 19, 0),
      gen35_15: at('Gen', 35, 15, 0),
      ps121_5_a: at('Ps', 121, 5, 0),
      ps121_5_b: at('Ps', 121, 5, 1),
      ex4_14: at('Ex', 4, 14, 0),
      job29_2: at('Job', 29, 2, 0),
      torahRestHasEx19_19: torahRest ? torahRest.innerText.includes('שמ׳ יט, יט') : null
    };
  });
  console.log('bhsa:', JSON.stringify(bhsa));
  if (!bhsa.gen15_8 || bhsa.gen15_8.r !== 'x') errs.push('Expected Gen 15:8 vocative r=x: ' + JSON.stringify(bhsa.gen15_8));
  if (!bhsa.ex18_15 || bhsa.ex18_15.r !== 'o') errs.push('Expected Ex 18:15 direct object r=o: ' + JSON.stringify(bhsa.ex18_15));
  if (!bhsa.ex33_7 || bhsa.ex33_7.r !== 'o') errs.push('Expected Ex 33:7 direct object r=o: ' + JSON.stringify(bhsa.ex33_7));
  if (!bhsa.ex19_19 || bhsa.ex19_19.r !== 's' || bhsa.ex19_19.vb !== '6030') errs.push('Expected Ex 19:19 r=s vb=6030 (ענה): ' + JSON.stringify(bhsa.ex19_19));
  if (bhsa.torahRestHasEx19_19 !== false) errs.push('Expected Torah revelations rest not to include Ex 19:19: ' + JSON.stringify(bhsa.torahRestHasEx19_19));
  if (!bhsa.gen35_15 || bhsa.gen35_15.r !== 's' || bhsa.gen35_15.vb !== '1696') errs.push('Expected Gen 35:15 r=s vb=1696 (דבר): ' + JSON.stringify(bhsa.gen35_15));
  if (!bhsa.ps121_5_a || bhsa.ps121_5_a.r !== 's' || bhsa.ps121_5_a.vb !== '8104') errs.push('Expected Ps 121:5 first ה׳ r=s vb=8104 (שמר): ' + JSON.stringify(bhsa.ps121_5_a));
  if (!bhsa.ps121_5_b || bhsa.ps121_5_b.r !== 'x') errs.push('Expected Ps 121:5 second ה׳ r=x: ' + JSON.stringify(bhsa.ps121_5_b));
  if (!bhsa.ex4_14 || bhsa.ex4_14.r !== 'g' || bhsa.ex4_14.hd !== '639') errs.push('Expected Ex 4:14 r=g hd=639 (אף): ' + JSON.stringify(bhsa.ex4_14));
  if (!bhsa.job29_2 || bhsa.job29_2.r !== 's' || bhsa.job29_2.vb !== '8104') errs.push('Expected Job 29:2 r=s vb=8104 (שמר): ' + JSON.stringify(bhsa.job29_2));
  // Test full-Tanakh Oaths (שבע) and split word shards hydration
  await p.evaluate(() => { location.hash = '#britot?c=lat'; });
  await p.waitForTimeout(300);
  const fullData = await p.evaluate(() => ({
    britTotal: BRIT.length,
    lateOaths: BRIT.filter(b => b.t === 'o' && b.v >= NL).length,
    lateOathVerses: new Set(BRIT.filter(b => b.t === 'o' && b.v >= NL).map(b => b.v)).size,
    lateDivineOathVerses: new Set(BRIT.filter(b => b.t === 'o' && b.v >= NL && b.kd === 'divine').map(b => b.v)).size,
    oathPanelVisible: Array.from(document.querySelectorAll('.panel h2')).some(h => h.innerText.includes('Oaths')),
    wordsHydrated: V.every(v => Array.isArray(v.w) && v.w.length === v.nw),
  }));
  console.log('fullData:', JSON.stringify(fullData));
  if (fullData.britTotal !== 469 || fullData.lateOaths !== 63 || fullData.lateOathVerses !== 57 || fullData.lateDivineOathVerses !== 21 || !fullData.oathPanelVisible || !fullData.wordsHydrated) {
    errs.push('Full-Tanakh oaths or shard hydration failed: ' + JSON.stringify(fullData));
  }
  console.log('errors:', JSON.stringify(errs));
  await b.close();
  if (errs.length) process.exit(1);
})();
