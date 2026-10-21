const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const { Blob, File } = require('node:buffer');

const page = fs.readFileSync('index.html', 'utf8');
const script = page.match(/<script>([\s\S]*?)<\/script>/)[1];
assert.match(page, /chords — <b>Consonance-ACE · pretrained model<\/b>/);
assert.match(page, /extended chord qualities and inversions/);
assert.doesNotMatch(page, /chroma-CQT template matching|Labels are major\/minor estimates/);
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
      classList: { add() {}, remove() {}, toggle() {} },
      clientWidth: 600,
      getContext: () => new Proxy({}, { get: (_, name) => name === 'createLinearGradient'
        ? () => ({ addColorStop() {} }) : () => {} }),
    });
    return elements.get(id);
  };
  const context = vm.createContext({
    document: { title: 'Sonic Microscopy', getElementById: element, querySelector: element, querySelectorAll: () => [], createElement: () => ({ click() { context.downloaded = this; } }) },
    window: { indexedDB, print() { context.prints++; }, addEventListener(name, callback) { events.set(name, callback); } }, FormData: class { append() {} },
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
assert.match(element('chordTrack').innerHTML, /title="&lt;img src=x onerror=alert\(1\)&gt; — 1\.0s per cycle"/);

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
      assert.ok(aceUi.element('chordPicker').innerHTML.includes(label), `${label} remains intact in the interval picker`);
      assert.ok(aceUi.element('chordTrack').innerHTML.includes(label), `${label} remains intact in the recurring progression`);
    }
    aceUi.context.selectChord(2);
    assert.match(aceUi.element('chordSelection').textContent, /Predicted: F:\(1,b3,5,b7\)\/b3/);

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
    const comparison = createFrontend();
    const current = JSON.parse(JSON.stringify(fixture));
    current.file = 'current track.wav';
    const currentAudio = new File(['current audio'], current.file);
    comparison.context.currentFixture = current;
    comparison.context.currentAudioFixture = currentAudio;
    vm.runInContext('render(currentFixture, currentAudioFixture)', comparison.context);
    const currentBefore = JSON.stringify(current);
    const importReference = async report => {
      const input = comparison.element('referenceFile');
      input.files = [report];
      await comparison.events.get('referenceFile:change')({ target: input });
    };

    const legacy = new File([JSON.stringify(fixture)], 'analysis.json', { type: 'application/json' });
    await importReference(legacy);
    assert.equal(comparison.element('referenceStatus').textContent.includes('Could not load'), false,
      'legacy analysis.json without newer fields remains importable');

    const reference = JSON.parse(JSON.stringify(fixture));
    reference.file = 'reference.wav';
    reference.duration_s = 61.4;
    reference.tempo_bpm = null;
    reference.tempo_candidates = [];
    reference.key_candidates = [{ key: '<img src=x onerror=alert(1)>', score: 0.65 }];
    reference.family_groups = [{ family: '<svg onload=alert(1)>', score: 0.4, instruments: [] }];
    reference.main_chord_progression = { chords: [
      { chord: 'C:maj7/G#', dur: 1 }, { chord: 'D:sus2', dur: 2 },
    ], repetitions: 1, coverage: 1, status: 'repeated' };
    reference.dynamics_curve = fixture.dynamics_curve.map(point => ({ t: point.t, db: null }));
    reference.user_corrections = { chords: { version: 1, entries: [] } };
    const hostileFile = new File([JSON.stringify(reference)], '<script>alert(1)</script>.json', { type: 'application/json' });
    await importReference(hostileFile);
    assert.equal(comparison.element('referenceResults').hidden, false);
    assert.match(comparison.element('referenceStatus').textContent, /Loaded <script>alert\(1\)<\/script>\.json/);
    assert.equal(comparison.element('referenceStatus').innerHTML, '', 'untrusted file names stay text');
    assert.equal(comparison.element('comparisonDurationReference').textContent, '61.4 s');
    assert.equal(comparison.element('comparisonTempoReference').textContent, 'Unclear');
    assert.equal(comparison.element('comparisonKeyReference').textContent, '<img src=x onerror=alert(1)> (0.65)');
    assert.equal(comparison.element('comparisonKeyReference').innerHTML, '', 'key labels stay text');
    assert.equal(comparison.element('comparisonFamiliesReference').textContent, '<svg onload=alert(1)>');
    assert.equal(comparison.element('comparisonFamiliesReference').innerHTML, '', 'family labels stay text');
    assert.equal(comparison.element('comparisonHarmonyReference').textContent, 'C:maj7/G# → D:sus2',
      'native Harte extended and inversion labels stay opaque');
    assert.equal(comparison.element('referenceEnergyCanvas').style.display, 'block',
      'the available current curve remains visible beside a silent reference');
    assert.match(comparison.element('referenceEnergyLegend').innerHTML, /null-only measurements/,
      'nullable silent energy is accepted and described');
    assert.equal(vm.runInContext('currentResult', comparison.context), current);
    assert.equal(vm.runInContext('currentAudio', comparison.context), currentAudio);
    assert.equal(JSON.stringify(current), currentBefore, 'comparison leaves the current report unchanged');
    comparison.events.get('exportJson:click')();
    const exported = JSON.parse(await comparison.context.lastBlob.text());
    assert.equal(Object.hasOwn(exported, 'reference'), false, 'the local comparison is not added to report exports');

    await importReference(new File(['{"duration_s":1'], 'broken.json', { type: 'application/json' }));
    assert.match(comparison.element('referenceStatus').textContent, /Could not load reference report/);
    assert.equal(comparison.element('referenceResults').hidden, true, 'invalid JSON clears an older reference');
    await importReference(new File([JSON.stringify({ ...reference, tempo_bpm: 'fast' })], 'bad-fields.json', { type: 'application/json' }));
    assert.match(comparison.element('referenceStatus').textContent, /tempo_bpm must be/);
    assert.equal(comparison.element('referenceResults').hidden, true, 'malformed fields clear an older reference');
    assert.equal(vm.runInContext('currentResult', comparison.context), current);
    assert.equal(vm.runInContext('currentAudio', comparison.context), currentAudio);

    await importReference(new File([JSON.stringify(reference)], 'clear-me.json', { type: 'application/json' }));
    comparison.events.get('clearReference:click')();
    assert.equal(comparison.element('referenceResults').hidden, true);
    assert.match(comparison.element('referenceStatus').textContent, /current report is unchanged/);
    assert.equal(vm.runInContext('currentResult', comparison.context), current);
    assert.equal(vm.runInContext('currentAudio', comparison.context), currentAudio);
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
    assert.match(instrumentSilenceUi.element('keyfacts').innerHTML,
      /Articulation<\/div><div class="v" style="font-size:20px">Unavailable<\/div>/,
      'explicit instrument unavailability replaces the global articulation headline');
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

  // Corrections belong to the saved report/audio pair, never the model prediction.
  const chordStorage = memoryStorage();
  const pilot = createFrontend(chordStorage);
  await vm.runInContext('restoration', pilot.context);
  const timed = { ...fixture, duration_s: 8, chords: [
    { chord: 'Cmaj', start: 0, dur: 2 }, { chord: 'Gmaj', start: 2, dur: 6 },
  ] };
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
    assert.ok(Math.abs(widths[0] - 200 / end) < 1e-10,
      'timeline uses precise chord extent rather than the rounded duration card');
    assert.ok(Math.abs(widths[1] - 100 * (end - 2) / end) < 1e-10);
  }
  pilot.context.endpoint = { ...timed, chords: [
    { chord: 'Cmaj', start: 0, dur: 8.01 }, { chord: 'Gmaj', start: 8.01, dur: 0.03 },
  ] };
  vm.runInContext('render(endpoint, pilotAudio)', pilot.context);
  assert.match(pilot.element('timedChordTrack').innerHTML, /data-chord-index="1"/,
    'a precise final interval beyond a rounded-down card remains accessible');
  assert.match(pilot.element('chordPicker').innerHTML, /8\.01–8\.04s · Gmaj/,
    'hundredths distinguish a short interval from a zero-length interval');
  pilot.context.selectChord(1);
  assert.match(pilot.element('chordSelection').textContent, /8\.01–8\.04s/);
  assert.equal(pilot.element('saveChord').disabled, false);
  pilot.element('sectionAudio').readyState = 1;
  pilot.events.get('sectionAudio:loadedmetadata')();
  assert.equal(pilot.element('sectionAudio').currentTime, 8.01);
  pilot.element('correctedChord').value = 'G7';
  await pilot.context.updateChordCorrection(false);
  assert.equal(chordStorage.record.chord_corrections.entries[0].start, 8.01,
    'corrections retain the precise original interval identity');
  const endpointRestored = createFrontend(chordStorage);
  await vm.runInContext('restoration', endpointRestored.context);
  endpointRestored.context.selectChord(1);
  assert.equal(endpointRestored.element('correctedChord').value, 'G7');
  for (const last of [
    { chord: 'Gmaj', start: 2, dur: 98 },
    { chord: 'Gmaj', start: 2, dur: Infinity },
    { chord: null, start: 2, dur: 5.96 },
  ]) {
    pilot.context.badExtent = { ...timed, chords: [timed.chords[0], last] };
    vm.runInContext('render(badExtent, pilotAudio)', pilot.context);
    assert.match(pilot.element('timedChordTrack').innerHTML, /flex:0 0 25%/,
      'an incompatible or nonfinite last endpoint cannot replace the report duration');
  }
  vm.runInContext('render(timed, pilotAudio)', pilot.context);
  assert.match(pilot.element('timedChordTrack').innerHTML, /data-chord-index="1"/);
  pilot.context.selectChord(1);
  assert.match(pilot.element('chordMessage').textContent, /becomes available/);
  pilot.element('sectionAudio').readyState = 1;
  pilot.events.get('sectionAudio:loadedmetadata')();
  assert.equal(pilot.element('sectionAudio').currentTime, 2, 'pending chord selection seeks once metadata loads');
  assert.equal(pilot.element('correctedChord').value, 'Gmaj');
  assert.equal(pilot.element('chordPicker').value, '1');
  pilot.events.get('chordPicker:change')({ target: { value: '0' } });
  assert.equal(pilot.element('sectionAudio').currentTime, 0, 'interval picker gives access to narrow timeline chords');
  pilot.context.selectChord(1);
  pilot.context.document.querySelectorAll = () => [];
  vm.runInContext('activeSection = selectedSection = 0;', pilot.context);
  pilot.events.get('timedChordTrack:click')({ target: { closest: () => ({ dataset: { chordIndex: '1' } }) } });
  assert.equal(vm.runInContext('activeSection', pilot.context), null, 'timeline seeking releases section playback bounds');
  pilot.element('correctedChord').value = ' G7 ';
  await pilot.context.updateChordCorrection(false);
  assert.equal(JSON.stringify(timed), original, 'corrections never mutate predictions');
  assert.equal(chordStorage.record.result, timed);
  assert.equal(chordStorage.record.chord_corrections.entries[0].predicted_chord, 'Gmaj');
  assert.equal(chordStorage.record.chord_corrections.entries[0].chord, 'G7');
  assert.match(pilot.element('timedChordTrack').innerHTML, /G7\*/);
  assert.match(pilot.element('correctionSummary').textContent, /Gmaj → G7/);
  assert.equal(pilot.element('resetChord').disabled, false);
  pilot.events.get('exportJson:click')();
  const exported = JSON.parse(await pilot.context.lastBlob.text());
  assert.equal(exported.file, timed.file, 'JSON export preserves the report root schema');
  assert.deepEqual(exported.chords, timed.chords, 'JSON export preserves the original chord runs');
  assert.equal(exported.user_corrections.chords.entries[0].chord, 'G7');
  assert.equal(Object.hasOwn(timed, 'user_corrections'), false, 'export adds corrections only to a copy');

  const reopenedPilot = createFrontend(chordStorage);
  await vm.runInContext('restoration', reopenedPilot.context);
  reopenedPilot.context.selectChord(1);
  assert.equal(reopenedPilot.element('correctedChord').value, 'G7', 'corrections restore with the saved recording');
  await reopenedPilot.context.updateChordCorrection(true);
  assert.equal(chordStorage.record.chord_corrections.entries.length, 0, 'Use prediction removes only the correction');
  assert.equal(reopenedPilot.element('correctedChord').value, 'Gmaj');
  assert.equal(JSON.stringify(timed), original);

  reopenedPilot.element('correctedChord').value = '<img src=x onerror=alert(1)>';
  await reopenedPilot.context.updateChordCorrection(false);
  assert.match(reopenedPilot.element('timedChordTrack').innerHTML, /&lt;img/);
  assert.doesNotMatch(reopenedPilot.element('timedChordTrack').innerHTML, /<img/);
  const savedCorrection = chordStorage.record.chord_corrections;
  const staleCorrection = { ...savedCorrection.entries[0], start: 999 };
  reopenedPilot.context.corrupt = { version: 1, entries: [null, {}, staleCorrection, { ...savedCorrection.entries[0], chord: 42 }] };
  reopenedPilot.context.timed = timed;
  vm.runInContext('render(timed, undefined, corrupt)', reopenedPilot.context);
  assert.match(reopenedPilot.element('correctionSummary').textContent, /No user corrections/);
  assert.equal(reopenedPilot.element('sectionAudio').src, '', 'report without audio cannot play a stale recording');
  reopenedPilot.context.oldCorrections = { version: 99, entries: savedCorrection.entries };
  vm.runInContext('render(timed, undefined, oldCorrections)', reopenedPilot.context);
  assert.match(reopenedPilot.element('correctionSummary').textContent, /No user corrections/);

  pilot.context.selectChord(0);
  pilot.element('correctedChord').value = '';
  await pilot.context.updateChordCorrection(false);
  assert.match(pilot.element('chordMessage').textContent, /Enter a chord label/);
  chordStorage.failWrites = true;
  pilot.element('correctedChord').value = 'C7';
  await pilot.context.updateChordCorrection(false);
  assert.match(pilot.element('chordMessage').textContent, /browser storage failed/);
  assert.match(pilot.element('correctionSummary').textContent, /Cmaj → C7/, 'storage failure keeps a correction in memory for export');
  chordStorage.failWrites = false;
  pilot.context.fetch = async () => ({ ok: true, json: async () => ({ ...timed, file: 'new.wav' }) });
  await vm.runInContext('runAnalysis(pilotAudio)', pilot.context);
  assert.equal(chordStorage.record.result.file, 'new.wav');
  assert.equal(chordStorage.record.chord_corrections.entries.length, 0, 'new analysis resets corrections');
  assert.match(pilot.element('correctionSummary').textContent, /No user corrections/);
  vm.runInContext('activeSection = selectedSection = 0;', pilot.context);
  pilot.events.get('sectionAudio:focusin')();
  assert.equal(vm.runInContext('activeSection', pilot.context), null, 'native whole-recording controls release section bounds');
  const queuedStorage = memoryStorage();
  const queued = createFrontend(queuedStorage);
  await vm.runInContext('restoration', queued.context);
  queued.context.timed = timed;
  queued.context.pilotAudio = new File(['queued audio'], 'queued.wav');
  vm.runInContext('render(timed, pilotAudio)', queued.context);
  queued.context.selectChord(1);
  queued.element('correctedChord').value = 'G7';
  queuedStorage.holdWrites = true;
  const pendingCorrection = queued.context.updateChordCorrection(false);
  await new Promise(resolve => setImmediate(resolve));
  queued.context.fetch = async () => ({ ok: true, json: async () => ({ ...timed, file: 'newest.wav' }) });
  const pendingAnalysis = vm.runInContext('runAnalysis(pilotAudio)', queued.context);
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(queuedStorage.pendingWrites.length, 1, 'new analysis waits for the prior correction write');
  queuedStorage.holdWrites = false;
  queuedStorage.pendingWrites.shift()();
  await pendingCorrection;
  await pendingAnalysis;
  assert.equal(queuedStorage.record.result.file, 'newest.wav', 'late correction writes cannot replace the newest report/audio pair');
  assert.equal(queuedStorage.record.chord_corrections.entries.length, 0);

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
  console.log('Frontend checks passed: immutable chord corrections, timed seeking, correction restore/reset/export, safe rendering, report/audio persistence, restoration, storage failures, section playback, Space to play/pause, selection, seeking, boundaries, volume, errors, cleanup, uploads, PDF export, and instrument cards.');
}
run().catch(error => { console.error(error); process.exitCode = 1; });
