# Frontend QA — 2026-10-21

## Single Harmony player

The persistent player above the chord timeline now switches to the selected
chord and loops its interval. The lower per-chord player list is removed.
**Full recording** releases the loop without changing position or play/pause state.

- Frontend harness passes: dynamic control binding, selection before metadata,
  switching intervals, looping/native end, seek/restart/volume/keyboard controls,
  full-recording release, ordinary section boundaries and playback failures.
- Installed Google Chrome, headed Playwright, retained real GuitarSet report/audio:
  five repeated selections reuse the same DOM player, two ordinary wraps and two
  final native-end loops pass. Switching while playing retains playback; paused
  selection stays paused. Restart follows the new chord, keyboard controls work,
  and Space activates the Full recording button normally. Full playback crosses
  the former loop boundary. Prediction data is unchanged; reload restores one
  player in full-recording mode.
- Desktop and 390×844 screenshots inspected. Mobile body is 375 px wide and the
  player fits; caption has no overflow. Page/console errors: **0**.

Evidence is retained locally in `output/playwright/single-harmony/`. This UI-only
change reuses the previously uploaded audio; no new inference, backend suite,
recognition-accuracy measurement or authenticated hosted upload ran. Browser-timed
loops can retain a small gap; other browsers remain unverified.

Release: runtime `9399905` is pushed and deployed as Modal **v12**, tag `9399905`,
at 23:57:10 +08:00 on 2026-10-21. The 118.035-second build passed pinned-model
loading and its page check. Live unauthenticated `GET /` and `POST /analyze` both
returned **401** with the expected login challenge. Authentication/resources are
unchanged; follow-up release notes are docs-only.

## Chord vocabulary and looping players — Modal v11

Each timed chord now has an expandable looping player, with seek/restart/volume
and the existing keyboard shortcuts. Selection opens and reveals that interval's
player in a bounded scrolling list. Full-recording and ordinary section controls
retain their earlier behavior. No chord uses the dark background fill; unsupported
harmony (`X`) has a separate neutral fill and reads **Unclear**. New inference
emits major/minor only; historical saved labels are retained unchanged.

Validation completed locally:

- Python discovery: **193 run, 187 passed, six skipped** for the optional native
  chord evaluator. Decoder checks cover every root, extensions/inversions,
  unsupported sus/dim/aug/power chords, conflicting/missing thirds, low evidence
  and run merging. Workflow checks exclude `X` from progressions.
- `node tests/test_frontend.cjs` passes, including interval player controls,
  ordinary loops, final audio-end loops, paused seeking, keyboard controls,
  closing players, switching bounds, playback failure and distinct `N`/`X`.
- Installed **Google Chrome**, headed Playwright, real 22.147-second GuitarSet WAV
  upload: ten intervals, ten players; all emitted labels in the reduced vocabulary.
  Two repeated ordinary loops and two native audio-end loops passed. The final
  interval is only 17.58 ms. Pause/restart, keyboard seeking/volume/mute, collapse,
  full-recording playback beyond a chord boundary, JSON export and reload/restore pass.
- At **390×844**, body width is 375 px including the viewport's scrollbar allowance;
  the expanded player stays within the screen. Desktop/mobile screenshots inspected.
  Browser page/console errors: **0**. No-chord computed fill is `rgb(20,26,34)`.

Two early browser assertions were corrected after inspection: observed Chrome
seek times are rounded to microseconds (a 1 µs boundary tolerance is appropriate),
and closing `<details>` dispatches its toggle event asynchronously. The final
check waits for that event's paused result. Neither required an application fix;
the original failed logs remain in ignored `output/playwright/chord-loops/`.

The [preliminary research limitation](../research/docs/chord_model_research_report.md#preliminary-limitation-seventh-and-extended-chords)
records the historical seventh-quality scores and the loss of sometimes-correct
detail. No new recognition-accuracy measurement is claimed. Loops use browser
timing and may have a small gap. Other browsers, native print preview and an
authenticated hosted upload remain unverified.

Release: runtime commit `a1e9319` is pushed to `main` and deployed as Modal
**v11**, tag `a1e9319`, at 23:42:56 +08:00 on 2026-10-21. Build completed in
170.651 seconds, including pinned-model verification/loading and the Flask
page-serving check. Live unauthenticated `GET /` and `POST /analyze` both returned
HTTP 401 with the expected Basic-login challenge. Resource/login configuration
is unchanged. Staged/commit secret scans and the tracked-text high-confidence
scan passed. Release metadata remains ignored in
`output/chord-loop-release-2026-10-21/`. The task-owned Chrome session and local
QA server are stopped; recordings, historical evidence and current QA artifacts
remain local. Subsequent release-note edits do not change the deployed runtime.

## Earlier Harmony interface follow-up (Modal v10)

The requested UI changes are implemented and deployed. Reference comparison
and chord correction controls are removed. Time signature replaces the articulation summary
and its standalone section. Harmony now has shared playback controls, two
proportional scroll/zoom views, matching chord colors and empty white no-chord
rectangles. Routine key/tempo boilerplate is removed; ambiguity and unavailable
states remain visible.

Validation:

- `node tests/test_frontend.cjs` passes, including focused zoom/tooltip/color,
  precise endpoint and full-recording/section playback regressions, plus existing
  upload, restore, export and storage-error coverage.
- Installed **Google Chrome** through headed Playwright: a real 22.1-second
  GuitarSet WAV upload completed locally in 10.627 seconds and restored after
  reload. Playback, restart, Space, arrow seeking/volume, mute, chord seeking,
  hover interval, button/keyboard/Ctrl-wheel zoom and reset passed.
- A display-only recurring-progression fixture verified reordered matching
  colors, white no-chord boxes, progression zoom/tooltip and print CSS wrapping.
  It was not represented as an inferred progression. The original real-upload
  report was restored afterward.
- A **390×844** Chrome viewport has no page overflow (body 375 px, viewport
  390 px including scrollbar); the timeline scrolls internally. Mobile playback,
  switching section/full-recording bounds, restart and first summary card passed.
- Browser console: zero errors/warnings on the final page. `git diff --check`
  passes. Desktop, mobile and print-layout screenshots were inspected.

The recurring-view check found a hidden-panel sizing defect, now fixed with a
regression check: measure after showing a previously empty panel so its first
zoom click works. Two browser assertions were corrected without app changes:
no-overflow allows the vertical scrollbar, and summary text checks account for
uppercase CSS. No application failure is concealed by those assertion changes.

Ignored evidence: `output/playwright/harmony-ui/`, including executable browser
checks and their final logs. Print CSS was checked through media emulation;
Chrome's native print preview/cancel and other browsers remain unverified.
Backend code, models and estimator thresholds were unchanged, so Python/model
accuracy suites were not repeated.

Release: runtime commit `b2f022c` is pushed to `main` and deployed as Modal
**v10**, tag `b2f022c`. The Linux image verified/loaded the pinned models
and passed its Flask page-serving smoke test. Live unauthenticated `GET /` and
`POST /analyze` both returned HTTP 401 with the expected Basic-login challenge.
An authenticated live upload was not run. Resource/login configuration is
unchanged. Final release metadata remains local in
`output/harmony-release-2026-10-21/release.json`.
See the [pilot workflow](pilot_workflow.md) for the user-facing controls.

## Earlier release review (before this interface change)

The running application was tested through installed Google Chrome using headed
Playwright controls. A real
22.1-second GuitarSet WAV upload produced the report. No reproducible application
defect was found; critical/high findings: **0**. No implementation feedback remained.

The following user flows passed:

- Report navigation and section expansion.
- Section play/pause, Space, keyboard seeking and volume, and restart.
- Chord selection/seeking, saving a correction, and restoring the prediction.
- JSON export, reference import/comparison, and clearing the reference.
- Invalid reference and invalid audio messages without losing the previous report.
- Successful audio retry after an error, re-enabled upload, and report/audio restore
  after reload.
- A 390×844 viewport without page horizontal overflow; navigation scrolls horizontally.

Export PDF opened Chrome's native print flow, which blocked automation. Preview
content and print cancellation remain **unverified**. This is a testing limitation,
not a demonstrated application defect. The automated frontend harness separately
passed its PDF-export checks.

Release verification also passed Python discovery: **191 tests run, 185 passed,
six skipped** for the optional native chord evaluator. Browser screenshots and
the detailed session report remain local in ignored `output/`.
