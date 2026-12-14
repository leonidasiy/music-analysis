# Chord-summary coverage correction

Status: 2026-10-20. The owner approved the two explained coverage fixes conditional
on overall benefit, and clarified that the stopping threshold means relative
percent improvement. The prepared chord correction and focused regression are
now applied locally. This is a correctness repair under the existing maximum-covered-time purpose,
not a new musical interpretation, improved chord recognition or evidence of
platform-wide >5% convergence. See the [matched implementation verification](refinement_round_1.md#approved-coverage-fixes)
for the combined changes, runtime and remaining limits.

## Reproduction and corrected behavior

The [existing README](../../README.md) and function docstring describe selecting the
repeated ordered phrase covering the most detected song time. The implementation
previously greedily kept the earliest non-overlapping occurrences of each phrase.
That maximizes occurrence count for equal-length run intervals, but need not
maximize covered seconds when the chord-run durations differ.

| Run index | Chord | Duration, seconds |
| --- | --- | ---: |
| 0 | Amin | 4 |
| 1 | Gmaj | 1 |
| 2 | Amin | 4 |
| 3 | Cmaj | 2 |
| 4 | Amin | 1 |
| 5 | Gmaj | 2 |
| 6 | Amin | 8 |
| 7 | Gmaj | 2 |
| 8 | Amin | 2 |

The phrase `Amin → Gmaj → Amin` occurs at run indices 0, 4 and 6.
Occurrences at 4 and 6 overlap, so both cannot count. The old summary chooses
0 and 4: 20/26 seconds. Choosing 0 and 6 covers 21/26 seconds. It still has two
non-overlapping repetitions; the average cycle becomes 6, 1.5 and 3 seconds.
An exhaustive enumeration confirms that this is the global optimum, retaining
the existing shorter-phrase tie break and excluding `N` from phrases.

The applied patch retains all occurrence starts, then uses weighted interval
selection to find maximum-duration compatible occurrences with at least two
repetitions. Prefix sums avoid resumming every candidate interval. It preserves
the output schema, labels, fallback states, average-duration calculation, coverage
ranking, detector, frontend, correction storage and exports. Existing saved
reports are not rewritten. The chord repair changes only `analyzer.py` and the
focused regression in `tests/test_workflow.py`.

## Evidence and checks

- 2,200 fixed-seed synthetic cases match a separate exhaustive subset enumerator
  on maximum covered duration and selected phrase length. Cases include `N`,
  nonrepeating inputs and unequal run durations.
- The new regression reproduces failures on the old function, with and without
  an opening `N`. The candidate passes all five selected progression and mocked
  full-analysis workflow tests.
- All 136 archived summaries are unchanged: 36 GuitarSet, 60 OpenMIC pilot and
  40 OpenMIC follow-up. This is fixed-report replay, not audio/model inference or
  ground-truth chord scoring. The defect was not observed in these real reports.
- Two synthetic 808-run inputs exercise the maximum run count implied by the
  approved 300-second pilot and current 8192-sample chord hop at 22,050 Hz.
  Single local observations were 0.246/0.271 seconds for the current function and
  0.373/0.403 seconds for the candidate. This adds computation; it is not a
  counterbalanced timing experiment, cloud-cost estimate or latency guarantee.
- Before approval, `git apply --check` accepted the prepared two-file patch without
  changing application bytes. After approval, that exact patch was applied.
  No model training, deployment or paid compute ran.

The report's public `duration_s` is rounded to one decimal, while chord-run
endpoints retain precision. Replay reconstructs the endpoint from the final run
and allows only 1e-12 coverage tolerance for floating-point reconstruction;
all other baseline summary fields must match exactly. Two initial interrupted
diagnostic attempts are preserved: one exposed rounded-duration mismatch and
the next exposed a last-bit endpoint discrepancy. Neither modified the candidate
algorithm. A later prefix-sum refinement passed the same checks and is the
version in the proposed patch.

## Reviewable artifacts

Owner-only (0600), ignored local files:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `output/progression-coverage-proposal-efficient-2026-10-20.json` | 511,304 | `d8afe914bd121e403db466a39b0085f587e29d4b4c7e20c2174d9e626897df14` |
| `output/progression-coverage-proposed.patch` | 2,868 | `2413d01eac758648891c9dd015195635c0960a3d9ae1d85ac61ff26d10557a9c` |
| `output/progression-patch-checks-2026-10-20.json` | 102,390 | `6072e711d41c5475c71f7b415afc81281829d9963efd3357c99b3468f4a58979` |

The JSON archives embed complete candidate/driver/test sources, frozen protocol,
baseline artifact hashes, per-case inputs/outputs, counterexample, verification
and capacity results. Local drivers are
`output/evaluate_progression_coverage_efficient.py` and
`output/prepare_progression_patch.py`. Preserve artifacts and use new output paths
when reproducing. The pre-approval `analyzer.py` snapshot has SHA-256
`be74ef3286444c2a7ed52a5a81fa7913d02a9a43e72816a95db7a153a7749dfa`.
