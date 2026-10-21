# Reuse identical full-recording HPSS measurements

Status: 2026-10-21. Applied locally after exact-output and timing checks. No
musical purpose, definition, threshold, model, report field, nullable contract,
audio retention or frontend behavior changed. This is a computation reuse repair
within the authorized quality work, separate from the pending
[articulation evidence](articulation_evidence_proposal.md) and
[short-audio boundary](short_audio_repeatability.md) proposals.

## Change and scope

The existing section-articulation analysis reports a percussive/harmonic ratio.
If a section starts at zero and its decoded sample interval reaches the end of
the recording, that measurement uses the same samples, STFT and HPSS settings
as the global ratio. Both report the value rounded to three decimals.
The global summary now reuses this already reported number. The code retains
the existing global computation when no such section or usable measurement
exists. A rounded endpoint that leaves out even part of the tail is ineligible;
the test checks a 6.04-second waveform whose section ends at 6.0 seconds.

This adds no persistent cache, retained waveform, feature object, new helper
argument or public API. Zero is a valid measured ratio, so the fallback tests
`is None` rather than truthiness. The single change reaches the global techniques
block in `analyzer.analyze`; existing callers, JSON/PDF exports and the frontend
retain their contracts. Both approved coverage repairs remain applied.

On the existing 100 OpenMIC reports, 79 have an eligible full-length section.
All 79 stored section/global values are exactly equal. Eligibility uses decoded
sample counts from the preceding independently checked component archive;
rounded report duration alone is insufficient. This is an archive consistency
check, not 100 new timed model runs or a population frequency estimate.

## Frozen paired comparison

Before timing, the candidate and selection were frozen: the same 20 already
licensed recordings used in the earlier unsuccessful instrument-cache experiment
(eight OpenMIC pilot, six follow-up, six GuitarSet). Both engines warmed once,
shared the pinned evaluation-mode models and device, then ran three paired
rounds per recording. AB/BA order alternated by recording and round. Timing
includes decoding, DSP and all three instrument models, excluding model loading
and artifact writes. Nothing was selected by the resulting speed measurements.

All **60 measured pairs / 120 complete reports** have exactly equal reports and
model diagnostics, without tolerance or tie canonicalization. Both warmup reports
and diagnostics also agree exactly. No instrument or musical accuracy improvement
is claimed.

| Fixed cohort | Recordings | Sum of per-recording median seconds, before | After | Relative runtime reduction |
| --- | ---: | ---: | ---: | ---: |
| OpenMIC pilot | 8 | 7.4844 | 6.7733 | 9.50% |
| OpenMIC follow-up | 6 | 5.4966 | 4.0852 | 25.68% |
| GuitarSet | 6 | 16.7588 | 15.7127 | 6.24% |
| Combined | 20 | 29.7397 | 26.5712 | **10.65%** |

Relative reduction is `(before − after) / before × 100`, as selected by the owner.
Combined reductions using each round's totals are 10.32%, 10.63% and 10.54%.
These are descriptive warm local measurements; three repeats are not a
statistical significance test, a cold-upload latency guarantee, a long-track
benchmark or a Modal serving-cost measurement. The pilot currently reloads models
per isolated worker, so its whole-request percentage can be smaller.

An earlier profile identified repeated onset work, but the beat tracker's median
aggregation differs from the tempo estimator's mean. No onset features were
shared or estimator arguments changed. The retained optimization avoids only an
identical, already computed scalar measurement.

## Applied verification and pending proposals

The whole-recording regression fails before the change because HPSS runs twice,
then passes afterward with one call and the same report value. Four focused
tests cover full-length reuse, zero reuse, truncated-tail fallback and an upload
without a section. All four pass on the applied tree. The existing workflow
suite (29 tests) and DSP-quality suite (seven tests) also pass: **40 tests total**.
The matched pipeline experiment uses the real three-model engine; focused signal
tests replace instrument inference with empty lists. No new browser, manual PDF,
HTTP success-upload or hosted check was needed for this JSON-preserving engine
change. No deployment, training, new model download or spending occurred.

The articulation proposal remains unapplied and passes `git apply --check`.
The short-audio repair is also unapplied; its patch was rebased to the current
engine as `output/short-hpss-repair-proposed-v2.patch`, with the original boundary
algorithm and three proposed tests preserved. Those tests pass in the rebased
candidate namespace, and its dry-apply check passes. Original immutable proposal
artifacts retain their original baseline identities. Use the rebased patch for
the current tree rather than interpreting old whole-file hash checks as current
expectations.

Engine SHA-256 immediately after this repair:
`438535d7087746f76f6ab629a22342c68a5e6ad0c3c67ed926a39eaa8ea491f7`.
Its only difference from `b179c1350275539a28aa9db36a020eff316402dd754a6074ee14b0f0eab7ce6c`
is this reuse block. Four regression tests are in `tests/test_hpss_reuse.py`.
The later [instrument-result reuse](instrument_result_reuse.md) changes the source
again while preserving reports. Both pending evidence/boundary patches still
dry-apply; the combined bundle is revalidated on that later baseline.

## Preserved evidence

Owner-only ignored artifacts, mode 0600:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `output/hpss-ratio-reuse-comparison-2026-10-21.json` | 28,682,045 | `c1b82b72964ffca95cdc37051d3f76c62ae70f4e47970cbda96eeeb5c9bee6b8` |
| `output/hpss-ratio-reuse-proposed.patch` (now applied) | 3,125 | `66ef97d9575a2e5d013c34191dbdb4f948fc8c5a2500e4d1376e1919edeaead7` |
| `output/hpss-ratio-reuse-applied-verification-2026-10-21.json` | 4,858 | `d42a11fbf416eaa3af3c7c91dd757016db01beccbf87560910f5db627dbb8766` |

The comparison embeds both exact engine sources, complete before/after reports
and model scores, all measured wall times, warmed reports, fixed selection and
annotation/license provenance, audio and referenced archive identities, packages,
model assets, machine/device, executable driver, proposed tests and failing/
passing logs. Its driver uses exclusive artifact creation; reproduce from the
embedded snapshots using fresh output paths, not by overwriting the original.
The applied verification pins current application/test bytes and captures all
40 test outcomes and both pending patches' dry-apply results.

This round exceeds the owner's relative 5% threshold for warm runtime on the
fixed workload. It does not prove whole-platform convergence or resolve the
remaining accuracy, evidence-contract, licensing, cloud-cost or hosted gates.
