# Instrument fusion repair — matched regression on 100 recordings

Two consistency bugs are fixed locally. A weaker CLAP description can no longer
overwrite stronger evidence for the same canonical instrument. Raw CLAP cosine
suggestions can no longer bypass fusion when constructing global or section
reports. All prompts, model weights, relative-score transformation inputs,
numeric thresholds and report field names remain unchanged.

## Resulting behavior

CLAP still encodes all 71 production text prompts. After computing the existing
relative scores over that full set, the engine keeps the strongest relative score
and cosine per canonical instrument. Existing maximum coverage per name is
preserved. This prevents repeated descriptions from overwriting a higher score
or occupying multiple positions in the instrument ranking.

Both report paths now consume the fused output, which already applies the
instrument whitelist, coverage rules, aliases, family suppression and CLAP
complement tiers. The existing inclusive 0.20 cutoff remains; section detections
must also belong to the displayed global list. Family bars remain maximum member
scores. CLAP-only world instruments remain supported through fusion.

Removed comments claimed a top-three/similarity-gap filter that the code never
implemented. No such filter was introduced. Scores remain uncalibrated; these
repairs do not validate the existing heuristic tiers or establish fine-instrument
accuracy. Saved reports remain readable with their original predictions;
reanalyze to apply the fixes. Rankings, family maxima and the frontend's derived
lead instrument may change.

## Controlled comparison and results

The two existing manifests fix 60 original-pilot and 40 follow-up OpenMIC excerpts.
All are previously inspected, individually CC BY 4.0 recordings. This sprint adds
no audio source, license interpretation, annotation or tuning split. Original
credits, license/source fields, release evidence and audio hashes remain in the
[pilot](../benchmarks/openmic-pilot.json) and
[follow-up](../benchmarks/openmic-fusion.json) manifests. The same attribution and
rights limits in the [original baseline](openmic_baseline.md) apply; audio remains
unmodified. This is regression evidence, not fresh validation or audience accuracy.

The first attempted comparison correctly failed its source-invariance check:
the original 60-case archive predates the tail-window repair. For example,
`003972_284160` decodes to 480,001 samples at 48 kHz despite its rounded ten-second
duration. Its extra final window changes CLAP scores. Comparing that archive
directly would mix two different repairs.

The controlled 60-case baseline was therefore rerun from the preserved pre-fusion
source, which already includes the tail repair. The source hash matches the engine
used by the earlier 40-case prompt experiment. A private module ran the trusted
snapshot with the original root-relative assets; the working tree was never
swapped. Exact engine/runner source text, supporting-source hashes, actual packages,
model assets and full predictions were archived. The existing 40-case baseline
already had the matching window behavior and needed no rerun. The original
historical archives remain untouched.

| Cohort | Scored observed pairs | TP / FP / FN / TN, before and after | Combined AP, before and after |
| --- | ---: | --- | ---: |
| Original pilot development, 30 clips | 112 | 43 / 4 / 5 / 60 | 0.9298 |
| Original pilot evaluation, 30 clips | 84 | 24 / 3 / 4 / 53 | 0.9688 |
| Follow-up evaluation, 40 clips | 54 | 19 / 3 / 2 / 30 | 0.9375 |

All **250 scored observations** retained their displayed decision. Source BEATs
and EfficientAT outputs, mapped maximum CLAP cosines, key, tempo, chords and
dynamics were exactly equal in the matched comparisons. Combined AP also stayed
equal within each cohort; the cohorts have different class denominators, so do
not compare or average those AP values as one accuracy number. Missing,
fractional/disputed and duplicate-group annotations remain unscored.

Across 99 of the 100 clips, unscored displayed names changed: **104 additions and
245 removals**, counting each name within each clip. Duplicate handling can promote
an instrument through its strongest description, while removing raw bypasses can
remove suggestions that did not survive fusion. These counts are neither false
positives removed nor verified improvements. Sparse references cannot settle
their audibility or the world-instrument distinctions; listening review remains
necessary. No numeric rule was selected to improve these now-inspected results.

## Verification and artifacts

- All **84 Python tests** passed. Three new focused tests cover maximum canonical
  scores after the unchanged transform, sparse-class projection, raw global and
  section bypasses, inclusive cutoff and surviving fused world instruments.
- Existing Node frontend checks passed, including empty reports, instrument cards,
  playback, corrections, persistence and exports. The report contract is unchanged.
- A real licensed OGG upload through Flask's isolated worker returned HTTP 200 in
  7.357 seconds. Every displayed row had fused coverage, global names were unique,
  section membership/cutoffs held and model diagnostics were absent from the
  browser report. Artifact: `output/fusion-repair-upload-2026-10-20.json`.
- The offline comparison asserted exact source-score invariance and checked all
  100 repaired reports for whitelist membership, coverage, unique names, cutoff,
  section membership and complete family grouping. A read-only specialist reviewed
  the implementation, tests and matched-baseline isolation.

Full prediction and comparison archives remain in ignored `output/`, owner-only
0600. Their identities:

| Artifact | SHA-256 |
| --- | --- |
| `fusion-repair-matched-baseline-2026-10-20.json` — 60 pre-repair reports | `00d949463f072d1cd035985acfa39cc2b2e15ea4a043d35e9ac5f8ecec1856d4` |
| `fusion-repair-pilot-2026-10-20.json` — 60 repaired reports | `35a12c1b2eeb22d5e369cc557a61a1cdd38b42a15054613f0c29e47179c9af65` |
| `fusion-repair-followup-2026-10-20.json` — 40 repaired reports | `8fc9e1800dac4e118cb7265ee34731cdadc6ba8321f6f41f7a4c72e02159b1dc` |
| `fusion-repair-comparison-2026-10-20.json` — exact summaries and per-case changes | `f8aed5abc17ebb96184698f85349ce4904848029c0240f6782ce73e37fdaa4b2` |

The comparison archive includes its complete assert-based analysis script and
input artifact hashes. The matched baseline includes its complete engine and
runner source. To rerun current repaired inference with the prepared media/models:

```sh
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmark_instruments.py --manifest research/benchmarks/openmic-pilot.json --output output/fusion-pilot-repeat.json
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmark_instruments.py --manifest research/benchmarks/openmic-fusion.json --output output/fusion-followup-repeat.json
```

Use new output paths. No training, deployment, paid compute or public accuracy
claim was introduced. Further heuristic tuning needs new evidence; the next
independently useful roadmap work is preparing the static public pages and
licensed examples locally, alongside listening review. Publication and hosted
analysis still require the separate release and operating checks in the
[hosting and operating guide](../../docs/hosting.md).

## Equal-mean fusion follow-up

Status: 2026-10-21. **Rejected; existing maximum-score fusion retained.**
The candidate replaces only the AudioSet score maximum with the equal mean of
the already transformed BEATs/EfficientAT scores for matching canonical labels.
One-source labels retain their original score. Existing coverage source selection,
CLAP prompts, complement tiers, family corroboration thresholds, aliases, family
suppression and the inclusive 0.20 display rule stay fixed. Lower AudioSet scores
can nevertheless change the inputs to those unchanged CLAP rules. This is an
ensemble experiment, not probability calibration, a new model or fitted weights.

Before replay, a protocol fixes all **100 already inspected** licensed OpenMIC
recordings and **221 captured global/section calls**, preserving the three
existing cohorts. The complete actual scorer returns and coverage maps come from
the [repeatability capture](fusion_repeatability.md); input, source, metadata and
media hashes are checked. Each recording's individual CC BY 4.0 grant and the
original creator/artist credits remain in the unchanged manifests above. No new
audio, inference, training, external processing, dependency or cloud work occurs.

Scoring retains sparse nonduplicate unanimous-only observations, voice exclusion,
the same class projection, tied-score AP and displayed decisions. The declared
retention rule requires more than 5% relative reduction in displayed FP+FN, with
neither FP nor FN increasing and combined macro AP nondecreasing within each
cohort. Passing would support a separate frozen recording/full-report study,
including section consequences, rather than automatic application.

| Cohort | Observed pairs | Current TP / FP / FN / TN | Equal mean TP / FP / FN / TN | Combined macro AP, current → mean |
| --- | ---: | --- | --- | ---: |
| Pilot development | 112 | 43 / 4 / 5 / 60 | 43 / 3 / 5 / 61 | 0.929825 → 0.929825 |
| Pilot evaluation | 84 | 24 / 3 / 4 / 53 | 24 / 3 / 4 / 53 | 0.968750 → 0.937500 |
| Follow-up evaluation | 54 | 19 / 3 / 2 / 30 | 19 / 3 / 2 / 30 | 0.937500 → 0.937500 |

Across the same 250 observed decisions, errors fall **21→20**, a **4.76% relative
reduction**. The sole changed observed decision removes displayed bass for the
development recording `022425_952320`, whose reference is negative. This does not
adjudicate the audibility of unannotated instruments. Combined AP uses identical
19/16/8 eligible classes per cohort and is not pooled: pilot-evaluation bass AP
falls 1.0→0.5, lowering its macro AP **3.23% relative** despite unchanged displayed
counts. The candidate fails both the improvement threshold and nonregression rule.

All 221 baseline replays reproduce the captured fused rows as multisets; tied
ordering remains governed by the separate pending policy. Controlled checks cover
the 0.9/0.1→0.5 matching-label mean, unchanged winning-source coverage, one-source
fallback and empty sources. No proposed tie or section-evidence standard is applied.

Independent verification obtains the same candidate results by giving both inputs
their mean and running the **unchanged maximum fusion**, while carrying original
coverage through both inputs. All 221 fused/technique outputs agree. Original
BEATs/EfficientAT/CLAP scores, raw CLAP suggestions and source-based family
uncertainty are checked unchanged. Separate sparse-label scoring reconstructs
every cohort's displayed counts, duplicate/disputed exclusions, combined class AP,
class denominators and macro AP without using `summarize` or its AP helper.

Ignored owner-only artifacts embed the protocols, complete replay outputs,
reference metadata, summaries and executable drivers:

| Artifact | SHA-256 |
| --- | --- |
| `output/instrument-mean-fusion-2026-10-21/protocol.json` | `bc9deb6920b154427ff7f68c3c3ff916738f1a07baf90eb8eeac4198c163846f` |
| `output/instrument-mean-fusion-2026-10-21/comparison.json` | `3e9ac3b4b4fa92a46dc847fb52f3fdda8905c157025d7e9ef8885825b3887db7` |
| `output/instrument-mean-fusion-2026-10-21/verification.json` | `9dfa967274da662d5c4be5c0c1a0f3d83373ce6800fce7e9d7870392a2e50dd4` |

Local drivers are `output/evaluate_instrument_mean_fusion.py` and
`output/verify_instrument_mean_fusion.py`; use matching captured inputs and new
output paths for reproduction. Engine SHA-256 remains
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.
No application regression run or frontend change is needed for this rejected
isolated candidate. Sparse broad labels do not validate fine instrument names,
section audibility, population accuracy or whole-platform convergence; commercial
release and hosted-operation questions remain separate.

The subsequent [report-boundary audit](instrument_reporting_audit.md) evaluates
child-cutoff suppression and earlier whitelist filtering. Neither improves final
scored decisions. It also corrects an initial misclassification of 442 internal
taxonomy candidates as public violations: the final report filter already removes
them. Earlier filtering changes 39 section descriptions without adjudicated benefit
and is not applied. A focused final-report regression and 18 related tests pass.

## Geometric-mean fusion follow-up

Status: 2026-10-21. **Rejected; maximum-score fusion retained.** A frozen one-factor
experiment replaces the matching-label AudioSet maximum with the geometric mean
of the nonnegative, already transformed BEATs/EfficientAT scores. One-source
fallback, original coverage selection, CLAP tiers, family support, aliases,
suppression, score rounding and inclusive 0.20 cutoff remain unchanged. There are
no fitted weights or new models. Scores remain uncalibrated. This follows the
failed arithmetic-mean experiment; it is a separate, fixed consensus hypothesis.

All 100 previously inspected individually CC BY 4.0 recordings and 221 captured
global/section calls are fixed before replay. Original cohorts, sparse observed
labels, unknown/disputed/duplicate exclusions, voice exclusion, class mapping and
AP denominators stay fixed. The protocol retains the earlier requirement for
more than 5% relative displayed-error reduction with no cohort-level FP, FN or
combined macro-AP regression. Passing would permit further frozen validation,
not automatic application or approval of a new section standard.

The experiment applies the actual final-report generic filter before measuring
combined/global rows, then restricts section rows to displayed global names at
the existing cutoff. Baseline replay reproduces all 100 actual global lists and
121 section lists as multisets. Internal taxonomy candidates are not counted as
public errors. Section projections are inspected, not scored as audible ground
truth; captured returns do not establish full candidate report behavior.

| Cohort | Current TP / FP / FN / TN | Geometric mean TP / FP / FN / TN | Combined macro AP, current → candidate |
| --- | --- | --- | ---: |
| Pilot development | 43 / 4 / 5 / 60 | 43 / 3 / 5 / 61 | 0.929825 → 0.929825 |
| Pilot evaluation | 24 / 3 / 4 / 53 | 24 / 3 / 4 / 53 | 0.968750 → 0.937500 |
| Follow-up evaluation | 19 / 3 / 2 / 30 | 17 / 2 / 4 / 31 | 0.937500 → 0.937500 |

Across the same 250 observed decisions, errors remain **21→21: 0% relative
improvement**. False positives fall 10→8, but misses rise 11→13. The four changed
decisions remove bass on negative-reference `022425_952320` and ukulele on
negative-reference `118488_203520`, while losing cymbals on positive-reference
`114242_46080` and guitar on positive-reference `149408_88320`. Pilot-evaluation
bass AP again falls 1.0→0.5; its cohort macro AP declines 3.23% relative. These
regressions reject the unconditional consensus replacement. The reference labels
do not adjudicate unannotated instruments, fine taxonomy or section audibility.

Independent verification gives both tagger inputs their geometric mean, carries
original coverage through both, and runs unchanged maximum fusion. All 221
fused/technique outputs match as multisets. Original source scores, raw CLAP
suggestions and source-based family uncertainty remain unchanged. Separate
sparse-label counting and tie-aware AP arithmetic reproduce every class/cohort
denominator, exclusion, changed observed decision and rejection condition.
Controlled checks cover unequal scores, zero, equal scores, one source and empty
sources. Input, audio, metadata, supporting-source and license identities pass.

Owner-only archives under ignored `output/instrument-geometric-fusion-2026-10-21/`:

| Artifact | SHA-256 |
| --- | --- |
| `protocol.json` | `f9d50f1cb3d567f22621f56af2413600cab7f3291738bb4b49f02aa1bc17384f` |
| `comparison.json` | `1d466120149a67d949fcfecdb35678291dc0fc69220f84e1fd3e284419794934` |
| `verification.json` | `5403fe0be3d106b249fdbddf6289121e847e6db25a611d185f5651fe7c31740d` |

Executable drivers are `output/evaluate_instrument_geometric_fusion.py` and
`output/verify_instrument_geometric_fusion.py`, embedded in the archives. An initial
verifier-preparation assertion stopped before writing its file; the retained
corrected verifier and actual replay pass without changing the candidate.
Engine SHA-256 remains
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.
No application changes or new section-standard approval are inferred. No model
inference, fresh recordings, full app/browser tests, deployment or cloud work run
for this rejected isolated candidate. This does not establish convergence across
the platform or clear commercial release requirements.

## Conservative consensus follow-up

Status: 2026-10-21. The implemented candidate combines overlapping transformed
BEATs/EfficientAT scores as `0.75 * max(a, b) + 0.25 * ((a + b) / 2)`.
One-source labels keep their scores. The existing coverage-map construction,
CLAP descriptions and tiers, whitelist, aliases, family suppression, uncalibrated
score meaning and inclusive 0.20 display rules remain. This is one fixed
same-target instrument-recognition experiment, not a search over fitted weights.

The archive-only comparison uses the same 100 previously inspected recordings
and 221 global/section calls. An independent verifier reproduces candidate fusion
through transformed inputs to the unchanged maximum function, and separately
recomputes sparse class decisions and tied-score AP.

| Cohort | Archive baseline FP / FN | Candidate FP / FN | Combined macro AP, both |
| --- | --- | --- | ---: |
| Pilot development | 4 / 5 | 3 / 5 | 0.929825 |
| Pilot evaluation | 3 / 4 | 3 / 4 | 0.968750 |
| Follow-up evaluation | 3 / 2 | 3 / 2 | 0.937500 |

Across 250 scored observations, errors fall **21 to 20: 4.76% relative**.
The sole observed class-decision correction removes bass for the negative
reference on development recording `022425_952320`. There is no cohort FP, FN
or AP regression. This is one corrected observation, not a general accuracy claim.
The candidate also changes 301 raw displayed rows, including 184 rows without
scorable references, and 23 section instrument memberships. Eleven raw-name
membership changes do not change their projected class decision. Those changes
are not verified improvements or evidence of section audibility.
The fixed scorer returns come from a historical capture; the replay does not
recompute scores with the current text embeddings or prove the same error change
for current full analyses. The paired full-report check addresses that separately.

The first frozen run stops on an invalid experimental invariant: preserving the
source coverage map does not preserve final coverage when a different duplicate
or alias wins. Its protocol and failure remain unchanged. A separately frozen
v2 reruns the same formula and records consequences instead: final Piano and
Zither coverage each changes from 0 to 1 in one call. All 221 baseline captures
and candidate outputs pass independent verification. No formula was changed to
repair this measurement check.

Artifacts under ignored `output/instrument-conservative-fusion-2026-10-21/`:

| Artifact | SHA-256 |
| --- | --- |
| `failure.json` — preserved v1 check failure | `ff8ce0f52f46a1f4b472e21ab5f51630302d17454faaef8c78315c965ff5bd31` |
| `v2/protocol.json` | `867ba81a140b7337a9c58e061fb97ea9c3044d9da6e98b4da913aeb9c6f411ad` |
| `v2/comparison.json` | `a7efabf204d365a1601e3be809229e79a456440ed756f741cb395b5ce9dda91e` |
| `v2/verification.json` | `43c78446ab4243b15cd88314cbf55710a80c3dc06946e737cca719a5984540ab` |

The owner explicitly directs retaining and applying already implemented
beneficial changes below 5%; that threshold only decides whether to continue
the relevant section after applying its newest change. No further formula is
planned on this same archive. Existing individual recording grants and
attribution stay in the original manifests; no new media, rights interpretation,
training, dependency, cloud work or lead-role claim is introduced by this replay.

### Current-engine full-report validation

The fixed candidate then completes 440 actual analyses: paired baseline and
candidate reports on 220 existing licensed recordings, with current 99-description
CLAP embeddings. The original 100 and additional 120 recordings are disjoint.
The latter were not used to choose this formula, but have been inspected in other
experiments; they are not an untouched generalization set. All model scores,
coverage and non-instrument report fields match within each pair.

| Cohort | Baseline FP / FN | Candidate FP / FN | Combined macro AP, both |
| --- | --- | --- | ---: |
| Pilot development, 30 recordings | 4 / 4 | 3 / 4 | 0.934211 |
| Pilot evaluation, 30 recordings | 3 / 3 | 3 / 3 | 0.968750 |
| Follow-up evaluation, 40 recordings | 3 / 2 | 3 / 2 | 0.937500 |
| Family validation, 60 recordings | 6 / 8 | 6 / 8 | 0.958333 |
| Retained validation, 60 recordings | 4 / 2 | 4 / 2 | Unavailable |

The predeclared primary original 100 have **19 to 18 errors, a 5.26% relative
reduction**. The additional 120 remain at 20 errors; all 220 descriptively have
**39 to 38 errors, a 2.56% relative reduction**, across 401 scored observations.
These fresh results are separate from the historical 4.76% replay above. No
cohort has an observed FP/FN or comparable-AP regression. Retained-validation AP
is unavailable in both arms, so an all-cohort AP nonregression claim is
inconclusive. Of 13 changed projected-class decisions, one removes the scored
bass false positive; 12 concern unobserved labels. Those 12 are not accuracy
improvements, and neither comparison validates melody/solo roles.

Collection finishes all reports and 220 pair checks, then final aggregation
raises `KeyError('cohort')`. Its interrupted raw state is preserved unchanged.
A separate summary-only finalization reproduces all saved checks exactly and
marks the recovered comparison `finished_from_archived_reports`; no analysis
is rerun. An independent verifier checks every report, pair check, source/media
identity, sparse count and comparable AP. The process had `PYTHONHASHSEED`
unset, despite a requested value of 0. Both arms share one process and balanced
AB/BA order, but cross-process tied-order reproducibility is not established.

Artifacts under ignored `output/instrument-conservative-full-reports-2026-10-21/`:

| Artifact | SHA-256 |
| --- | --- |
| `protocol.json` | `82910c5c78ebae77518e32aebf37090b5c662b718caa1beb54f8c10c0b0a8973` |
| `comparison.json` | `8dc826fb5f1f24e801f04bf8865c1ccd514e953659852a0fddaa6c662f8a705f` |
| `finalization.json` | `57a4b12a2bff280ebd9e82dc762942e662af2d225fe426c86182b31e9793b619` |
| `execution_deviation.json` | `67882ef457f07a8ebbb5e7b68350eafdf49a164512c773a2e71159801f5c224e` |
| `verification.json` | `38ff4786fdf28221de294d5193ac40ecc2606a0b03f68364b8e3477dde0de603` |

### Isolated-instrument regression check and application decision

The same frozen six-line formula is replayed on 325 existing TinySOL calls from
216 recordings, with captured BEATs/EfficientAT arrays and the actual production
99-description CLAP returns. All 325 baseline outputs reproduce the actual
archive as per-list multisets with exact family uncertainty; all 216 global
projections match. This uses the actual production encoding, not the earlier
concatenated prototype or source-control candidate CLAP outputs.
The production archive does not store per-call BEATs/EfficientAT returns; the
replay uses the pinned source-control arrays, matched call geometry and global
source projections, plus exact baseline-output reproduction. Direct per-call
raw-array equality between the two archives cannot be verified.

Supported nominal target-display coverage falls **154/186 to 152/186**.
French horn falls **5/15 to 3/15**; all other per-instrument counts are unchanged.
Cases `1f18b5c82f180f1767d7` and `af6ddc200e5e8b955a15` lose their target, whose
baseline scores were 0.205 and 0.208, just above the unchanged 0.20 display rule.
An independent two-case calculation gives 0.190775 and 0.18905 from the pinned
BEATs/EfficientAT pairs (0.0919, 0.2049) and (0.0564, 0.208), respectively.
For those two calls, the baseline fused-row multisets match the actual archive,
candidate target rows match the independent calculation, and raw CLAP rows,
family uncertainty and target coverage remain unchanged. This targeted review
does not claim a full independent 325-call candidate transformation replay.
Thirty unsupported identities remain excluded. Ninety supported target rows
change score or visibility, with no fused-row coverage changes. Other displayed
instruments are unscored: this is nominal target coverage, not exhaustive
precision, AP or an audible-role measurement.

The first run stops on a return-shape assertion bug: the experiment compares
returned raw CLAP rows to an entire three-part scorer tuple. Its driver and
failure remain preserved; v2 corrects only that assertion and freezes the same
formula, inputs and target policy before completing the replay.

Artifacts under ignored `output/instrument-conservative-tinysol-2026-10-21/`:

| Artifact | SHA-256 |
| --- | --- |
| `v2/protocol.json` | `f98b75e84a7514e718bdfb28f2c4561e291039249c469fe68f1b669bd5bd4b81` |
| `v2/comparison.json` | `f4baa7414667defc2d759e97d838d8d1d2399c8656992240d803225fa17846c4` |

**Do not apply this candidate:** its mixed-recording benefit is accompanied by
a known isolated-instrument regression, so overall benefit is not established.
The reason is the regression, not the below-5% descriptive improvement. The
experimental implementation and evidence are retained. The exact staged formula
and focused tests passed 151 Python tests; that staged patch is not applied to
the project tree. Existing beneficial changes, including those below 5%, stay
applied. No further formula search on these same recordings is planned.
