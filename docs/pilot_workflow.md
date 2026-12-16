# Harmony controls

The current interface replaces the earlier correction pilot and reference-report
comparison. Those controls are removed; model predictions and report/audio
persistence retain their existing schemas.

## Listening and navigation

1. Analyze audio or reopen the same app URL to restore the last report and audio.
2. Open **Harmony**. Play/pause, restart, seek and volume work like section players.
   Space toggles playback, arrows seek five seconds or adjust volume, and M mutes.
3. Click a timed chord to immediately play its interval in the single player above
   the timeline. Playback loops that interval; selecting another
   chord updates the same player. Seek, restart, volume and keyboard controls
   match section players; chord times show hundredths of a second. **Back to main track**
   releases the loop and automatically plays the full recording from the current
   chord position, even if the loop was paused. Ordinary section playback still
   stops at its section end.
4. Hover or keyboard-focus a chord to see its interval. No chord (`N` in report
   data) is an empty muted rectangle with an accessible name and timing tooltip.
   Unsupported harmony (`X`) is labeled **Unclear**, with a separate neutral fill.
5. Scroll either chord view horizontally. Use +/− buttons, +/− keys while the
   timeline is focused, or Ctrl/⌘ + mouse wheel to zoom. Arrow keys on a focused
   timeline keep their scrolling behavior. Reset restores its readable starting
   scale and scroll position. Zoom centers on the viewport or mouse pointer.

Chord widths remain proportional to duration. The default scale leaves room for
chord labels; no-chord gaps retain their timing but do not drive that scale.
Very brief gaps can need zoom. Both views use the same label-to-color mapping.
**Recurring progression** shows a single cycle with average chord durations;
its tooltip reports duration per cycle rather than a unique recording interval.
Empty views show a status message without unused zoom controls.

New analyses emit major/minor chords only. Weak historical seventh/sus/voicing
results motivate this reduction; it does not establish higher accuracy. See the
[research limitation](../research/docs/chord_model_research_report.md#preliminary-limitation-seventh-and-extended-chords).
No new model or training is involved. Browser-timed loops can have a small gap;
they are not sample-accurate audio editing.

Time signature is the first summary card, before Key. The standalone meter
section and summary articulation card are removed. Routine explanations are
shortened; ambiguous/unclear key warnings, unavailable-evidence messages and
alternative pulse levels remain available.

## Saved reports and export

JSON export retains original report fields and chord labels, including `X` and `N`.
Saved historical reports retain their richer labels; reanalyze to use the reduced
decoder. The app does not rewrite existing reports or exports. It adds no new
correction metadata. Existing browser records containing `chord_corrections`
still restore their original report and audio; that legacy field is no longer
used by the interface. Removing the UI does not proactively erase saved records
or old exported files. A new analysis replaces the saved pair as before.

Print CSS wraps timelines for page width rather than cropping a zoomed strip.
Playback and zoom controls are omitted. Printing does not change screen zoom.

## Verification

`node tests/test_frontend.cjs` covers precise chord endpoints, immutable report
exports, safe labels, shared colors and muted no-chord boxes, tooltip hover/focus,
zoom anchors and bounds, full-recording/section switching, playback shortcuts,
current-recording ranges, per-chord looping (including the final audio interval),
restoration, upload failures and print preparation.
Browser follow-up is recorded in [frontend QA](frontend_qa.md).

The following older chart-rendering notes are historical evidence.

## Chart rendering regressions

Two presentation defects were repaired on 2026-10-20 while the separate
[articulation evidence proposal](../research/docs/articulation_evidence_proposal.md) awaits approval.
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

The subsequent [short-audio investigation](../research/docs/short_audio_repeatability.md) now
isolates the cause to incorrect repeated boundary reflection in the temporal
median filter. A frozen padding candidate passes an independent reflection
oracle, preserves 221 checked component pairs on the 100 licensed recordings,
and makes the short full-DSP reports repeat exactly. It remains unapplied;
the historical full-report replay remains failed and is not overwritten.

On 2026-10-21, [ratio reuse](../research/docs/hpss_ratio_reuse.md) changes the engine source while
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
[chord-evaluation proposal](../research/docs/chord_evaluation_proposal.md) remains unapproved.
