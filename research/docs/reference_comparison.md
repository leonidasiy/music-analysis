# Local reference-report comparison (historical)

Removed from the frontend at the owner’s request on 2026-10-21. The notes below
record the earlier implementation and its checks; they do not describe current UI.

Implemented 2026-10-21 in the existing analysis interface. After a report is
displayed, choose a previously exported JSON report under **Reference comparison**.
The table compares duration, tempo and its candidates, key candidates, instrument
family labels and recurring chord labels. An overlaid energy plot aligns each
recording from start to end; its dB values remain relative to each recording's
own peak. This is descriptive comparison, not a musical-similarity score.

The reference stays in browser memory for the session. Importing or clearing it
does not change the current report, audio, chord corrections, saved analysis or
exports. No audio is reanalyzed and the reference is not uploaded. Missing fields
are unavailable; malformed fields produce an inline error and clear the previous
reference. Imported labels are rendered as text. Legacy reports and reports with
separate user corrections or null digital-silence dynamics are supported.

Validation: `node tests/test_frontend.cjs` passes, including asynchronous JSON
imports, invalid JSON/field shapes, hostile labels, null energy, clearing,
unchanged current audio/report and export separation. A real Chromium session
renders the existing `analysis.json` fixture, imports that file through the file
chooser, displays both columns and the energy plot, and clears the reference.
There are no browser console errors; resource inspection shows no reference
upload. The [screen capture](../../output/playwright/reference-comparison.png) was
inspected. `git diff --check -- index.html tests/test_frontend.cjs` passes.

This does not improve estimator accuracy or validate the legacy fixture's labels.
Comparison is omitted from PDF and JSON exports, and reference audio playback is
not provided. Large JSON files can consume browser memory; Safari/Firefox and
mobile devices were not exercised in this check.
