# Retain the implemented HPSS filter refinement

Status: 2026-10-21. **Applied locally** in the combined RMS and HPSS patch.
The runtime-application revision `analyzer.py` SHA-256 was
`fbf62af45dc301f4f056c788fd87eb8860fab984040636d31afe9a681fa20cbf`; that
revision passed all 156 root Python tests. Its actual Flask `/analyze` upload
for `004075_226560` returned HTTP 200 with an exactly matching complete ordered
report; cleanup, request limits and the CLAP cache were verified. Combined
timing was not measured; the 2.84% result below is from the isolated HPSS
comparison only. A later exact-silence change is documented in the
[exact-silence proposal](exact_silence_dynamics_proposal.md).

The earlier [HPSS experiment](instrument_result_reuse.md#rejected-hpss-alternatives)
implemented a default-equivalent median-filter path, preserved its measured
reports and reduced warm runtime 2.18%. It was excluded by the former 5% gate.
The owner subsequently directed retaining and applying beneficial implemented
changes below 5%. This revalidation uses the exact archived helper on the current
engine; the historical percentage is not transferred to the new baseline.

The helper uses installed SciPy's specialized two-dimensional median filter with
explicit symmetric borders. It preserves the pinned librosa defaults: 31-element
median filters along frequency and time axes, magnitude/phase handling,
power-two soft masks and zero splitting.
Spectra with fewer than 31 time frames retain the existing librosa fallback.
The section and fallback global HPSS consumers use the helper; existing spectrum
reuse for flatness and full-section ratio reuse remain intact. No dependency,
musical definition, threshold, instrument ordering or report field changes.
The implementation mirrors pinned library behavior and needs its component
equivalence tests rerun when those dependencies change.

The new stage compares complete component values, bytes, dtype, shape, layout
and input preservation across **40 combinations** of complex64/complex128,
silence/tone/impulses/noise and 30/31/32/44/127 frames. The short-input fallback
propagates failures. Existing ratio-reuse tests observe the new shared HPSS
boundary while retaining their full-input, zero, truncated-tail and no-section
expectations. All **152 staged Python tests pass**. An initial stage omitted
unchanged test dependencies; its errors are preserved and resolved by copying
the missing source/metadata, with no model weights or test weakening.

The fixed 20 licensed runtime recordings run three alternating AB/BA pairs each,
offline with shared pinned evaluation-mode models. Timing includes decode, DSP
and inference, excluding loading, warmup and artifact writes. All **60 paired
reports, model diagnostics and raw scorer returns match exactly**, without
tolerance or canonicalized ordering.

| Cohort | Clips | Sum per-case median seconds, before | After | Relative reduction |
| --- | ---: | ---: | ---: | ---: |
| OpenMIC pilot | 8 | 5.922904 | 5.789189 | 2.258% |
| OpenMIC follow-up | 6 | 2.841981 | 2.760641 | 2.862% |
| GuitarSet | 6 | 13.386387 | 12.971991 | 3.096% |
| All | 20 | 22.151272 | 21.521822 | **2.842%** |

Whole-round reductions are 2.885%, 2.502% and 2.124%. These are descriptive
local warm measurements on an already inspected workload, not statistical
significance, cold-upload latency, cloud costs or musical accuracy. RMS call
counts remain 213 in each arm, so the separate RMS reuse is not included here.
Do not add these percentages to historical or RMS measurements.

This beneficial implemented change is eligible for retention under the owner's
clarification. Its below-5% result stops further refinement of this HPSS path
after application; it is not an application veto or whole-platform convergence.

Owner-only evidence:

- `output/hpss-filter-retention-source.json`: exact helper provenance, source,
  patch, component checks and staged test logs.
- `output/hpss-filter-retention-runtime-2026-10-21.json`: complete paired outputs
  and timings, SHA-256
  `511297b611ba2b437b93624ab237a9764b78a9d477d7189eca042bfba46a8302`.
- `output/hpss-filter-retention-verification-2026-10-21.json`: independent
  archive check, SHA-256
  `08709289de12474611d0add5a06d32d1b679ba9e2da2414f01a2251c76395528`.
- `output/hpss-filter-retention.patch`: prepared engine and focused test changes.
- `output/runtime-retention-application-2026-10-21/{source,validation,upload}.json`
  and `python-tests.log`: applied combined patch, 156-test run and local upload
  verification. The application record says the combined timing was not measured.

Evidence links: [isolated runtime](../../output/hpss-filter-retention-runtime-2026-10-21.json),
[independent verification](../../output/hpss-filter-retention-verification-2026-10-21.json),
[application source](../../output/runtime-retention-application-2026-10-21/source.json),
[application validation](../../output/runtime-retention-application-2026-10-21/validation.json),
[local upload](../../output/runtime-retention-application-2026-10-21/upload.json),
[applied combined patch](../../output/runtime-retention-application-2026-10-21/combined.patch),
[156-test log](../../output/runtime-retention-application-2026-10-21/python-tests.log).

Existing recording grants and attribution remain in the frozen selection.
No new media, weights, training, deployment or spending is introduced.
