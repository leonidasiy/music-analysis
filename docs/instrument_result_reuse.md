# Reuse identical full-recording instrument results

Status: 2026-10-21. **Applied locally.** The full-result step below reduces the
fixed paired workload's warm runtime by **7.54%**. A subsequent
[window-level extension](#applied-extension-reuse-exact-model-windows) reduces its
own matched baseline by another **5.71%**, preserving every measured source return
and report. These are separate paired experiments, not additive percentages or a
cumulative benchmark. No musical standard, model, threshold, report field,
nullable contract or frontend behavior changed.

The specialized HPSS filter described in the historical section below was later
revalidated on the current engine and applied together with exact RMS reuse.
Its **2.84%** paired result is separate from the older **2.18%** HPSS result and
from the RMS timing; the combined patch was integration-tested without a new
combined timing claim. See [current HPSS evidence](hpss_filter_retention.md) and
[RMS reuse evidence](rms_feature_reuse.md).

## Small change and exact eligibility

`analyze()` already runs the three-model ensemble globally before each section.
A zero-start section now reuses those results only when its slices contain
**every sample at all three model rates**: 16, 32 and 48 kHz. These slices come
directly from the global waveforms, so zero start and equal lengths establish
identical inputs. Every other section keeps its own inference pass.

Reused instrument rows, technique rows and nested family candidates are
deep-copied so section mutation cannot change global/source objects. The change
adds one standard-library import and a conditional around the existing section
ensemble call. There is no persistent cache, extra retained waveform, dependency,
helper argument or public API.

The existing 100-recording source-capture archive has **six eligible sections
among 121**, with exactly equal global/section source scores, coverage and fusion
outputs. This differs from the 79 eligible sections in the
[22 kHz HPSS audit](hpss_ratio_reuse.md). Some ten-second clips have 480,001 samples
at 48 kHz while their section contains 480,000; these remain ineligible.

The [earlier cache experiment](refinement_round_1.md#rejected-optimization-reuse-identical-instrument-inputs)
ran before the approved opening-section repair and found no useful reuse on its
fixed workload. That historical result is retained. The coverage repair changes
which inputs reach the section models; this experiment measures the current engine.

## Frozen paired measurements

The selection is the same **20 previously licensed recordings** used for earlier
runtime comparisons, including ineligible cases. Engines share original pinned
evaluation-mode models/device, warm once each, then run three paired rounds per
clip in alternating AB/BA order. Timing includes decoding, DSP and inference,
excluding model loading and artifact writes. Nothing is selected by timing.

All **60 measured pairs / 120 complete reports** and global model diagnostics
match exactly, without tolerance or tie canonicalization. Both warmup reports and
diagnostics also match. Three clips are eligible in this fixed selection.

| Cohort | Clips | Sum of per-clip median seconds, before | After | Relative runtime reduction |
| --- | ---: | ---: | ---: | ---: |
| OpenMIC pilot | 8 | 6.7806 | 6.7786 | 0.03% |
| OpenMIC follow-up | 6 | 4.0951 | 3.9541 | 3.44% |
| GuitarSet | 6 | 15.8018 | 13.9331 | 11.83% |
| Combined | 20 | **26.6775** | **24.6658** | **7.54%** |

Relative reduction is `(before − after) / before × 100`. Combined round-total
reductions are **7.21%, 7.41%, 7.58%**. Ensemble calls fall 51→48 per round,
removing three duplicate passes through all three models. Every call reduction
matches independently audited sample eligibility. The near-zero pilot difference
is not a speed claim. Results are descriptive warm local measurements, not
statistical significance, a traffic estimate, long-track testing, paired cold
latency or Modal costs. The upload worker still reloads its models. No musical
accuracy gain or platform convergence follows from avoiding identical work.

## Rejected HPSS alternatives

This section preserves the historical decision and measurement: the specialized
filter was not applied after that run's 2.18% result. It was later revalidated on
the current engine and applied under the owner's updated retention direction;
the current result is documented in [HPSS filter retention](hpss_filter_retention.md).
The old percentage remains historical and is not combined with the new result.

A DSP-only profile found HPSS dominant on one existing licensed guitar recording.
Array-layout changes saved about 1% of its HPSS time and were discarded. A
specialized median filter preserved the sampled components exactly and saved
about 8% of HPSS time. SciPy documents a
[possible specialized-filter speed advantage](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.median_filter.html)
and its [zero-padding behavior](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.medfilt2d.html);
the candidate explicitly reflects boundaries before filtering.

In the frozen full-pipeline comparison, this filter preserved all 120 measured
reports and model diagnostics but improved runtime only **2.18%** (rounds 2.08%,
2.23%, 2.12%). It was **not applied**. A component microbenchmark alone does not
establish whole-pipeline benefit. Short spectra retained the existing library
path; the pending boundary repair was not applied in this experiment.

## Verification and evidence

- Seven new tests cover full reuse, rounded-up endpoints, rounded-down truncation,
  one missing sample at each model rate, partial sections, independent nested data
  ownership and no-section uploads. Three fail against the earlier engine;
  all seven pass after the change. The application passes **109 Python tests**.
- Eligible licensed `027129_53760` completes through the local Flask multipart
  route and real isolated worker with status 200. The full report matches its
  preserved baseline, allowing only contiguous equal-score row ordering between
  processes. Temporary files/directories are removed and the lock is released.
- The **identical pending repair-bundle patch** is revalidated only in an isolated
  copy of this baseline: **115 Python tests**, the frontend harness and two real
  local worker uploads pass. Its nullable evidence and short-boundary repairs
  remain staged; the existing approval question keeps the same behavior/scope.
- An independent verifier recomputes every timing aggregate and call count,
  checks all complete paired outputs, applied source/test bytes, upload cleanup,
  staged sources and pending patch dry-application.

Engine SHA-256 immediately after the full-result step, before the window extension:
`390788ae8502dcaa32f24e07a16eab18d09464e11dbcd669b858722cfe54124d`.
Its only changes from `438535d7087746f76f6ab629a22342c68a5e6ad0c3c67ed926a39eaa8ea491f7`
are the import and inference conditional. Tests: `tests/test_instrument_reuse.py`.

Owner-only artifacts under ignored `output/`:

| Artifact | SHA-256 |
| --- | --- |
| `hpss-filter-runtime-2026-10-21.json` (rejected) | `ab6d93d75eae0740c77cb63fbb932cd70c5cf23d4d5866d6cd7f1fd9cea896b9` |
| `full-section-instrument-reuse-runtime-2026-10-21.json` | `cd19481d74b0b6a53e509411354c40311289e35c035c5c00f13c74302b96b05a` |
| `full-section-instrument-reuse-proposed.patch` (applied) | `aa1c7700831105c9cdf8017fa29466bc88497ba0f3cb193125cb9acb7f2e9ede` |
| `runtime-refinement-verification-2026-10-21.json` | `bb7e4d6f5147bff72bc77a3bd7eb67e10ad66b15a9ed2e57a0266e630915e15d` |

Comparisons embed frozen engines/drivers, complete predictions, global model
diagnostics, selection/audio provenance, packages/assets and paired times. The
verifier embeds its driver, test logs and identities of the audit, integration and
staged-bundle artifacts. Original evidence is retained. No new recordings,
external audio processing, training, deployment or spending occurred. Release
licensing, hosted reliability and section-evidence/tie-policy decisions remain open.

## Rejected extension: per-model source reuse

A subsequent request-local candidate reuses raw scores separately at each model
rate. A zero-start section may contain all 16 and 32 kHz samples while omitting
one 48 kHz sample. It can then reuse BEATs/EfficientAT returns, rerun CLAP, and
perform the existing fusion. Partial and nonzero-start inputs still run their
own scorers. The applied all-rate result reuse remains in both compared engines.
No waveforms are retained in the proposed score dictionary across requests.

An independent audit of the existing 100-recording source capture finds 79
eligible sections for each of BEATs and EfficientAT, versus six for CLAP. Raw
scores and coverage match exactly for every eligible source. This makes **73
additional calls per AudioSet model** eligible beyond the applied all-rate reuse;
these are source-call opportunities, not 73 independent recordings or an accuracy
gain. The frozen 20-recording timing selection has eight such opportunities per
AudioSet model. It is unchanged from the earlier experiments.

Six proposed regression tests cover one-sample differences at each rate,
truncated sections, partial/nonzero-start sections, request isolation, diagnostic
equality and result ownership. The earlier engine produces four test failures
and one error (the new private keyword is unsupported); the candidate passes all
six. These tests remain inside the prepared archive, outside the application suite.

The same three-round alternating paired protocol checks all complete reports and
global diagnostics exactly. **All 60 pairs / 120 measured reports match.**

| Cohort | Clips | Sum of per-clip median seconds, before | Candidate | Relative runtime reduction |
| --- | ---: | ---: | ---: | ---: |
| OpenMIC pilot | 8 | 6.7872 | 6.4073 | 5.60% |
| OpenMIC follow-up | 6 | 3.9524 | 3.3096 | 16.26% |
| GuitarSet | 6 | 13.8767 | 13.9216 | −0.32% |
| Combined | 20 | **24.6162** | **23.6385** | **3.97%** |

Combined round reductions are **4.01%, 4.32%, 3.94%**. BEATs and EfficientAT
calls each fall 48→40 per round; CLAP and ensemble calls remain at 48. An
independent verifier derives every expected call count from section endpoints
and captured sample lengths and recomputes all timing aggregates. The small
GuitarSet difference is not evidence of a systematic regression or benefit.

**Not applied:** the combined result falls below this experiment's predeclared
greater-than-5% whole-workload target. Cohort-specific savings do not replace that
primary measure. During this experiment the production engine remained
`390788ae8502dcaa32f24e07a16eab18d09464e11dbcd669b858722cfe54124d`;
the seven applied reuse tests remain unchanged and the six proposed source-reuse
tests are not installed. Both separate pending repair patches still dry-apply.
The window-level extension below is a subsequent independent change; the frozen
whole-source patch remains unapplied.
This does not establish platform-wide convergence, musical accuracy, cold-worker
latency or hosted cost savings.

Additional owner-only artifacts under ignored `output/`:

| Artifact | SHA-256 |
| --- | --- |
| `per-source-instrument-reuse-audit-2026-10-21.json` | `70a748107e7051efd24cc901cb77d883a96ffcd5c60f8a9c5b1f5086bae9e726` |
| `per-source-instrument-reuse-candidate-2026-10-21.json` | `3b9555e6042ca468796a6d77692a7115c30b5054c4cbe07f806a40b3b6d01a51` |
| `per-source-instrument-reuse-runtime-2026-10-21.json` | `6bdecf148e33ee24263801d292982caeff670819b76560ae5c4b13776df20cb5` |
| `per-source-instrument-reuse-proposed.patch` | `f1b1389650b46b4ae0818f8615d33efc94f8cdf25df264d9ac85c32b89552686` |
| `per-source-instrument-reuse-verification-2026-10-21.json` | `e7f52ce9515eb0a35d3e218f65cd9d6b5755af08072b757c2cab3f15dda9ee3a` |

## Applied extension: reuse exact model windows

The three scorers now share a dictionary local to one `analyze()` call. Keys
identify the model rate and exact absolute sample interval within its original
resampled waveform. Values are the existing BEATs/EfficientAT probability vectors
or normalized CLAP audio embeddings. A section supplies the same integer sample
offset used to slice its waveform. Different starts, ends, rates and recordings
cannot share entries through this analysis path. A one-sample difference creates
a different key. This dictionary holds only model tensors and is discarded after
that analysis; existing report storage and CLAP text-embedding caching are unchanged.

Every selected window still contributes to its original pooling operation and
coverage denominator, including reused windows. Score transformations, text
embeddings, fusion, thresholding, section selection and report structure are
unchanged. The earlier all-rate full-result shortcut remains. The rejected
whole-source dictionary is not included in this patch.

The existing 100-recording interval audit finds 73 avoidable windows **per model**
after the full-result shortcut: BEATs/EfficientAT each 215→142, CLAP 309→236.
These are eligibility counts, not 100 new full-model comparisons or accuracy.
On the same fixed 20-recording timing workload, each model avoids ten windows:
BEATs/EfficientAT each 88→78 and CLAP 101→91 per round. Actual model forward-call
counts match the independent interval calculation for every recording and round.

Both engines share the pinned evaluation-mode models/device, warm once each,
and run three alternating paired rounds. Timing includes decode, DSP, inference
and the same instrumentation, excluding model loading and artifact serialization.
All **60 pairs / 120 complete reports**, global model diagnostics and **every
actual source-score/coverage return** match exactly, without tolerance or tie
canonicalization. Complete source returns are archived for each recording's first
pair; exact serialized hashes are retained for every pair after in-memory equality
checks. No musical accuracy improvement is claimed.

| Cohort | Clips | Sum of per-clip median seconds, before | After | Relative runtime reduction |
| --- | ---: | ---: | ---: | ---: |
| OpenMIC pilot | 8 | 6.7853 | 6.3665 | 6.17% |
| OpenMIC follow-up | 6 | 3.9520 | 3.2426 | 17.95% |
| GuitarSet | 6 | 13.9278 | 13.6483 | 2.01% |
| Combined | 20 | **24.6650** | **23.2574** | **5.71%** |

The relative reduction is `(before − after) / before × 100`. Combined round-total
reductions are **5.65%, 5.83%, 5.83%**. These descriptive local warm measurements
exceed the declared greater-than-5% target; they are not statistical significance,
a representative traffic mix, long-track validation, cold latency or cloud costs.
Nonoverlapping model windows still require their original inference. The largest
cached tensor payload among these recordings is 81,432 bytes; this excludes
dictionary/framework overhead and is not a whole-process memory measurement.

Seven focused regressions cover all three scorers' exact results and coverage,
nonzero offsets, truncated intervals, model-rate namespaces, independent result
ownership, default per-call isolation, request isolation and failure propagation.
The earlier engine cannot satisfy six new-cache tests; the candidate passes all
seven. After applying the exact prepared engine/test patch, **all 116 Python
tests pass**. Licensed `004075_226560` completes via the actual Flask multipart
route and isolated worker with HTTP 200. Its complete report matches the saved
baseline, allowing only contiguous equal-score ordering between processes;
temporary worker input/output directories are removed and the lock is released.
The upload's single cold wall time is integration evidence, not a paired speed
measurement. No frontend files changed, so no browser or PDF check was repeated.

Engine SHA-256 after this window-reuse application and before the later RMS/HPSS
retention patch:
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.
The patch changes five existing engine functions and adds
`tests/test_window_reuse.py`, with no dependency, model, configuration or public
report API change. Both pending repair patches still pass `git apply --check`.
Their earlier 115-test staged-bundle run remains evidence for its frozen baseline;
the nullable-evidence, boundary and tie-policy proposals are not newly applied or
represented as fully revalidated on this revision.

Additional owner-only artifacts under ignored `output/`:

| Artifact | SHA-256 |
| --- | --- |
| `window-instrument-reuse-audit-2026-10-21.json` | `4f69edaf9d0c78c06386ea5ba921f607e225021bdd1dbe49695b623a7f0d661f` |
| `window-instrument-reuse-candidate-2026-10-21.json` | `a2f7cc42b0130bd297e11163547d284d18def100dc7375ae89a8393ef281488d` |
| `window-instrument-reuse-runtime-2026-10-21.json` | `f72449c61ee497ad132c3b54b34005dab3e0235fc0097260a39b1c087d62162f` |
| `window-instrument-reuse-proposed.patch` (applied) | `df658555a434bf53526bd861463cd5e5075277a551d1724218107a562c965126` |
| `window-instrument-reuse-upload-2026-10-21.json` | `c02aedc87e8019e252e0a944ff8c00cc1f96753ec750beb8d02b2d28efd2f348` |
| `window-instrument-reuse-verification-final-2026-10-21.json` | `0029380f8d26db6900255781f5141df84ea1e505ccb6bba7a9ec200bd6c6f9c9` |

Archives embed complete engine/test/driver sources, selection/audio provenance,
package/assets identities, outputs and timings. No new recordings, external audio
processing, training, deployment or spending occurred. Release licensing, broader
musical accuracy, hosted reliability and platform-wide convergence remain open.
