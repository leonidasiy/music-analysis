# Exact-silence dynamics — approved and applied

Status: 2026-10-21. The owner approved the exact-silence unavailable state.
The backend, screen/print rendering and focused regression coverage are applied locally.

Subsequent approved work also applies the [instrument correction](exact_silence_instrument_proposal.md):
new entirely zero reports have no instrument/technique predictions and unavailable
lead/articulation headlines. The evidence and scope below describe the earlier
dynamics-only revision.

A ten-second, exactly zero waveform previously produced a 0 dB curve and an `ff`
section marking. That followed the retained zero-RMS calculation, presenting
digital silence as the top of the relative loudness scale. Key, tempo, meter,
chords and section articulation already have their own missing-evidence behavior.

| Result | Previous exact-silence output | Applied output |
| --- | --- | --- |
| Dynamic range card | `0 dB` | `Unavailable` |
| Section dynamics | `ff / fortissimo`, mean `0 dB` | `Unavailable — digital silence` |
| Dynamics chart | Flat line at the top, `0 dB` | `Dynamics unavailable: digital silence.` |
| JSON dynamics measurements | Numeric zero | JSON `null` for unavailable measurements |

The condition is an exactly zero decoded analysis waveform, not a learned
silence detector or a new loudness threshold. Very quiet nonzero audio retains
its existing peak-relative interpretation. Silent passages inside an otherwise
nonzero recording also retain the existing global-reference floor and markings.

Applied JSON contract for this condition only:

- `global_dynamics`: `mean_db` and `range_db` become `null`, with
  `status: "unavailable"` and `reason: "digital_silence"`.
- Every existing dynamics-curve timestamp remains; its `db` becomes `null`.
- Each section's `dynamics`: `mean_db`, `min_db`, `max_db` and `marking` become
  `null`, with the same status and reason.

Nonzero reports retain their existing fields and values. The browser must render
the unavailable state in the overview, section list/detail, chart and printed
PDF, without interpolating `null dB`, `undefined` or an `ff` label. JSON export
preserves the explicit missing measurements. Historical reports retain their
saved values; this proposal does not infer silence from old 0 dB reports.

Benefits: removes the reproduced false loudness statement and explicitly
represents undefined peak-relative dynamics. Costs: consumers of new silence
reports must handle nullable measurements; a zero dynamic range is no longer
displayed even though the waveform is constant. This does not change instrument
recognition, lead-role detection, section boundaries, or nonzero dynamics.

Verification: all **158 Python tests** and the existing Node frontend harness pass.
Twelve generated zero cases cover 8/16/22.05/48 kHz and 0.25/3/10 seconds,
including curve timestamps, existing sections and strict JSON nulls. The numeric
RMS helper remains unchanged. Two generated nonzero controls, including an
160 dB quieter recording with a silent passage, retain complete pre-change DSP
reports exactly. The zero control changes only dynamics fields.

Real isolated-worker uploads pass for generated silence and an existing licensed
OpenMIC recording. The latter's complete ordered report matches its frozen
pre-change comparison. Locks release, temporary files disappear and the model
text cache is preserved. An actual browser upload shows unavailable dynamics in
the overview, expanded section and chart; browser storage restores that report
after reload. Screen and print CSS were visually inspected, with no null/undefined
text or browser errors. The operating-system Save as PDF dialog was not exercised.

Owner-only evidence: [workflow archive](../../output/exact-silence-application-2026-10-21/workflow.json),
[validation record](../../output/exact-silence-application-2026-10-21/validation.json),
[screen](../../output/playwright/exact-silence-screen.png) and
[print rendering](../../output/playwright/exact-silence-print.png).
An initial comparison-harness failure omitted the isolated baseline's unchanged
instrument metadata path; its failed archive/log remain alongside the successful
run. The harness now explicitly shares the project's metadata; application code
did not need a repair for that failure.

This corrects twelve generated cases, not a population accuracy percentage.
Other outputs remain outside this approved correction: the real zero upload
still receives false instrument detections and the existing lead/articulation
headlines. Their standards were not changed. No new licensed assets, model,
dependency, training, spending or deployment was introduced.
