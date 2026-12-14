# PLP-to-global-tempo comparison — reject this adapter

Status: 2026-10-21. Two frozen PLP comparisons complete on all **78 guitar and
115 drum recordings**. Independent replay verifies all **386 pulse reconstructions**.
Neither adapter replaces the production tempo estimator. A normalization defect
in the experimental library method is reproduced and corrected only in an
isolated research function; the application and installed package remain unchanged.

## Method and scope

[Predominant local pulse (PLP)](https://librosa.org/doc/0.11.0/generated/librosa.beat.plp.html)
uses a Fourier tempogram to infer local pulse positions. This experiment asks
whether those positions, reduced to a single median inter-pulse interval, improve
global BPM estimates. It does not evaluate PLP's other beat-tracking, streaming
or variable-tempo uses.

The initial protocol freezes the whole inspected selection from the
[previous drum/guitar diagnostic](groove_rhythm_diagnostic.md) before running:
all 78 previously admitted guitar tempo cases and all 115 supplied GMD WAVs.
The nine missing GMD audio cases remain explicit source exclusions in the
original manifest; no new case is excluded based on a prediction. Original
splits and comping/solo groups remain available, but these inspected convenience
samples are not independent validation or representative popular-music accuracy.

The adapter reuses production's onset-strength envelope and three-onset gate,
eight-second frame window, strict upper BPM bound below 320 and exact
`−0.5 × (log2(BPM) − log2(120))²` prior. PLP has no additional lower BPM bound.
Use the documented local maxima as pulse positions, then
`60 × sample_rate / (512 × median(diff(maxima_frames)))`, rounded to one decimal.
Fewer than three maxima or an out-of-range derived BPM produces unavailable;
availability is always counted separately. No threshold fitting, reference
matching tolerance or octave correction is added.

Scoring retains `benchmark.score_report`: primary exact relative error is
`abs(predicted/reference − 1)`. Octave-aware error stays a separate diagnostic.
Neither a different pulse level nor a smaller numerical normalization error
automatically satisfies the owner's requirement for overall product benefit.

## Results

Every method returns an estimate for all selected cases. Values below are means
of exact relative BPM error, **not the percentage of songs predicted incorrectly**.

| Source | Recordings | Current production | Initial PLP adapter | Phase-corrected PLP adapter |
| --- | ---: | ---: | ---: | ---: |
| GuitarSet | 78 | 17.9536% | 76.7571% | 74.6036% |
| GMD electronic-kit performances | 115 | 26.4168% | 64.3641% | 62.9537% |

Against production, the corrected adapter worsens mean error **315.54% relative**
on guitar and **138.31% relative** on drums. It also worsens every original
selection split and both guitar playing-style groups. Guitar estimates improve
on 13 cases, worsen on 58 and stay equal on seven; drum estimates improve on 14,
worsen on 70 and stay equal on 31. Availability stays 78/78 and 115/115, so no
mean is improved by dropping difficult cases.

The corrected adapter also worsens mean octave-aware error: guitar
10.5805% → 13.1092%, drums 7.6968% → 8.7634%. On the frame-quantized synthetic
60-BPM control, both adapters give 123.0 BPM; 120/180-BPM controls give
123.0/184.6. These constructed controls are separate from the real-recording
diagnostics and do not establish general beat-timing accuracy.

Disposition: **reject both adapters** for production. Correcting the numerical
defect is insufficient to resolve metrical-level mistakes. Do not tune more
parameters on these outcomes and label the resulting fit as fresh validation.

## Isolated normalization defect

The installed librosa **1.0.0** source is embedded in the protocols. The cited
0.11 documentation describes the same operations; its
[published source](https://librosa.org/doc/0.11.0/_modules/librosa/beat.html#plp)
also shows the normalization expression. The reproduction concerns our actual
installed source, without claiming every release has been tested.

After retaining frequency peaks, PLP intends to normalize the complex coefficients
before inverse transformation. Its denominator takes a complex maximum before
taking magnitudes:

```diff
- np.abs(ftgram.max(axis=-2, keepdims=True))
+ np.abs(ftgram).max(axis=-2, keepdims=True)
```

The failing minimal coefficient pattern is a negative retained coefficient and a
zeroed frequency bin: `[-1+0j, 0+0j]`. The original calculation chooses zero and
divides by its tiny-value safeguard, producing magnitude `9.22 × 10¹⁸` rather
than one. Removing either the negative coefficient or zero bin removes this
failure. Taking magnitudes first preserves the intended scale.

A deterministic reproduction runs the actual PLP body and observes its real
inverse-transform input. A sixteen-second synthetic onset train produces a
maximum normalized magnitude **7.36 × 10¹⁹**, failing a unit-magnitude assertion
with a float32 roundoff allowance. The one-expression correction passes the
same test, maximum **1.000000119**, without changing the prior, frequency
selection, window or peak-to-BPM adapter. The first harness attempt failed before
DSP because it omitted the module's postponed-annotation compiler setting; that
initial harness source is preserved, and the corrected harness supplies the
original setting rather than changing DSP code.

Independent reconstruction of the real-corpus runs finds oversized coefficients
on **193/193** initial signals and **0/193** corrected signals; the corrected
maximum is **1.000000238**. It still yields poor global BPM estimates. This
separates a confirmed numerical-contract repair from an unsupported musical
accuracy claim. Production uses onset autocorrelation and never calls PLP, so
this is not a newly discovered defect on the current `/analyze` path.

## Provenance and verification

No audio or checkpoints were downloaded, uploaded, changed or used for training.
The existing GuitarSet and GMD CC BY 4.0 grants, attribution, original annotation
identities and GMD checksum-verification limits remain in the parent manifests
and [source review](groove_rhythm_diagnostic.md). The installed librosa BSD license
is retained with the copied research function in the phase-correction protocol.
No new dependency, model asset, deployment or billable cloud operation is used.

The verifier checks all frozen source/archive/audio identities and actual WAV
durations. It reconstructs Fourier transforms from the original onset streams,
applies the frequency mask/prior and both normalization rules, runs inverse
transforms and independently computes pulse normalization and local maxima.
It calls neither tested PLP function, the Fourier-tempogram wrapper nor the
local-maxima API. Every pulse sample, peak and BPM matches exactly. All scores,
availability counts, relative changes and subgroup summaries are independently
recomputed, along with both versions of the synthetic pulse controls.

Owner-only files under ignored `output/`:

| Artifact | SHA-256 |
| --- | --- |
| `plp-tempo-research-2026-10-21/protocol.json` | `f587aaccc3650007b9bdcabbfa90d328db03163daeacc8e2a2d65bec8bf82970` |
| `plp-tempo-research-2026-10-21/comparison.json` | `af03f673d3d5b560d0e2123543ac10edab62b5fb6b15a030a23d50a27fc6d16b` |
| `plp-phase-tempo-research-2026-10-21/protocol.json` | `a7a6254b3af0771e15b61e1ef942f7fe4deb8c2051b424853dea9b927e56f052` |
| `plp-phase-tempo-research-2026-10-21/comparison.json` | `85da3b52b15383083cf150274451a15b069a33ae7905cc926ee3fb64009f4e07` |
| `plp-phase-tempo-research-2026-10-21/verification.json` | `0793830ea149071cfef21060af936ee5bdb2aab98be36f2538c6f8f52c53edd0` |

These archives embed complete drivers, candidate/upstream source, original
selection/provenance references, package identities, full tempo outputs, pulse
vectors/peaks and normalization evidence. The original verified archives retain
full annotations and onset streams. Preserve them when repeating, using new
destination paths rather than overwriting evidence.

```sh
HF_HUB_OFFLINE=1 .venv/bin/python output/evaluate_plp_tempo.py
# Expected to fail the actual normalization assertion on installed PLP:
.venv/bin/python output/repro_plp_normalization.py --output NEW-current.json
# The isolated candidate passes the identical assertion:
.venv/bin/python output/repro_plp_normalization.py \
  --source output/plp-tempo-research-2026-10-21/plp-phase-candidate.py \
  --output NEW-candidate.json
HF_HUB_OFFLINE=1 .venv/bin/python output/evaluate_plp_phase_tempo.py
HF_HUB_OFFLINE=1 .venv/bin/python output/verify_plp_tempo.py
```

Application source remains SHA-256
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.
No application/frontend suite was repeated for this unapplied experiment.
No new whole-report, hosted-cost, public-release, variable-tempo, beat-timing or
platform-wide convergence result is claimed. The separate section-evidence
and tie-policy proposals remain pending their own owner decisions.
