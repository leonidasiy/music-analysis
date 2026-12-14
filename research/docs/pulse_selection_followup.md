# Pulse-selection follow-up — reject the onset/prior refinement

Status: 2026-10-20. The [initial rhythm-model comparison](rhythm_model_comparison.md)
identified half/double-tempo errors. A new experimental selector uses the existing
onset evidence and tempo prior to choose among those pulse levels. It looks useful
on the 27 inspected recordings but introduces new octave errors on 20 additional
recordings. Retain the current application estimator. No application model, frontend, section
purpose, quality standard or interpretation of the owner's 5% rule changed.

## Fixed refinement and additional recordings

The experimental [evaluator](../benchmarks/evaluate_pulse_selection.py) reads
archived Beat This! predictions, verifies their original inputs and rechecks the
unchanged primary estimator. It compares the model's original, half and double
median pulse. Each is ranked using linearly interpolated mean onset autocorrelation
at its lag plus the existing 120 BPM pseudo-log-normal prior, using the same
`log1p(1e6 * support)` transform and 320 BPM upper search bound as
[librosa's tempo estimator](https://librosa.org/doc/main/_modules/librosa/feature/rhythm.html#tempo).
The eight-second tempogram, sample rate and report rounding match the application.
Negative correlation contributes no positive support; missing pulse/onset evidence
remains unavailable. No weights, thresholds or priors were fitted. These synthetic
half/double candidates are experimental, and do not replace the application's
measured `tempo_candidates`.

The first development attempt exposed tiny negative FFT autocorrelation roundoff
and stopped before completing a case. That interrupted archive is retained.
Positive-support handling was corrected and tested before any additional-recording
predictions. The final source SHA-256
`74b0bebb7614b481f474afa4d0b6cd4cc9151e38465cd39ac3a3525ab950f5bc`
is identical in the completed development and follow-up archives. A timestamped
protocol froze the source, baseline, follow-up selection and existing scoring
before the follow-up run. No subsequent refinement was chosen from its outcomes.

The [follow-up manifest](../benchmarks/guitarset-rhythm-followup.json) includes
every eligible uninspected comping identity from the published fold with the
largest eligible count. Previously inspected identities and the three known
GuitarSet errata were excluded; ties would choose the lowest fold. Eligible counts
for folds 0–7 were 15, 18, 17, 19, 17, 18, 20 and 16, selecting all 20 in fold 6.
The [original v1.0 split](https://github.com/CPJKU/beat_this_annotations/blob/c3c47fd37d3074d9f8119f18bbf460f909609f22/guitarset/8-folds.split)
is pinned by SHA-256
`f89662e69dd27f586feec238f2e9f8f0da58841f8143460667b929e09a0f5bfc`.
Neither recording IDs nor audio hashes overlap the 58 previously inspected cases.

The new set uses `fold6`, whose checkpoint records `fold=6`, `no_val=False`,
`hung_data=False` and GTZAN as its test dataset. Development uses `single_final0`.
These are different checkpoints and cohorts: compare methods within each group,
and do not pool them as one deployed model. Published validation is not independent
test data. The 20 performances cover 16 lead sheets; only three recordings use
lead sheets absent from our previous selections. Performers/progression families
overlap training and previous local data. Microphone audio is used while the
published model split names mix variants of those performances. All references
are 4/4. These limits preclude general popular-music or meter-accuracy claims.

## Results at the same one-decimal report precision

Scoring reuses `benchmark.score_report` without changing its definitions. Exact
error is `abs(estimate/reference - 1)`; octave-aware error separately accepts the
reference, half reference or double reference. All methods produced estimates
for every selected case, so these means exclude no missing outputs.

| Group / method | Mean exact error | Median exact error | Maximum exact error | Mean octave-aware error |
| --- | ---: | ---: | ---: | ---: |
| Development 27 / current DSP | 10.54% | 1.33% | 53.81% | 8.56% |
| Development 27 / model median | 12.21% | 1.00% | 102.46% | 1.09% |
| Development 27 / onset-selected pulse | 4.87% | 0.83% | 104.08% | 1.10% |
| Additional 20 / current DSP | 20.67% | 30.52% | 54.55% | 17.34% |
| Additional 20 / model median | 12.77% | 0.84% | 50.00% | 2.43% |
| Additional 20 / onset-selected pulse | 15.90% | 0.83% | 101.65% | 2.44% |

On the additional recordings, selection improves three model-median estimates,
worsens two and leaves 15 unchanged. Against current DSP, it is closer on 12 and
worse on eight. Its lower mean than current DSP does not establish an acceptable
replacement: it worsens the model median's mean and creates these new errors:

| Recording | Reference | Model median | Onset-selected pulse |
| --- | ---: | ---: | ---: |
| `00_Rock2-85-F_comp` | 85 | 85.7 | 171.4 |
| `04_Funk3-98-A_comp` | 98 | 96.8 | 193.5 |

The selector also leaves approximately half-tempo 100 against reference 200 and
130.4 against reference 88. A median below 1% conceals these substantial errors.
The simpler model itself did better on this cohort but did worse on the initial
27; cohort and checkpoint both differ, so that reversal cannot isolate its cause.

Disposition: reject this selector for production. Investigate the identified
metrical-level errors with suitable additional evidence before another heuristic.
Neither beat/downbeat timing accuracy, other meters, variable-tempo behavior,
population accuracy, statistical significance nor platform convergence is proven.
The pending [section repair](refinement_round_1.md) and stopping-rule decision
remain separate owner decisions.

## Rights, isolation and verification

Attribution: Qingyang Xi, Rachel M. Bittner, Johan Pauwels, Xuzhou Ye and Juan P.
Bello, *GuitarSet: A Dataset for Guitar Transcription*, ISMIR 2018;
[GuitarSet v1.1.0](https://doi.org/10.5281/zenodo.3371780), CC BY 4.0. The
[existing source-grant evidence, notices and limitations](dsp_quality.md) apply.
The shared preparer verified both already-cached source archives and every selected
WAV/JAMS; the original audio/annotations were not changed or redistributed. No new
audio download, private upload, external inference, model training or cloud work ran.

The experimental checkpoint uses the authors' same declared MIT grant and
[training-rights caveat](https://github.com/CPJKU/beat_this/blob/b95c8ab0c58c2d9fcfd40508ae8dffbc05ac4f5c/README.md#license)
as the initial experiment. Its 81,054,590 bytes came from the authors' checkpoint
host, SHA-256
`07b32a484f2c99b676e7061650ea2cd2f9f889d87ea6c712782c5855742070b1`.
This observed hash identifies the download; no independent publisher checksum was
located. Strict local loading used `weights_only=True`, CPU float32 and
`dbn=False`. Previously isolated packages were reused; no application dependency
or model asset changed. This does not close commercial release clearance.

All 27 development and 20 follow-up comparisons completed. Seven focused tests
cover half/double selection, prior behavior, missing/invalid evidence, negative FFT
roundoff, archived scores, changed inputs, overwrite protection and interruption
checkpoints. Verification also checked identical frozen source, full input hashes,
disjoint follow-up IDs/audio, original references, exact archive-only rescoring and
selected-candidate replay. No application/UI suite was rerun because those files
were untouched. The analyzer remains byte-identical to the prior comparison.

Archives remain ignored and owner-only 0600:

| Artifact | SHA-256 |
| --- | --- |
| `beat-this-followup-2026-10-20.json` — raw model outputs and full provenance | `02812f911f80f49e7a6a78826b4b4d12a1f936f595e711b0e7ffa0cd3007269c` |
| `pulse-selection-development-fixed-2026-10-20.json` | `c9062066086b3a28452060f13655e0aa06d1aaa0115ee2ed31ccf626ebdb1e93` |
| `pulse-selection-followup-2026-10-20.json` | `7372d30b56648df415cfb12575108540d9fa9eb5db69b9894cfaa8df4eb819fd` |
| `pulse-selection-comparison-2026-10-20.json` — exact summaries and analysis script | `568f79218eee74810b230ee06fffc364380facc23337cb5c1f383cc23af86666` |

Raw collection preserves full JAMS, logits/timestamps, checkpoint hyperparameters,
manifest, model/runner source, source/license discovery and the frozen protocol.
The collection script is embedded there and retained locally at
`output/evaluate_beat_this_followup.py`. With those prepared inputs/archives:

```sh
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmarks/evaluate_pulse_selection.py --predictions output/beat-this-followup-2026-10-20.json --output output/pulse-followup-repeat.json
.venv/bin/python -m unittest discover -s tests -p test_pulse_selection.py
```

Use a new output path. This evaluator needs existing audio for onset evidence,
but does not load any neural model. Saved comparisons can be rescored from their
archived predictions/candidate scores without audio or weights. These recordings
are now inspected and cannot serve as fresh validation for further tuning.
