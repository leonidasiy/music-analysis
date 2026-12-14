# Analysis-quality sprint — delivered locally

Latest: [instrument fusion repairs and matched regression](instrument_fusion_repair.md).

Follow-up: [tail coverage repair and fresh full-report prompt validation](quality_followup.md).
The promising wording was rejected after it added observed misses on fresh data;
production retains the original prompts.

This increment prioritizes evidence and useful analysis with a small pilot
interface. No cloud deployment, paid computation, fine-tuning or new dependency
was added.

| Area | Delivered behavior/evidence | Material limit |
| --- | --- | --- |
| Instrument correctness | Removed eight incorrect AudioSet ID overrides. All 527 model classes now resolve through the bundled canonical ontology. | Saved reports retain their old predictions; reanalyze to apply the fix. |
| Instrument evaluation | [Sixty individually CC BY 4.0 OpenMIC recordings](openmic_baseline.md), verified archive/audio, original partitions, artist-disjoint development/evaluation, partial-label scoring and independent source-model archives. | Small coverage-oriented sample, sparse/disputed/duplicate annotations, broad class projections and unknown training overlap. |
| Key/tempo quality | [Thirty-six-recording DSP comparison](dsp_quality.md), including 24 additional recordings selected before predictions. Retained existing point algorithms after alternatives failed to improve consistently. | Shared progression templates; large tempo outliers and unpitched-key errors remain. |
| Honest output | Key-representation disagreement and alternative reading, actual tempo peaks, explicit unclear key on unusable profiles and nullable tempo with insufficient onsets; UI/exports/benchmark handle the contract. | “Estimated” is not confidence. Silence handling is not general percussion/unpitched detection. |
| Prompt research | [Fixed CLAP wording experiment](clap_prompt_experiments.md), development selection followed by separate evaluation. Selected template AP 0.8722→0.9222 on the same 15 evaluation classes/68 observed pairs. | Production prompts remain unchanged: full vocabulary, score transformation, fusion and display effects need validation. |
| Pilot usefulness | [Timed chord playback and corrections](../../docs/pilot_workflow.md), native audio controls, interval picker, separate browser-local correction provenance, safe JSON/PDF review exports. | One saved report/audio pair per browser; no accounts, synchronization, import, timing edits or automatic training. |

The instrument diagnostic completed 60/60. On its evaluation observations, the
current displayed output had TP/FP/FN/TN = 24/3/4/53. These are counts on selected
observed labels, not general accuracy. The independent-model AP comparison does
not establish that a model should be removed or fine-tuned. Several omitted
instrument detections still rank correctly before the display rule; listen and
review the source labels before altering thresholds.

The public frontend remains the existing protected workbench; separate public
educational pages and licensed samples are still pending. Hosted costs,
commercial artifact/license clearance and reliability remain separate open work
in the [license review](../../docs/commercial_licenses.md) and [Phase 0](../../docs/phase0.md).
Dataset grants are recorded in the [rights review](../../docs/music_rights_and_accuracy.md),
without certifying every third-party right or commercial release obligation.

## Verification

- All 73 Python unit tests and the existing Node frontend checks pass. Focused
  coverage includes AudioSet identity agreement, AP ties, sparse/duplicate label
  handling, verified extraction, uncertainty boundaries and immutable corrections.
- Actual local inference: all 60 instrument cases; both DSP comparison splits;
  60 CLAP prompt cases; and three synthetic Flask uploads.
- After the AudioSet fix, the real Flask subprocess workflow completed a licensed
  ten-second OGG upload and four-second silence upload. Silence returned unclear
  key, null tempo and no-chord intervals; model diagnostics were not exposed in
  the web report. Artifact: `output/quality-upload-2026-10-20.json`.
- Local Chromium exercised playback, seek, correction/save/reload/reset and a
  390px mobile layout. Node checks also cover new key/tempo rendering and old
  saved reports. No Safari/Firefox or accessibility conformance claim is made.
- Full prediction artifacts stay under ignored `output/`, with owner-only
  permissions, exact source/model identities and reproducible commands in the
  individual reports. Documentation links and the diff were checked.

Next investigate the concrete instrument disagreements by listening and test the
promising prompt wording through the full vocabulary/fusion on fresh licensed
material. Add broader tempo/key reference coverage before adopting a new DSP
estimator. Use invited-user playback/corrections to learn whether the analysis
helps their work; browser corrections are feedback, not verified training labels.
