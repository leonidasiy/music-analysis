# Pretrained chord-model comparison and integration

Subsequent product vocabulary change omits sevenths and other voicing detail;
see the [research limitation](chord_model_research_report.md#preliminary-limitation-seventh-and-extended-chords).
The native-label scores preserved here do not evaluate that reduction.

Latest refinement: the [completed hop comparison](chord_hop_comparison.md)
retains a 2,048-sample CQT hop, raising performed triads/tetrads to 55.77%/51.12%.
The original hop-512 model-adoption comparison below remains preserved. The
follow-up improves pooled results but retains individual and quality-specific
regressions; it is not fresh generalization evidence or training authorization.

The owner authorized a local Consonance-ACE trial and conditional adoption if
performance was promising. The fixed 60-recording GuitarSet comping comparison
improves performed-chord agreement, so the pretrained model replaces the
major/minor template recognizer. No training or fine-tuning is introduced.

The [detailed researcher report](chord_model_research_report.md) contains the
original papers, model/training settings, evaluation contract, failure slices,
provenance gaps and prioritized research experiments. The separate
[preprocessing review](chord_preprocessing_findings.md) traces the paper/release
hop-size mismatch to pinned source files without changing inference defaults.

| Duration-weighted agreement | Previous recognizer | Consonance-ACE | Relative change |
| --- | ---: | ---: | ---: |
| Performed triads — primary | 42.48% | 46.16% | +8.68% |
| Performed tetrads — secondary | 34.34% | 40.46% | +17.82% |
| Instructed triads — separate diagnostic | 52.03% | 52.67% | +1.22% |
| Instructed tetrads — separate diagnostic | 48.13% | 41.60% | −13.55% |

These are chord-label agreement scores across 1,832.6404 labeled seconds, not
probabilities, instrument scores or general music accuracy. All 60 cases and all
240 track/metric comparisons complete. Both the original 18 and additional 42
recordings improve on the performed metrics. Every measured style and performer
improves on primary triads; individual recordings can regress. Root-only agreement
declines slightly, from 63.00% to 61.95%. The instructed-tetrad regression remains
a material limitation. The primary improvement exceeds the owner's 5% relative
continuation threshold; absolute agreement remains below the owner's 60%
no-additional-training threshold. Neither result authorizes training.

The approved `mir_eval==0.8.2` triad metric already ignores bass/inversion: C major,
C/E and C/G receive equal credit. It compares the chord root and triadic content;
it does not equate every chord sharing a root. Tetrads also ignore inversion while
checking more pitch content. A focused evaluator regression verifies this policy
and preserves native Harte labels, including extensions, explicit interval sets
and inversions. Historical compact `Cmaj` / `Cmin` predictions remain supported.

## What still causes disagreements

The [read-only diagnostic](../../output/chord-error-diagnostic-2026-10-21/REPORT.md)
partitions performed-reference time into 40.46% tetrad agreement, 5.70% triad
agreement with tetrad disagreement, 15.79% same-root/different-triad, 25.63%
different-root and 12.42% no-chord predictions. Missing predictions are negligible.
The overall score is therefore not explained solely by omitted sevenths.

Plain major/minor labels score about 73%/67% on triads. Including their extensions,
the major/minor families score 63.78%/44.65%; suspended references score only
2.79%. These slices have different denominators and are not independent tests.
Style scores range from 18.46% for funk to 71.61% for singer-songwriter recordings.
Richer labels are supported, but reliable sus-chord recognition is not established.

GuitarSet's performed chords are inferred from note annotations, using lead-sheet
roots and boundaries; the reference is not an independent human consensus about
the heard harmony. Its creators explicitly describe this construction in the
[dataset paper, §5.2](https://guitarset.weebly.com/uploads/1/2/1/6/121620128/xi_ismir_2018.pdf).
Style/voicing mismatch, missed harmonic activity and annotation conventions are
plausible contributors. These scores do not establish how much error is perceptual
ambiguity versus an incorrect model prediction. Reviewing representative
disagreements is preferable to assuming either explanation or loosening the
approved metric. The [Consonance-ACE paper](https://arxiv.org/abs/2509.01588)
also examines human annotation disagreement; its published results are separate
from this local benchmark.

## Production behavior

`chord_model.py` contains the checkpoint's forward architecture and inference
routines without upstream's training framework. The pinned official source is
commit `d17633aea4e68e616e735d09df97b97ae3428e71`; checkpoint SHA-256 is
`6ab1a314366fefb3d09e351ae7cb7f826a9e0718e94e7ff164df844ba7bcd954`.
Asset preparation downloads it explicitly; inference checks the hash, loads with
`weights_only=True`, removes only the training loss buffer and strictly loads
the remaining tensors. The MIT notice is retained. See the
[asset/license review](consonance_ace_assets.md) for dependency and release limits.

The engine reuses its decoded native mono waveform and the model's torchaudio
resampler for chord input, retaining the existing librosa input for other DSP.
Inference preserves upstream's 20-second chunks, CQT frequency settings,
normalization and decoder defaults; the evaluated local refinement uses a
2,048-sample CQT hop in place of upstream inference's 512. Upstream pads final
chunks and returns intervals past the recording;
the adapter clips them to the precise audio end. Exact digital silence returns
`N` without loading the model. Model failures propagate rather than silently
falling back to a different recognizer. UI, corrections, JSON and print preserve
native labels; earlier reports remain readable. Docker preparation includes the
new source, notice, asset verification and model load.

The official trial used 25.48 seconds summed CPU inference for 60 short recordings
(median 0.408 seconds, maximum 0.672 seconds), plus 0.045 seconds for model loading.
These are local chord-only timings, not full uploads, cloud cost or a five-minute
runtime guarantee. Production adds only the Harte formatting dependency and its
music21/Lark dependencies; training-only Lightning, gin and pumpp are not added.

## Reproducible evidence

- [Frozen official trial](../../output/consonance-ace-trial-2026-10-21/REPORT.md):
  pinned source/checkpoint/packages, original annotation and audio hashes, native
  predictions, errors and every case's scores. Independent hash/aggregation audit
  passes. The evaluation uses the already inspected cohort, not a fresh holdout.
- [Adapter parity](../../output/consonance-adapter-2026-10-21/parity_report.json):
  bitwise-equal CQT and forward outputs against official code; all 60 clipped
  native label sequences and interval counts match. Maximum boundary difference
  from six-decimal `.lab` files is 0.5 microseconds and maximum score difference
  is below 0.000000064.
- [Combined pipeline replay](../../output/consonance-integration-2026-10-21/pipeline.json)
  and [production scores](../../output/consonance-integration-2026-10-21/production-scores.json)
  record the applied engine separately from the official trial.

## Application checks

The integrated application suite runs 179 Python tests (173 pass, six evaluation
tests skip in the application environment); the Node frontend harness passes. All 15 relevant
evaluation/alignment/archive tests pass in the isolated evaluation environment.
The final synthetic-smoke notation compatibility repair additionally passes all
12 benchmark tests; it equates historical `Cmaj` with native `C:maj` without
changing the approved real-music metric or treating different qualities as equal.
All model assets verify offline. Actual Flask uploads of licensed audio and
exact digital silence succeed. Real Chromium playback, native-label correction,
restoration, JSON export and print rendering were exercised; original predictions
remain separate from corrections. The 60-case combined replay preserves every
non-chord report field from its controlled baseline, with instrument inference
mocked during that replay. Browser evidence includes the
[chord correction capture](../../output/playwright/consonance-chord-correction.png).

No cloud work or new audio acquisition is part of this change. Commercial redistribution and hosted reliability remain
separate work; this small acoustic-guitar benchmark does not establish general
audience accuracy.
