# Quality refinement results — 2026-10-21

**Latest model result:** the subsequent pretrained Consonance-ACE trial is now
integrated at the owner's request. On all 60 comping recordings, performed triads
increase from 42.48% to 46.16% and tetrads from 34.34% to 40.46%. See the
[integration summary](consonance_ace_benchmark.md) and
[researcher report](chord_model_research_report.md). The timing-only benchmark
below remains a separate historical comparison with a different denominator.

Follow-up: the [deeper research and 60-recording comparison](quality_plausibility.md)
reject harmonic-only chord input and a flat expanded vocabulary because overall
agreement regresses. The original 18-case baseline below replays exactly. The
follow-up applies a progression-label escaping repair and evaluator/test support;
it does not enable richer chord detection or change the analysis engine.

The approved chord benchmark is complete. Keep the applied improvements and stop
the current chord-timing refinement path: its **1.01% relative** real-recording
gain is below the owner's strict >5% continuation rule. Beneficial implemented
changes remain applied even below that threshold. This is a stopping point for
the measured paths, not evidence that every platform section is accurate or that
no further improvement is possible. No application code changed in this run.

## Newly executed chord benchmark

Actual current-engine DSP ran on **18/18 GuitarSet comping recordings**, selected
by the previously agreed manifest, covering six performers and five styles.
Instrument inference was replaced by an empty result; no instrument weights,
new media, training, cloud deployment or billable computation ran. The current
chord intervals equal the archived applied midpoint repair exactly on every case.
The earlier intervals come from its preserved paired before/after experiment.

The [approved contract](chord_evaluation_proposal.md) uses official
[`mir_eval` triad comparison](https://mir-eval.readthedocs.io/latest/api/chord.html#mir_eval.chord.triads):
root and chord content through the augmented fifth, ignoring bass and higher
extensions. References retain diminished, augmented, suspended and incomplete
sonorities; they are not reduced to the detector's major/minor vocabulary.

| Metric | Before timing repair | Current engine | Relative increase | Percentage-point change |
| --- | ---: | ---: | ---: | ---: |
| **Primary: performed-track duration agreement** | **49.0974%** | **49.5916%** | **1.0066%** | **+0.4942** |
| Secondary: instructed-track duration agreement | 55.4890% | 55.7397% | 0.4517% | +0.2507 |
| Performed-track per-recording mean, descriptive | 47.8588% | 48.2975% | — | +0.4387 |

Primary matched time increases **250.7271 → 253.2508 seconds**, over the same
**510.6728 labeled seconds**. Reference internal gaps and excluded reference time
are both zero. Missing predictions count wrong, including about 0.00003175 seconds
where reference endpoints extend past predictions. Prediction time outside the
reference is preserved separately, about 0.00015692 seconds in either version.
No timing collar, annotation-confidence weighting or outcome-based exclusion is
used. Overlapping predictions count wrong rather than double-counting correct
time; historical floating-point overlap totals only 1.99×10⁻¹³ seconds.

| Performed reference, style | Clips | Before | Current | Relative change |
| --- | ---: | ---: | ---: | ---: |
| Bossa nova (BN) | 4 | 23.03% | 23.15% | +0.51% |
| Funk | 3 | 24.13% | 24.42% | +1.20% |
| Jazz | 4 | 42.25% | 43.47% | +2.89% |
| Rock | 4 | 75.75% | 75.46% | **−0.39%** |
| Singer-songwriter (SS) | 3 | 69.53% | 70.66% | +1.63% |

Ten recordings improve, six regress and two stay equal. Four performer groups
improve; performers 03 and 05 regress by 0.95% and 1.38% relative respectively.
The aggregate benefit does not mean every recording improves. Full performer
and recording results remain in the score archive.

These are dependent, previously inspected acoustic-guitar references, with
lead-sheet-derived segmentation/roots. The same labels also appear on paired
solo recordings, which are not pooled into the score. No explicit `N` reference
occurs, so no-chord detection is untested. This result is neither general-song
accuracy nor statistical significance; recognition remains limited at 49.59% on
this diagnostic. Further recognition research needs broader suitable references
and listening adjudication, rather than more timing variants on these outcomes.

The 18 chord/meter DSP calls take **25.318 seconds summed**, median **1.4125
seconds** per recording. This is one local collection with model inference
skipped, not a paired speed comparison, full-analysis latency or cloud cost.

## Previously measured, applied improvements

These are historical validated results, **not rerun in this benchmark**. Their
different samples and metrics must not be added or called one overall accuracy
percentage.

| Applied change | Measured result | Scope and evidence |
| --- | --- | --- |
| Retain original CLAP queries and add family descriptions | Displayed errors **43 → 39**, **9.30% relative reduction** | 220 mixed clips / 401 scored observed pairs; [report](clap_family_descriptions.md) |
| Same query change, isolated instruments | Target display **125 → 154 / 186**, **23.20% relative increase** | Target presence, not exhaustive accuracy; some identities regress; [report](clap_family_descriptions.md) |
| Repair omitted opening sections | Timeline coverage **94.84% → 100%**, **5.44% relative increase** | 100 recordings / 51.6 seconds recovered; not verse/chorus accuracy; [report](refinement_round_1.md#approved-coverage-fixes) |
| Midpoint chord intervals | Synthetic mean boundary error **187.59 → 93.14 ms**, **50.35% reduction** | Generated transitions; real-recording agreement is measured separately above; [report](chord_timing_diagnostic.md) |
| Reuse global HPSS ratios | **10.65% less warm runtime** | Independent fixed 20-recording comparison; [report](hpss_ratio_reuse.md) |
| Reuse exact full instrument results | **7.54% less warm runtime** | Independent matched comparison; [report](instrument_result_reuse.md) |
| Reuse exact model windows | **5.71% less warm runtime** | Independent matched comparison; [report](instrument_result_reuse.md) |
| Share DSP features | **5.47% less warm runtime** | Independent matched comparison; [report](dsp_feature_reuse.md) |
| Specialized HPSS filtering | **2.84% less warm runtime**, retained | Below-5% implemented benefit; [report](hpss_filter_retention.md) |
| Load CLAP text model only on cache misses | **1.02% less request latency**, retained | Small six-recording local measurement; [report](clap_lazy_text_loading.md) |
| Reuse normalized chord templates | Historical **0.11% less warm runtime**, retained | Small descriptive effect; [report](chord_template_reuse.md) |

Other applied correctness fixes include canonical AudioSet identities, analysis
tail coverage, repeatable short-input handling, nullable unsupported articulation,
gain-relative dynamics, exact-digital-silence unavailable states, and precise
browser chord endpoints. They have focused regression evidence, without a
defensible general accuracy-improvement percentage.

Key/tempo/meter alternatives and later CLAP-pooling/fusion candidates were not
promoted where improvements failed to transfer or introduced regressions. For
example, the later conservative fusion variant reduces mixed errors 39 → 38 but
reduces isolated target display 154 → 152 / 186; it remains unapplied. Existing
key/tempo point estimators remain. Melody/solo lead-role identification, section
articulation accuracy and musical structure still lack suitable validation.

## Reproduction, verification and rights

New code is confined to [the archive scorer](../benchmarks/evaluate_chords.py),
[focused tests](../../tests/test_chord_evaluation.py) and documentation. **13 relevant
tests pass** in the isolated evaluator environment. An independently implemented
endpoint sweep checks all **72 recording × reference-track × version** results,
all aggregates, source identity and every selected audio/annotation checksum.
It shares the approved chord-label library and is not independent musical truth.
Production `.venv` has no `mir_eval` installation; numerical dependencies and
application requirements are unchanged. See [commands](../benchmarks/README.md#approved-chord-triad-diagnostic).

Evaluation-only `mir_eval==0.8.2` uses the official 102,794-byte wheel, checked
against PyPI's SHA-256. Its MIT notice and publisher metadata are preserved beside
the wheel. Existing GuitarSet CC BY 4.0 attribution and provenance are retained
in [the source review](dsp_quality.md#source-and-fixed-selection). No recordings
are redistributed; commercial model-license clearance remains a separate release
task. Hosted costs and reliability were not measured.

Owner-only artifacts in `output/chord-benchmark-2026-10-21/`:

| Artifact | SHA-256 |
| --- | --- |
| `manifest.json` | `6b95f511d6cf8d785cc6a5ea00614e80b5585376130777000c39bbbf97507814` |
| `current-predictions.json` | `cae11360005022aabd8495b281a934797870c45f8fd6b0ea86d6b25d67a643ee` |
| `scores.json` | `e9cfa8bbf0e9b05c8c41c1afa8d4885c062f8a1903ee60455a98f10133fd7b5d` |
| `verification.json` | `a8dc7f4ec9faba51d384c2bbca41cd4eb2b85a8ccbfff09002b0c3baf84787be` |
| `evaluator-provenance.json` | `54d1ec945b67036d1b9a883eb8fce210885fb663acae5e4183a49a5a7e514a78` |

The predictions embed current engine/runner sources, package versions, manifest
and original annotations; scores embed both engines, the scorer and all cases.
The historical comparison input retains SHA-256
`b5a4c4e31ba841100467b7e7b33f4d94731b84a18b5352dca33dbec2d69d19cd`.
The verification artifact embeds its executable independent driver.
