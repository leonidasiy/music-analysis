# Pilot: listen, inspect, correct

The pilot uses the existing analysis interface and browser-local saved report/audio pair. It adds no account, cloud storage, subscription, or model training.

## Listening and review

1. Analyze an authorized recording, or reopen this browser to restore the last completed analysis.
2. Open **Harmony and playback**. Use the native recording player to listen to the full track. Section players remain available for bounded section playback.
3. Select a timed chord button to seek to its approximate start. The **Chord interval** menu provides the same access when short segments are hard to select or the timeline needs horizontal scrolling. Keyboard users can activate the buttons or use the native menu.
4. Read the original prediction below the timeline. Enter a chord label and choose **Save correction**, or choose **Use prediction** to remove that interval's correction.
5. Export JSON to retain the original report plus correction metadata. Export PDF includes a separate correction summary.

Clicking a chord positions playback; it does not automatically start audio. The player can continue beyond the selected chord. Selecting a section player applies that section's playback boundary. Using the full-recording controls or selecting a chord releases the section boundary.

Chord timing and labels are estimates. Corrections change the displayed timeline label and are marked with an asterisk. They do not change model predictions, recompute the recurring-progression summary, or retrain models. Labels are nonempty free text; this permits user notation beyond the detector's major/minor vocabulary without claiming the detector recognizes it.

## Storage and export contract

The IndexedDB `analysis` store's `last` record contains:

```text
{
  result: original analysis report,
  audio: original local File/Blob,
  chord_corrections: {
    version: 1,
    entries: [{
      run_index, start, dur, predicted_chord,
      chord, updated_at
    }]
  }
}
```

`run_index` identifies the original `result.chords` entry. `start`, `dur`, and `predicted_chord` preserve the prediction being corrected. `chord` is the user's label; `updated_at` is the browser's ISO timestamp, not verified authorship. Only entries matching the saved report's original run identity are restored. Missing, unknown-version, malformed, or stale correction entries are ignored; the underlying report and audio can still restore. Starting a new successful analysis clears previous corrections. Failed analysis preserves the existing saved pair.

JSON exports preserve the report's root fields and original `chords`. A separate field contains `user_corrections: { chords: { version: 1, entries: [...] } }`. The in-memory report remains unchanged. The export includes no audio and this pilot does not import JSON; portable playback requires the original recording.

Report/audio/correction writes share a serialized queue so an older correction write cannot complete after a newer analysis write and replace it. Storage failures are visible. An unsaved correction remains in memory and can be exported; reloading can restore the older saved state. There is one saved analysis per browser profile, and browser storage eviction or deletion can remove it. There is no cross-device synchronization.

## Verification

`node --test tests/test_frontend.cjs` checks timed seeking, pending selection before audio metadata loads, section-boundary release, interval-menu selection, immutable original predictions, correction restore/reset, stale/corrupt/old correction handling, safe label rendering, root-compatible JSON export, storage failure feedback, new-analysis reset, stale-audio clearing, and the existing section-player/persistence/export workflows.

A local Chromium check used synthetic eight-second WAV audio and a fixture report, without calling the analysis backend. It exercised chord selection and seeking to 2.0 seconds, saving `G7` beside the original `Gmaj`, reload restoration with audio, playback, correction reset, interval-menu access, and timeline-button focus retention. The 390px mobile view had no page-wide horizontal overflow; the timeline scrolls inside its panel. This is not an accessibility conformance audit or a Safari/Firefox codec test.

## Chart rendering regressions

Two presentation defects were repaired on 2026-10-20 while the separate
[articulation evidence proposal](articulation_evidence_proposal.md) awaits approval.
These preserve the current musical estimates, definitions, graph scale, JSON,
corrections and saved-report contract. No model, prompt, threshold or dependency
changed in that round; its engine was SHA-256
`b179c1350275539a28aa9db36a020eff316402dd754a6074ee14b0f0eab7ce6c`.

- A scheduled redraw retained an older report after a new report rendered. It now
  redraws only when its report is still current. The current report keeps its
  post-layout redraw; print and resize behavior are preserved.
- Rounded curve timestamps can coincide. The renderer divided by zero in that
  case, producing non-finite coordinates and losing the trace/time tick. Such
  points now share the finite left-edge coordinate. A single measurement gets a
  visible point marker; ordinary multi-time curves keep their existing mapping.

The frontend harness reproduced the stale callback failure before its fix, then
reproduced the non-finite-coordinate failure before the second fix. The complete
harness passes afterward, including playback, corrections, restoration, write
ordering, PDF/JSON export and print-state checks. New assertions cover stale and
current callbacks, single/repeated timestamps, ordinary curves, finite canvas
arguments and a single-measurement marker. Python code was unchanged; the Python
suite was not repeated for these frontend-only edits.

Real Chromium checks use four generated DSP-report fixtures for 10, 30, 50 and
100 ms tones. Instrument inference was replaced with empty lists when producing
those reports. This is a renderer test, **not a full-model short-upload test** or
music-accuracy claim. Before the fix, the first three fixtures generated 8, 10 and
12 canvas calls with non-finite arguments; afterward each generates zero. The
100 ms control stays at zero. The old delayed callback redraws the previous
report before the fix and is ignored afterward; the current callback still draws.

Before/after screenshots were inspected: the single-point report gains its point
and `0s` tick. This does not establish Safari/Firefox behavior, audio codec support,
manual PDF appearance or hosted reliability. The Chromium session and localhost
preview were used only for local testing; no recordings were uploaded or analyzed
by cloud services. No deployment or spending occurred.

Owner-only, ignored evidence:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `output/chart-rendering-verification-complete-2026-10-20.json` | 399,175 | `e8f060a2801c8bcadbc00c3de23b7ba18a276c81f22af7e3ce4def78bab379fc` |

The archive embeds before/after application and harness sources, the applied diff
identity, full generated predictions, an executable signal recipe and waveform
identities, package versions, failing/passing logs, real-browser probes and driver
sources. It hashes `output/playwright/chart-before.png` and `chart-after.png`.
The earlier archive is superseded: its supplementary waveform-hash reconstruction
changed floating-point operation order. The final recipe retains the actual
original order; this metadata correction changed no application code or test
outcome. The short fixture reports can be regenerated using the embedded recipe
and preserved engine, without loading models or contacting external services.
These deterministic repairs do not establish platform-wide >5% convergence.

An additional recipe replay reproduces all four exact chart inputs (curves,
duration and sections). Three complete DSP reports match exactly. For the 30 ms
fixture only, the global percussive/harmonic ratio changes from 0.329 to 0.326;
the full-report exact-replay check therefore **fails**. No tolerance was added,
no engine was changed, and the cause was unresolved at that stage. This is separate from the
passing renderer assertions and browser probes. Complete regenerated predictions
and the explicit failed full-report status are preserved in
`output/chart-rendering-replay-comparison-2026-10-20.json` and
`output/chart-rendering-final-checks-2026-10-20.json`. Do not treat the fixture
recipe as proof of exact whole-report reproducibility or close the broader DSP
quality investigation on these checks.

The subsequent [short-audio investigation](short_audio_repeatability.md) now
isolates the cause to incorrect repeated boundary reflection in the temporal
median filter. A frozen padding candidate passes an independent reflection
oracle, preserves 221 checked component pairs on the 100 licensed recordings,
and makes the short full-DSP reports repeat exactly. It remains unapplied;
the historical full-report replay remains failed and is not overwritten.

On 2026-10-21, [ratio reuse](hpss_ratio_reuse.md) changes the engine source while
preserving reports: a full-recording section's existing measurement replaces an
identical global calculation. Both evidence/boundary proposals remain unapplied;
the latter has a rebased patch for the current source.

## Precise chord endpoints — applied 2026-10-21

The timeline previously clamped intervals to `duration_s`, a headline value
rounded to tenths. Precise chord endpoints can extend almost 50 ms beyond that
value. The display path clipped the final endpoint in 23 of the 36 historical
harmony snapshots checked here, by up to 48.39 ms. This is a presentation defect,
not a chord-recognition error or an accuracy percentage.

The timeline now uses the final chord endpoint when it is compatible with the
header's rounding precision, allowing floating-point roundoff at the half-tenth
boundary. Invalid/nonfinite or incompatible endpoints retain the existing
duration fallback. Timeline proportions, interval selection, seeking and
correction restoration use that extent. The duration card and serialized report
remain unchanged. Interval labels, accessible names and correction summaries now
show hundredths so short intervals do not appear to have zero length. Existing
minimum button widths and the interval menu remain; specified proportions are
not a claim of exact pixel proportions for very short buttons.

The complete frontend harness passes, including regressions for rounded-up/down
durations, the rounding boundary, invalid endpoints, a final interval starting
beyond the rounded header, immutable corrections and restoration. The new
regression fails against the earlier renderer. Archive replay checks the specified
proportional widths and unchanged predictions for 45 reports: 36 historical
snapshots, six generated controls and three current licensed reports.

Real Chromium uses a generated 6.04-second recording and explicitly UI-only chord
labels. A 6.01–6.04-second interval can be selected through the menu, played to
the end, corrected, saved, restored and exported. The downloaded JSON preserves
the complete original report plus separate correction metadata. The
[screen rendering](../output/playwright/chord-endpoint-correction.png) was inspected.
This does not validate those fixture labels as detected chords. A preliminary
regenerated-WAV byte-identity check failed; that failure is preserved. Subsequent
decoded samples match the earlier generator recipe exactly, without claiming
the regenerated container matches the absent original bytes. The failed fixture
setup also caused one local 404 before the fixture was available.

Owner-only evidence under ignored `output/chord-timeline-endpoints-2026-10-21/`:

- [Final geometry replay](../output/chord-timeline-endpoints-2026-10-21/geometry-final.json),
  SHA-256 `12a8c2c4096aa96e890937d4a24ab9dca09b63d2d89986b7848a3ebf52d2ffc3`.
- [Validation and browser results](../output/chord-timeline-endpoints-2026-10-21/validation.json),
  SHA-256 `195795cd9e9b31ec2918afa01b678e9394e6b3b7b40615970a6e7e0e1a89d5f3`.

Only `index.html` and its existing frontend test harness change. The analyzer is
byte-identical; Python/model tests were not repeated. No estimator, scoring
standard, production dependency, native PDF-dialog behavior or cloud deployment
was changed. Safari/Firefox and musical accuracy were not tested. The separate
[chord-evaluation proposal](chord_evaluation_proposal.md) remains unapproved.
