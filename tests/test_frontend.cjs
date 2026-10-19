const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const { Blob, File } = require('node:buffer');

const script = fs.readFileSync('index.html', 'utf8').match(/<script>([\s\S]*?)<\/script>/)[1];
function createFrontend(indexedDB){
  const elements = new Map();
  const events = new Map();
  const element = id => {
    if (!elements.has(id)) elements.set(id, {
      style: {}, disabled: false, value: '', textContent: '', innerHTML: '',
      attributes: {}, setAttribute(name, value) { this.attributes[name] = value; },
      paused: true, readyState: 0, currentTime: 0, volume: 1, muted: false, error: null,
      pause() { this.paused = true; }, load() { this.readyState = 0; }, async play() { this.paused = false; },
      addEventListener(name, callback) { events.set(`${id}:${name}`, callback); }, click() {}, scrollIntoView() {},
      classList: { add() {}, remove() {}, toggle() {} },
      clientWidth: 600,
      getContext: () => new Proxy({}, { get: (_, name) => name === 'createLinearGradient'
        ? () => ({ addColorStop() {} }) : () => {} }),
    });
    return elements.get(id);
  };
  const context = vm.createContext({
    document: { title: 'Sonic Microscopy', getElementById: element, querySelector: element, querySelectorAll: () => [] },
    window: { indexedDB, print() { context.prints++; }, addEventListener(name, callback) { events.set(name, callback); } }, FormData: class { append() {} },
    Blob,
    setTimeout() {}, console,
    URL: { createObjectURL: () => 'blob:local-audio', revokeObjectURL(url) { context.revokedUrl = url; } },
    requestAnimationFrame() { return 1; }, cancelAnimationFrame() {},
  });
  vm.runInContext(script, context);
  return { context, element, events };
}
const { context, element, events } = createFrontend();

function memoryStorage(){
  return {
    record: undefined, failWrites: false, holdReads: false,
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
context.familyGroups(element('nameCheck'), [{ family: 'Kalimba', score: 0.5, instruments: lowercaseRows }]);
assert.match(element('nameCheck').innerHTML, />Kalimba<\/span>/);
assert.doesNotMatch(element('nameCheck').innerHTML, /inst-sub/);
for (const name of ['Kalimba', 'Choir', 'Harmonica', 'Accordion']) {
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
assert.match(element('keyfacts').innerHTML, /None detected/);

context.leadFixture = {
  ...fixture,
  global_instruments: [{ instrument: 'Marimba, xylophone', score: 0.99 }, { instrument: 'Piano', score: 0.1 }],
  sections: [
    { ...fixture.sections[0], start: 0, end: 300, instruments: [{ instrument: 'Marimba, xylophone', score: 0.9 }, { instrument: 'piano', score: 0.6 }] },
    { ...fixture.sections[0], start: 300, end: 301, instruments: [{ instrument: 'Piano', score: 0.6 }] },
  ],
};
vm.runInContext('render(leadFixture)', context);
assert.match(element('keyfacts').innerHTML, /Lead instrument<\/div><div class="v">Piano<\/div>/, 'lead uses the section sum, without duration weighting');
assert.doesNotMatch(element('keyfacts').innerHTML, /summed across sections/, 'lead card hides the summed percentage');
assert.doesNotMatch(element('keyfacts').innerHTML, /class="note"/, 'summary cards show labels and values without subtext');
assert.match(element('sectionList').innerHTML, /Marimba, xylophone · Piano/, 'section summary capitalizes instrument names');
context.leadFixture.sections = [];
vm.runInContext('render(leadFixture)', context);
assert.match(element('keyfacts').innerHTML, /None detected/, 'no sections means no lead, even with global detections');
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
vm.runInContext('render(fixture)', context);

const labels = new Map();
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

async function run() {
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
  console.log('Frontend checks passed: report/audio persistence, restoration, storage failures, section playback, Space to play/pause, selection, seeking, boundaries, volume, errors, cleanup, uploads, PDF export, and instrument cards.');
}
run().catch(error => { console.error(error); process.exitCode = 1; });
