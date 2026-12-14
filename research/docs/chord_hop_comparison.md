# Chord CQT-hop comparison — 2026-10-21

Subsequent decoder change: decoding is now limited to major/minor plus unclear
and no-chord states. This historical comparison used native richer labels;
its scores do not measure the reduced decoder. See the
[seventh-chord limitation and decision](chord_model_research_report.md#preliminary-limitation-seventh-and-extended-chords).

The fixed 60-recording local comparison supports retaining a **2,048-sample CQT
hop** in `chord_model.py`. Performed-reference triad agreement improves from
46.1629% to **55.7723%**, a 9.6094 percentage-point or **20.8162% relative** gain.
The primary score remains below the owner's 60% no-training target. No training,
fine-tuning, new recordings, dependencies, remote processing or deployment ran.

This implements the first experiment proposed in the
[preprocessing review](chord_preprocessing_findings.md). It demonstrates sensitivity
to the feature grid; it does not establish which grid generated the checkpoint's
undocumented training cache. The original trial and its scores remain preserved.

## Protocol and results

Both variants use the same pinned checkpoint, mono decoding and torchaudio
resampling, 22,050 Hz sample rate, 144 CQT bins at 24 bins/octave from C1,
peak normalization, 20-second chunks, threshold 0.5, 0.5-second short-event filter,
native Harte labels and precise audio-end clipping. Only the CQT hop changes.
The frame grid changes from 862 to 216 frames per padded 20-second chunk.
Beat synchronization stays off. The approved `mir_eval==0.8.2` scoring contract
and both reference tracks are unchanged.

| Duration-weighted agreement | Hop 512 | Hop 2,048 | Relative change |
| --- | ---: | ---: | ---: |
| Performed triads — primary | 46.1629% | 55.7723% | +20.8162% |
| Performed tetrads | 40.4613% | 51.1220% | +26.3479% |
| Performed root — diagnostic | 61.9491% | 79.1528% | +27.7708% |
| Instructed triads | 52.6684% | 69.0506% | +31.1046% |
| Instructed tetrads | 41.6044% | 56.5663% | +35.9622% |

All 60 paired cases finish without inference/scoring errors, covering
1,832.6404 labeled seconds. All native baseline label sequences match the
original trial; interval differences stay within its six-decimal serialization.
Primary agreement improves on 51 recordings, regresses on six and is unchanged
on three. Both cohorts and every measured style/performer improve on all pooled
root/triad/tetrad measures, on both reference tracks.

| Primary subgroup | Hop 512 | Hop 2,048 |
| --- | ---: | ---: |
| Original 18 recordings | 54.84% | 62.63% |
| Additional 42 recordings | 42.81% | 53.12% |
| Bossa nova | 32.57% | 42.27% |
| Funk | 18.46% | 30.91% |
| Jazz | 34.70% | 45.99% |
| Rock | 70.96% | 76.81% |
| Singer-songwriter | 71.61% | 79.66% |

Paired cluster bootstrap uses 2,000 fixed-seed draws. The primary change's
2.5th–97.5th percentiles are +6.24 to +12.97 points when grouping by the 27
source-track identifiers, and +6.35 to +12.26 points when grouping their 15
lead-sheet names across tempo/key/performer variants. These are descriptive
intervals on already inspected, dependent data, not fresh validation.

Both hops warm once before timing; pair order alternates by recording. Summed
local CPU chord-inference time falls from 19.8415 to 6.7766 seconds, **65.85%
lower**. Medians are 0.3136 and 0.1054 seconds. The collection takes 30.49 seconds
including scoring/checkpointing. This is one paired pass on short recordings,
excluding model loading, audio decoding/resampling and full instrument analysis;
it does not measure upload speed or cloud cost.

## Limits and next evidence

The six primary regressions are `01_Rock1-90-C#_comp`, `02_SS1-100-C#_comp`,
`03_BN2-131-B_comp`, `01_Jazz2-187-F#_comp`, `01_Rock1-130-A_comp` and
`02_Funk3-98-A_comp`. The Jazz recording falls from 16.05% to zero, and
`01_Rock1-130-A_comp` falls from 91.72% to 73.44%.

Native reference-quality slices also retain important failures:

| Reference quality | Labeled seconds | Triads 512 → 2,048 | Tetrads 512 → 2,048 |
| --- | ---: | ---: | ---: |
| Plain major | 691.990 | 73.31% → 84.30% | 67.74% → 83.32% |
| Plain minor | 210.614 | 66.99% → 81.86% | 64.74% → 81.86% |
| Half-diminished seventh | 51.919 | 6.13% → 35.15% | 6.13% → 31.40% |
| Suspended second | 46.404 | 0% → 0% | 0% → 0% |
| Suspended fourth | 24.304 | 8.12% → 5.33% | 0% → 5.33% |
| Major sixth | 68.808 | 30.86% → 32.17% | 9.46% → 0% |
| Explicit interval labels | 183.908 | 8.18% → 6.52% | 7.59% → 5.82% |

The complete slice archive includes smaller qualities and denominators. These
slices are descriptive, with notation sensitivity and annotation-construction
limits documented in the [research report](chord_model_research_report.md).
Aggregate benefit supports the small local change; it does not establish reliable
suspended/extended-chord recognition or improvement for every recording.

The primary gain exceeds the owner's continuation threshold, but further decoder
tuning needs a separate source-grouped validation/test design. Prioritize
previously uninspected, rights-cleared mixed-instrument references and blinded
qualified review of concrete disagreements. Reusing these cases is not a new
holdout. Training, spending, human participation and deployment are not inferred
from a below-60% score. Original cache provenance and CUDA/MPS remain unverified.

## Verification and reproduction

The experiment freezes adapter, asset registry, scorer and interval helpers
before inference. Audio, annotations, checkpoint, source and runner hashes are
recorded; complete predictions and references are saved after each paired case.
Independent interval-boundary partitioning reproduces all **720** saved scores
within 2.23e-16, and separately verifies group aggregation and both cluster
bootstraps. Root agreement is a secondary diagnostic using the same missing-time
and ambiguous-overlap handling; the primary scorer is unchanged.

Nineteen chord/model/evaluator tests and 35 workflow tests pass. The added
20-second A440 calibration checks the actual 216-frame/144-bin feature grid and
expected pitch bin. The integrated pipeline reproduces candidate predictions on
all 60 recordings. Its 120 paired reports have identical non-chord fields with
fixed empty instrument outputs; this isolates the chord path rather than claiming
to rerun every instrument model. A separate real-model Flask upload through the
project-tree isolated worker returns HTTP 200, nonempty instrument results and
exactly the saved candidate chords. Integration finishes in 194.75 seconds,
including the worker. Frozen source and project-tree hashes match afterward.

Local artifacts (ignored, owner-only):

- [Frozen protocol](../../output/chord-hop-2026-10-21/protocol.json),
  [paired predictions/scores](../../output/chord-hop-2026-10-21/results.json),
  [independent verification](../../output/chord-hop-2026-10-21/verification.json).
- [Quality slices](../../output/chord-hop-2026-10-21/quality-slices.json),
  [application checks](../../output/chord-hop-2026-10-21/application.json),
  [real-worker report](../../output/chord-hop-2026-10-21/real-worker-report.json).
- [Runner](../../output/chord-hop-2026-10-21/run_comparison.py),
  [independent verifier](../../output/chord-hop-2026-10-21/verify_comparison.py),
  [integration check](../../output/chord-hop-2026-10-21/check_application.py).

For another paired collection, copy `run_comparison.py` into a fresh directory
directly under `output/`, then run that copy using
`output/chord-benchmark-2026-10-21/eval-venv/bin/python` with `HF_HUB_OFFLINE=1`.
The script requires the retained original manifest, trial archive and audio;
it refuses to overwrite earlier results and records the actual source/package
identities. Use the same fresh directory for copies of the verifier and slicer.
No source audio or generated reports are added to the distributable application.
