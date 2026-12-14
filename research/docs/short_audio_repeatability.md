# Short-audio HPSS repeatability

Status: 2026-10-20. **Cause reproduced; repair prepared and checked, not applied.**
The two approved coverage fixes remain applied. The separate
[articulation evidence contract](articulation_evidence_proposal.md) is still pending.
No model, dependency, musical definition, report contract or application file was
changed in this investigation. The engine used was SHA-256
`b179c1350275539a28aa9db36a020eff316402dd754a6074ee14b0f0eab7ce6c`.
Subsequent [exact-output ratio reuse](hpss_ratio_reuse.md) changes the application
source on 2026-10-21. The boundary repair remains unapplied; its rebased v2
patch below targets that older engine. A current shared-DSP rebase and a newly
measured full-model input limit are recorded at the end. The original evidence
retains its frozen base.
Later [instrument-result reuse](instrument_result_reuse.md) changes that baseline
again while preserving reports. Both this patch and the identical combined bundle
still dry-apply; the combined candidate passes 115 Python tests, frontend checks
and two local uploads on the later baseline. The boundary repair remains unapplied.

## Reproduction and cause

The [chart-fixture replay](../../docs/pilot_workflow.md#chart-rendering-regressions) found a
30 ms tone whose global percussive/harmonic ratio did not reproduce exactly.
Five further analyses of the same preserved FLOAT WAV produced ratios
`0.390, 0.379, 0.340, 0.385, 0.362`. Source and decoded samples matched exactly;
the STFT also matched exactly. Repeated HPSS calls changed the separated
components. This excludes signal generation and decoding as the cause of this
specific discrepancy.

Stage probes isolate the temporal median filter. A two-frame input with SciPy's
default 31-point reflected window does not reliably match an independent
NumPy symmetric-padding/window-median calculation. Changing memory layout can
make a wrong result repeatable: C-contiguous copying is **not** a valid repair.
Neither is comparison with `generic_filter` a sufficient independent oracle here;
it shares the same underlying boundary-offset machinery.

The [SciPy reflection contract](https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.median_filter.html)
specifies half-sample symmetry. For this odd 31-point window and exactly two
samples per row, its median is exactly the row reversed. NumPy symmetric padding
and a sliding-window median independently agree with that closed form.

The [SciPy 1.18.1 source](https://github.com/scipy/scipy/blob/v1.18.1/scipy/ndimage/src/ni_support.c#L601)
can map a repeated negative reflection to `-1`: with axis length 2 and coordinate
`-8`, normalization produces 0 and the following expression produces `-1`.
The local installed version is 1.18.1. A controlled experiment places a guard
column before a two-column input view, keeping the entire backing allocation
owned by the experiment. Changing only the guard from -100 to +100 changes the
filter output in both C and Fortran layouts, despite identical input-view values.
This reproduces an invalid dependence on data outside the input view; it does
not rely on random allocator contents. Explicit symmetric padding removes that
dependence and restores the closed-form answer.

Magnitude/phase extraction, frozen-input masks and the source spectrum remain
stable. Historical upstream issues were inspected, but are not asserted to be
the same bug. No installed package was patched or downgraded, and no external
issue or message was posted.

## Frozen candidate and checks

The proposed shared helper keeps the existing STFT and default 31-point HPSS
kernels. When there are fewer than 31 time frames, it explicitly pads 15 frames
on each side using half-sample symmetry, separates the padded spectrum, then
returns the original frames. Longer inputs follow the existing HPSS call.
Both engine call sites use the helper: section articulation and the global
techniques summary. Section audio already padded to one second takes the
unchanged longer-input branch.

This preserves the intended mathematical boundary rule, thresholds and JSON
types. It deliberately changes erroneous short-input measurements: the 30 ms
fixture's correct rounded ratio under this rule is `0.393`, rather than the
historical `0.329`. The old exact historical replay therefore remains failed;
the candidate is checked against the independent rule, not a changed tolerance.
Digital-silence and insufficient-onset semantics are outside this repair and
remain governed by the separate pending proposal.

| Check | Result |
| --- | --- |
| Real full-DSP report seam before repair | Fails: repeated ratios `0.402, 0.325, 0.402, 0.325, 0.402` instead of `0.393` |
| Proposed regression suite | Three tests pass; component oracle covers 30 signal/length combinations, three repeats each |
| Four preserved tones, ten direct repeats each | Current: 30/40 exact oracle matches; candidate: 40/40 |
| Guarded two-column input, both layouts | Candidate restores exact answer regardless of guard value |
| Existing 100 licensed OpenMIC recordings and 121 sections | All 221 before/candidate component pairs exactly equal; all global rounded ratios also match their archived reports |
| Four short fixtures, three alternating full-DSP pairs each | 24 complete reports saved; all fields except the global ratio exactly equal; candidate reports repeat exactly |
| Proposed two-file patch | `git apply --check` passes; unapplied |

The 40 direct calls are repetitions of four synthetic signals, not independent
music samples or an instrument-accuracy score. No population accuracy gain,
statistical significance, speed gain or whole-platform greater-than-5% convergence
is claimed. The licensed cohort is an existing regression selection, not fresh
evaluation data. Its full reports are not regenerated with the models in this
round; paired HPSS components and archived global ratios are checked instead.
Short full-report tests replace instrument inference with empty lists and do
not establish full-model support for ultrashort recordings.

The extra padded allocation applies only to short spectra; the ordinary-input
path retains its original separation. Runtime and peak memory were not
benchmarked. No cloud computation, deployment, training, new dependency or new
recording acquisition occurred.

## Evidence and reproduction

Ignored owner-only (0600) artifacts:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `output/short-hpss-repair-proposal-2026-10-20.json` | 736,226 | `4397ca2cf96f4c26b9b5bc23682d4f1b02b1ecd7e56335c72776aacc2cc76313` |
| `output/short-hpss-repair-full-reports-2026-10-20.json` | 79,861 | `3ffc59ceaa6ffe8539b9c108b8fa77d0c3caa38087d2f139426015f1a8665641` |
| `output/short-hpss-repair-proposed.patch` | 4,944 | `fd36384820dbe2686ec105459a776ad3461398056e422255e62f2a891d9c2dc1` |
| `output/short-hpss-repair-proposed-v2.patch` (current base) | 4,943 | `2eb83a5af3b192a3d25c56395d6c2f178bc3671bdfeb4509bc36bb5a86cd5885` |
| `output/short-hpss-repair-rebase-2026-10-21.json` | 134,006 | `2415f2baf355d0c8ae55670eed9e17845a07f77b312607a2b044e536a99180ac` |

The proposal embeds current/candidate engine sources, proposed regression tests,
complete runner source, synthetic samples, package identities, failing/passing
logs, guarded-view outputs, licensed sample provenance/hashes and all measured
component identities/ratios. The supplementary archive retains all 24 full DSP
predictions, WAV identities and its executable driver. Both pin the earlier
matched licensed baseline by SHA-256. Original reproduction and unsuccessful
layout-control probes remain under ignored `output/`; none supersedes a failed
check with a success default.

The frozen candidate test source can be run against the archived candidate
namespace without mutating the application. The drivers use exclusive output
creation; preserve their original artifacts or select fresh filenames when
repeating the experiment. The proposed application patch is separately reviewable
and has not changed the outstanding articulation patch.

The rebase retains the exact helper algorithm and proposed test source, embeds
the new baseline/candidate sources and driver, and records all three proposed
tests passing in isolation. Both pending patches dry-applied to that historical
tree; neither was applied. The original whole-file baseline assertions require their
preserved historical source rather than the updated production engine.

## Shared-DSP rebase and real upload boundary

The standalone reflection repair is now restaged on the current engine
`58e0e2047901f54bdc1b31b8d14d19374a1783e34f6a17cd8378e41d6da6eac9`.
Its helper accepts the existing spectrum, preserving shared section-STFT reuse;
both HPSS call sites retain their existing inputs. The independent component
tests use that signature. **All 133 Python tests pass** in the isolated stage,
including the three reflection regressions. The two-file patch dry-applies to
production. Production remains unchanged; nullable articulation, onset settings,
instrument ordering and musical thresholds remain unchanged in the stage too.

The new unmocked upload check exposes a limit hidden by the earlier DSP-only
tests: the generated 30 ms recording fails in BEATs before the global HPSS path.
The staged Flask route returns **HTTP 500**, so this check fails and is retained.
No successful short-upload or end-to-end reliability claim follows from the
passing unit tests. A separate run through the unchanged production route
reproduces the same failure and checks the model geometry:

| Current local check | Result |
| --- | --- |
| 30 ms, 480 samples at 16 kHz; real route and worker | HTTP 500, `analysis_failed` |
| 175 ms, 2,800 samples at 16 kHz; real route and all three models | HTTP 200 |
| Kaldi filterbank at 2,799 samples | 15 time frames; pinned 16-frame BEATs patch cannot fit |
| Filterbank at 2,800 and 2,801 samples | 16 frames; patch fits |

The pinned configuration has `input_patch_size=16`. Its preprocessing uses
400-sample (25 ms) frames and a 160-sample (10 ms) shift at 16 kHz, so its minimum
is `400 + 15 × 160 = 2,800` decoded samples. Both real requests release the lock
and remove temporary worker files. This establishes one native-rate sample
boundary, not an all-codec/resampling boundary test or short-recording accuracy.

An additional direct-DSP screen checks 8–30 STFT frames: 69 synthetic signals
(silence, 220 Hz tone and seeded noise) and three calls each. All **207/207**
current HPSS component pairs already match the independent symmetric-padding
oracle exactly. These inputs start at 3,859 samples at 22,050 Hz, the corresponding
lower resampled length for the BEATs boundary. Noise uses NumPy seed 20261021,
standard deviation 0.1, with ascending frame counts and signal order
silence/tone/noise; tone amplitude is 0.1. This is a bounded diagnostic, not proof
over every valid signal.

Consequently, do not count the old 30→40/40 DSP agreement result as a demonstrated
public-upload improvement. Keep this mathematical repair staged. The concrete
public failure to address next is useful validation for unsupported short model
inputs; padding or changing musical evidence standards is a separate decision.
That [validation repair is now staged and tested](short_audio_validation.md),
with 16 real worker boundary checks passing. The reflection repair remains
separate and unapplied.

Owner-only evidence under ignored `output/`:

| Artifact | SHA-256 |
| --- | --- |
| `short-hpss-dsp-rebase-proposed.patch` | `a12b96718f04e7b50a2759f494b7c564420a479c8c89939a52e884ea1814474f` |
| `short-hpss-dsp-rebase-source.json` | `77103d65cfbf794f5e6a791802572aabc9bf2c1891b89e7c1c790a751f25ade8` |
| `short-hpss-dsp-rebase-tests.log` | `ca5295416d249b3fd06e7c0e21894df245bc5dd1a7c8f875c2a8c4163d7f72c3` |
| `short-hpss-dsp-rebase-upload.log` (failed real upload) | `ddcb6ddb8b1dd75522186bf44b5d373c76dba7c8a3575c700a1faab4359ac50f` |
| `short-upload-geometry-diagnostic.json` | `eb4d6400252fadc72c4dc90efa7baa77b369dfc3c3845fafecd0e03e770b3c17` |
| `short-hpss-valid-frame-screen.json` | `1cffb74face4b78a9a1cb3d7b44a178b08c1fa64ad6cc8e0da2d1ffb8adb73e0` |

The source and upload-diagnostic JSON files embed their complete drivers and
source snapshots. The failed upload log retains its traceback. No dependency,
model, installed package or production code was changed.
