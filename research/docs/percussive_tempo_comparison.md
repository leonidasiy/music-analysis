# Percussive-only tempo comparison

Status: 2026-10-21. **Rejected; application unchanged.** Default percussive
extraction before tempo onset analysis slightly lowers mean error on guitar but
raises it on drums and guitar comping. It does not meet the owner's greater-than-
5% relative improvement objective. A larger solo-only gain does not justify a
general replacement.

## One frozen candidate

The candidate changes only the waveform passed to tempo's onset-strength call:
`librosa.effects.percussive(y)` replaces `y`. This uses the installed defaults
for STFT, harmonic/percussive separation and waveform reconstruction, described
by the official [percussive extraction API](https://librosa.org/doc/0.11.0/generated/librosa.effects.percussive.html)
and [HPSS example](https://librosa.org/doc/0.11.0/auto_examples/plot_hprss.html).
The hypothesis is that separating attacks from sustained energy could improve
pulse selection; the documentation does not establish that task benefit.

There is no margin/kernel sweep, fitted fallback or new model. Constant-input
checks, mean onset aggregation, event detection, three-event abstention,
eight-second tempogram, 120 BPM prior, search range, one-decimal BPM, candidate
peak rules and scoring definitions remain fixed. Onset values, candidate peaks
and availability may change because the analyzed component changes. Meter,
chords, instrument inference and production feature-sharing code are not edited.

These runs exercise the standalone helper without a supplied onset envelope.
Current `analyze()` supplies its shared envelope; replacing only the helper's
fallback expression would leave that production path unchanged. Adoption would
need explicit integration at that caller and whole-report validation. The
candidate is rejected before that work, so this is a comparison of tempo
algorithms, not a claim of changed full application reports.

The protocol freezes all **78 previously admitted GuitarSet** and **115 available
Groove MIDI Dataset** recordings before candidate inference, preserving original
source groups and guitar solo/comping labels. These are already inspected
diagnostics, including groups whose historical names contain “fresh”; this is
not new held-out validation. Original media and annotation hashes are checked.
No source audio is acquired, modified, redistributed or sent outside the local
analysis workflow. Existing [GuitarSet](dsp_quality.md) and
[GMD](groove_rhythm_diagnostic.md#source-rights-and-selection) attribution, CC BY
4.0 evidence and limitations apply; commercial application clearance is separate.

The earlier [uniform-prior result](dsp_quality.md#predeclared-comparisons-and-results)
already rejects that alternative on guitar. It is not repeated or refined here.

## Results

Primary error remains `abs(rounded_prediction / reference − 1)` using
`benchmark.score_report`. Half/double-tempo matches remain a separate diagnostic.
All 193 cases produce estimates in both variants; no failed or abstaining cases
are dropped. No statistical-significance or population-accuracy claim follows.

| Source / subgroup | Recordings | Mean exact relative BPM error, before → candidate | Relative change in mean error |
| --- | ---: | ---: | ---: |
| GuitarSet, all | 78 | 17.9536% → 17.7050% | 1.38% reduction |
| GMD, all | 115 | 26.4168% → 26.6756% | 0.98% increase |
| Guitar comping | 60 | 16.1581% → 17.0278% | 5.38% increase |
| Guitar solos | 18 | 23.9384% → 19.9624% | 16.61% reduction |
| Guitar historical performance-validation group | 20 | 20.6659% → 23.3207% | 12.85% increase |
| GMD test | 72 | 30.8520% → 31.2653% | 1.34% increase |
| GMD validation | 43 | 18.9905% → 18.9905% | 0% |

Relative error reduction is `(before − candidate) / before × 100`, not a
percentage-point change. Source corpora are not pooled into a general-accuracy
headline. Guitar improves on three recordings, worsens on three and stays equal
on 72; drums improve on four, worsen on two and stay equal on 109.

Concrete regressions include guitar `02_SS3-84-Bb_comp`: 83.4 → 129.2 BPM against
84, and GMD `drummer1/eval_session/10`: 99.4 → 198.8 BPM against 102. Conversely,
guitar `01_Rock1-90-C#_solo` improves 184.6 → 92.3 against 90. Correcting one
octave error while creating another does not resolve pulse-level ambiguity.
The prespecified retention screen fails; production keeps its existing waveform.

## Reproduction and verification

Local drivers under ignored `output/` are `evaluate_percussive_tempo.py` and
`verify_percussive_tempo.py`. The protocol embeds the original/candidate helpers,
complete engine and scorer sources, input archives/IDs, installed package
versions and upstream implementation sources. Exclusive paths protect earlier
evidence. The comparison archives all 386 tempo dictionaries, complete onset
arrays/events, tempogram hashes/strengths, source references and per-case scores.

The separate verifier reconstructs separation using STFT → HPSS → ISTFT without
calling `effects.percussive`, then calculates mean positive spectral flux and its
alignment without `onset_strength`. It rebuilds tempograms with explicit padding,
Hann windows, autocorrelation and normalization; recomputes prior ranking and all
candidate peaks; and independently checks references, scores, every source/split/
playing-style summary and the frozen retention decision. Shared low-level
transforms and the existing HPSS implementation remain dependencies of this check.
All **193 recordings / 386 baseline-candidate reconstructions** pass, including
exact onset arrays, tempogram hashes and the complete tempo dictionaries' values.
Every score and subgroup summary is verified; the retention decision remains false.

| Owner-only artifact | SHA-256 |
| --- | --- |
| `percussive-tempo-2026-10-21/protocol.json` | `f72faed5341082bc7784fab64c3cc1c9482bcd9c4205ab4c313b193e97573968` |
| `percussive-tempo-2026-10-21/comparison.json` | `4d4db46bb8cd472849ec5bf859888ddb041145b0f541b032e7429c69a47a7659` |
| `percussive-tempo-2026-10-21/verification.json` | `00a4394883d61316dc5ab210c402166f2da8a3fb04dc06ff658ddd1fae0210e6` |

The production engine remains SHA-256
`58e0e2047901f54bdc1b31b8d14d19374a1783e34f6a17cd8378e41d6da6eac9`.
No production tests, full-model upload, listening review, new model access,
training or cloud work are required for this rejected isolated experiment.
Runtime/cost benefit, broader musical accuracy and whole-platform convergence
remain unestablished. Pending changes to musical standards remain separate.
