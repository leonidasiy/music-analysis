# Retained CLAP family descriptions

Status: 2026-10-21. Adopted locally after fixed-candidate validation and production
encoding replay. This refines instrument queries with the existing pinned CLAP
model; it does not fine-tune weights or change instrument identities, families,
fusion rules, display thresholds, or section standards.

## Change and selection

Keep every original core/world query (71), then append 28 core descriptions:

```text
a recording of a bassoon
a recording of a bassoon, a musical instrument in the woodwinds family
```

The family comes from the existing musical-family metadata, not the display
headings that collapse small families. Unmapped vocals get no new description.
Both queries map to the same canonical instrument. Existing maximum evidence
and coverage aggregation handles them, just as it handles world descriptions.
The cache already includes the complete query list, so it invalidates naturally.

This follows the [rejected Bassoon-only experiment](bassoon_recognition_diagnostic.md)
and a broader replacement experiment. Replacing all mapped core queries improved
TinySOL target display 125→154/186, but lost two existing OpenMIC positives and
reduced one cohort's combined ranking AP; it was rejected. The retained-query
candidate preserves original evidence instead. More queries can still change
competition and relative scores; this is not a guarantee against individual errors.

The retained candidate was fixed before replay on 216 inspected TinySOL and 160
inspected OpenMIC clips. That replay reduced mixed-recording errors 36→33 (8.3%
relative), with no cohort-level FP, FN or comparable combined-AP regression.
A further 60 OpenMIC clips were then selected and frozen before candidate inference,
excluding the prior 235 inspected IDs, artists, tracks and audio hashes. They
retain their original `train` partition; this is not an official-test result or
proof of separation from model pretraining. No wording was selected from their
outcomes. Paired complete reports were generated for these final 60 recordings.

## Measured results

Errors mean displayed false positives plus false negatives on explicitly observed,
unanimous, nonduplicate binary labels. Missing/disputed labels remain unknown.
Relative error reduction is `(baseline−candidate)/baseline×100`.

| OpenMIC cohort | Clips | Baseline FP / FN | Candidate FP / FN | Combined macro AP, before → after |
| --- | ---: | ---: | ---: | --- |
| Initial development | 30 | 4 / 5 | 4 / 4 | 0.9298 → 0.9342 |
| Initial evaluation | 30 | 3 / 4 | 3 / 3 | 0.9688 → 0.9688 |
| Existing follow-up | 40 | 3 / 2 | 3 / 2 | 0.9375 → 0.9375 |
| First additional evaluation | 60 | 6 / 9 | 6 / 8 | 0.9583 → 0.9583 |
| Final frozen evaluation | 60 | 5 / 2 | 4 / 2 | Undefined → undefined |
| **Total** | **220** | **21 / 22** | **20 / 19** | Cohorts kept separate |

That is **43→39 errors, a 9.3% relative reduction**, across 401 scored pairs
(147 positive, 254 negative). The final frozen cohort alone improves 7→6 errors
(14.3% relative). All classes in that final cohort have one-sided observed labels,
so ranking AP is unavailable; it does not pass a measurable AP comparison.
The four cohorts where AP is comparable show no regression. No statistical
significance or population-accuracy claim follows from four fewer errors.

On [TinySOL](tinysol_baseline.md), supported source identity appears in
**125→154/186** reports, a **23.2% relative increase**. The same 30 unsupported
Tuba/Viola cases remain excluded. These are isolated-note identity observations,
not exhaustive absence labels or mixed-recording precision. Some individual
identities still regress. On mixed clips, the refinement also introduces one
scored negative Banjo prediction while removing another negative Accordion
prediction; aggregate improvement does not mean every prediction improves.

## Production verification

Encoding all 99 prompts together differs from the prototype's concatenated text
embeddings by at most `9.294599294662476e-07`. Therefore prototype identity was
not assumed: the actual staged implementation replayed all **436 clips / 812
fusion calls** with captured audio features and unchanged AudioSet returns.
Twenty-three CLAP calls and twelve fusion calls differ from the prototype;
the actual implementation retains the reported counts, AP and 125→154 solo gain.
Cold-produced and warm-loaded text embeddings agree exactly. This is a correctness
check, not a paired runtime/cost result. Complete new articulation accuracy was
not evaluated; instrument changes can affect its existing descriptive hints.

The production change is confined to `analyzer.py` query construction and
canonical mapping. Three focused tests cover metadata choice, original query
preservation, and maximum evidence from either description. All **125 Python
tests pass** offline. A real multipart Flask upload of the licensed affected clip
`010399_61440` exercises the isolated worker and all three pinned models: the
entire JSON report matches its frozen candidate, allowing instrument-row ordering;
the false-positive Ukulele is absent, existing limits hold, temporary files are
removed and the admission lock is released. Frontend/PDF code is unchanged.

## Reproduction and rights evidence

The admitted OpenMIC clips retain individual CC BY 4.0 metadata, original labels,
credits, modification notices, source partitions, audio hashes and publisher
archive/checksum checks. See the [release inspection](openmic_release_inspection.md)
and [rights review](../../docs/music_rights_and_accuracy.md); this query experiment grants
no additional rights or commercial-model clearance. New frozen selections are
[family validation](../benchmarks/openmic-family-validation.json) and
[retained validation](../benchmarks/openmic-retained-validation.json).

Owner-only, Git-ignored `output/` artifacts embed executable driver sources and
source hashes. Preserve these alongside the manifests; regenerating from new
predictions is not equivalent to archive replay.

| Artifact in `output/` | Purpose |
| --- | --- |
| `tinysol-balanced-family-descriptions-2026-10-21.json` and matching `-verification` | Full replacement controls and captured audio/text features |
| `openmic-balanced-family-descriptions-2026-10-21.json` and matching `-verification` | Replacement rejection on 100 mixed clips |
| `openmic-family-validation-protocol-2026-10-21.json`, `openmic-family-validation-comparison-2026-10-21.json` and matching `-verification` | First frozen 60, inspected before retention refinement |
| `retained-core-descriptions-2026-10-21/{protocol,comparison,verification}.json` | Fixed retained candidate and 376-clip replay |
| `openmic-retained-validation-protocol-2026-10-21.json`, `openmic-retained-validation-comparison-2026-10-21.json` and matching `-verification` | Final frozen 60 and complete paired reports |
| `retained-core-proposal-2026-10-21/production-verification.json` | Actual 99-query encoding, all 436 replay records, scores and source hashes |
| `retained-core-upload-2026-10-21.json` | Actual isolated-worker upload and complete report |
| `retained-core-tests-2026-10-21.log` | Offline Python suite |

Production engine SHA-256:
`d709931f0a2e325a00809182661989da204158d38378fc4d35ef21c824964204`.
The production replay driver is `output/verify_retained_core_production.py`;
the upload driver is `output/verify_retained_core_upload.py`. Both require existing
pinned local assets and preserved inputs. Their output paths refuse overwrite;
use separate paths for a new collection. Historical verifiers that pin the prior
engine are intentionally historical checks, not current-engine test failures.

All 295 selected OpenMIC recordings are now inspected; future tuning must not
call them untouched validation. Broader listening usefulness, exhaustive fine
instrument presence, commercial release licensing, actual cloud cost and hosted
reliability remain open. This measured improvement supports another quality
round, not a claim that the platform has reached its stopping condition. No new
model weights, training, deployment, paid compute or dependency was introduced.


## Remaining OpenMIC validation capacity

A checksum-verified metadata/annotation census after all 295 inspected selections
finds **34 original-train excerpts from 32 remaining artists**, but **zero usable
unanimous, nonduplicate, nonvoice binary observations** under the existing policy.
No original-test excerpt remains artist/track/ID eligible. None of the 34 publisher
audio MD5 values duplicates the prior selections. This is exhaustion under our
current admission/exclusion and annotation policy, not a claim that OpenMIC has no
other recordings, licenses or possible research uses.

The census reads the original source CSVs and five frozen manifests, checks their
hashes, preserves every remaining observation, and cross-checks the existing
selector in original and reversed metadata order. No audio extraction, inference,
new admission rule or reinterpretation of disputed labels occurs. Evidence:
`output/openmic-remaining-census-2026-10-21.json`, SHA-256
`ea90ce4e0d2be18c7aafd761414107b6524abba1ccc476f32eb3f2d766560c03`;
embedded driver `output/census_openmic_remaining.py`. Further instrument promotion
needs another suitable rights-evidenced corpus or an explicitly agreed annotation
process; simply drawing another 60 from this pool cannot validate an improvement.

## Prompt-pooling follow-ups

Status: 2026-10-21. **Both candidates rejected; the adopted maximum-evidence
method remains unchanged.** Two successive, frozen experiments test combining
descriptions without choosing one wording from observed errors:

1. **Mean cosine:** average per-window cosines for prompts with the same exact
   canonical name, then repeat that average in their existing columns before the
   current maximum-over-windows, relative-logistic, coverage and deduplication
   steps.
2. **Normalized mean text:** after the first candidate fails, freeze a follow-up
   that averages each canonical group's text vectors and L2-normalizes that
   centroid before computing audio/text cosines. Singleton vectors stay equal.
   The cached matrix is cloned; its stored bytes are not modified.

Both keep all 99 texts, prompt multiplicities, canonical identities, audio
windows/features, other-model scores, fusion weights, display thresholds and
final instrument filters. Neither fits weights or changes section purposes,
report vocabulary or confidence standards. No new model, encoding or inference
runs; the actual current scorer/fusion executes with saved pinned features.

All **436 inspected recordings and 812 fusion calls per candidate** are retained:
216 TinySOL clips and 220 OpenMIC clips. Every baseline scorer/fusion result is
reproduced against the adopted production replay. Complete global and section
instrument projections are checked, including 960 section projections (480
baseline/candidate pairs) per experiment. This is not complete report/articulation replay, fresh validation or
a runtime measurement.

| OpenMIC cohort | Clips | Current FP / FN | Mean cosine | Normalized mean text |
| --- | ---: | ---: | ---: | ---: |
| Initial development | 30 | 4 / 4 | 3 / 4 | 2 / 4 |
| Initial evaluation | 30 | 3 / 3 | 4 / 2 | 4 / 3 |
| Existing follow-up | 40 | 3 / 2 | 5 / 2 | 2 / 3 |
| First additional evaluation | 60 | 6 / 8 | 10 / 8 | 8 / 8 |
| Final inspected evaluation | 60 | 4 / 2 | 9 / 2 | 7 / 2 |
| **Total** | **220** | **20 / 19** | **31 / 18** | **23 / 20** |

Observed displayed errors increase **39→49 (25.64% relative)** with mean cosine,
and **39→43 (10.26% relative)** with normalized mean text. Combined macro AP
declines in the same two cohorts for both candidates: initial evaluation
0.96875→0.95833 and first additional evaluation 0.95833→0.94167. The other two
comparable cohorts stay equal. AP in the final one-sided-label cohort remains
undefined; it is not a passing ranking comparison. Unknown, disputed and
duplicate annotations remain excluded under the existing policy.

Supported solo target display changes 154→156/186 (mean cosine) and 154→155/186
(normalized mean text). The first gains four targets and loses two; the second
gains three and loses two. The same 30 unsupported Tuba/Viola clips remain
unscored. These small isolated-source gains do not offset mixed-recording
regressions or establish exhaustive precision. Neither candidate meets the
existing greater-than-5% relative-error reduction and cohort-control requirement.

Separate verification reconstructs canonical pooling/normalization, relative
scores and coverage outside the candidate scorer, then replays every fusion
call and final instrument filter. Sparse label counts and tied-threshold AP are
independently recomputed. Hand-built scorer checks cover orthogonal descriptions
and a singleton. Production source/cache hashes remain equal.

The first normalized-text verifier used CPU reductions and failed one three-
decimal logistic comparison. Its source and failed log are preserved. The
completed verifier uses the original Apple GPU device and shares the basic
mean/norm/matrix-multiply operations; it calls neither the candidate scorer nor
its pooling block. Every public score/coverage comparison remains exact: no
tolerance or tie-order policy is introduced. This verifies numerical replay,
not independent model correctness.

Owner-only evidence under ignored `output/`:

| Directory / artifact | SHA-256 |
| --- | --- |
| `clap-mean-pooling-2026-10-21/protocol.json` | `9cdacca8690e8aca16a23352a82922acd6c6b46364a2ab9ff06c135e2d661ee4` |
| `clap-mean-pooling-2026-10-21/comparison.json` | `0d40290ece9441dd9f8111023ca3ebc0c71739e6a24d253b6d844f88a8bbc743` |
| `clap-mean-pooling-2026-10-21/verification.json` | `619470205af64e411c2e82f67e5425bbc81e61c935dc2e7316c96d2b33bd17e9` |
| `clap-normalized-mean-2026-10-21/protocol.json` | `ceb0a91913db73c396e7cf808ec34c919ceb52f43a188bfacc5cb338e07ad722` |
| `clap-normalized-mean-2026-10-21/comparison.json` | `88db6c15338e61a366a1a09646194099eb1be42a2ee915c005465060c4cfe525` |
| `clap-normalized-mean-2026-10-21/verification-v2.json` | `20c64a041731a76218317b2e8660fe922877836267e9fd463fbc8a4bba259a51` |

Protocols embed `output/evaluate_clap_mean_pooling.py` and
`output/evaluate_clap_normalized_mean.py`; completed verifiers embed
`output/verify_clap_mean_pooling.py` and
`output/verify_clap_normalized_mean_v2.py`. The failed first normalized verifier
is `output/verify_clap_normalized_mean.py`, with matching failed log. Original
grants, attributions and benchmark limitations above remain applicable. No
application test suite, upload, listening review, cloud cost, deployment or
whole-platform convergence result is claimed for these rejected candidates.
