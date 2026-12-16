const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const { Blob, File } = require('node:buffer');

const page = fs.readFileSync('index.html', 'utf8');
const script = page.match(/<script>([\s\S]*?)<\/script>/)[1];
assert.match(page, /chords — <b>Consonance-ACE · pretrained model<\/b>/);
assert.doesNotMatch(page, /id="(?:referenceComparison|referenceFile|chordPicker|chordEditor|correctedChord|correctionSummary|meter)"/);
assert.match(page, /<h3>Harmony<\/h3>/);
assert.doesNotMatch(page, /Harmony and playback|Key candidates are profile similarities|Tempo is an estimate/);
assert.doesNotMatch(page, /chroma-CQT template matching|Labels are major\/minor estimates/);
assert.equal((page.match(/id="harmonyPlayer"/g) || []).length, 1);
assert.doesNotMatch(page, /id="chordPlayers"|class="chord-interval"/);
function createFrontend(indexedDB){
  const elements = new Map();
  const events = new Map();
  const timers = [];
  const element = id => {
    if (!elements.has(id)) elements.set(id, {
      style: {}, disabled: false, value: '', textContent: '', innerHTML: '',
      attributes: {}, setAttribute(name, value) { this.attributes[name] = value; },
      paused: true, readyState: 0, currentTime: 0, volume: 1, muted: false, error: null,
      pause() { this.paused = true; }, load() { this.readyState = 0; }, async play() { this.paused = false; },
      addEventListener(name, callback) { events.set(`${id}:${name}`, callback); }, click() {}, focus() {}, scrollIntoView() {},
      querySelector(selector) { return element(`${id}:${selector}`); },
      classList: { add() {}, remove() {}, toggle() {} },
      clientWidth: 600, scrollLeft: 0, scrollTop: 0, offsetWidth: 160, offsetHeight: 30,
      getBoundingClientRect() { return { left: 20, top: 200, width: 600 }; },
      getContext: () => new Proxy({}, { get: (_, name) => name === 'createLinearGradient'
        ? () => ({ addColorStop() {} }) : () => {} }),
    });
    return elements.get(id);
  };
  const context = vm.createContext({
    document: { title: 'Sonic Microscopy', getElementById: element, querySelector: element, querySelectorAll: () => [], createElement: () => ({ click() { context.downloaded = this; } }) },
    window: { innerWidth: 1200, indexedDB, print() { context.prints++; }, addEventListener(name, callback) { events.set(name, callback); } }, FormData: class { append() {} },
    Blob,
    setTimeout(callback) { timers.push(callback); }, console,
    URL: { createObjectURL: blob => { context.lastBlob = blob; return 'blob:local-audio'; }, revokeObjectURL(url) { context.revokedUrl = url; } },
    requestAnimationFrame() { return 1; }, cancelAnimationFrame() {},
  });
  vm.runInContext(script, context);
  return { context, element, events, timers };
}
const { context, element, events } = createFrontend();

function memoryStorage(){
  return {
    record: undefined, failWrites: false, holdReads: false, holdWrites: false, pendingWrites: [],
    open(){
      const opening = {};
      queueMicrotask(() => {
        opening.result = {
          close() {},
          transaction: (_, mode) => {
            const request = {}, transaction = { objectStore: () => ({
              get: () => request,
              put: record => { request.value = record; return request; },
            }) };
            const complete = () => {
              if (mode === 'readwrite' && this.failWrites){
                transaction.error = new Error('quota exceeded');
                transaction.onabort();
              } else {
                if (mode === 'readwrite') this.record = request.value;
                request.result = this.record;
                transaction.oncomplete();
              }
            };
            if (mode === 'readonly' && this.holdReads) this.finishRead = complete;
            else if (mode === 'readwrite' && this.holdWrites) this.pendingWrites.push(complete);
            else queueMicrotask(complete);
            return transaction;
          },
        };
        opening.onsuccess();
      });
      return opening;
    },
  };
}
context.prints = 0;
events.get('exportPdf:click')();
assert.equal(context.prints, 0, 'no report is exported before analysis');
const drawDynamics = context.drawDyn;
vm.runInContext('drawDyn = () => {};', context);
assert.equal(context.instrumentName('bass guitar'), 'Bass guitar');
assert.equal(context.instrumentName('MIDI keyboard'), 'MIDI keyboard', 'preserve existing casing after the first letter');
const lowercaseRows = [{ instrument: 'kalimba', score: 0.5 }];
context.instRows(element('nameCheck'), lowercaseRows);
assert.match(element('nameCheck').innerHTML, />Kalimba<\/span>/);
assert.match(element('nameCheck').innerHTML, />0.50<\/span>/);
assert.doesNotMatch(element('nameCheck').innerHTML, /probability the instrument|>50%<\/span>/);
context.familyGroups(element('nameCheck'), [{ family: 'Kalimba', score: 0.5, instruments: lowercaseRows }]);
assert.match(element('nameCheck').innerHTML, />Kalimba<\/span>/);
assert.doesNotMatch(element('nameCheck').innerHTML, /inst-sub/);
for (const name of ['Kalimba', 'Choir', 'Harmonica', 'Accordion', 'Vocal']) {
  context.familyGroups(element('soloCheck'), [{ family: name, score: 0.5,
    instruments: [{ instrument: name.toLowerCase(), score: 0.5 }] }]);
  assert.match(element('soloCheck').innerHTML, new RegExp(`>${name}</span>`));
  assert.doesNotMatch(element('soloCheck').innerHTML, /inst-sub/, 'standalone family has no duplicate child');
  assert.match(element('soloCheck').innerHTML, /width:50.0%/);
}
context.familyGroups(element('soloCheck'), [{ family: 'Woodwinds', score: 0.5,
  instruments: [{ instrument: 'flute', score: 0.5 }] }]);
assert.match(element('soloCheck').innerHTML, /inst-sub/, 'one detection does not shrink a supported family');
assert.match(context.instRowsEl(lowercaseRows), />Kalimba<\/span>/);
const fixture = JSON.parse(fs.readFileSync('analysis.json', 'utf8'));
fixture.global_instruments = [];
context.fixture = fixture;
context.directTempoFixture = { ...fixture, tempo_bpm: 119.0476190476, tempo_method: 'beat_this_direct', tempo_model: 'single_final0', tempo_candidates: [] };
vm.runInContext('render(directTempoFixture)', context);
assert.match(element('keyfacts').innerHTML, /119\.0<small>BPM/);
assert.doesNotMatch(element('keyfacts').innerHTML, /119\.047619/);
assert.match(element('tempoEstimateNote').textContent, /Beat This!/);
assert.equal(element('tempoEstimateNote').hidden, false);
context.emptyFixture = { ...fixture, sections: fixture.sections.map(section => ({ ...section, instruments: [] })) };
vm.runInContext('render(emptyFixture)', context);
assert.match(element('keyfacts').innerHTML, /Reanalyze/, 'historical presence scores do not imply lead roles');

context.leadFixture = {
  ...fixture,
  global_instruments: [{ instrument: 'Marimba, xylophone', score: 0.99 }, { instrument: 'Piano', score: 0.1 }],
  lead_instruments: ['Piano', 'Vocal'],
  sections: [
    { ...fixture.sections[0], start: 0, end: 300, lead_instruments: ['piano'], instruments: [{ instrument: 'Marimba, xylophone', score: 0.9 }, { instrument: 'piano', score: 0.6 }] },
    { ...fixture.sections[0], start: 300, end: 301, lead_instruments: [], instruments: [{ instrument: 'Piano', score: 0.6 }] },
  ],
};
vm.runInContext('render(leadFixture)', context);
assert.match(element('keyfacts').innerHTML, /Lead instrument<\/div><div class="v">Piano · Vocal<\/div>/, 'headline uses independent role predictions');
assert.doesNotMatch(element('keyfacts').innerHTML, /summed across sections/, 'lead card hides the summed percentage');
assert.doesNotMatch(element('keyfacts').innerHTML, /class="note"/, 'summary cards show labels and values without subtext');
assert.match(element('sectionList').innerHTML, /Lead: Piano/, 'section summary shows role prediction rather than top presence scores');
assert.match(element('sectionList').innerHTML, /Lead: -/, 'explicit abstention never falls back to presence');
assert.match(element('sectionList').innerHTML, /Marimba, xylophone/, 'presence rows remain available');
const separateMallets = [{ instrument: 'marimba', score: 0.53 }, { instrument: 'xylophone', score: 0.395 }];
context.separateMalletFixture = { ...context.leadFixture,
  global_instruments: separateMallets,
  family_groups: [{ family: 'Percussion', score: 0.53, instruments: separateMallets }],
  sections: [{ ...context.leadFixture.sections[0], instruments: separateMallets }],
};
vm.runInContext('render(separateMalletFixture)', context);
for (const target of ['globalInst', 'sectionList']) {
  const html = element(target).innerHTML;
  assert.match(html, />Marimba<\/span>/);
  assert.match(html, />Xylophone<\/span>/);
  assert.match(html, />0.53<\/span>/);
  assert.match(html, />0.40<\/span>/);
  assert.doesNotMatch(html, /Marimba, xylophone/);
}
context.vocalLeadFixture = { ...fixture,
  lead_instruments: ['Vocal'],
  global_instruments: [{ instrument: 'Vocal', score: 0.9 }, { instrument: 'Piano', score: 0.5 }],
  sections: [{ ...fixture.sections[0], lead_instruments: ['Vocal', 'Piano'], instruments: [
    { instrument: 'Vocal', score: 0.9 }, { instrument: 'Piano', score: 0.5 }] }],
  family_groups: [{ family: 'Vocal', score: 0.9, instruments: [{ instrument: 'Vocal', score: 0.9 }] }],
};
vm.runInContext('render(vocalLeadFixture)', context);
assert.match(element('keyfacts').innerHTML, /Lead instrument<\/div><div class="v">Vocal<\/div>/,
  'Vocal is a supported role prediction');
assert.match(element('sectionList').innerHTML, /Vocal · Piano/);
assert.match(element('globalInst').innerHTML, />Vocal<\/span>/);
assert.doesNotMatch(element('globalInst').innerHTML, /inst-sub/, 'Vocal family has no duplicate child');
context.leadFixture.sections = [];
context.leadFixture.lead_instruments = [];
vm.runInContext('render(leadFixture)', context);
assert.match(element('keyfacts').innerHTML, /Lead instrument<\/div><div class="v">-<\/div>/, 'empty role selection displays a dash despite global detections');
context.hostileLead = { ...fixture, lead_instruments: ['<img src=x onerror=alert(1)>'], sections: [] };
vm.runInContext('render(hostileLead)', context);
assert.match(element('keyfacts').innerHTML, /&lt;img/);
assert.doesNotMatch(element('keyfacts').innerHTML, /<img/);
assert.throws(() => context.leadInstrumentText({lead_instruments: [null]}), /Invalid lead-instrument/);
vm.runInContext('render(fixture)', context);
assert.match(element('chordSummary').textContent, /Reanalyze/, 'old reports ask for a fresh progression estimate');
context.chordFixture = { ...fixture, main_chord_progression: {
  chords: [{ chord: 'Cmaj', dur: 1 }, { chord: 'Gmaj', dur: 3 }],
  repetitions: 4, coverage: 0.8, status: 'repeated',
} };
vm.runInContext('render(chordFixture)', context);
assert.match(element('chordTrack').innerHTML, /flex:0 0 25%/);
assert.match(element('chordTrack').innerHTML, /flex:0 0 75%/);
assert.match(element('chordTrack').innerHTML, /aria-label="Cmaj, 1.0 seconds per cycle"/);
assert.match(element('chordSummary').textContent, /4 non-overlapping repetitions · 80%/);
context.chordFixture.main_chord_progression = { chords: [], repetitions: 0, coverage: 0, status: 'no_repeat' };
vm.runInContext('render(chordFixture)', context);
assert.equal(element('chordTrack').style.display, 'none');
assert.match(element('chordSummary').textContent, /No recurring chord progression/);

context.expandedChordFixture = { ...fixture, duration_s: 4, chords: [
  { chord: 'Csus2', start: 0, dur: 1 }, { chord: 'Cmaj7', start: 1, dur: 3 },
], main_chord_progression: {
  chords: [{ chord: 'Csus2', dur: 1 }, { chord: 'Cmaj7', dur: 3 }],
  repetitions: 2, coverage: 1, status: 'repeated',
} };
context.expandedAudio = new File(['expanded chords'], 'expanded.wav');
vm.runInContext('render(expandedChordFixture, expandedAudio)', context);
assert.match(element('timedChordTrack').innerHTML, /Csus2/);
assert.match(element('timedChordTrack').innerHTML, /Cmaj7/);
assert.match(element('chordTrack').innerHTML, /Csus2/);
assert.match(element('chordTrack').innerHTML, /Cmaj7/);
element('sectionAudio').readyState = 1;
context.selectChord(1);
assert.equal(element('sectionAudio').currentTime, 1, 'extended chord selection still seeks by interval start');

context.maliciousChordFixture = { ...fixture, main_chord_progression: {
  chords: [{ chord: '<img src=x onerror=alert(1)>', dur: 1 }],
  repetitions: 2, coverage: 1, status: 'repeated',
} };
vm.runInContext('render(maliciousChordFixture)', context);
assert.doesNotMatch(element('chordTrack').innerHTML, /<img/);
assert.match(element('chordTrack').innerHTML, /&lt;img src=x onerror=alert\(1\)&gt;/);
assert.match(element('chordTrack').innerHTML, /aria-label="&lt;img src=x onerror=alert\(1\)&gt;, 1\.0 seconds per cycle"/);
assert.match(element('chordTrack').innerHTML, /data-chord-tooltip="&lt;img src=x onerror=alert\(1\)&gt; · 1\.00s per cycle"/);

vm.runInContext('render(fixture)', context);

const labels = new Map();
context.unclearFixture = { ...fixture, tempo_bpm: null, key: { key: 'Unclear', score: 0 },
  key_candidates: [], key_status: 'unclear', key_reason: 'No usable tonal profile.',
  tempo_reason: 'Too few onsets to estimate a pulse.', tempo_candidates: [] };
vm.runInContext('render(unclearFixture)', context);
assert.match(element('keyfacts').innerHTML, /Unclear/);
assert.doesNotMatch(element('keyfacts').innerHTML, /null|undefined/);
assert.equal(element('keyCands').innerHTML, '');
assert.match(element('keyEstimateNote').textContent, /No usable tonal profile/);
context.ambiguousFixture = { ...fixture, key_status: 'ambiguous', key_reason: 'Key readings disagree.',
  key_alternative: { key: 'A minor' }, tempo_candidates: [{ bpm: 120, strength: .7 }, { bpm: 60, strength: .6 }] };
vm.runInContext('render(ambiguousFixture)', context);
assert.match(element('keyfacts').innerHTML, /Key · ambiguous/);
assert.match(element('keyEstimateNote').textContent, /Alternative reading: A minor/);
assert.match(element('tempoEstimateNote').textContent, /120 BPM, 60 BPM/);
vm.runInContext('render(fixture)', context);
const canvas = element('dynCanvas');
canvas.clientWidth = 600;
canvas.getContext = () => new Proxy({}, { get(_, method) {
  if (method === 'fillText') return (text, x, y) => labels.set(text, y);
  if (method === 'createLinearGradient') return () => ({ addColorStop() {} });
  return () => {};
} });
drawDynamics(fixture);
assert.ok(labels.get('0 dB') < labels.get('-40 dB'), 'louder values plot higher');
context.redraws = 0;
vm.runInContext('drawDyn = () => { redraws++; };', context);
events.get('resize')();
assert.equal(context.redraws, 1, 'resizing redraws the current report');

const delayed = createFrontend();
delayed.context.oldReport = fixture;
delayed.context.newReport = { ...fixture, file: 'latest.wav' };
delayed.context.drawn = [];
vm.runInContext('drawDyn = report => drawn.push(report); render(oldReport); render(newReport); drawn.length = 0;', delayed.context);
delayed.timers[0]();
assert.equal(delayed.context.drawn.length, 0, 'a previous report cannot overwrite the latest chart');
delayed.timers[1]();
assert.equal(delayed.context.drawn[0], delayed.context.newReport, 'the current report still gets its delayed redraw');

let pointMarkers = 0;
canvas.getContext = () => new Proxy({}, { get(_, method) {
  const finite = (...args) => args.forEach(value => {
    if (typeof value === 'number') assert.ok(Number.isFinite(value), `${method} receives finite coordinates`);
  });
  if (method === 'createLinearGradient') return (...args) => { finite(...args); return { addColorStop() {} }; };
  if (method === 'arc') return (...args) => { finite(...args); pointMarkers++; };
  return finite;
} });
for (const points of [[{ t: 0, db: 0 }], [{ t: 0, db: -3 }, { t: 0, db: -10 }], fixture.dynamics_curve]) {
  drawDynamics({ ...fixture, sections: [], dynamics_curve: points });
}
assert.equal(pointMarkers, 1, 'a single measurement remains visible as a point');

const sections = [{ open: false }, { open: true }];
context.document.querySelectorAll = selector => selector === '.section-band' ? sections : [];
events.get('exportPdf:click')();
assert.equal(context.prints, 1, 'export opens the native print dialog');
events.get('beforeprint')();
assert.ok(sections.every(section => section.open), 'PDF includes collapsed sections');
assert.equal(context.document.title, 'Sonic Microscopy - ' + fixture.file);
events.get('beforeprint')(); // repeated events must not replace the original state
events.get('afterprint')();
assert.deepEqual(sections.map(section => section.open), [false, true], 'saving or canceling restores section state');
assert.equal(context.document.title, 'Sonic Microscopy');
assert.equal(context.redraws, 3, 'chart redraws for print and screen widths');
events.get('afterprint')();
assert.equal(context.redraws, 3, 'duplicate cleanup is harmless');


{
  const evidence = createFrontend();
  const report = JSON.parse(JSON.stringify(fixture));
  report.sections[0].articulation = { metrics: { median_ioi_s: null }, terms: [],
    verdict: 'Articulation unavailable: digital silence.' };
  evidence.context.report = report;
  vm.runInContext('render(report)', evidence.context);
  assert.match(evidence.element('sectionList').innerHTML, /Articulation unavailable: digital silence\./);
  report.sections[0].articulation.verdict = '<img src=x onerror=alert(1)>';
  vm.runInContext('render(report)', evidence.context);
  assert.match(evidence.element('sectionList').innerHTML, /&lt;img/);
  assert.doesNotMatch(evidence.element('sectionList').innerHTML, /<img/);
  report.sections[0].articulation = { terms: [] };
  vm.runInContext('render(report)', evidence.context);
  assert.match(evidence.element('sectionList').innerHTML, /no distinctive articulation detected/);
}

async function run() {
  {
    const aceUi = createFrontend();
    const aceLabels = ['C:maj7', 'D:sus2', 'F:(1,b3,5,b7)/b3'];
    const report = { ...JSON.parse(JSON.stringify(fixture)), duration_s: 6,
      chords: aceLabels.map((chord, index) => ({ chord, start: index * 2, dur: 2 })),
      main_chord_progression: { chords: aceLabels.map(chord => ({ chord, dur: 2 })),
        repetitions: 2, coverage: 1, status: 'repeated' } };
    aceUi.context.aceReport = report;
    vm.runInContext('render(aceReport)', aceUi.context);
    for (const label of aceLabels) {
      assert.ok(aceUi.element('timedChordTrack').innerHTML.includes(label), `${label} remains intact in the timed display`);
      assert.ok(aceUi.element('chordTrack').innerHTML.includes(label), `${label} remains intact in the recurring progression`);
    }
    aceUi.context.selectChord(2);
    assert.equal(vm.runInContext('selectedChord', aceUi.context), 2);

    aceUi.events.get('exportPdf:click')();
    aceUi.events.get('beforeprint')();
    for (const label of aceLabels) {
      assert.ok(aceUi.element('timedChordTrack').innerHTML.includes(label), `${label} survives print preparation`);
      assert.ok(aceUi.element('chordTrack').innerHTML.includes(label), `${label} survives print preparation in the progression`);
    }
    aceUi.events.get('afterprint')();
    aceUi.events.get('exportJson:click')();
    const exported = JSON.parse(await aceUi.context.lastBlob.text());
    assert.deepEqual(exported.chords.map(run => run.chord), aceLabels, 'JSON export preserves ACE Harte labels exactly');
    assert.deepEqual(exported.main_chord_progression.chords.map(chord => chord.chord), aceLabels,
      'JSON export preserves recurring ACE Harte labels exactly');
  }

  {
    const silenceUi = createFrontend();
    const silence = JSON.parse(JSON.stringify(fixture));
    silence.global_dynamics = { mean_db: null, range_db: null, status: 'unavailable', reason: 'digital_silence' };
    silence.dynamics_curve = silence.dynamics_curve.map(point => ({ ...point, db: null }));
    silence.sections = silence.sections.map(section => ({ ...section, dynamics: {
      mean_db: null, min_db: null, max_db: null, marking: null,
      status: 'unavailable', reason: 'digital_silence',
    } }));
    silenceUi.context.silence = silence;
    silenceUi.context.fixture = fixture;
    silenceUi.context.prints = 0;
    vm.runInContext('render(silence)', silenceUi.context);
    assert.match(silenceUi.element('keyfacts').innerHTML, /Dynamic range<\/div><div class="v">Unavailable<\/div>/,
      'digital silence has no numeric overview range');
    assert.match(silenceUi.element('sectionList').innerHTML, /Dynamics unavailable: digital silence\./,
      'section summary and detail explain unavailable dynamics');
    assert.match(silenceUi.element('sectionList').innerHTML, />Unavailable<\/span>/);
    assert.doesNotMatch(silenceUi.element('sectionList').innerHTML, /ff — fortissimo|mean <b|>null<\/span>/,
      'silent sections do not show a loud marking or null dB values');
    assert.equal(silenceUi.element('dynUnavailable').style.display, 'block');
    assert.equal(silenceUi.element('dynCanvas').style.display, 'none', 'null dB points are never drawn');
    assert.equal(silenceUi.element('dynLegend').style.display, 'none');
    assert.equal(silence.instrument_analysis, undefined, 'historical dynamics-only silence has no instrument-silence status');
    const historicalLead = silenceUi.element('keyfacts').innerHTML.match(/<div class="fact"><div class="k">Lead instrument<\/div><div class="v">([^<]+)/);
    assert.ok(historicalLead && historicalLead[1] !== 'Unavailable', 'dynamics-only historical reports keep their saved instrument headline');
    assert.match(silenceUi.element('sectionList').innerHTML, /mandolin/i,
      'dynamics-only historical reports keep their saved section instruments');

    silenceUi.events.get('exportJson:click')();
    const exportedSilence = JSON.parse(await silenceUi.context.lastBlob.text());
    assert.equal(exportedSilence.global_dynamics.range_db, null, 'JSON export keeps explicit null measurements');
    assert.deepEqual(exportedSilence.dynamics_curve.map(point => point.t), silence.dynamics_curve.map(point => point.t),
      'JSON export preserves all dynamics timestamps');
    assert.ok(exportedSilence.dynamics_curve.every(point => point.db === null));
    assert.equal(exportedSilence.sections[0].dynamics.mean_db, null);
    assert.equal(exportedSilence.sections[0].dynamics.min_db, null);
    assert.equal(exportedSilence.sections[0].dynamics.max_db, null);
    assert.equal(exportedSilence.sections[0].dynamics.marking, null);
    assert.equal(exportedSilence.sections[0].dynamics.status, 'unavailable');
    assert.equal(exportedSilence.sections[0].dynamics.reason, 'digital_silence');

    silenceUi.events.get('exportPdf:click')();
    silenceUi.events.get('beforeprint')();
    assert.equal(silenceUi.context.prints, 1);
    assert.equal(silenceUi.element('dynUnavailable').style.display, 'block', 'PDF keeps the unavailable chart message');
    assert.equal(silenceUi.element('dynCanvas').style.display, 'none');
    silenceUi.events.get('afterprint')();
    assert.equal(silenceUi.element('dynUnavailable').style.display, 'block');
    vm.runInContext('render(fixture)', silenceUi.context);
    assert.equal(silenceUi.element('dynUnavailable').style.display, 'none', 'a later historical report restores the normal chart');
    assert.notEqual(silenceUi.element('dynCanvas').style.display, 'none');
    assert.match(silenceUi.element('sectionList').innerHTML, /mean <b/);
  }

  {
    const legacyUi = createFrontend();
    const numericZero = JSON.parse(JSON.stringify(fixture));
    numericZero.global_dynamics = { mean_db: 0, range_db: 0 };
    numericZero.dynamics_curve = numericZero.dynamics_curve.map(point => ({ ...point, db: 0 }));
    numericZero.sections = numericZero.sections.map(section => ({ ...section, dynamics: {
      mean_db: 0, min_db: 0, max_db: 0, marking: 'p',
    } }));
    legacyUi.context.numericZero = numericZero;
    vm.runInContext('render(numericZero)', legacyUi.context);
    assert.match(legacyUi.element('keyfacts').innerHTML, /Dynamic range<\/div><div class="v">0<small>dB<\/small><\/div>/,
      'legacy numeric zero is not inferred to mean digital silence');
    assert.match(legacyUi.element('sectionList').innerHTML, />p<\/span>/);
    assert.equal(legacyUi.element('dynUnavailable').style.display, 'none');
    assert.notEqual(legacyUi.element('dynCanvas').style.display, 'none');
  }

  {
    const instrumentSilenceUi = createFrontend();
    const instrumentSilenceStorage = memoryStorage();
    const report = JSON.parse(fs.readFileSync('analysis.json', 'utf8'));
    report.instrument_analysis = { status: 'unavailable', reason: 'digital_silence' };
    report.global_instruments = [];
    report.family_groups = [];
    report.techniques.percussive_harmonic_ratio = 0;
    report.sections = report.sections.map(section => ({ ...section, instruments: [], family_uncertainty: [],
      instrument_techniques: [], articulation: { ...section.articulation } }));
    instrumentSilenceUi.context.instrumentSilence = report;
    vm.runInContext('render(instrumentSilence)', instrumentSilenceUi.context);

    assert.match(instrumentSilenceUi.element('keyfacts').innerHTML,
      /Lead instrument<\/div><div class="v">Unavailable<\/div>/,
      'explicit instrument unavailability replaces the lead headline');
    assert.doesNotMatch(instrumentSilenceUi.element('keyfacts').innerHTML, /Articulation/,
      'time signature replaces the articulation headline for all reports');
    assert.match(instrumentSilenceUi.element('globalInst').innerHTML,
      /No instrument evidence is available: digital silence\. Instrument models were not run\./,
      'global instrument area explains the unavailable evidence');
    assert.doesNotMatch(instrumentSilenceUi.element('globalInst').innerHTML, /inst-row|fam-block/);
    assert.match(instrumentSilenceUi.element('sectionList').innerHTML,
      /No instrument evidence: digital silence/,
      'collapsed section summary has no prediction headline');
    assert.match(instrumentSilenceUi.element('sectionList').innerHTML,
      /No instrument evidence is available: digital silence\. Instrument models were not run\./,
      'section detail explains the unavailable evidence');
    assert.doesNotMatch(instrumentSilenceUi.element('sectionList').innerHTML,
      /inst-row|fam-block|TAGGER-DETECTED TECHNIQUES/,
      'instrument, family and tagger predictions are not rendered');

    instrumentSilenceUi.events.get('exportJson:click')();
    const exported = JSON.parse(await instrumentSilenceUi.context.lastBlob.text());
    assert.deepEqual(exported.instrument_analysis, { status: 'unavailable', reason: 'digital_silence' });
    assert.deepEqual(exported.global_instruments, []);
    assert.deepEqual(exported.family_groups, []);
    assert.ok(exported.sections.every(section => section.instruments.length === 0
      && section.family_uncertainty.length === 0 && section.instrument_techniques.length === 0));

    instrumentSilenceUi.events.get('exportPdf:click')();
    instrumentSilenceUi.events.get('beforeprint')();
    assert.match(instrumentSilenceUi.element('globalInst').innerHTML, /Instrument models were not run/,
      'print keeps the global no-evidence explanation');
    assert.match(instrumentSilenceUi.element('sectionList').innerHTML, /Instrument models were not run/,
      'print keeps section no-evidence explanations');
    instrumentSilenceUi.events.get('afterprint')();

    const saveUi = createFrontend(instrumentSilenceStorage);
    await vm.runInContext('restoration', saveUi.context);
    saveUi.context.silenceReport = report;
    saveUi.context.silenceAudio = new File(['silent audio'], 'silence.wav');
    vm.runInContext('render(silenceReport, silenceAudio)', saveUi.context);
    await vm.runInContext('saveAnalysis()', saveUi.context);
    const restoredUi = createFrontend(instrumentSilenceStorage);
    await vm.runInContext('restoration', restoredUi.context);
    assert.match(restoredUi.element('keyfacts').innerHTML,
      /Lead instrument<\/div><div class="v">Unavailable<\/div>/,
      'restored new reports retain the explicit instrument-unavailable state');
    assert.match(restoredUi.element('globalInst').innerHTML, /Instrument models were not run/);
  }

  const pilot = createFrontend();
  const timed = { ...fixture, duration_s: 8, chords: [
    { chord: 'Cmaj', start: 0, dur: 2 }, { chord: 'Gmaj', start: 2, dur: 6 },
  ], main_chord_progression: { chords: [{ chord: 'Gmaj', dur: 6 }, { chord: 'Cmaj', dur: 2 }],
    repetitions: 2, coverage: 1, status: 'repeated' } };
  const original = JSON.stringify(timed);
  pilot.context.timed = timed;
  pilot.context.pilotAudio = new File(['pilot recording'], 'pilot.wav');
  for (const end of [7.96, 8.04, 8.05]) {
    const precise = { ...timed, chords: [
      { chord: 'Cmaj', start: 0, dur: 2 }, { chord: 'Gmaj', start: 2, dur: end - 2 },
    ] };
    pilot.context.precise = precise;
    vm.runInContext('render(precise, pilotAudio)', pilot.context);
    const widths = [...pilot.element('timedChordTrack').innerHTML.matchAll(/flex:0 0 ([\d.]+)%/g)]
      .map(match => Number(match[1]));
    assert.ok(Math.abs(widths[0] - 200 / end) < 1e-10, 'precise timeline extent survives rounded duration');
    assert.ok(Math.abs(widths[1] - 100 * (end - 2) / end) < 1e-10);
  }
  pilot.context.endpoint = { ...timed, chords: [
    { chord: 'Cmaj', start: 0, dur: 8.01 }, { chord: 'Gmaj', start: 8.01, dur: 0.03 },
  ] };
  vm.runInContext('render(endpoint, pilotAudio)', pilot.context);
  assert.match(pilot.element('timedChordTrack').innerHTML, /data-chord-tooltip="Gmaj · 8\.01–8\.04s"/);
  const width = parseFloat(pilot.element('timedChordTrack').style.width);
  assert.ok(width * .03 / 8.04 >= 24 + 4*11, 'even the shortest chord label has room at default zoom');
  pilot.context.selectChord(1);
  pilot.element('sectionAudio').readyState = 1;
  pilot.events.get('sectionAudio:loadedmetadata')();
  assert.equal(pilot.element('sectionAudio').currentTime, 8.01, 'pending selection seeks after audio loads');
  for (const last of [
    { chord: 'Gmaj', start: 2, dur: 98 },
    { chord: 'Gmaj', start: 2, dur: Infinity },
    { chord: null, start: 2, dur: 5.96 },
  ]) {
    pilot.context.badExtent = { ...timed, chords: [timed.chords[0], last] };
    vm.runInContext('render(badExtent, pilotAudio)', pilot.context);
    assert.match(pilot.element('timedChordTrack').innerHTML, /flex:0 0 25%/);
  }
  vm.runInContext('render(timed, pilotAudio)', pilot.context);
  pilot.element('sectionAudio').readyState = 1;
  vm.runInContext('activeSection = selectedSection = 0;', pilot.context);
  pilot.events.get('timedChordTrack:click')({ target: { closest: () => ({ dataset: { chordIndex: '1' } }) } });
  assert.equal(vm.runInContext('activeSection', pilot.context), 'chord:1', 'chord selection switches to its looping interval');
  assert.match(pilot.element('timedChordTrack').innerHTML, /aria-controls="harmonyPlayer"/);
  assert.equal(pilot.element('sectionAudio').currentTime, 2);
  assert.equal(JSON.stringify(timed), original, 'selection leaves predictions unchanged');
  assert.match(pilot.element('keyfacts').innerHTML, /^\s*<div class="fact"><div class="k">Time signature/);
  assert.doesNotMatch(pilot.element('keyfacts').innerHTML, /Articulation/);
  for (const label of ['Cmaj', 'Gmaj']) {
    const color = pilot.context.chordColor(label);
    assert.ok(pilot.element('timedChordTrack').innerHTML.includes(color));
    assert.ok(pilot.element('chordTrack').innerHTML.includes(color), 'colors agree across reordered chord views');
  }
  assert.notEqual(pilot.context.chordColor('Cmaj'), pilot.context.chordColor('Gmaj'));
  pilot.events.get('exportJson:click')();
  const exported = JSON.parse(await pilot.context.lastBlob.text());
  assert.deepEqual(exported, timed, 'JSON export keeps original report fields without correction metadata');

  for (const track of ['timedChordTrack', 'chordTrack']) {
    const trackEl = pilot.element(track), viewport = pilot.element(track+'Viewport');
    const base = parseFloat(trackEl.style.width);
    viewport.scrollLeft = 100;
    pilot.events.get(track+'ZoomIn:click')();
    assert.equal(parseFloat(trackEl.style.width), base*1.5);
    assert.equal(viewport.scrollLeft, (100+300-20)*1.5-300+20, 'zoom preserves the viewport center');
    pilot.events.get(track+'ZoomOut:click')();
    assert.equal(parseFloat(trackEl.style.width), base);
    let prevented = 0;
    const event = key => ({ key, preventDefault() { prevented++; } });
    pilot.events.get(track+'Viewport:keydown')(event('+'));
    assert.equal(parseFloat(trackEl.style.width), base*1.5);
    pilot.events.get(track+'Viewport:keydown')(event('-'));
    assert.equal(parseFloat(trackEl.style.width), base);
    assert.equal(prevented, 2);
    const wheel = { deltaY: -80, deltaMode: 0, clientX: 100, preventDefault() { prevented++; } };
    pilot.events.get(track+'Viewport:wheel')(wheel);
    assert.equal(parseFloat(trackEl.style.width), base, 'plain wheel keeps native scrolling');
    pilot.events.get(track+'Viewport:wheel')({...wheel, ctrlKey:true});
    assert.ok(parseFloat(trackEl.style.width) > base);
    pilot.events.get(track+'Viewport:wheel')({...wheel, metaKey:true});
    assert.equal(prevented, 4, 'only modified wheel zoom is consumed');
    pilot.context.zoomChords(track, 1e100);
    assert.equal(parseFloat(trackEl.style.width), 16000000, 'extreme zoom stays within browser layout limits');
    pilot.context.zoomChords(track, 1e-100);
    assert.equal(parseFloat(trackEl.style.width), 560, 'zoom out fits the viewport');
    assert.equal(pilot.element(track+'ZoomOut').disabled, true);
    pilot.events.get(track+'Reset:click')();
    assert.equal(parseFloat(trackEl.style.width), base);
    assert.equal(viewport.scrollLeft, 0);
    const target = { closest: () => ({ dataset: { chordTooltip: 'Gmaj · 2.00–8.00s' },
      getBoundingClientRect: () => ({left:1100, top:200}) }) };
    pilot.events.get(track+'Viewport:pointerover')({target});
    assert.equal(pilot.element('chordTooltip').hidden, false);
    assert.equal(pilot.element('chordTooltip').textContent, 'Gmaj · 2.00–8.00s');
    assert.equal(pilot.element('chordTooltip').style.left, '1028px', 'tooltip stays inside screen');
    pilot.events.get(track+'Viewport:scroll')();
    assert.equal(pilot.element('chordTooltip').hidden, true);
    pilot.events.get(track+'Viewport:focusin')({target});
    assert.equal(pilot.element('chordTooltip').hidden, false, 'keyboard focus reveals interval');
    pilot.events.get(track+'Viewport:focusout')();
    assert.equal(pilot.element('chordTooltip').hidden, true);
  }
  pilot.context.noChord = { ...timed, chords:[{chord:'N',start:0,dur:.02},{chord:'Cmaj',start:.02,dur:7.98}],
    main_chord_progression:{chords:[{chord:'N',dur:1},{chord:'Cmaj',dur:7}],repetitions:2,coverage:1,status:'repeated'} };
  vm.runInContext('render(noChord)', pilot.context);
  for (const track of ['timedChordTrack', 'chordTrack']) {
    const html = pilot.element(track).innerHTML;
    assert.match(html, /--chord-color:var\(--bg2\)/);
    assert.match(html, /<span class="name"><\/span>/, 'no chord is an empty muted rectangle');
    assert.match(html, /data-chord-tooltip="No chord · /, 'empty rectangle keeps its accessible interval');
  }
  assert.equal(parseFloat(pilot.element('timedChordTrack').style.width), 560, 'tiny no-chord gap does not overzoom the default view');
  pilot.context.unknownChord = {...timed, chords:[{chord:'X',start:0,dur:8}]};
  vm.runInContext('render(unknownChord)', pilot.context);
  assert.match(pilot.element('timedChordTrack').innerHTML, /data-chord-tooltip="Unclear · 0.00–8.00s"/);
  assert.match(pilot.element('timedChordTrack').innerHTML, /<span class="name">Unclear<\/span>/);
  assert.notEqual(pilot.context.chordColor('N'), pilot.context.chordColor('X'), 'unsupported harmony is distinct from no chord');
  {
    const viewport = pilot.element('chordTrackViewport');
    Object.defineProperty(viewport, 'clientWidth', {configurable:true, get() {return this.hidden ? 0 : 600;}});
    viewport.hidden = true;
    pilot.context.resetChordZoom('chordTrack', [{chord:'Cmaj',dur:8}], 8);
    assert.equal(viewport.hidden, false);
    assert.equal(parseFloat(pilot.element('chordTrack').style.width), 560, 'an empty view is shown before its width is measured');
    pilot.events.get('chordTrackZoomIn:click')();
    assert.equal(parseFloat(pilot.element('chordTrack').style.width), 840, 'first zoom works after empty-to-populated transition');
  }
  vm.runInContext('render(timed)', pilot.context);
  assert.equal(pilot.element('sectionAudio').src, '', 'reports without audio cannot play stale audio');

  const storage = memoryStorage();
  const firstVisit = createFrontend(storage);
  await vm.runInContext('restoration', firstVisit.context);
  assert.equal(vm.runInContext('currentResult', firstVisit.context), null, 'first visit has no report');
  firstVisit.context.audioFile = new File(['saved audio'], 'clip.mp3');
  firstVisit.context.fetch = async () => ({ ok: true, json: async () => fixture });
  await vm.runInContext('runAnalysis(audioFile)', firstVisit.context);
  assert.equal(storage.record.result.file, fixture.file);
  assert.equal(await storage.record.audio.text(), 'saved audio');
  assert.match(firstVisit.element('persistenceNote').textContent, /Report and audio saved/);

  const reopened = createFrontend(storage);
  const restoredPlayers = fixture.sections.map((_, index) => ({
    querySelector: selector => reopened.element(`restored-${index}:${selector}`),
    addEventListener() {},
    closest: () => reopened.element(`restored-details-${index}`),
    classList: { toggle() {} },
  }));
  reopened.context.document.querySelectorAll = selector => selector === '.section-player' ? restoredPlayers : [];
  await vm.runInContext('restoration', reopened.context);
  assert.equal(reopened.element('report').style.display, 'block', 'startup restores without a request');
  assert.equal(vm.runInContext('currentResult.file', reopened.context), fixture.file);
  assert.equal(reopened.element('sectionAudio').src, 'blob:local-audio', 'restored audio feeds the section player');
  assert.match(reopened.element('persistenceNote').textContent, /including audio for section playback/);
  reopened.element('sectionAudio').readyState = 1;
  await reopened.context.playSection(0);
  assert.equal(reopened.element('sectionAudio').paused, false, 'restored audio can play');
  assert.equal(reopened.element('sectionAudio').currentTime, fixture.sections[0].start);
  assert.equal(restoredPlayers[0].querySelector('.section-play').disabled, false);

  const previous = storage.record;
  firstVisit.context.fetch = async () => ({ ok: false, json: async () => ({ error: 'decoder failed' }) });
  await vm.runInContext('runAnalysis(audioFile)', firstVisit.context);
  assert.equal(storage.record, previous, 'failed analysis preserves the saved report and audio');
  storage.failWrites = true;
  firstVisit.context.fetch = async () => ({ ok: true, json: async () => ({ ...fixture, file: 'next.mp3' }) });
  await vm.runInContext('runAnalysis(audioFile)', firstVisit.context);
  assert.equal(storage.record, previous, 'failed storage preserves the previous pair');
  assert.equal(vm.runInContext('currentResult.file', firstVisit.context), 'next.mp3');
  assert.equal(firstVisit.element('statusText').textContent, 'idle', 'storage failure does not fail analysis');
  assert.match(firstVisit.element('persistenceNote').textContent, /could not save/);
  storage.failWrites = false;
  await vm.runInContext('runAnalysis(audioFile)', firstVisit.context);
  assert.equal(storage.record.result.file, 'next.mp3', 'next success replaces the saved pair');

  for (const result of [{}, { ...fixture, key_candidates: null }]){
    storage.record = { result, audio: new File(['audio'], 'clip.mp3') };
    const corrupt = createFrontend(storage);
    await vm.runInContext('restoration', corrupt.context);
    assert.equal(vm.runInContext('currentResult', corrupt.context), null);
    assert.equal(corrupt.element('report').style.display, 'none');
    assert.match(corrupt.element('persistenceNote').textContent, /could not be restored/);
  }
  const unavailable = createFrontend();
  await vm.runInContext('restoration', unavailable.context);
  assert.match(unavailable.element('persistenceNote').textContent, /storage may be unavailable/);

  storage.record = previous;
  storage.holdReads = true;
  const racing = createFrontend(storage);
  await new Promise(resolve => setImmediate(resolve));
  racing.context.newResult = { ...fixture, file: 'newer.mp3' };
  vm.runInContext('render(newResult)', racing.context);
  storage.finishRead();
  await vm.runInContext('restoration', racing.context);
  assert.equal(vm.runInContext('currentResult.file', racing.context), 'newer.mp3', 'late restore cannot replace a newer analysis');

  {
    const whole = createFrontend();
    whole.context.report = { ...fixture, duration_s: 40, chords: [], sections: [
      {...fixture.sections[0], start:10, end:20}, {...fixture.sections[0], start:30, end:40},
    ] };
    whole.context.audioFile = new File(['audio'], 'whole.wav');
    const sectionPlayers = [0, 1].map(index => ({
      querySelector: selector => whole.element(`section-${index}:${selector}`),
      addEventListener: (name, callback) => whole.events.set(`section-${index}:${name}`, callback),
      closest: () => whole.element(`section-${index}-details`),
      classList: {toggle() {}},
    }));
    const harmony = whole.element('harmonyPlayer');
    harmony.id = 'harmonyPlayer'; harmony.dataset = {};
    harmony.querySelector = selector => whole.element(`harmony:${selector}`);
    whole.context.document.querySelectorAll = selector => selector === '.section-player' ? [...sectionPlayers, harmony] : [];
    vm.runInContext('render(report, audioFile)', whole.context);
    const audio = whole.element('sectionAudio');
    assert.equal(harmony.querySelector('.section-play').disabled, true);
    audio.duration = 40; audio.readyState = 1;
    whole.events.get('sectionAudio:loadedmetadata')();
    assert.equal(harmony.querySelector('.section-play').disabled, false);
    assert.equal(Number(harmony.querySelector('.section-seek').max), 40);
    await whole.context.playSection(0);
    audio.currentTime = 18;
    await whole.context.playSection(-1);
    assert.equal(audio.currentTime, 18, 'whole recording continues from the section playback position');
    assert.equal(harmony.querySelector('.section-play').attributes['aria-label'], 'Pause recording');
    audio.currentTime = 21;
    whole.context.playbackTick();
    assert.equal(audio.paused, false, 'Harmony can play past the previous section boundary');
    await whole.context.playSection(-1);
    assert.equal(audio.paused, true);
    const key = value => ({ key:value, target: {closest:selector => selector === '.section-player' ? harmony : null}, preventDefault() {} });
    whole.events.get('keydown')(key('ArrowRight'));
    assert.equal(audio.currentTime, 26);
    whole.events.get('keydown')(key('ArrowLeft'));
    assert.equal(audio.currentTime, 21);
    whole.events.get('keydown')(key(' '));
    await new Promise(resolve => setImmediate(resolve));
    assert.equal(audio.paused, false);
    whole.events.get('keydown')(key(' '));
    assert.equal(audio.paused, true);
    whole.events.get('keydown')(key('m'));
    assert.equal(audio.muted, true);
    whole.events.get('keydown')(key('ArrowUp'));
    assert.equal(audio.muted, false);
    assert.equal(audio.volume, .05);
    whole.events.get('harmony:.section-seek:input')({target:{value:'35'}});
    assert.equal(audio.currentTime, 35);
    whole.events.get('harmony:.section-restart:click')();
    assert.equal(audio.currentTime, 0);
    audio.currentTime = 39;
    whole.events.get('keydown')(key('ArrowRight'));
    assert.equal(audio.currentTime, 40, 'Harmony seeking clamps to recording end');
    assert.equal(audio.paused, true);
    await whole.context.playSection(-1);
    assert.equal(audio.currentTime, 0, 'whole recording restarts from its end');
    whole.events.get('harmony:.section-volume:input')({target:{value:'.6'}});
    assert.equal(audio.volume, .6);
    assert.equal(audio.muted, false);
    audio.currentTime = 15;
    const pan = {key:'ArrowRight', target:{closest:selector => selector === '.chord-timeline' ? {} : null},
      preventDefault() {throw new Error('Timeline arrows must keep native scrolling');}};
    whole.events.get('keydown')(pan);
    assert.equal(audio.currentTime, 15, 'focused timeline arrows never seek audio');
    await whole.context.playSection(1);
    audio.currentTime = 40;
    whole.context.playbackTick();
    assert.equal(audio.paused, true, 'switching back to sections restores their playback bounds');
    const previousBinding = whole.events.get('harmony:.section-play:click');
    whole.context.bindSectionPlayers();
    assert.equal(whole.events.get('harmony:.section-play:click'), previousBinding, 'static Harmony controls bind only once');
    whole.context.report = {...whole.context.report, duration_s:12};
    vm.runInContext('render(report, audioFile)', whole.context);
    audio.duration = 12; audio.readyState = 1;
    whole.events.get('sectionAudio:loadedmetadata')();
    assert.equal(Number(harmony.querySelector('.section-seek').max), 12, 'new recording uses its current duration');
    whole.events.get('harmony:.section-seek:input')({target:{value:'99'}});
    assert.equal(audio.currentTime, 12, 'bound controls cannot retain the previous recording range');
  }

  {
    const follow = createFrontend();
    follow.context.report = {...fixture, duration_s:8, sections:[], chords:[
      {chord:'C:maj',start:0,dur:1.25}, {chord:null,start:1.25,dur:.75},
      {chord:'X',start:2,dur:2}, {chord:'N',start:4,dur:4},
    ]};
    follow.context.audioFile = new File(['audio'], 'follow.wav');
    const harmony = follow.element('harmonyPlayer');
    harmony.id = 'harmonyPlayer'; harmony.dataset = {};
    harmony.querySelector = selector => follow.element('harmony:'+selector);
    const viewport = follow.element('timedChordTrackViewport');
    viewport.clientLeft = 1;
    const buttons = [0, 2, 3].map((index, position) => {
      const button = follow.element('chord-'+index);
      button.dataset = {chordIndex:String(index)};
      button.removeAttribute = name => {delete button.attributes[name];};
      button.setAttribute('aria-pressed', 'false');
      button.getBoundingClientRect = () => ({left:40+900*position-viewport.scrollLeft,
        right:200+900*position-viewport.scrollLeft});
      return button;
    });
    follow.context.document.querySelectorAll = selector => selector === '.section-player' ? [harmony]
      : selector === '#timedChordTrack [data-chord-index]' ? buttons : [];
    vm.runInContext('render(report, audioFile)', follow.context);
    const audio = follow.element('sectionAudio');
    audio.duration = 8; audio.readyState = 1;
    follow.events.get('sectionAudio:loadedmetadata')();
    const marked = () => buttons.filter(button => button.attributes['aria-current'] === 'true').map(button => Number(button.dataset.chordIndex));
    assert.deepEqual(marked(), [], 'loading audio does not mark a chord before a player is selected');
    await follow.events.get('harmony:.section-play:click')();
    assert.deepEqual(marked(), [0], 'main playback highlights its first chord');
    audio.currentTime = 1.25;
    follow.events.get('sectionAudio:timeupdate')();
    assert.deepEqual(marked(), [], 'exact interval end and invalid chord gaps clear the highlight');
    audio.currentTime = 2;
    follow.context.animatePlayback();
    assert.deepEqual(marked(), [2], 'animation follows the next interval at its exact start, using original indices');
    assert.ok(viewport.scrollLeft > 0, 'offscreen current chord scrolls horizontally into view');
    const bounds = buttons[1].getBoundingClientRect();
    assert.ok(bounds.left >= 21 && bounds.right <= 621, 'current chord fits within the viewport');
    assert.equal(vm.runInContext('selectedChord', follow.context), null, 'following playback never selects a loop');
    assert.ok(buttons.every(button => button.attributes['aria-pressed'] === 'false'), 'loop selection remains separate from current playback');
    const pan = viewport.scrollLeft;
    follow.context.playbackTick();
    assert.equal(viewport.scrollLeft, pan, 'same chord does not repeatedly scroll the timeline');
    await follow.context.playSection(-1);
    follow.events.get('sectionAudio:pause')();
    assert.deepEqual(marked(), [2], 'pause retains the chord at the current position');
    follow.events.get('harmony:.section-seek:input')({target:{value:'0.5'}});
    assert.deepEqual(marked(), [0], 'paused backward seeking updates the highlight');
    assert.ok(buttons[0].getBoundingClientRect().left >= 21, 'backward seeking scrolls the chord back into view');
    follow.events.get('harmony:.section-seek:input')({target:{value:'5'}});
    assert.deepEqual(marked(), [3], 'explicit no-chord interval can be current');
    follow.events.get('harmony:.section-restart:click')();
    assert.deepEqual(marked(), [0], 'restart immediately highlights the first chord');
    follow.context.selectChord(2);
    assert.deepEqual(marked(), [2], 'selected looping chord is also current');
    assert.equal(audio.paused, false, 'selecting a chord starts paused playback');
    audio.currentTime = 4.01;
    follow.context.playbackTick();
    assert.equal(audio.currentTime, 2, 'following preserves loop bounds');
    assert.deepEqual(marked(), [2], 'loop wrap never marks the next chord');
    follow.events.get('harmonyFullRecording:click')();
    audio.currentTime = 4;
    follow.context.playbackTick();
    assert.deepEqual(marked(), [3], 'released loop follows full recording again');
    audio.currentTime = 8; audio.ended = true;
    follow.events.get('sectionAudio:ended')();
    assert.deepEqual(marked(), [], 'recording end clears the highlight');
    audio.ended = false;
    await follow.context.playSection(-1);
    assert.deepEqual(marked(), [0], 'replay restores the highlight');
    audio.error = new Error('decode failed');
    follow.events.get('sectionAudio:error')();
    assert.deepEqual(marked(), [], 'audio failure clears the current chord');
    audio.error = null;
    follow.context.updatePlayers();
    follow.context.setAudioFile(new File(['replacement'], 'next.wav'));
    assert.deepEqual(marked(), [], 'replacing the audio clears the previous highlight');
    follow.context.report = {...follow.context.report, chords:[]};
    vm.runInContext('render(report, audioFile)', follow.context);
    audio.readyState = 1;
    await follow.context.playSection(-1);
    assert.deepEqual(marked(), [], 'reports without timed chords still play normally');
  }

  {
    const loop = createFrontend();
    loop.context.report = {...fixture, duration_s:8, sections:[{...fixture.sections[0],start:0,end:8}], chords:[
      {chord:'C:maj',start:0,dur:1.25}, {chord:'X',start:1.25,dur:2.75}, {chord:'N',start:4,dur:4},
    ]};
    loop.context.audioFile = new File(['audio'], 'loops.wav');
    const section = loop.element('sectionPlayer');
    const harmony = loop.element('harmonyPlayer');
    for (const [index, player] of [section, harmony].entries()){
      player.id = index === 0 ? 'sectionPlayer' : 'harmonyPlayer';
      player.dataset = {};
      player.querySelector = selector => loop.element(player.id+':'+selector);
      player.closest = () => loop.element(player.id+'Details');
    }
    loop.context.document.querySelectorAll = selector => selector === '.section-player' ? [section, harmony] : [];
    vm.runInContext('render(report, audioFile)', loop.context);
    const audio = loop.element('sectionAudio');
    assert.equal(harmony.querySelector('.section-play').disabled, true);
    loop.context.selectChord(0);
    audio.readyState = 1; audio.duration = 8;
    loop.events.get('sectionAudio:loadedmetadata')();
    assert.equal(harmony.querySelector('.section-play').disabled, false);
    assert.equal(harmony.querySelector('.player-time').textContent, '0.00s / 1.25s');
    assert.equal(audio.paused, false, 'pending chord selection starts playback once audio loads');
    audio.currentTime = 1.26;
    loop.context.playbackTick();
    assert.equal(audio.currentTime, 0, 'playing chord returns to its own start at its end');
    assert.equal(audio.paused, false, 'loop continues playing');
    audio.currentTime = .6;
    await loop.context.playSection('chord:0');
    assert.equal(audio.paused, true);
    await loop.context.playSection('chord:0');
    assert.equal(audio.currentTime, .6, 'pause/resume retains position within the interval');
    loop.context.selectChord(1);
    assert.equal(audio.paused, false, 'switching chords preserves playing state');
    assert.match(loop.element('harmonyCaption').textContent, /Loop · Unclear · 1.25–4.00s/);
    assert.equal(harmony.querySelector('.section-seek').max, 2.75);
    assert.equal(audio.currentTime, 1.25, 'another chord starts at its own beginning');
    assert.equal(harmony.querySelector('.section-play').attributes['aria-pressed'], 'true');
    audio.currentTime = 4;
    loop.context.playbackTick();
    assert.equal(audio.currentTime, 1.25, 'nonzero loop start is preserved');
    const key = key => ({key, target:{closest:selector => selector === '.section-player' ? harmony : null}, preventDefault(){}});
    loop.events.get('keydown')(key('ArrowRight'));
    assert.equal(audio.currentTime, 1.25, 'keyboard seeking stays within a playing loop');
    loop.events.get('keydown')(key(' '));
    assert.equal(audio.paused, true);
    loop.events.get('harmonyPlayer:.section-seek:input')({target:{value:'99'}});
    assert.equal(audio.currentTime, 4, 'paused seek clamps to interval end without starting playback');
    loop.events.get('keydown')(key(' '));
    assert.equal(audio.currentTime, 1.25, 'play at the end restarts the loop');
    loop.events.get('harmonyPlayer:.section-restart:click')();
    assert.equal(audio.currentTime, 1.25);
    loop.events.get('harmonyPlayer:.section-volume:input')({target:{value:'.4'}});
    assert.equal(audio.volume, .4);
    loop.context.selectChord(2);
    assert.equal(harmony.querySelector('.section-seek').max, 4);
    audio.currentTime = 8; audio.paused = true; audio.ended = true;
    loop.events.get('sectionAudio:ended')();
    await new Promise(resolve => setImmediate(resolve));
    assert.equal(audio.currentTime, 4, 'the last interval loops even at the native audio end');
    assert.equal(audio.paused, false);
    audio.ended = false;
    const position = audio.currentTime;
    await loop.events.get('harmonyFullRecording:click')();
    assert.equal(audio.currentTime, position, 'releasing the loop retains playback position');
    assert.equal(audio.paused, false);
    assert.equal(loop.element('harmonyFullRecording').hidden, true);
    assert.equal(loop.element('harmonyCaption').textContent, 'Full recording');
    assert.equal(harmony.querySelector('.section-seek').max, 8);
    audio.currentTime = 5;
    loop.context.playbackTick();
    assert.equal(audio.currentTime, 5, 'full recording playback releases the chord loop');
    loop.events.get('timedChordTrack:click')({target:{closest:() => ({dataset:{chordIndex:'1'}})}});
    assert.equal(audio.currentTime, 1.25, 'clicking a chord during main playback seeks immediately');
    assert.equal(audio.paused, false, 'clicking a chord during main playback automatically plays its interval');
    assert.equal(loop.element('harmonyFullRecording').hidden, false, 'return button is available in chord playback');
    audio.currentTime = 2;
    loop.context.selectChord(1);
    assert.equal(audio.currentTime, 1.25, 'clicking the selected chord restarts its interval');
    assert.equal(audio.paused, false, 'clicking the selected chord keeps playback running');
    await loop.context.playSection('chord:1');
    assert.equal(audio.paused, true);
    audio.currentTime = 2.5;
    await loop.events.get('harmonyFullRecording:click')();
    assert.equal(audio.currentTime, 2.5, 'return from a paused chord retains its current position');
    assert.equal(audio.paused, false, 'return from a paused chord automatically plays the main track');
    assert.equal(vm.runInContext('activeSection', loop.context), -1);
    assert.equal(vm.runInContext('selectedSection', loop.context), -1);
    assert.equal(vm.runInContext('selectedChord', loop.context), null);
    await loop.context.playSection(0);
    audio.currentTime = 8;
    loop.context.playbackTick();
    assert.equal(audio.paused, true, 'ordinary section playback still stops at its boundary');
    audio.play = async () => {throw new Error('codec failure');};
    loop.context.selectChord(0);
    await new Promise(resolve => setImmediate(resolve));
    assert.match(harmony.querySelector('.player-message').textContent, /Playback failed/);
    await loop.events.get('harmonyFullRecording:click')();
    assert.match(harmony.querySelector('.player-message').textContent, /Playback failed/);
  }

  const players = [0, 1].map(index => ({
    querySelector(selector) { return element(`player-${index}:${selector}`); },
    addEventListener(name, callback) { events.set(`player-${index}:${name}`, callback); },
    closest() { return element(`details-${index}`); },
    classList: { toggle(name, enabled) { this[name] = enabled; } },
  }));
  context.document.querySelectorAll = selector => selector === '.section-player' ? players : [];
  vm.runInContext('currentResult = { sections: [{start: 10, end: 20}, {start: 30, end: 45}] };', context);
  context.setAudioFile(new File(['audio'], 'clip.mp3'));
  const audio = element('sectionAudio');
  context.bindSectionPlayers();
  assert.equal(players[0].querySelector('.section-play').disabled, true, 'wait for metadata before allowing seeking');
  audio.readyState = 1;
  events.get('sectionAudio:loadedmetadata')();
  assert.equal(players[0].querySelector('.section-play').disabled, false);
  await context.playSection(0);
  assert.equal(audio.currentTime, 10, 'start at the selected section');
  assert.equal(audio.paused, false);
  assert.equal(players[0].querySelector('.section-play').attributes['aria-label'], 'Pause section 1');
  let prevented = 0;
  const keyEvent = (key, override = {}) => ({ key, target: { closest: () => null }, preventDefault() { prevented++; }, ...override });
  const space = keyEvent(' ');
  for (const override of [
    { key: 'Enter' }, { defaultPrevented: true }, { altKey: true }, { ctrlKey: true }, { metaKey: true }, { shiftKey: true },
    { target: { isContentEditable: true, closest: () => null } },
    ...['input', 'textarea', 'select', 'button', 'summary', 'a[href]', '[role="button"]', '[role="textbox"]']
      .map(tag => ({ target: { closest: selector => tag === 'input'
        ? selector.startsWith('input,') ? {} : null : selector.includes(tag) ? {} : null } })),
  ]) events.get('keydown')({ ...space, ...override });
  assert.equal(audio.paused, false, 'typing, control activation, modifier shortcuts, and other keys keep their behavior');
  assert.equal(prevented, 0);
  audio.currentTime = 12;
  events.get('keydown')(space);
  assert.equal(audio.paused, true, 'Space pauses playing audio');
  assert.equal(audio.currentTime, 12, 'Space preserves the playback position');
  assert.equal(prevented, 1, 'pausing prevents page scrolling');
  events.get('sectionAudio:pause')();
  assert.equal(players[0].querySelector('.section-play').attributes['aria-label'], 'Play section 1');
  events.get('keydown')(space);
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(audio.paused, false, 'Space resumes the selected section after pausing');
  assert.equal(audio.currentTime, 12, 'Space resumes at the paused position');
  assert.equal(prevented, 2, 'resuming also prevents page scrolling');
  events.get('keydown')(space);
  assert.equal(audio.paused, true, 'Space can pause the resumed section again');
  assert.equal(players[0].classList['is-active'], true, 'paused section stays visibly selected');
  const beforeRepeat = prevented;
  events.get('keydown')(keyEvent(' ', { repeat: true }));
  assert.equal(audio.paused, true, 'holding Space does not repeatedly toggle playback');
  assert.equal(prevented, beforeRepeat + 1, 'held Space does not scroll the page');
  vm.runInContext('activeSection = selectedSection = null', context);
  const beforeNoSelection = prevented;
  events.get('keydown')(space);
  assert.equal(audio.paused, true, 'Space does nothing when no section is selected');
  assert.equal(prevented, beforeNoSelection, 'Space keeps its normal page behavior without a selected section');
  vm.runInContext('activeSection = 0', context);
  audio.currentTime = 20;
  events.get('keydown')(space);
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(audio.paused, false, 'Space starts playback when paused at the section end');
  assert.equal(audio.currentTime, 10, 'Space at the section end restarts the selected section');
  events.get('keydown')(space);
  assert.equal(audio.paused, true, 'Space pauses after restarting from the section end');
  const seekTarget = { closest: selector => selector === '.section-player' ? players[0]
    : selector === 'input[type=range]' || selector.startsWith('input,') ? {} : null };
  const seekSpace = keyEvent(' ', { target: seekTarget });
  const beforeSeekSpace = prevented;
  events.get('keydown')(seekSpace);
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(audio.paused, false, 'Space on the section seek bar starts its selected section');
  assert.equal(audio.currentTime, 10, 'Space on the seek bar restarts at the section start');
  assert.equal(prevented, beforeSeekSpace + 1, 'Space on the seek bar prevents page scrolling');
  events.get('keydown')(seekSpace);
  assert.equal(audio.paused, true, 'Space on the seek bar pauses playback');
  audio.currentTime = 15;
  const beforeRangeArrow = prevented;
  events.get('keydown')(keyEvent('ArrowLeft', { target: seekSpace.target }));
  assert.equal(audio.currentTime, 10, 'range arrow shortcut seeks the selected section');
  assert.equal(audio.paused, true, 'range arrow shortcut does not start playback');
  assert.equal(prevented, beforeRangeArrow + 1, 'range arrow shortcut prevents native slider movement');
  const resetTarget = { closest: selector => selector === '.section-player' ? players[0]
    : selector === '.section-player button' || selector.startsWith('input, textarea') ? {} : null };
  events.get('player-0:pointerdown')();
  events.get('player-0:.section-restart:click')();
  assert.equal(audio.currentTime, 10, 'clicking reset selects and restarts its section');
  audio.volume = 0.5;
  events.get('keydown')(keyEvent('ArrowRight', { target: resetTarget }));
  assert.equal(audio.currentTime, 15, 'arrow shortcuts work after clicking reset');
  events.get('keydown')(keyEvent('ArrowUp', { target: resetTarget }));
  assert.equal(audio.volume, 0.55, 'volume shortcuts work after clicking reset');
  events.get('keydown')(keyEvent('m', { target: resetTarget }));
  assert.equal(audio.muted, true, 'mute shortcut works after clicking reset');
  events.get('keydown')(keyEvent(' ', { target: resetTarget }));
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(audio.paused, false, 'Space starts playback after clicking reset');
  audio.pause();
  audio.muted = false;
  const shortcut = (key, override) => keyEvent(key, override);
  audio.currentTime = 11;
  events.get('keydown')(shortcut('ArrowLeft'));
  assert.equal(audio.currentTime, 10, 'left seeks five seconds and clamps to section start while paused');
  events.get('keydown')(shortcut('ArrowRight'));
  assert.equal(audio.currentTime, 15, 'right seeks five seconds while paused');
  audio.paused = false;
  audio.currentTime = 19;
  events.get('keydown')(shortcut('ArrowRight'));
  assert.equal(audio.currentTime, 20, 'right seek clamps to section end');
  assert.equal(audio.paused, true, 'seeking to the section end leaves playback paused');
  events.get('keydown')(shortcut('ArrowLeft'));
  assert.equal(audio.currentTime, 15, 'left seek works from the section end while paused');
  audio.currentTime = 10;
  events.get('keydown')(shortcut('ArrowLeft'));
  assert.equal(audio.currentTime, 10, 'left seek clamps to the active section start');
  assert.equal(audio.paused, true, 'arrow keys do not start paused playback');

  audio.volume = 0.5;
  events.get('keydown')(shortcut('ArrowUp'));
  assert.equal(audio.volume, 0.55, 'up raises volume by five percent');
  events.get('keydown')(shortcut('ArrowDown'));
  assert.equal(audio.volume, 0.5, 'down lowers volume by five percent');
  audio.volume = 0.99;
  events.get('keydown')(shortcut('ArrowUp'));
  assert.equal(audio.volume, 1, 'volume increase clamps at one');
  audio.volume = 0.01;
  events.get('keydown')(shortcut('ArrowDown'));
  assert.equal(audio.volume, 0, 'volume decrease clamps at zero');

  audio.volume = 0.6;
  audio.muted = false;
  events.get('keydown')(shortcut('m'));
  assert.equal(audio.muted, true, 'M mutes');
  assert.equal(audio.volume, 0.6, 'mute preserves the volume setting');
  events.get('sectionAudio:volumechange')();
  assert.equal(players[0].querySelector('.section-volume').value, 0, 'muted player control displays zero');
  events.get('keydown')(shortcut('m', { repeat: true }));
  assert.equal(audio.muted, true, 'repeated M keydown does not unmute');
  events.get('keydown')(shortcut('m'));
  assert.equal(audio.muted, false, 'M unmutes');
  assert.equal(audio.volume, 0.6, 'unmute restores the preserved volume');
  events.get('sectionAudio:volumechange')();
  assert.equal(players[0].querySelector('.section-volume').value, 0.6, 'unmuted player control displays volume');

  audio.muted = true;
  audio.volume = 0.6;
  events.get('keydown')(shortcut('ArrowUp'));
  assert.equal(audio.muted, false, 'volume adjustment unmutes');
  assert.equal(audio.volume, 0.05, 'volume up from mute starts at five percent');
  audio.muted = true;
  events.get('keydown')(shortcut('ArrowDown'));
  assert.equal(audio.muted, false, 'volume down from mute also unmutes');
  assert.equal(audio.volume, 0, 'volume down from mute remains at zero');

  // No shortcut should consume the key or mutate playback until the player is usable and selected.
  const unselected = { key: 'ArrowRight', target: { closest: () => null }, preventDefault() { prevented++; } };
  vm.runInContext('activeSection = selectedSection = null', context);
  const beforeUnselected = [audio.currentTime, audio.volume, audio.muted, prevented];
  events.get('keydown')(unselected);
  assert.deepEqual([audio.currentTime, audio.volume, audio.muted, prevented], beforeUnselected, 'shortcuts are ignored without a selected section');
  vm.runInContext('activeSection = 0', context);
  audio.readyState = 0;
  events.get('keydown')(unselected);
  assert.deepEqual([audio.currentTime, audio.volume, audio.muted, prevented], beforeUnselected, 'shortcuts are ignored before audio is ready');
  audio.readyState = 1;
  vm.runInContext('audioUrl = null', context);
  events.get('keydown')(unselected);
  assert.deepEqual([audio.currentTime, audio.volume, audio.muted, prevented], beforeUnselected, 'shortcuts are ignored without selected audio');
  context.setAudioFile(new File(['audio'], 'clip.mp3'));
  audio.readyState = 1;
  vm.runInContext('activeSection = 0', context);
  for (const override of [{ isComposing: true }, { defaultPrevented: true }, { altKey: true }, { ctrlKey: true }, { metaKey: true }, { shiftKey: true },
    ...['input', 'textarea', 'select', 'button', 'summary', 'a[href]', '[role="button"]', '[role="textbox"]']
      .map(tag => ({ target: { closest: selector => tag === 'input'
        ? selector.startsWith('input,') ? {} : null : selector.includes(tag) ? {} : null } }))]) {
    const before = [audio.currentTime, audio.volume, audio.muted, prevented];
    events.get('keydown')(shortcut(override.key || 'ArrowRight', override));
    assert.deepEqual([audio.currentTime, audio.volume, audio.muted, prevented], before, `shortcut ignored for ${override.isComposing ? 'IME' : override.key === 'm' ? 'repeated M' : 'focused control'}`);
  }
  await context.playSection(0);
  audio.currentTime = 14;
  await context.playSection(0);
  assert.equal(audio.paused, true, 'click again to pause');
  await context.playSection(0);
  assert.equal(audio.currentTime, 14, 'resume from the paused position');
  await context.playSection(1);
  assert.equal(audio.currentTime, 30, 'switch to another section using the same audio element');
  assert.equal(players[0].querySelector('.section-play').attributes['aria-label'], 'Play section 1');
  assert.equal(players[0].classList['is-active'], false, 'switching sections clears the previous selection');
  assert.equal(players[1].classList['is-active'], true, 'newly selected section is highlighted');
  events.get('player-1:.section-seek:input')({ target: { value: '5' } });
  assert.equal(audio.currentTime, 35, 'seek relative to the section start');
  assert.equal(players[1].querySelector('.player-time').textContent, '0:05 / 0:15');
  audio.currentTime = 45.1;
  context.playbackTick();
  assert.equal(audio.paused, true, 'stop at the section boundary');
  assert.equal(audio.currentTime, 45);
  await context.playSection(1);
  assert.equal(audio.currentTime, 30, 'replay starts at the beginning');
  events.get('details-1:toggle')({ target: { open: false } });
  assert.equal(audio.paused, true, 'collapsing the active section pauses playback');
  audio.ended = true;
  audio.currentTime = 44.96;
  await context.playSection(1);
  assert.equal(audio.currentTime, 30, 'native audio end replays the section even when report timing rounds upward');
  audio.ended = false;
  events.get('player-0:.section-volume:input')({ target: { value: '0' } });
  assert.equal(audio.volume, 0, 'volume supports muting');
  audio.pause();
  audio.play = async () => { throw new Error('unsupported codec'); };
  await context.playSection(0);
  assert.match(players[0].querySelector('.player-message').textContent, /Playback failed/);
  context.setAudioFile(new File(['replacement'], 'next.mp3'));
  assert.equal(context.revokedUrl, 'blob:local-audio', 'replacing audio releases the previous object URL');
  assert.equal(audio.paused, true);
  context.document.querySelectorAll = () => [];
  vm.runInContext('render = () => {};', context);
  context.audioFile = new File(['audio'], 'clip.mp3');
  context.unreadableFile = { slice() { return { arrayBuffer: async () => { throw new Error('read timed out'); } }; } };
  context.fetch = () => { throw new Error('unreadable files must not be uploaded'); };
  await vm.runInContext('runAnalysis(unreadableFile)', context);
  assert.match(element('progressLabel').textContent, /download it in Finder first/);
  assert.equal(element('browseBtn').disabled, false);
  assert.equal(element('fileInput').disabled, false);
  let finish;
  let requests = 0;
  context.fetch = () => { requests++; return new Promise(resolve => { finish = resolve; }); };
  const pending = vm.runInContext('runAnalysis(audioFile)', context);
  assert.equal(element('browseBtn').disabled, true);
  await vm.runInContext('runAnalysis(audioFile)', context);
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(requests, 1);
  finish({ ok: false, json: async () => ({ error: 'decoder failed' }) });
  await pending;
  assert.equal(element('progressWrap').style.display, 'block');
  assert.equal(element('progressLabel').textContent, 'failed: decoder failed');
  assert.equal(element('browseBtn').disabled, false);
  assert.equal(element('fileInput').disabled, false);

  context.fetch = async () => ({ ok: false, status: 502, statusText: 'Bad Gateway', json: async () => { throw new SyntaxError(); } });
  await vm.runInContext('runAnalysis(audioFile)', context);
  assert.match(element('progressLabel').textContent, /502 Bad Gateway/);

  context.fetch = async () => ({ ok: true, json: async () => ({}) });
  await vm.runInContext('runAnalysis(audioFile)', context);
  assert.equal(element('progressWrap').style.display, 'none');
  assert.equal(element('statusText').textContent, 'idle');
  assert.equal(element('browseBtn').disabled, false);
  console.log('Frontend checks passed: proportional chord timelines, zoom, hover/focus intervals, consistent colors, timed seeking, safe rendering, report/audio persistence, restoration, storage failures, section playback, Space to play/pause, selection, seeking, boundaries, volume, errors, cleanup, uploads, PDF export, and instrument cards.');
}
run().catch(error => { console.error(error); process.exitCode = 1; });
