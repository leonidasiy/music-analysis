# Refinement round 1 — measured experiments and coverage repairs

Status: 2026-10-20. The owner approved the explained section and chord-summary
repairs conditional on overall benefit, and clarified that greater-than-5% means
relative improvement. Both are applied locally; implementation evidence follows
the original proposal below. Per-section primary accuracy metrics remain open;
these coverage repairs and unsuccessful experiments do not establish platform-wide
convergence. Other changes to section purposes or standards still need approval.

## Rejected optimization: reuse identical instrument inputs

The candidate kept a request-local last-input/result cache for each of BEATs,
EfficientAT and CLAP. Only exactly equal waveforms reused scores; fusion rebuilt
its output rows. This avoided cross-request persistence, waveform-length guesses,
and shared mutable report rows. A read-only specialist checked those invariants.

Before inference, the protocol fixed 20 already inspected, licensed recordings:
the first four development and first four evaluation cases from the OpenMIC pilot,
the first six follow-up cases, and GuitarSet DSP cases 12–17. Both trusted engine
snapshots used the same pinned evaluation-mode model objects and device. Each
engine warmed once. Three paired rounds alternated execution order by case and
round; timed work included decoding, DSP and inference, excluding model loading.
Complete reports, source diagnostics, call counts, model/package/source identities,
manifest snapshots and the entire runner/engine source were archived.

| Cohort | Clips | Sum of per-case median seconds, baseline | Candidate | Relative reduction |
| --- | ---: | ---: | ---: | ---: |
| Original OpenMIC pilot | 8 | 7.4152 | 7.4140 | 0.016% |
| OpenMIC follow-up | 6 | 5.3664 | 5.3733 | −0.128% |
| GuitarSet DSP | 6 | 16.9970 | 16.9337 | 0.372% |
| Fixed selection combined | 20 | 29.7787 | 29.7210 | 0.193% |

All **60 pairs / 120 measured analyses** completed with exactly equal full reports
and model diagnostics. Scorer counts were also identical: 51 calls per model per
round in each engine. The real section slices differed from their global inputs,
so the cache did not eliminate calls on this selection. Sub-percent timing
variation does not establish a speed gain; there is no evidence of a greater-than-5%
benefit here. The candidate and its exploratory tests were removed. The engine
was verified byte-for-byte equal to the saved pre-experiment source, SHA-256
`be74ef3286444c2a7ed52a5a81fa7913d02a9a43e72816a95db7a153a7749dfa`.

These local warm-model results are neither cold upload latency nor Modal costs,
population accuracy, statistical significance, or proof that no other improvement
is possible. The usual per-upload worker still reloads its models.

## Section coverage defect: original proposal

An offline union-of-intervals audit of the 100 completed
[fusion-repair reports](instrument_fusion_repair.md) found:

| Existing cohort | Reports with gaps | Omitted opening time |
| --- | ---: | ---: |
| Original pilot, 60 clips | 45 | 34.8 s |
| Follow-up, 40 clips | 26 | 16.8 s |
| Total, 100 clips / 1,000 s | **71** | **51.6 s** |

This uses the reports' existing one-decimal `duration_s` and interval endpoints,
not decoded sample precision or musical section annotations. Union measurement
avoids double-counting overlaps and records each uncovered interval. Its self-checks
cover empty coverage, overlapping intervals, out-of-order sections and internal
gaps. Both input archives are finished, error-free and hash-identified; IDs are
unique across cohorts. This measures timeline coverage, not verse/chorus accuracy.

The cause is in `analyze()`: an RMS novelty boundary before three seconds is
accepted, then its opening interval is discarded because it is shorter than the
existing three-second minimum. Later sections begin after zero. For example,
`004075_226560` has only a 0.5–10.0 s section: the first half-second is missing.

**Proposed smallest repair:** change the candidate-boundary filter from
`0 < b < dur - 3` to `3 <= b < dur - 3`. An invalid early split would be ignored,
so the first surviving section includes the opening. Retain RMS novelty, the
three-second minimum, later boundaries, final buffer, one-decimal rounding, and
the existing behavior for recordings shorter than three seconds. No verse/chorus
labels, taxonomy, score threshold or report field would be added.

This changes the first section's playback interval, dynamics, instrument scores,
techniques, family uncertainty and articulation inputs. The browser's derived
lead instrument may change. Global key, tempo, chord predictions, global instrument
predictions, and later sections should remain equal. The implementation
verification below checks these expectations separately from the original audit.

Acceptance checks for the approved implementation:

- Boundaries below three seconds merge into the first section; exactly-three-second
  and later valid boundaries retain their existing treatment.
- Eligible recordings have contiguous section coverage from zero to their existing
  rounded report end; recordings shorter than three seconds keep their contract.
- A matched rerun of the 100 reports eliminates the audited opening gaps without
  changes to global estimates or unaffected later section intervals/results.
- First-section changes are archived and reported as changed estimates, not assumed
  accuracy improvements. Inclusive instrument cutoffs, global membership, family
  grouping, browser playback, corrections and exports keep their existing contracts.

Original rounded coverage is 94.84%. Complete coverage would be +5.16 percentage
points (about 5.44% relative), **if demonstrated after implementation**. That would
improve this coverage metric; it would not establish a comparable recognition gain
or meet the entire platform's stopping rule. No sectioning behavior or quality
standard was changed while preparing this proposal.

## Preserved evidence

Artifacts are ignored, owner-only 0600 files under `output/`; audio was not changed,
redistributed, uploaded or used for training. Existing manifest source grants,
credits and limitations remain applicable. No new license interpretation is needed
for this local reuse of the admitted corpus.

| Artifact | SHA-256 |
| --- | --- |
| `section-reuse-comparison-2026-10-20.json` — 20 clips, three full paired rounds, complete sources | `743b48e63d643527d79bf10d85327736c9d90cf35ff4822bebb6e7ce038634fe` |
| `section-coverage-audit-2026-10-20.json` — all 100 interval sets and gaps, source hashes and audit script | `0fcc238e64b5155496daade442584a7d18172b8cd61910404c2c06fea6378408` |

The archived scripts use exclusive output creation. To repeat, use their embedded
source, a new output path, and the same prepared manifests/media/models. The timing
runner also needs the two embedded engine snapshots; do not replace the current
working tree to run its historical candidate. At the proposal stage, only
documentation and evidence were retained. The implementation verification below
records checks after approval. No deployment, hosted reliability exercise, cloud
charge or training occurred.

## Controlled dynamics and articulation diagnostic

Before applying the approved coverage fixes, seven generated eight-second signals
were analyzed with the preserved pre-repair engine. Instrument inference was
replaced with empty results to isolate DSP; the whole-signal articulation helper
was also evaluated with no instrument and with Piano, Harp, Flute or Violin
conditioning. Those instrument names are supplied test conditions, not detections
or ground truth. The files are locally synthesized FLOAT WAVs at 22,050 Hz.

| Signal | Existing detected onsets | Candidate with onset normalization disabled |
| --- | ---: | ---: |
| Digital silence | 0 | 0 |
| Steady 220 Hz tone | 75 | 0 |
| Same tone, 20 dB quieter | 75 | 0 |
| Four amplitude levels | 3 | 3 |
| One windowed note | 1 | 1 |
| Seven windowed notes, one second apart | 13 | 14 |
| Two seconds of tone, then silence | 1 | 1 |

The one-factor candidate changes only `normalize=False` in the articulation
helper's onset detector. It removes spurious steady-tone events but adds another
event to the seven-note control. It is **rejected as a general repair**; no onset,
articulation or dynamics policy is changed. It does not improve every tested case,
and these controls cannot establish real-music accuracy or a population effect.
No onset-matching tolerance or new musical scoring standard is introduced.

The diagnostic also identifies unresolved interpretation problems: digital silence
receives `ff` and sustained/legato language; zero or one detected onset receives
a default one-second inter-onset interval despite no measurable interval. With
instrument conditioning, silence can receive descriptions such as sustained
keyboard chords or sparse plucked arpeggiation. These are measured outputs of
unchanged rules, not claims that instruments or musical notes exist in silence.
Changing their evidence requirements or unavailable-value contract remains a
separate decision under the owner's section-standard instruction.

The relative dB calculation itself is reproduced from archived RMS samples,
including the amplitude floor and 80 dB clipping. Reducing the steady signal by
20 dB leaves its reported relative dynamics exactly unchanged, as expected for
peak-referenced values. These values do not measure absolute playback loudness.
The installed library sources and versions are embedded; public documentation
for another release is not treated as the executable implementation.

An archive-only verifier checks the dB formula, global mean/range, onset rates,
actual interval differences, helper median/fallback values, all 35 baseline
conditioning outputs, unchanged non-onset metrics, and the seven event-count
pairs. Input archive and WAV hashes are verified. Full reports, raw RMS/dB/onset
arrays, conditioning results, source and generated-signal recipes are preserved.
No models, new recordings, paid computation or training were used for this diagnostic.

| Owner-only local artifact (0600) | SHA-256 |
| --- | --- |
| `dynamics-articulation-diagnostic-2026-10-20.json` | `5e37dcaf8005703bb39a855bf9706aa83ef144f8ac0f896506f71a4666f655b6` |
| `articulation-onset-normalization-2026-10-20.json` | `aeff72ce60832c42792ac2f700db3e6e895a2e0059c168041dc3b4bf6caaa72b` |
| `articulation-diagnostics-verification-2026-10-20.json` | `8e1fec3b71f9bd2d513cc96efb9dedd221ec2fc476b620cc408c140de2c35f9e` |

The diagnostic's `engine_unchanged` flag describes its own pre-approval run.
Subsequent approved coverage changes do not retroactively change that snapshot.

## Approved coverage fixes

The owner approved the two demonstrated repairs provided that they improve the
platform overall, and clarified that percent change means relative change.
For higher-is-better metrics this is `(new − old) / old × 100`; for errors or
runtime it is `(old − new) / old × 100`. Percentage-point changes are reported
separately. A zero baseline has no defined relative increase. This clarification
does not define unmeasured musical ground truth or establish convergence.

The retained engine changes are the one-line minimum-boundary correction and the
[duration-optimal repeated-phrase selection](progression_coverage_proposal.md).
The verifier reconstructs the pre-approval engine from its hash-verified archived
source and proves that the current source differs only in those two places.
No models, prompt descriptions, instrument policies, musical section names,
frontend schema or historical saved reports are changed.

For the matched experiment, both engines use the same evaluation-mode pinned
model objects, warm once, and analyze all 60 pilot plus 40 follow-up OpenMIC clips
in alternating AB/BA order. Complete reports, global source diagnostics, per-clip
references and license metadata, engine/runner sources, supporting source hashes,
packages and timing are preserved. Audio hashes and frozen manifests are checked
before inference. Timing includes decoding, DSP and inference but excludes model
loading; one paired round is descriptive local timing, not a serving-cost estimate
or proof of a small speed difference.

Archived outputs can reorder equal-score instrument rows because earlier fusion
iterates over a Python set. Historical comparison canonicalizes only contiguous
equal-score rows, preserving every row, numeric value and unequal-score ordering.
The live paired engines must match **exactly** for global reports, model
diagnostics and all unaffected sections. This diagnostic adjustment changes no
production tie-breaking rule. Three interrupted verification archives retain the
original stricter-ordering checks; no product algorithm changed in response.

The applied progression function also passes all 2,200 independent exhaustive
subset-oracle cases again, and reproduces all 136 archived summaries exactly.
The synthetic counterexample improves covered time from 20 to 21 seconds, a 5%
relative increase (3.85 percentage points of the 26-second recording). The 136
saved real reports do not exhibit that defect, so no measured real-music chord
recognition gain is claimed. The earlier 808-run capacity observations add about
0.13 seconds for the candidate on those constructed inputs; this is a correctness
tradeoff, not a performance optimization.

### Matched results

All 100 live pairs / 200 measured analyses completed. Rounded interval-union
coverage is:

| Cohort | Clips with repaired opening / total | Recovered seconds | Before | After | Relative coverage increase |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pilot | 45 / 60 | 34.8 | 94.20% | 100% | 6.16% |
| Follow-up | 26 / 40 | 16.8 | 95.80% | 100% | 4.38% |
| Combined | **71 / 100** | **51.6** | **94.84%** | **100%** | **5.44%** |

The combined improvement is +5.16 percentage points. No gaps remain at the
existing rounded report endpoints. In every live pair, all global fields and
instrument diagnostics match exactly, as do later sections and previously
complete first sections. Of the 71 repaired first sections, dynamics and displayed
instruments change in 68, technique tags in 48, and family uncertainty and
articulation in 71. These outputs now include the omitted audio; there are no
section-level reference labels proving their musical accuracy. No instrument
membership or score threshold is changed. Historical comparison finds two
reports with tied-row order differences and 100 diagnostics with combined-row
order differences; their canonical comparisons pass without numeric tolerance.

Warm total time for 100 analyses is 99.9192 seconds before and 99.2933 after
(0.63% lower); pilot totals are 57.9013/57.6279 and follow-up 42.0180/41.6655.
This small observed variation provides no evidence of a speed gain or a material
runtime penalty on these clips. It excludes model initialization and does not
measure cold uploads, long-track costs, Modal billing or hosted reliability.
The combined changes are retained for their demonstrated coverage correctness
under the existing contract, with unchanged global predictions on the matched
corpus. This is an overall benefit in the tested coverage workflow, not a claim
of platform-wide or first-section recognition improvement.

Focused regression coverage checks the unequal-duration repeated phrase with and
without opening `N`, early boundaries, exactly-three-second boundaries, the
unchanged tail buffer, later boundaries and clips shorter than three seconds.
The source applied in that coverage round is SHA-256
`b179c1350275539a28aa9db36a020eff316402dd754a6074ee14b0f0eab7ce6c`.

| Owner-only local artifact (0600) | Bytes | SHA-256 |
| --- | ---: | --- |
| `approved-coverage-matched-2026-10-20.json` | 42,453,395 | `e8dafa8f9936e776a3418b8aa2a2b81064f9ac425fb4cb76b029ed1b33f06309` |

The archive embeds the complete verifier, independent progression oracle, both
engine sources, all paired reports/diagnostics, references and identity checks.
Its original baseline hash is preserved separately from the applied engine hash.
The local driver is `output/verify_approved_coverage.py`; reproduce with the
embedded source and a new exclusive output path. No cloud work, training or
deployment occurred.

### Application checks

All **98 Python tests pass**, including the new progression and section-boundary
regressions. Frontend Node checks pass for section playback, chord seeking and
immutable corrections, report/audio persistence, restoration, upload handling,
PDF export and instrument rendering. These are existing JavaScript harness checks,
not a fresh manual browser inspection.

A real local multipart `POST /analyze` uploads affected licensed clip
`004075_226560` through Flask and the unmocked isolated subprocess. All three
original models run offline. HTTP 200 returns the complete 0.0–10.0 s section;
the full report matches the paired after-report, allowing only tied-row ordering
across Python processes. Temporary input, report and directory are removed and
the analysis lock is released. Observed cold-worker request time is 6.71 seconds
for this one ten-second clip; it is not a latency guarantee. No HTTP service was
published and no audio left the local machine.

| Owner-only local artifact (0600) | Bytes | SHA-256 |
| --- | ---: | --- |
| `approved-coverage-upload-2026-10-20.json` | 111,401 | `f8f0afe2b678d38d6bc54ce0046428afeadaf62294c2d55c7641bafbe4d552ab` |

The upload archive includes its complete driver, server, CLI and engine sources,
full result, source-media identity and matched-archive hash. Its local driver is
`output/verify_coverage_upload.py`. Application checks and this paired experiment
close these two local repairs only. First-section musical accuracy, other quality
metrics, clean release licensing/build verification, cloud costs and hosted
reliability remain open.
