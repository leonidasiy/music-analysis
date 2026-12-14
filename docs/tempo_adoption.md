# Direct neural tempo adoption — 30 October 2026

**Status: existing local implementation retained; current-app regression verified 9 November 2026.** Eight actual full-analyzer off/on pairs tied at1/8 above-tolerance failures per arm, with one rescue and one regression, zero missing/severe outputs, and all direct predictions matching the prior component ledger. This verifies execution, not a new independent accuracy gain. Static packaging checks do not establish a Docker image/container-runtime build, commercial clearance or completion of broader rhythm/meter validation.

## Method now wired into development source

`analyzer.analyze()` passes the original decoded mono waveform and native sample rate to `tempo_model.predict_tempo()`. The pinned Beat This! 1.1.0 `single_final0` checkpoint runs float32 on MPS when available, otherwise CPU. The official minimal decoder operates at 50 frames/second with its unchanged zero-logit threshold. At least four finite, nonnegative, strictly increasing beat events are required; BPM is `60 / median(diff(events))`. There is no octave correction, BPM clipping, parameter fitting or reference-driven selection.

The report retains full numerical precision; the UI displays one decimal and identifies the direct model. Candidate alternatives are empty rather than invented confidence scores. Silence/DC and insufficient beats return no BPM. Ordinary backend unavailability is explicit; resource failures propagate. The old `analyzer._estimate_tempo()` remains an explicit legacy baseline, **not an automatic fallback**. Meter still uses the prior independent DSP path; no meter or downbeat-accuracy improvement is asserted.

## Evidence and scoring policy

Use the percentage of intended recordings above a **strict 8% relative-BPM error** (`100*abs(predicted/reference-1)`), not mean error magnitude. Exactly 8% is acceptable; a numerical comparison epsilon of 1e-9 percentage points handles equality. Severe deviations strictly above 50% and missing estimates stay separate. Conservative comparisons include missing in unacceptable-or-missing incidence, always retaining the full intended denominator.

The frozen development pilot has 151 recordings: original estimator 62/151 (41.06%) combined failures; preprocessing candidate 59/151 (39.07%); direct model 11 above tolerance plus 2 missing, 13/151 (8.61%); DP 16/151 (10.60%). Direct severe failures are 2/151 (1.32%), versus 27/151 (17.88%) for the old estimator. Independent saved-output audits verified 151 activation pairs, 302 event readouts and paired arithmetic. The production-component ledger contains all 151 intended inputs and matches the saved direct predictions. Its recorded `tempo_model.py`, `model_assets.json` and `requirements.txt` hashes still match; `analyzer.py` has since changed, including the maximum-two policy. The 9-November current-source full-app check reproduces the eight selected direct predictions, rather than treating an old whole-file analyzer hash as current.

These are **training-exposed, narrow development observations**, not independently confirmed broad accuracy: 100 exact publisher-training matches, 21 publisher-validation matches, 18 related-comp solos and 12 unresolved identities. Publisher validation is not untouched or performer/session-independent. Solos remain 6/18 (33.33%) combined failures and all three new direct regressions against preprocessing are solos. The unresolved subset remains 4/12 (33.33%).

### Contrary historical comparison

The [older 27-recording validation comparison](rhythm_model_comparison.md) remains a historical rejection under mean-error magnitude. Post-hoc rescoring at the current incidence endpoint gives 7/27 (25.93%) legacy versus 5/27 (18.52%) direct, no missing; **severe errors worsen from 1/27 to 2/27**. Its CPU, 22,050-Hz and one-decimal setup differs from the current pilot. The cohorts overlap: do not pool them or present this as a new independent confirmation. The historical report and endpoint are not rewritten.

## Assets, setup and rollback

The checkpoint is pinned in `model_assets.json` with SHA-256 `38b96e499575734e71f66fa27538ecc5a24f057bdd67e5228b4efff219ac95dc`. Preparation is explicit: install the pinned `requirements.txt`, then `python model_assets.py --download`; `python model_assets.py` verifies offline. Inference never downloads. Actual checkpoint metadata is checked (`fold=None`, `no_val=False`) and weights are loaded with `weights_only=True`; the upstream network-capable loader is not called. Package/runtime versions are pinned, and source/license notices are included in the build context.

Local adoption reused the already verified checkpoint and three pure-Python wheels. No audio acquisition, retraining or model download was needed. Rollback requires an explicit source decision to call the preserved legacy helper; missing direct estimates do not trigger it automatically.

## Completion boundary and open work

- Fresh production-component comparison, integration/regression tests (227 run, zero failures/errors, nine documented skips), one real 12-second full-report smoke, localhost desktop/mobile browser checks and independent code/scope review pass on retained source-bound evidence. Static deployment-packaging qualification passes for pinned dependencies, checkpoint identity, license notices and build-context files. Image-build/container-runtime qualification has not run; it remains a release limit.
- Independent, rights-evidenced **genre/audio-type-diverse final validation remains open**, retaining source/artist/composition/performance grouping and category-level scores.
- Beat-event timing, perceptual tactus, downbeat timing, literal/changing meter, solo failures and production/hosted release qualification are separate work. Do not mark all of rhythm/meter complete.
- Ungated DP fabricates approximately 300 BPM on non-rhythmic controls and is not adopted. CASM was not run and remains deferred pending explicit decoder licensing.

## Primary references

- [Beat This! official code and model documentation](https://github.com/CPJKU/beat_this) — publisher implementation; code/weight licensing does not establish underlying training-audio rights.
- [Publisher annotation v1.0](https://github.com/CPJKU/beat_this_annotations/tree/v1.0) — source split metadata, not independent empirical replication.
- [Immutable checkpoint mirror](https://huggingface.co/oulianov/beat_this/tree/fea475438eb3b8e509c7661a44f1ca97ffbe9829) — byte provenance, not another performance study.
