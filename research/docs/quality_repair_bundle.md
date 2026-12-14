# Two staged quality repairs

Current disposition, 2026-10-21: the owner has now explicitly approved the
nullable-articulation contract described here, together with the separate
relative-RMS and midpoint-chord proposals. They are composed in
`output/approved-quality-changes.patch`, whose stage passes 144 Python tests and
the existing frontend harness; three real-worker uploads and the 192-case
synthetic chord bridge also pass.
The frozen-source instrument baseline has now finished and passed independent
verification. The exact combined patch is applied locally; 144 Python tests and
the frontend harness also pass in the project tree. See the
[application checks](../../output/approved-quality-application-2026-10-21/validation-report.md). This **does not approve or apply the HPSS reflection repair**
in this historical bundle: real supported inputs already match its oracle.
The separate typed short-input error repair is included in the applied patch instead.
The old lexical instrument tie policy remains excluded. Historical statuses and
artifacts below describe the earlier bundle, not the newly approved composition.

Status: 2026-10-21. **Combined, verified locally, not applied.** The chord-summary
and opening-section repairs shown in the earlier approval visual are already
[applied](refinement_round_1.md#approved-coverage-fixes). This is a separate bundle;
it does not extend that approval to a new section-evidence contract.

```mermaid
flowchart TD
    A[Chord summary and opening coverage] --> B[Approved and applied]
    C[Missing articulation evidence] --> E[Combined staged patch]
    D[Short-audio HPSS boundary repair] --> E
    E --> F[108 Python tests, frontend checks, two real local uploads pass]
    F --> G[Owner decision on nullable evidence, then application]
    H[Instrument tie policy] --> I[Separate decision; excluded]
```

## Exact proposed behavior

| Case | Existing behavior | Staged repair |
| --- | --- | --- |
| Fewer than two detected onsets | Invents a one-second median interval | Reports `median_ioi_s: null`; omits terms requiring that interval |
| Exactly digital silence | Can assign sustained or instrument-linked articulation | Empty section terms and visible “Articulation unavailable: digital silence.”; undefined section metrics are `null` |
| Fewer than 31 HPSS time frames | Boundary filtering can depend on values outside the input view | Explicit symmetric padding implements the existing mathematical reflection rule |

The frontend handles empty terms and escapes the unavailable verdict. JSON keeps
null values; saved reports are not rewritten. External JSON consumers must accept
nullable section-articulation metrics. Print/PDF uses the same rendered content.
No near-silence threshold, model, taxonomy, onset setting, musical threshold or
instrument tie policy changes. Global silence headlines remain a separate issue.

The six-file patch changes `analyzer.py`, `index.html`, `tests/test_workflow.py`,
`tests/test_frontend.cjs`, `tests/test_hpss_reuse.py`, and adds `tests/test_hpss.py`.
The reuse test now supplies a controlled numeric zero on nonzero audio, so it
continues testing actual zero reuse independently of the new silence semantics.
There are no new dependencies or persistent data migrations.

## Benefit and limits

The [articulation comparison](articulation_evidence_proposal.md) removes all three
invented interval values found in 121 sections across 100 existing recordings;
the other 118 controlled section outputs stay equal. Three paired full-model
reports preserve all non-articulation fields and source scores. The remaining
descriptions have not been adjudicated as musically correct.

The [boundary comparison](short_audio_repeatability.md) improves exact agreement
with the independent reflection oracle from 30/40 to 40/40 direct calls: a
**33.33% relative increase**, or 25 percentage points. These are repeated calls on
four synthetic signals, not 40 independent recordings. All 221 HPSS component
pairs on the existing licensed corpus remain exactly equal.

Use relative changes for the owner's improvement threshold. Keep each metric and
its denominator explicit; there is no defensible aggregate musical-accuracy
percentage for this bundle. The evidence supports correcting known unsupported
measurements and a boundary defect without the measured regressions, rather than
a claim that every section or model improves by more than 5%.

## Combined verification

The original patch was applied only to an isolated local copy of engine SHA-256
`438535d7087746f76f6ab629a22342c68a5e6ad0c3c67ed926a39eaa8ea491f7`.
Subsequent [exact-input instrument reuse](instrument_result_reuse.md) changes the
production engine to `390788ae8502dcaa32f24e07a16eab18d09464e11dbcd669b858722cfe54124d`
while preserving measured outputs. The **identical pending patch** is revalidated
on that baseline in `quality-repair-bundle-stage-v2-2026-10-21`: **115 Python tests**,
the frontend harness and both real local worker uploads pass. The original 108-test
evidence below remains historical. No pending repair is applied to production,
and the existing approval question retains its original behavior and scope.

Cleanup later removed the obsolete working copy named above. This paragraph
describes its historical validation; retained source and later application records
are linked in the [approved-change report](articulation_evidence_proposal.md).

The later [window-level inference reuse](instrument_result_reuse.md#applied-extension-reuse-exact-model-windows)
is applied independently at engine
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.
The original bundle still dry-applies, but the 115-test/two-upload stage above
remains evidence for its frozen `390788…` baseline. No new combined staged run or
approval of this bundle is implied by that output-preserving optimization.

The later [shared DSP feature reuse](dsp_feature_reuse.md) changes helper
signatures and the section STFT context. On that applied engine (`58e0e204…`),
the frozen pending patch **no longer passes `git apply --check`**. The dry-apply
and staged-test results below describe earlier baselines only. The proposed
semantics remain unapplied and need a reviewed rebase and a fresh combined
staged run before any future application; no additional approval is implied.

A later [standalone shared-DSP rebase and real upload check](short_audio_repeatability.md#shared-dsp-rebase-and-real-upload-boundary)
passes 133 Python tests for the reflection repair alone, but its 30 ms real upload
fails in BEATs. The unchanged route also fails at that length and succeeds on a
175 ms generated input. The earlier 30→40/40 DSP-oracle gain therefore does not
demonstrate a public-upload improvement. The combined bundle remains unapplied;
its historical test results do not close this full-model input limitation.

- All **108 Python tests** and the complete existing Node frontend harness pass.
- Both digital silence and licensed OpenMIC `147492_153600` complete through the
  staged Flask multipart route and real isolated analysis workers, offline, using
  existing pinned models. Both return HTTP status 200; temporary input/output
  directories are removed and the analysis lock is released.
- The licensed full report matches the frozen availability-candidate report
  exactly, allowing only contiguous equal-score row ordering between processes.
  This comparison does not alter the unresolved production tie policy.
- The combined patch passes `git apply --check` against the production tree.
  All six production paths retain their original bytes or absence.

The first frontend attempts failed because the stage lacked the harness's
existing `analysis.json` fixture; one retry also used an incorrect relative Python
path. The corrected stage links that designated fixture and passes. Failed logs
are retained. The final verification archive embeds the corrected builder and
the fixture's hash, not its content. No candidate logic changed for these retries.

Owner-only artifacts under ignored `output/`:

| Artifact | SHA-256 |
| --- | --- |
| `quality-repair-bundle-proposed.patch` | `a8be327132dbc2f1bd2ce688241da52e9bb02d85d2a5dd12a0aa92205929cf00` |
| `quality-repair-bundle-source-2026-10-21.json` | `f1eecb5b5dae5c1be3465c32e206c9bf21b05e6747a219e37a342223a5c495d1` |
| `quality-repair-bundle-upload-2026-10-21.json` | `b3b726f871fd69c99ba536dbe5ae3d055afe3cdae52f675a046b855375ba02a3` |
| `quality-repair-bundle-verification-2026-10-21.json` | `17646976a13e66881adcd8c37b4c2225d87d0bed591ea3378a509affd04f065b` |
| `quality-repair-bundle-source-v2-2026-10-21.json` | `bf31637b2d7b35fd1cb71b591bf64b0566a13c9936ec7e4b6b461c4572574ca4` |
| `quality-repair-bundle-upload-v2-2026-10-21.json` | `1ab05d9e326b7b5638e7e885a586e42ca20cfb838ddf8ae07f164de1e132b19f` |
| `runtime-refinement-verification-2026-10-21.json` | `bb7e4d6f5147bff72bc77a3bd7eb67e10ad66b15a9ed2e57a0266e630915e15d` |

The uploads use the local Flask test client, not a deployed HTTP service. Short
full-DSP tests mock instrument inference; full-model ultrashort support remains
unverified. No new browser/PDF appearance check, cloud cost measurement, release
license clearance or whole-platform convergence result is claimed.

Before any approved application of this separate bundle, rebase its frozen
behavior onto the current engine, review the resulting patch and repeat the
combined staged checks, then check the actual application tree. The
[fusion tie-policy proposal](fusion_repeatability.md) remains excluded.
