# Section articulation: unavailable evidence proposal

## Current status — approved and applied locally

On 2026-10-21, the owner explicitly approved three standards: nullable section
articulation and exact digital-silence handling, a peak-relative RMS floor, and
midpoint chord intervals including the documented final-endpoint convention.
They were prepared together in an isolated working copy, with the separately
verified short-input repair retained in the same bundle. Cleanup removed that
working copy; the frozen source, patch and validation records below remain.
The source archive
[`approved-quality-changes-source.json`](../../output/approved-quality-changes-source.json)
has SHA-256
`59471c15c5aff06583ed24c79a6fad4a4df4bcf64a9e6892c2d1bdfa4bd0289c`; the
combined patch [`approved-quality-changes.patch`](../../output/approved-quality-changes.patch)
has SHA-256
`0b472fd40f340182bbbf1ac7e4a4587c7aecebd6592e78ae952a2609a75a9f1c`. The
archive preserves its original `state=staged` and `applied=false`; the later
[application record](../../output/approved-quality-application-2026-10-21/application.json)
records the verified application. The staged validation
[`report`](../../output/approved-quality-validation-2026-10-21/validation-report.md)
(SHA-256 `72b3c06b1d843f85cd2fdc7927504a5a9b61dc37f963f911a06995db09a3f2be`)
records 144 Python tests, the Node frontend harness, offline model-asset checks
and three real staged uploads passing. The separate [192-case synthetic chord bridge](../../output/approved-quality-chord-replay.json)
now reproduces every approved candidate chord interval, progression summary and
synthetic timing score exactly on the combined-stage DSP. The exact patch is
now applied locally; all 144 Python tests and the Node harness pass in the
actual project tree. See the [application checks](../../output/approved-quality-application-2026-10-21/validation-report.md).
This status supersedes earlier approval and
next-action language in the historical proposal below.

The fourth instrument tie-policy proposal remains unapproved and is excluded
from the applied patch. Its current evaluation is lead-only for main melody/solo, with
other instrument ordering unchanged; this is distinct from the earlier lexical
proposal.

## Historical proposal record

Status at the time of the original proposal (2026-10-20): **prepared and checked,
not applied; owner approval was still pending.** The owner had approved the
previous two coverage repairs.
The engine used for the measurements below is SHA-256
`b179c1350275539a28aa9db36a020eff316402dd754a6074ee14b0f0eab7ce6c`.
On 2026-10-21, [exact-output ratio reuse](hpss_ratio_reuse.md) changes the production
source while preserving reports. This pending evidence patch still passes
`git apply --check`; its original artifacts and source identities remain frozen.
Later [instrument-result reuse](instrument_result_reuse.md) preserves measured
outputs on another source revision. The identical combined evidence/boundary patch
is revalidated there with 115 Python tests, frontend checks and two local uploads;
the evidence contract was still unapplied at that historical verification point.
The subsequent owner approval and current combined stage are recorded above.

## Approved behavior being staged

Represent a missing measurement as unavailable instead of inventing a note gap
or assigning section articulation to digital silence:

| Input/evidence | Current output | Proposed output |
| --- | --- | --- |
| Fewer than two detected onsets in a nonzero section | `median_ioi_s: 1.0`; gap-dependent terms can use this default | `median_ioi_s: null`; omit terms requiring a gap |
| Exactly zero samples throughout the section | Sustained/legato, keyboard-chord or plucked-arpeggiation language, depending on supplied instruments | Empty terms; visible “Articulation unavailable: digital silence.” |
| At least two detected onsets in nonzero audio | Existing measured interval and heuristic terms | Unchanged |

For digital silence, `onset_rate` remains the measured `0.0`. The undefined
`p_h_ratio`, `median_ioi_s`, `sustain_frac` and `flatness` become `null`.
No near-silence threshold is introduced: tiny nonzero tones, DC offsets and a
single nonzero sample do not enter the digital-silence branch. Existing onset
settings, sustain thresholds, taxonomy, models and non-silent label rules remain.

The proposed frontend displays the unavailable verdict when terms are empty,
escapes that text, and retains the fallback for legacy reports without a verdict.
JSON preserves `null`; print/PDF uses the same rendered section content. Existing
saved predictions are not rewritten. External JSON consumers must accept nullable
metrics. This is an evidence-availability correction, not note transcription or
proof of musical articulation accuracy.

This proposal changes only **section articulation**. The separate dynamics marking
and global articulation headline retain their current rules, including known
silence weaknesses. They need their own concrete review; this patch does not
claim to fix every silent-input label or platform-wide quality issue.

## Measurement and regression evidence

The candidate was frozen before the real-section comparison. No application file
was edited to run it. It uses the current engine, existing synthetic signals and
previously admitted, individually licensed OpenMIC audio. No new data acquisition,
training, cloud computation or network processing occurred.

- All **121 sections / 100 recordings** were checked with actual DSP/onset streams.
  Baseline metrics match their full-report archives exactly. Three sections have
  one detected onset and an invented one-second median; the other **118 outputs
  remain exactly equal** under the diagnostic's controlled instrument inputs.
- The section diagnostic uses displayed instrument lists as conditioning; these
  can differ from the original pre-display inputs. Therefore the three affected
  recordings were additionally run through **both full three-model pipelines**.
  Complete reports, source scores, actual pre-display instrument inputs, sample
  identities and frozen sources are preserved. All non-articulation fields and
  model diagnostics match exactly; only the expected articulation changes occur.
- Two affected recordings (`137401_111360`, `082438_161280`) retain their existing
  “mixed articulation” wording with a null gap metric. `147492_153600` loses the
  unsupported “sparse plucked arpeggiation; note gap 1.00s” term and retains its
  independently triggered wind-phrasing term. These are not human-adjudicated
  improvements to the remaining descriptions.
- All **35 signal/conditioning pairs** reproduce their archived baseline first.
  Five silent conditions lose misleading articulation terms; ten one-onset
  conditions lose invented interval values. The other 20 are unchanged. These
  are seven controlled signals, not 35 independent music recordings.
- Four edge controls cover tiny nonzero tone/DC/sample inputs and short digital
  silence. Three proposed Python regression tests pass. The complete proposed
  frontend harness passes, including unavailable/legacy rendering, escaped
  verdicts, playback, corrections, persistence and exports. No new manual browser
  or PDF appearance check was performed.
- `git apply --check output/articulation-availability-proposed.patch` passes for
  the four-file patch: `analyzer.py`, `index.html`, `tests/test_workflow.py` and
  `tests/test_frontend.cjs`. Application/test bytes stayed unchanged during that
  proposal experiment. Subsequent [chart rendering fixes](../../docs/pilot_workflow.md#chart-rendering-regressions)
  change the frontend and its harness without applying this evidence patch. The
  prepared patch still passes `git apply --check` on the updated tree. Embedded
  historical whole-file snapshots are not current frontend identity expectations;
  use the preserved sources when reproducing the original comparison. The engine
  hash at that point and pending articulation contract remain unchanged. The later
  ratio-reuse change has a new source identity, recorded above; reproduce historical
  whole-file assertions using their embedded sources.

The diagnostic removes 3/3 unsupported numeric interval values in this known
selection; this does not define a new primary accuracy metric or establish a
statistically significant population improvement. The owner's stopping rule uses
relative change, but a whole-platform convergence claim remains unsupported.

## Preserved artifacts

Ignored owner-only (0600) files under `output/`:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `articulation-availability-proposal-complete-2026-10-20.json` | 524,423 | `e00ca3f5fd5ee5a33e2157668df9c20c792b696cf4e882add8dc49e9b9f9aafa` |
| `articulation-availability-proposed.patch` | 8,093 | `23a9c8f24a444b5ad5da41ab718929576157871d1adb980f19d9511447d2602b` |
| `articulation-availability-patch-checks-2026-10-20.json` | 378,359 | `090b0184b356cd74979bdf8db737bff576d96e6dddc7faea61faa26d97c1804c` |
| `articulation-availability-full-reports-inputs-2026-10-20.json` | 1,416,298 | `c611afc6175e11c7096cd72c9550ee672603a65f1873b83560f11fcfbfd684c5` |
| `articulation-availability-verification-2026-10-20.json` | 5,619 | `a89b0c65645268ebe5d98f74107f48e9e719750698ad4e1a328db3a6f280c316` |

Archives embed source/driver snapshots, references or hash-identified source
archives, package identities, full paired helper/report outputs and checks.
The full-model evidence inherits the pinned assets, licenses and environment
identities of its referenced matched baseline. The complete proposed frontend and
regression sources are embedded in the patch-check archive. Its execution adapter,
`output/check_articulation_availability_frontend.cjs`, is embedded in the independent
verification archive. That archive also verifies all 121 interval-availability
conditions, all three full-report input pairs, exact non-articulation equality,
precise removed terms, file identities and unchanged application/test bytes.

An initial signal-replay archive is preserved: the generic loader changed a
signed-zero bit in one FLOAT WAV. The final control replay uses SoundFile to
preserve the original waveform bytes; real audio continues through the unchanged
application loader. An earlier three-pair full-report archive is retained but did
not capture the declared pre-display input lists. The final archive above adds
that instrumentation and verifies identical input lists across both engines.
Neither adjustment changed the candidate algorithm. Reproduce using embedded
sources and new exclusive output paths; do not overwrite historical evidence.

The original next step was to apply this individual patch after approval. That
instruction is superseded by the combined stage above: use its archived source
and patch identities for the staged change, and do not treat staging as
production application. Hosted reliability, clean release licensing/builds and
actual cloud costs remain outside this local proposal.
