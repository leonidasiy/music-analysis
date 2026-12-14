# Lead-role cutoff sensitivity — 2026-10-21

Subsequent owner decision: **use 0.35**. The platform cutoff is now 0.35, with
the strict 0.02 gap and maximum three leads unchanged. The comparison below
preserves the original 0.34 baseline and 0.36 recommendation.

The [applied-selector check](../../output/lead-role-cutoff-review-2026-10-21/applied-035-verification.json)
replays the updated platform selector on all **45 recordings / 61 sections**:
all selections match the independent 0.35 rule and remain unchanged from 0.34.
All six focused Python tests and the frontend harness pass. No new inference or
deployment runs for this constant change.

Original recommendation: **0.36 is a reasonable small experimental increase from 0.34**,
keeping the absolute gap at 0.02. Its observed benefit is narrow: one extra
OpenPIR proxy prediction disappears without losing a currently matched reference.
It does not improve the owner-reviewed matches or fix either unclear clip.
At the time of this comparison the platform remained at **0.34**; the later
owner-directed change is recorded above.

## Fixed comparison

The [protocol](../../output/lead-role-cutoff-review-2026-10-21/protocol.json) fixes
fourteen cutoffs before comparison, from 0.30 to 0.60, with the strict 0.02 gap
and maximum three unchanged. It hashes the saved integrated scores and references
for **45 recordings / 61 sections**. This replays the final selection rule over
saved raw scores; no new inference is needed. It is a post-hoc development study,
not an independent holdout or proof of an optimal threshold.

| Cutoff | Clear owner references included | Unclear owner clips correctly rejected | IKA Vocal included | OpenPIR proxy F1 | Sections returning `-` |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.30 | 4/7 | 0/2 | 15/15 | 72.73% | 1/61 |
| **0.34 baseline** | **4/7** | **0/2** | **15/15** | **72.73%** | **1/61** |
| **0.35 adopted** | **4/7** | **0/2** | **15/15** | **72.73%** | **1/61** |
| **0.36 proposed** | **4/7** | **0/2** | **15/15** | **74.42%** | **1/61** |
| 0.37 | 4/7 | 0/2 | 15/15 | 71.43% | 2/61 |
| 0.45 | 4/7 | 0/2 | 15/15 | 71.43% | 8/61 |
| 0.50 | 3/7 | 1/2 | 14/15 | 71.43% | 19/61 |
| 0.55 | 1/7 | 2/2 | 9/15 | 66.67% | 37/61 |

Owner scores use the seven clear single-lead clip judgments and two unclear
judgments. The partially identified shared Vocal/possible Accordion clip stays
outside complete-set metrics. Piano and Electric piano remain accepted alternatives
for one source. The ten owner labels were already used for development.

IKA supplies only lead-Vocal positive controls, with no exhaustive shared sets,
negative controls or section labels. OpenPIR supplies predominant instrumentation,
not melody-role truth. Its F1 here projects predictions to the source-derived
11-class taxonomy over 19 complete references; outside-taxonomy predictions remain
unscored. At 0.34 and 0.36, nine such predictions remain unscored. Section abstention
counts measure coverage only: no timed references establish whether they are correct.

## What changes at 0.36

Only one recording's selection changes among these 45:

| OpenPIR clip `001383_134400` | Raw role similarity | 0.34 selection | 0.36 selection |
| --- | ---: | --- | --- |
| Electric guitar, the proxy reference | 0.360605 | Included | Included |
| Vocal, outside that clip's reference | 0.357551 | Included | Excluded |

Its single section behaves the same way. Across all 61 sections, selected
candidates fall **82 → 81** with no additional empty selection. All ten owner
recording selections and all fifteen IKA selections remain identical. Owner
complete-set counts stay **TP 4 / FP 8 / FN 3**, exact matches **3/9**. IKA retains
four extra candidates, whose musical roles are unvalidated. OpenPIR projected
counts change **TP 16 / FP 3 / FN 9 → TP 16 / FP 2 / FN 9**. Its F1 increase is
**1.69 percentage points**, entirely from one proxy example, not general lead-role
accuracy. Raising the cutoff to 0.37 then removes that same correct Electric guitar.

Lowering the cutoff to 0.30 recovers no additional owner or public reference hits.
It cannot repair an absent candidate, such as R02 Vocal, or a candidate excluded
by the 0.02 gap, such as R06 Vocal. R05's weak second-section Vocal at 0.343642
is already outside the adopted 0.02 gap from the top score of 0.390353; lowering
the cutoff alone cannot restore it. Clip labels do not establish interval truth.

## Why not raise it much further

At 0.45, the owner complete-set false-positive count drops **8 → 6**, without
gaining an unclear-case rejection. However, OpenPIR loses a matched reference and
section abstentions increase **1 → 8**, without timed labels to judge those new
abstentions. The accepted owner Electric piano score is only **0.456269** and is
lost at 0.50. Raising the cutoff enough to reject both unclear owner recordings
requires going above the higher unclear top score, **0.526052**. That necessarily
discards the accepted piano and R05's Vocal, whose clip score is **0.505988**.
A cutoff cannot separate these overlapping correct and unclear score ranges.

The original recommendation was to test **0.36 as a provisional candidate** against
0.34 on newly labelled sections before calling it an overall accuracy improvement.
The owner subsequently chooses **0.35**, applied above. Do not tune further decimal
places to rescue this one proxy example. Stronger role ranking and unclear-case
evidence remain the larger needs.

## Evidence and checks

- [Full cutoff results and raw owner scores](../../output/lead-role-cutoff-review-2026-10-21/results.json)
- [Comparison script](../../output/lead-role-cutoff-review-2026-10-21/compare.py)
- [Independent verification](../../output/lead-role-cutoff-review-2026-10-21/verification.json)
  checks 630 clip selections and reconstructs 854 section selections across all
  cutoffs, matching saved per-cutoff section totals. Selection fixtures check
  inclusive cutoff, strict gap equality and set-metric arithmetic. Baseline
  selections match every saved integrated report.

The comparison itself ran no platform change, training, deployment or new
audio/model download; the subsequent 0.35 platform change is recorded above.
