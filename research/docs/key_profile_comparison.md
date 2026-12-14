# Key-profile refinement: measured tradeoffs, current estimator retained

Status: 2026-10-21. The initial alternative was checked on **72 licensed GuitarSet
recordings**; subsequent profile screening and a frozen **48 additional recordings**
also fail to support an unconditional replacement. Pooled gains can conceal
minor-key or candidate-coverage regressions. **No production estimator or report
contract changed.** The separate [staged repair bundle](quality_repair_bundle.md) remains
unapplied pending its existing approval question.

## One change, fixed before evaluation

The experiment replaces only the current Krumhansl major/minor coefficients with
the published Aarden–Essen coefficients. This is a plausible inexpensive
alternative: [music21 documents both profile methods](https://music21.org/music21docs/moduleReference/moduleAnalysisDiscrete.html).
It is not a new trained audio model. The experiment retains the application's
normalized CQT, whole-recording mean, centered correlation, score rounding, stable
ranking, 24 major/minor candidates and existing exact top-one/top-five reference-key
metrics. No coefficients, selector or additional candidate were fitted to results.

The coefficients were extracted as numeric literals from the
[official source at commit `46500f5`](https://github.com/cuthbertLab/music21/blob/46500f5dca40f244f517018ca7ff54c8a8947aaf/music21/analysis/discrete.py).
This does **not** run music21's symbolic-note pipeline or install music21.
Its [BSD license and notice](https://github.com/cuthbertLab/music21/blob/46500f5dca40f244f517018ca7ff54c8a8947aaf/LICENSE)
and complete source are retained with the local evidence. No upstream AGPL audio
package or new application dependency was added.

## Selection, annotation provenance and rights

The existing [36-recording DSP selection](dsp_quality.md) supplies the original
12 development and 24 additional recordings. Before any predictions in this new
experiment, the protocol also freezes every eligible recording whose lead sheet
is absent from all five existing GuitarSet manifests: **36 additional recordings**
from `Jazz3-137-Eb`, `Rock3-148-C` and `SS2-107-Ab`, all six performers, comping and
solo. Both recording IDs and normalized lead-sheet identities are disjoint from
those manifests; published errata are excluded. No outcomes selected these cases.

These additional recordings cover only three lead sheets and share performers,
styles and progression families with earlier work. They are not 36 independent
compositions or a representative popular-music test. This evidence does not
establish absence from a pretrained model's training set.

Audio and key labels come from the original
[GuitarSet v1.1.0 release](https://zenodo.org/records/3371780), whose retained
publisher metadata declares [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Attribution: Qingyang Xi, Rachel M. Bittner, Johan Pauwels, Xuzhou Ye and Juan
P. Bello, *GuitarSet: A Dataset for Guitar Transcription*, ISMIR 2018;
[doi:10.5281/zenodo.3371780](https://doi.org/10.5281/zenodo.3371780).
Both source ZIPs pass publisher MD5 and pinned SHA-256 checks before extraction;
each selected WAV and JAMS has its own SHA-256. Original `key_mode` observations,
their timing/confidence, source identities and the unchanged annotation archive
are preserved. Equivalent flat names use the application's existing sharp spelling.
Audio and annotations are unmodified; the selection and predictions are derived.
Retain supplied notices when sharing; no endorsement or warranty of every
third-party right is implied. This adds no commercial-release clearance claim.

## Results

Counts use the same reference key for both methods. A top-five match means the
reference appears in that method's first five candidates, not confidence in them.

| Cohort | Current top one | Alternative top one | Current top five | Alternative top five |
| --- | ---: | ---: | ---: | ---: |
| Existing 36 | 16/36 | 15/36 | 27/36 | 23/36 |
| Additional 36 | 18/36 | 26/36 | 35/36 | 30/36 |
| Combined 72 | **34/72** | **41/72** | **62/72** | **53/72** |

Combined first-choice agreement rises from 47.22% to 56.94%: **20.59% relative**,
or 9.72 percentage points. Top-five coverage declines **14.52% relatively**.
The gain is not uniform:

| Combined subgroup | Current top one | Alternative top one |
| --- | ---: | ---: |
| Major references | 19/48 | 29/48 |
| Minor references | 15/24 | 12/24 |
| Comping | 22/36 | 22/36 |
| Solo | 12/36 | 19/36 |

The additional cohort contains 24 major and 12 minor references. Its major matches
improve 7→18 while minor matches decline 11→8. Across the older cohort, major
matches fall 12→11 and minor matches stay 4→4. This pattern warns against treating
the pooled increase as a general improvement. Correlation values also have
different meanings after a profile change; they remain uncalibrated similarities.

**Disposition:** retain the current production estimator. Keep this alternative as
a measured tradeoff for future experiments, rather than unconditionally replacing
the key ranking and its alternatives. There is no approved product tradeoff that
values additional major-key matches above the lost minor-key and candidate results.
No post-hoc blend or per-style selector was deployed or called validated.

## Verification and preserved evidence

- All **72 direct primary-key measurements reproduce the actual production
  `_estimate_key` top candidate and top five** before comparing the alternative.
- A separate archive-only verifier replays every complete 24-key ranking exactly
  from preserved normalized chroma means and frozen sources. It re-reads reference
  keys from original hash-matched JAMS, checks WAV identities, verifies the
  one-factor source change and reproduces every cohort/subgroup count.
- Self-checks recover all 24 rotated published profiles and preserve flat-profile
  abstention. The unchanged engine used for this experiment has SHA-256
  `438535d7087746f76f6ab629a22342c68a5e6ad0c3c67ed926a39eaa8ea491f7`.
  Later [instrument-result reuse](instrument_result_reuse.md) changes its source
  without changing the key estimator or measured report values.
- These are key-only diagnostics. No instrument inference, full application
  regression run, deployment, cloud compute or training occurred in this round.

Owner-only artifacts are under ignored `output/key-profile-research-2026-10-21/`:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `protocol.json` | 46,636 | `8afe05ecefd10535865fd2c2407bbe16b5fe08ee91c494492677e61d8cadc1de` |
| `comparison.json` | 547,442 | `3e96f0375f33f2e7599c00b219d5ced27f9ce76d33f02180c2c403f96e0dd1b8` |
| `verification.json` | 8,655 | `7266958df6a42b461f27aa2457eb0ce31b39c866921639f092ac7052e0e8d638` |

The comparison embeds the complete executable driver, frozen engine and candidate
sources, reference selection, upstream/license identities, package versions,
complete predictions and feature/waveform identities. The verification embeds its
own independent driver. Additional WAVs, original upstream source/notice and logs
remain local. Drivers use exclusive creation: select new output names/directories
when reproducing, retaining historical artifacts. No audio was sent externally;
network access fetched public source and license text only.

The result leaves a useful research lead above the owner's relative 5% threshold,
with material regressions still to solve. It does not prove whole-platform
convergence, statistical significance or musical correctness beyond these
reference labels. Further work should preserve this baseline and test a frozen
candidate against both major/minor cases and the existing top-five workflow.

## Representation follow-up: CENS and FFT chroma

Two subsequent local experiments retain the production Krumhansl profiles and
change only the primary pitch-class representation. Both are **rejected as
primary-key replacements**. They each reuse the same 72 already inspected,
licensed recordings; these are not 144 independent recordings or a fresh test.
The previous selection, reference labels and [rights/provenance](#selection-annotation-provenance-and-rights)
remain in force.

Each candidate is frozen before its predictions, with no parameter fitting:

- [CENS](https://librosa.org/doc/0.11.0/generated/librosa.feature.chroma_cens.html)
  uses L1 normalization, fixed amplitude quantization, temporal smoothing and
  L2 normalization. Its documented matching/retrieval use does not establish
  key-estimation accuracy.
- [FFT chroma](https://librosa.org/doc/0.11.0/generated/librosa.feature.chroma_stft.html)
  uses the installed defaults: 2048-point power STFT, 512-sample hop, automatic
  tuning, default chroma filters and infinity column normalization. This second
  candidate is fixed after the CENS rejection; its outcome is still development
  evidence, rather than independent validation of a selected method.

Actual execution uses **librosa 1.0.0**, with complete installed function source
and license retained. The linked 0.11 documentation describes the operations;
the [1.0.0 release source](https://github.com/librosa/librosa/blob/1.0.0/librosa/feature/spectral.py)
and captured installed source establish the tested implementation/defaults.
Both experiments preserve all 24 major/minor profiles, averaging, correlation,
rounding, five-candidate count, constant-signal bypass and the existing
energy-weighted CQT alternative. Experimental disagreement text identifies the
changed representation. No application change is made.

| Existing recordings | Current top one / top five | CENS top one / top five | FFT top one / top five |
| --- | ---: | ---: | ---: |
| Original 36 | 16 / 27 | 15 / 26 | 18 / 30 |
| Additional 36 from the earlier study | 18 / 35 | 14 / 34 | 15 / 36 |
| Combined 72 | **34 / 62** | **29 / 60** | **33 / 66** |

CENS decreases first-choice matches **14.71% relatively** and top-five coverage
3.23%. Both cohorts, major/minor groups and comping/solo groups lose first-choice
matches. FFT decreases pooled first-choice matches **2.94%**, while improving
top-five coverage **6.45%**. That isolated improvement does not establish an
overall benefit: its comping first-choice matches fall 22→19 and comping top-five
coverage falls 33→32. Solo first-choice matches rise 12→14 and top-five coverage
rises 29→34; major first-choice matches fall 19→18 and minor stays 15→15.

Seven synthetic controls accompany each experiment. Silence/DC remain identical;
CENS retains the existing C-major and A-minor triad controls. FFT changes the
existing C-major-triad control to E minor, while retaining A minor. Neither
representation resolves the general single-pitch/unpitched-key limitation: tones,
clicks and noise can still receive tonal labels. These are controlled observations,
not human adjudication of ambiguous keys or population accuracy.

**Disposition:** retain the current primary estimator and candidate contract.
FFT's candidate-coverage result is a lead for a separate, frozen ranking
experiment; no widened list, blend or post-hoc selector is installed. A promising
future candidate needs separate recordings and subgroup checks before promotion.
The relative improvement threshold does not turn a secondary-metric gain with
primary regressions into a release decision or prove platform-wide convergence.

## Follow-up verification and archives

Both experiments reproduce every actual production key report and normalized-CQT
feature hash in the prior 72-recording archive. Complete candidate key reports,
all 24 rankings, feature means/hashes, waveform identities and original key-mode
annotation metadata/data are retained. The energy-weighted alternatives match
exactly between variants. An independent verifier for each experiment:

- re-reads original hash-matched WAVs/JAMS and their literal key references;
- rebuilds every candidate feature from normalization/quantization/convolution
  primitives or power-STFT/tuning/filter projection, without calling the tested
  `chroma_cens`/`chroma_stft` API; all feature hashes match exactly;
- replays all 24 correlations/ranks from stored means and recomputes every
  cohort/subgroup count and relative change;
- verifies that only the experimental key function differs and the production
  source remains `1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.

The first FFT runner stopped at its license-file assertion before predictions
because a broad text replacement altered `license` identifiers. Its source/log
are retained; corrected token-specific replacement preserves the license fields.
The completed archive embeds the corrected executable driver. This was an
experiment-runner failure, not an application or data defect.

Owner-only directories under ignored `output/`:

| Directory / artifact | SHA-256 |
| --- | --- |
| `key-cens-research-2026-10-21/protocol.json` | `e5296a80626b6a81e8015a26a308a323b61e0a55cec303dd8fd034716df2adf9` |
| `key-cens-research-2026-10-21/comparison.json` | `75c58a7412ed64cf5c67141fad4e1db8a70281779fd70d39135f066ea9fcc2bf` |
| `key-cens-research-2026-10-21/verification.json` | `0343a36ecfd15e16e0b3ef121aa04a0595b8e51e8967c8f5a04a0131d0f150d4` |
| `key-stft-research-2026-10-21/protocol.json` | `f1d96e83d7d2c72cab98bda5018b54ccaec4cb8158c1217424a481fda82c977f` |
| `key-stft-research-2026-10-21/comparison.json` | `a83250417aae2910ec88e3604e97c8702fc9bfae9e68a5636c5ba0e4325fe7ba` |
| `key-stft-research-2026-10-21/verification.json` | `e5d9d8ef74d51adcd6934a77799ade71aea0adcf515dc9331fb60cbcac34af16` |

All 72 cases per candidate and seven controls complete; application bytes remain
unchanged. No new recordings, dependency, instrument-model inference, training, deployment or
cloud work occurs. Application/browser tests were not repeated for these rejected
local candidates; source identities, numeric replay and changed documentation
links are the relevant checks. The separate section-standard proposals remain
pending, and broader musical accuracy, release clearance and hosted costs remain
unverified.

## Three published profiles and a separate recording check

A further protocol fixes three alternatives before scoring: SimpleWeights,
Bellman–Budge and Temperley–Kostka–Payne, extracted from the same
[pinned official source](https://github.com/cuthbertLab/music21/blob/46500f5dca40f244f517018ca7ff54c8a8947aaf/music21/analysis/discrete.py).
The retained BSD notice and source hashes above apply. This substitutes numeric
coefficients only; it does not install music21 or use its symbolic-note pipeline.
All 24 keys, normalized CQT means, correlation, rounding, abstention and exact
top-one/top-five metrics remain unchanged.

The exploratory screen replays the existing 72 recordings' saved float32 means.
Its predeclared rule requires more than 5% relative pooled top-one improvement
and no top-one/top-five decline in either 36-recording cohort or their
major/minor and comp/solo subgroups, including combined subgroups. Passing permits
an additional-recording study; these repeatedly inspected data are not validation.

| Profile | Top one / 72 | Relative top-one change | Top five / 72 | Screen result |
| --- | ---: | ---: | ---: | --- |
| Current Krumhansl | 34 | — | 62 | Baseline |
| SimpleWeights | 43 | +26.47% | 65 | Passes declared screen |
| Bellman–Budge | 47 | +38.24% | 60 | Candidate coverage and subgroup regressions |
| Temperley–Kostka–Payne | 46 | +35.29% | 62 | Minor-key and subgroup regressions |

Before running SimpleWeights on any additional audio, a second protocol freezes
48 previously unselected recording IDs. It excludes all 114 IDs in current
GuitarSet manifests and the screen, plus the three documented errata. For each
performer × reference mode × comp/solo stratum, it selects two eligible IDs by
ascending SHA-256 of `simpleweights-fresh-v1/` plus the ID. This gives 24 major
and 24 minor references, 24 comping and 24 solo recordings, across all six
performers and 23 source tracks. Fifteen of those source tracks also appear in
the screen. This is a stratified recording check with shared performers and
progressions, not independent compositions or a popular-music population sample.

Existing publisher-MD5/SHA-256-verified source ZIPs provide the unmodified WAVs
and original JAMS. Each selected file, original key observation, complete
annotation and the existing CC BY 4.0 grant/attribution are retained. No audio
is acquired from a new source, shared externally or used for training.

Both profiles run the actual `_estimate_key` function, including its
energy-weighted alternative and ambiguity handling. The fresh gate requires
more than 5% relative top-one improvement and no top-one/top-five decline in the
fresh major/minor/comp/solo subgroups. No further candidate is selected here.

| Additional-recording group | Current top one | SimpleWeights top one | Current top five | SimpleWeights top five |
| --- | ---: | ---: | ---: | ---: |
| All | 24/48 | 24/48 | 42/48 | 44/48 |
| Major | 9/24 | 11/24 | 20/24 | 22/24 |
| Minor | 15/24 | 13/24 | 22/24 | 22/24 |
| Comping | 13/24 | 12/24 | 23/24 | 23/24 |
| Solo | 11/24 | 12/24 | 19/24 | 21/24 |

**Reject the unconditional replacement.** Fresh top-one improvement is **0%**;
top-five coverage improves **4.76% relative**, while minor-key top-one matches
decline **13.33% relative** and comping matches decline **7.69% relative**.
Pooling the exploratory and fresh cohorts cannot override the frozen decision.
The earlier screen's 26.47% gain is not a validated product improvement.

An independent verifier reconstructs all **480 complete 24-key rankings** using
separate scalar dot-product/profile rotation arithmetic. It checks the 96 fresh
key reports' ranking, alternative, status and margin, original JAMS labels and
WAV hashes, the exact one-factor source changes, the frozen stratified selection,
all group counts and both gate decisions. All checks pass. Both runners also
check all 24 rotated profiles and zero/constant-profile abstention.

Owner-only archives under ignored `output/`:

| Artifact | SHA-256 |
| --- | --- |
| `key-published-profiles-2026-10-21/protocol.json` | `2c57dbffc786f74093e902de164d30c416cf55850503fbf79350c32019887438` |
| `key-published-profiles-2026-10-21/comparison.json` | `e8436943f158a61d7d099d705aa896883419a91411f042e20c4485f9aa1f7f9f` |
| `key-simple-fresh-2026-10-21/protocol.json` | `4092d1d29cc802a603df51854102f5d8ca261a0bcbcdbeac51017d28abcdbf0c` |
| `key-simple-fresh-2026-10-21/comparison.json` | `4ccc0d2635ada16426e59b5fee6ec4af8a93de8a1cd063825f43ea60cca429f5` |
| `key-simple-fresh-2026-10-21/verification.json` | `6598385b2aff1db70abb0e4cf135508109bbdb85fbeffc522187147b034a7858` |

The archives embed the frozen protocols and executable runners; the verifier is
`output/verify_published_key_profiles.py`. Engine SHA-256 remains
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.
No production, frontend or pending section-standard patch changes. No full app
tests, instrument-model inference, training, deployment or cloud work ran in this
round. Further gains need a different evaluated approach or broader annotations;
these failures do not establish whole-platform convergence.

## Equal-total-weight chroma frames

A separate frozen experiment changes only the primary CQT frame normalization
from maximum magnitude (`norm=np.inf`) to total magnitude (`norm=1`). The current
primary estimate already limits each frame's peak. The alternative gives each
usable frame equal total pitch-class mass, reducing the relative contribution of
frames with energy spread across many pitch classes. It is not the previously
tested CENS pipeline: there is no quantization, smoothing or profile replacement.
Mean pooling, all 24 Krumhansl templates, correlation, rounding, key candidates,
constant-signal abstention and the raw energy-weighted alternative stay unchanged.

The protocol is saved before prediction and fixes the same 72 previously
inspected, licensed GuitarSet recordings. Exact top-one agreement must improve
more than 5% relative, with no top-one or top-five decline in either original
36-recording cohort, their major/minor and comp/solo subgroups, or pooled
subgroups. Passing would permit additional frozen validation; it would not
authorize an application change. These are exploratory data, with shared
performers and progressions, not a fresh test or general-audience benchmark.

| Group | Current top one | L1 top one | Current top five | L1 top five |
| --- | ---: | ---: | ---: | ---: |
| Original cohort | 16/36 | 18/36 | 27/36 | 30/36 |
| Additional cohort | 18/36 | 18/36 | 35/36 | 36/36 |
| All recordings | 34/72 | 36/72 | 62/72 | 66/72 |
| Major | 19/48 | 21/48 | 44/48 | 45/48 |
| Minor | 15/24 | 15/24 | 18/24 | 21/24 |
| Comping | 22/36 | 21/36 | 33/36 | 33/36 |
| Solo | 12/36 | 15/36 | 29/36 | 33/36 |

**Do not adopt the unconditional replacement under the declared screen.** Pooled
top-one matches improve **5.88% relative** (47.22% to 50%, or 2.78 percentage
points), and top-five matches improve **6.45% relative**. But comping top-one
matches fall 22 to 21; additional-cohort comping falls 11 to 10. Six top-one labels
change: three wrong-to-right, one right-to-wrong and two wrong-to-wrong. The
additional cohort has zero net top-one improvement. The pooled gain cannot
override the frozen nonregression condition, nor establish a platform-wide gain.
No extra recordings are selected to rescue this result.

All current complete key reports and normalized feature hashes reproduce their
prior archived values exactly. The runner calls the actual key-estimation
function with a one-factor candidate, capturing the full raw CQT arrays in
compressed local archives. Source ZIPs, per-file audio and original key-annotation
hashes, and the existing CC BY 4.0 source evidence are checked. No new audio source,
external transfer, training or rights interpretation is introduced.

The independent verifier imports neither the analyzer nor librosa. It implements
per-column sums/maxima and scalar rotated-template correlation separately,
reconstructing **144 complete 24-key rankings, 144 complete key reports and 72
raw weighted rankings**, then checks all 15 cohort/subgroup counts and the frozen
decision. All checks pass. Self-checks cover unequal frame density, zero columns,
flat profiles, rotated single-pitch inputs, silence and DC. Engine source remains
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.

Owner-only artifacts under ignored `output/key-l1-normalization-2026-10-21/`:

| Artifact | SHA-256 |
| --- | --- |
| `protocol.json` | `5639f609e2942121a5a39bb4def524765133938feb6e668bc268443a40f8ca7c` |
| `comparison.json` | `94915a8a38f4d2b5ecda2f8beb3c2a83b828bd30c85e9884ffccb88a419d598c` |
| `verification.json` | `71eaaf44a97f7720cf28c777df336249ca90042c0653d47390425c395f2dae77` |

Executable runners are `output/evaluate_key_l1_normalization.py` and
`output/verify_key_l1_normalization.py`; their full sources are embedded in the
archives. No application code or pending section-standard proposal changes.
Full app/browser tests are unnecessary for this rejected research-only candidate;
the executable self-checks, real-audio feature capture and independent full-report
replay are its verification. No instrument-model inference, deployment, paid cloud
work or whole-platform stopping claim occurs.

## Temporal median pooling

On engine `58e0e2047901f54bdc1b31b8d14d19374a1783e34f6a17cd8378e41d6da6eac9`,
one frozen candidate replaces the primary normalized chroma's temporal mean with
its per-pitch-class median. The median vector is passed as one column to the
unchanged profile scorer. The hypothesis is that this could reduce brief
transient/outlier influence; it is not a task benefit established by theory or
documentation. No alternate quantile, trimming fraction or fallback is fitted.

The original 24 profiles, correlation, score rounding, key vocabulary, top-five
count, constant/flat-profile rules and ambiguity reporting remain fixed. The
raw energy-weighted alternative keeps its temporal mean. This differs from
earlier frame-normalization and published-profile experiments. It changes no
chord or meter algorithm, uncertainty standard or model weights.

The protocol freezes the same 72 inspected GuitarSet cases and the earlier
nonregression screen before inference. It reuses complete raw CQT arrays from
the verified L1 experiment, checking every compressed feature, original audio,
source annotation and license-evidence hash. The actual current/candidate key
helpers receive `raw_chroma`, as the current `analyze()` caller does; a two-sample
nonconstant input selects that existing branch without recomputing audio
features. This is complete key-report evaluation, not full application-report,
fresh-validation or serving-runtime testing. Prior source credits, CC BY 4.0
evidence and acoustic-guitar reference limitations remain applicable.

| Group | Current top one | Median top one | Current top five | Median top five |
| --- | ---: | ---: | ---: | ---: |
| Original cohort | 16/36 | 13/36 | 27/36 | 23/36 |
| Additional cohort | 18/36 | 12/36 | 35/36 | 35/36 |
| All recordings | 34/72 | 25/72 | 62/72 | 58/72 |
| Major | 19/48 | 11/48 | 44/48 | 42/48 |
| Minor | 15/24 | 14/24 | 18/24 | 16/24 |
| Comping | 22/36 | 15/36 | 33/36 | 30/36 |
| Solo | 12/36 | 10/36 | 29/36 | 28/36 |

**Reject median pooling.** Top-one matches decline **26.47% relative**
(`(25−34)/34×100`), from 47.22% to 34.72%, a 12.5-percentage-point loss.
Top-five matches decline 6.45% relative. Ten previously correct top-one estimates
become wrong and one wrong estimate becomes correct. Both cohorts and every
pooled major/minor/comping/solo group lose top-one matches. All raw weighted
alternatives remain exactly equal. No additional recordings are selected to
rescue this failed screen.

A separate verifier uses per-column maxima, sorted histories with float32
odd/even median handling and scalar rotated-profile correlation, without calling
the analyzer or librosa. It reproduces **144 full 24-key rankings and complete
key reports**, 72 raw weighted rankings, all 15 cohort/subgroup summaries and the
frozen decision. Zero/flat and odd/even median probes pass. The baseline reports
match the older real-audio archive exactly; the production engine stays unchanged.

Two interrupted collectors each stop after 36 cases: the first assumes every
reference has `annotation_path`; the second assumes an adjacent extracted JAMS
file. The corrected collector reads each member directly from the same verified
original annotation ZIP used by the prior feature collector, checking its hash
and full key annotation. Both failed protocols, comparisons, drivers and logs
remain preserved. Verification confirms identical candidate source, all 72
references and every completed prediction across both failures and the final
run. These are collection repairs, not post-result candidate refinements.

Owner-only artifacts under ignored `output/key-median-pooling-v3-2026-10-21/`:

| Artifact | SHA-256 |
| --- | --- |
| `protocol.json` | `caad1ee49e1da4d7902e36654dcf70fb94ca29c1e760f80761fa0ebd258cde37` |
| `comparison.json` | `f1fcda2e85ee1ca0a683ee66e5dfde660b7151021e2c9662edceb0e85a730986` |
| `verification.json` | `de5235fc8c25571cb3e6e0c0d0e6491f334c2600bccb55fe4ee497b1b57750bf` |

Drivers are `output/evaluate_key_median_pooling_v3.py` and
`output/verify_key_median_pooling.py`; their full sources are embedded. No new
audio, external inference, training, dependency, application edit, deployment or
cloud work occurs. Full app/browser tests are not rerun for this rejected
isolated candidate. Musical standards and pending proposals remain unchanged;
this result does not establish general accuracy or whole-platform convergence.
