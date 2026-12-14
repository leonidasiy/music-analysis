# Chord abstention comparison — 2026-10-22

**Decision: retain production's pitch activation threshold of strictly greater
than 0.50 and its existing rejection rules.** The measured relaxations fill
“Unclear” intervals mainly with incorrect labels. This is a completed local
comparison, not a deployed decoder change or fresh held-out accuracy result.

## Scope and scoring

Use the same 60 retained GuitarSet recordings (1,832.641 seconds), verified
against the existing audio/annotation hashes. Freeze the production decoder,
feature code, checkpoint identity and evaluation sources before inference.
Hold hop 2,048, 20-second chunks, 0.50 pitch activation, 0.5-second event filtering,
audio-end clipping and model weights constant. Run inference once per recording,
then replay the identical logits through all six decoders and the complete
existing merging/filtering pipeline. Baseline replay must exactly reproduce the
original production predictions. The collection finished in 6.74 seconds,
excluding interpreter startup; this is not an upload or cloud-runtime benchmark.

The primary metric remains duration-weighted **performed-reference triad
agreement**. Predicted `X` counts wrong on all reference-labeled time, including
reference `N`; it is never converted to no chord or dropped from the denominator.
Reference `X` remains unsupported. The evaluator now provides the explicit opt-in
`score(..., abstentions_wrong=True)` while retaining historical strict defaults.
Prediction overlap still counts wrong; invalid labels still fail validation.

## Final-output comparison

| Decoder | Performed agreement | Instructed agreement | Unclear time | Improved / regressed recordings |
| --- | ---: | ---: | ---: | ---: |
| Current baseline | 54.0455% | 67.5785% | 7.3233% | — |
| Allow altered fifth if perfect fifth is also active | 54.0468% | 67.5451% | 7.0605% | 2 / 1 |
| Trust root head without requiring active root pitch | 54.2087% | 67.9613% | 6.5098% | 5 / 4 |
| Combine those two relaxations | 54.2073% | 67.9276% | 6.2471% | 6 / 5 |
| Remove altered-fifth veto | 54.0498% | 67.5530% | 4.7819% | 3 / 1 |
| Remove root-pitch requirement and fifth veto | 54.2102% | 67.9356% | 3.9937% | 7 / 5 |

All variants still require exactly one active major/minor third. No new global
activation threshold or confidence margin was introduced. The baseline's current
54.05% differs from the earlier native-label decoder's 55.77%; this comparison
finally measures the reduced decoder and must not replace historical results.

Fewer abstentions alone is insufficient. On performed-reference time where the
baseline emitted `X` and a relaxed decoder emitted a label:

| Relaxation | Newly labeled seconds | Correct newly labeled seconds | Agreement on newly labeled time |
| --- | ---: | ---: | ---: |
| Perfect fifth permits altered fifth | 4.815 | 0.024 | 0.49% |
| Trust root head | 14.907 | 3.042 | 20.41% |
| Both targeted relaxations | 19.722 | 3.066 | 15.55% |
| Remove fifth veto | 46.574 | 0.077 | 0.17% |
| Remove both requirements | 61.019 | 3.120 | 5.11% |

For example, trusting the root head improves aggregate agreement by only 0.1632
percentage points while filling nearly 80% of recovered time incorrectly.
Agreement conditional on emitting a musical label (excluding `N` and `X`)
falls from 59.42% to 59.06%; removing both requirements lowers it to 57.49%.
Short-event filtering can shift existing neighboring labels, so aggregate
changes are not identical to correct recovered seconds. Those effects remain
included in all reported final-output scores.

## Why rejection happens

Raw frame diagnostics, clipped to actual audio before event filtering:

| Rejection condition | Seconds triggering condition |
| --- | ---: |
| Neither third exceeds 0.50 | 103.209 |
| Altered fifth exceeds 0.50 | 49.815 |
| Root pitch does not exceed 0.50 | 41.915 |
| Both thirds exceed 0.50 | 1.296 |

Conditions overlap: their sum is not total rejected time. At least one rule
rejects 173.446 raw-frame seconds; final post-filter “Unclear” time is lower.
The main issue is absent third evidence, which does not support choosing major
or minor confidently. The separate root-head no-chord prediction is unchanged.
“Unclear” still combines insufficient evidence and unsupported harmony; this
experiment does not justify interpreting it as calibrated chord uncertainty.

## Verification, limitations and next step

Eight isolated evaluator tests pass, including explicit abstentions, full
reference denominators, no-chord references, overlap, invalid inputs and strict
historical defaults. All **720** variant/track scores match the frozen comparison
and **720 independent direct-intersection checks**. The production decoder's
hash is unchanged. Evidence is retained locally:

- [Frozen protocol](../../output/chord-abstention-2026-10-22/protocol.json)
- [Runner](../../output/chord-abstention-2026-10-22/run.py) and [raw predictions/scores](../../output/chord-abstention-2026-10-22/results.json)
- [Summary](../../output/chord-abstention-2026-10-22/summary.json), [recovered-time checks](../../output/chord-abstention-2026-10-22/check_rescues.py) and [verification](../../output/chord-abstention-2026-10-22/verification.json)

The corpus is guitar-only, already inspected and contains dependent performances.
Its references have the previously documented construction limitations. These
are development diagnostics; they cannot establish mixed-instrument accuracy or
whether a particular user's “Unclear” section is justified. The next useful
input is a few timestamped unclear intervals from representative mixed-instrument
recordings with independent chord labels. Target missing-third errors there
before considering another threshold change. No training, downloads, dependency
installation, browser review, deployment or cloud processing ran.
