# Share identical RMS measurements

Status: 2026-10-21. **Applied locally** in the combined RMS and HPSS patch.
The runtime-application revision `analyzer.py` SHA-256 was
`fbf62af45dc301f4f056c788fd87eb8860fab984040636d31afe9a681fa20cbf`; that
revision passed all 156 root Python tests. Its actual Flask `/analyze` upload
for `004075_226560` returned HTTP 200 with an exactly matching complete ordered
report; cleanup, request limits and the CLAP cache were verified. Combined
timing was not measured. A later exact-silence change is documented in the
[exact-silence proposal](exact_silence_dynamics_proposal.md).

`analyze()` already computes a 512-hop RMS vector for dynamics. Meter analysis
can use that same vector. Section articulation can also use it when the existing
full-input check establishes the identical waveform with no one-second padding.
Other sections and standalone helper calls keep their own RMS calculation.
The supplied array is not mutated. Musical definitions, thresholds, instrument
ordering and report fields remain unchanged.

The frozen comparison reuses the existing 20 licensed runtime recordings:
eight OpenMIC pilot, six OpenMIC follow-up and six GuitarSet. Three alternating
AB/BA pairs per case use shared pinned evaluation-mode models, offline, with
model loading, warmup and serialization excluded. All **60 pairs / 120 reports**,
model diagnostics and raw scorer returns match exactly, without tolerance or
tie canonicalization. RMS calls fall **213 to 120**, with no case gaining a call.

| Cohort | Sum of per-case median seconds, before | After | Relative reduction |
| --- | ---: | ---: | ---: |
| OpenMIC pilot | 5.942912 | 5.924509 | 0.310% |
| OpenMIC follow-up | 2.841795 | 2.846681 | −0.172% |
| GuitarSet | 13.399746 | 13.364136 | 0.266% |
| All 20 recordings | 22.184453 | 22.135326 | 0.221% |

Whole-round reductions are −0.668%, +0.437% and −0.026%. The aggregate median
difference is about 49 ms and smaller than the round variation. Timing includes
RMS/scorer observation wrappers. These data do **not** establish a reliable
wall-clock speedup, statistical significance, cold-request latency or cloud costs.

The frozen experiment's `observed_runtime_nonregression` and
`continue_runtime_refinement` flags are both false and remain preserved.
The owner's actual retention direction concerns beneficial implemented changes
on the whole, including below 5%; it does not impose the experiment's extra
per-cohort runtime gate. Retention is justified as removal of deterministic
duplicate work with exact outputs and a positive primary descriptive result,
while preserving the timing uncertainty above. No further RMS tuning is planned.

Four focused regressions cover meter/articulation equivalence, input ownership,
exact-full versus truncated sections and padded fallback. The staged DSP,
dynamics, HPSS and workflow suites pass 53 tests. Independent archive verification
checks all pairs, source/patch identities, 20 audio hashes, six annotation hashes,
cache preservation, call counts, order and timing arithmetic.

Owner-only evidence:

- `output/rms-reuse-source.json`: frozen sources, patch and staged test log.
- `output/rms-reuse-runtime-2026-10-21.json`: complete paired outputs and timings,
  SHA-256 `cdd596ebe83172330afde443056412c70944cdeae3fb3d64052c20b96ddd7061`.
- `output/rms-reuse-verification-2026-10-21.json`: independent archive check,
  SHA-256 `e7972fb52f4a8198ed6dfce4df2a1f6d52dd3874a324e88be113623a96b20285`.
- `output/rms-reuse-proposed.patch`: exact prepared engine/test changes.
- `output/runtime-retention-application-2026-10-21/{source,validation,upload}.json`
  and `python-tests.log`: applied combined patch, 156-test run and local upload
  verification. The application record says the combined timing was not measured.

Evidence links: [isolated runtime](../../output/rms-reuse-runtime-2026-10-21.json),
[independent verification](../../output/rms-reuse-verification-2026-10-21.json),
[application source](../../output/runtime-retention-application-2026-10-21/source.json),
[application validation](../../output/runtime-retention-application-2026-10-21/validation.json),
[local upload](../../output/runtime-retention-application-2026-10-21/upload.json),
[applied combined patch](../../output/runtime-retention-application-2026-10-21/combined.patch),
[156-test log](../../output/runtime-retention-application-2026-10-21/python-tests.log).

Existing recording grants and attribution remain in the embedded selection.
No new media, model, dependency, training, deployment or spending is introduced.
