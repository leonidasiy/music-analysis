# Chord-template normalization experiment

## Current status — retained after owner clarification

The constant-template normalization change is **applied locally**. The owner
clarified on 2026-10-21 that beneficial changes already implemented should be
retained even below 5%; that rule governs refinement stopping, rather than a
minimum retention requirement. The historical observed 0.11% runtime reduction
below is small and is not a new or statistically established speedup claim.

The current rebase changes exactly two expressions in `analyzer.py`, preserving
the later midpoint timing, progression, cache and DSP repairs. Its isolated check
replays all nine archived chroma controls with exactly equal complete chord runs
and progressions. On the checked six-frame control, template norm calls fall
from 144 to 24 while the 12 frame norm calls remain. The frozen stage-only check
is retained as evidence, not shipped as a test depending on ignored archives.

All **150 Python tests** pass after application. A real project-tree Flask upload
with all pinned models produces a complete report exactly equal to the prior
frozen baseline, removes temporary files, releases the lock and leaves the
project text cache unchanged. See the [stage evidence](../../output/chord-template-retention-source.json)
and [application record](../../output/chord-template-retention-application-2026-10-21/application.json).
The resulting analyzer SHA-256 is
`bf84b7ad183ff0d046d196f9817fe13971e3593602c01db5c9c69ffeabcf874c`.
No recognition accuracy gain, additive percentage saving or cloud benefit is
claimed. The original comparison and verification archives are unchanged.

## Historical standalone disposition

Original status: 2026-10-21. **Rejected; application unchanged then.** Moving constant
normalization out of the per-frame chord comparison preserves the measured
outputs, but improves the fixed full-analysis workload by only **0.11% relative**.
This does not establish the owner's greater-than-5% improvement threshold or a
meaningful speed gain. No chord-recognition accuracy improvement is claimed.

## Candidate and frozen comparison

The current detector creates 24 major/minor triad vectors, then divides each by
its norm during every chroma-frame comparison. The isolated candidate normalizes
each vector once at construction instead. These are the only two changed
expressions. Chroma extraction, frame normalization, smoothing, comparison order,
tie behavior, silence threshold, chord runs and progression selection stay the
same. No musical standard, report field, model or dependency changes.

Before inference, the protocol freezes the same 20 licensed recordings used in
earlier runtime comparisons: eight OpenMIC pilot, six OpenMIC follow-up and six
GuitarSet recordings. Audio hashes and selection-archive identity are verified.
Both engines share the pinned evaluation-mode models/device and warm once each.
Three paired rounds per recording alternate AB/BA order. Timing includes decode,
DSP and inference with identical scorer instrumentation; model loading and
artifact serialization are excluded. Selection does not depend on timing.

Every complete report, global model diagnostic and actual source score/coverage
return must match exactly, without tolerance or tied-row canonicalization.
Nine additional controlled chroma cases exercise zero input, uniform ties,
individual pitch classes, float32/float64 and large/small scales through the
actual extracted chord-classification statements. All comparisons pass.

| Cohort | Recordings | Sum per-recording median seconds, before | Candidate | Relative reduction |
| --- | ---: | ---: | ---: | ---: |
| OpenMIC pilot | 8 | 6.38014 | 6.37689 | 0.05% |
| OpenMIC follow-up | 6 | 3.24989 | 3.25292 | −0.09% |
| GuitarSet | 6 | 13.61712 | 13.59243 | 0.18% |
| Combined | 20 | **23.24714** | **23.22225** | **0.11%** |

Relative reduction is `(before − candidate) / before × 100`. Combined round-total
reductions are 0.14%, 0.16% and 0.18%. All **60 measured pairs / 120 complete
reports**, plus both warmups, match exactly on all three required output groups.
The candidate is not retained: these small differences are descriptive timing
variation, below the predeclared retention threshold. A cheaper inner loop alone
does not demonstrate a useful full-pipeline improvement.

## Evidence and limits

An independent verifier reconstructs every median from the three paired timings,
checks execution order, all cohort/round aggregates, all output comparisons,
selection/audio hashes and the exact two-expression source delta. It also verifies
that production still equals the frozen original engine:
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.

Owner-only artifacts under ignored `output/`:

| Artifact | SHA-256 |
| --- | --- |
| `chord-template-reuse-runtime-2026-10-21.json` | `90562dd331f5ed8ecdba9c9538c447ed5829f58af1b7aa9e970a2a36cd8a8917` |
| `chord-template-reuse-verification-2026-10-21.json` | `fadaae74198db3a1ac0f5e5d25cfd9e9101d2476bfafc28d518b1e825a2d0c45` |

The runtime archive embeds the complete runner, both engine sources, frozen
selection/references, model inventory, package/machine identities, controlled
inputs/results and all paired reports/source returns. Local drivers are
`output/evaluate_chord_template_reuse.py` and
`output/verify_chord_template_reuse.py`. Outputs are created exclusively; use new
paths if repeating. Existing dataset grants/credits and their limitations apply.
No source audio is changed, redistributed, sent remotely or used for training.

No application tests or new upload check were needed for this rejected,
isolated-only experiment. No cloud cost, cold-upload latency, representative
musical accuracy, listening review or whole-platform convergence is established.
The [harmony reference limitations](harmony_baseline_readiness.md) still require
an explicit comparison policy before interpreting ambiguous solo/performed chord
labels. Pending RMS-floor, nullable-articulation/HPSS and instrument tie decisions
remain separate and unapplied.

## Key/chord chroma reuse follow-up

This historical isolated result is superseded for application status by the
[five-part DSP bundle](dsp_feature_reuse.md), which includes the same chroma
reuse and reduces warm workload time 5.47% relative with exact measured outputs.
The constant-template normalization candidate above was later retained under
the owner's clarified policy, as recorded at the top of this document.

On the later engine `d709931f0a2e325a00809182661989da204158d38378fc4d35ef21c824964204`,
an isolated candidate retains key estimation's raw 512-hop CQT chroma, takes
every sixteenth column and applies the existing infinity normalization for the
8,192-hop chord detector. Standalone key estimation keeps its existing path.
No chord timing, taxonomy, score or model changes are proposed.

The same frozen 20-recording workload first passes exact feature-array and final
chord-field comparisons, with maximum difference zero. Three alternating AB/BA
full-analysis rounds then preserve all **60 paired complete reports**, global
diagnostics and actual source-score returns exactly. The two warmups also match.
Independent replay checks the four source replacements, inputs, every output,
order, median and aggregate.

| Cohort | Recordings | Sum median seconds, before | Candidate | Relative reduction |
| --- | ---: | ---: | ---: | ---: |
| OpenMIC pilot | 8 | 6.39677 | 6.22807 | 2.64% |
| OpenMIC follow-up | 6 | 3.26073 | 3.15088 | 3.37% |
| GuitarSet | 6 | 13.63719 | 13.48697 | 1.10% |
| Combined | 20 | **23.29470** | **22.86592** | **1.84%** |

Combined round-total reductions are 1.80%, 2.02% and 1.61%. This preliminary
timing pass overlaps the BabySlakh download and incremental checksum hashing;
AB/BA pairing does not establish absence of contention. Its observed gain is
below the predeclared greater-than-5% relative retention threshold, so the
candidate is **not adopted**. No quiet repeat or broader boundary/control run is
needed to promote this rejected candidate; those would be necessary before any
future adoption. There is no runtime-convergence or accuracy conclusion.

Owner-only artifacts under ignored `output/`:

| Artifact | SHA-256 |
| --- | --- |
| `chroma-reuse-runtime-2026-10-21.json` | `f4f8c3f30d9ab22595baf2d70c75b04be63b7b389d18c6c530ee6b038f297fc6` |
| `chroma-reuse-verification-2026-10-21.json` | `64d27fbc2e9fb949ccaca0b6d0b2983f31dd8cf0b1e3e62b0a63a1f9ca7d849e` |

The preflight archive is `output/chroma-reuse-preflight-2026-10-21/`; drivers are
`output/probe_chroma_reuse.py`, `output/evaluate_chroma_reuse.py` and
`output/verify_chroma_reuse.py`. Production retains the frozen engine bytes.
No application tests, upload check, training, cloud work or section-standard
change occurred for this isolated, rejected experiment.
