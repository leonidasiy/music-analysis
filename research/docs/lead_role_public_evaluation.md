# Public reference evaluation — 2026-10-21

Subsequent owner approval: [platform integration](lead_role_integration.md) adopts
the narrower 0.02 gap and repeats real-model/output checks. The original 0.05
evaluation below and its artifacts remain unchanged.

The download retry succeeds after networking becomes available. The public
IKA CI Pop Music archive and OpenPIR annotations are now available locally.
All **35 planned recordings / 48 detected sections** complete with the existing
experimental rule: **raw similarity >=0.34**, strict **<0.05 absolute gap** from
the top, at most three candidates, otherwise `-`. No threshold or prompt tuning,
new model, training or production change is introduced.

## Acquisition and reference scope

The [IKA CI Pop Music Dataset](https://zenodo.org/records/7060282) archive is
8,436,906 bytes. Its MD5 matches the publisher's record:
`c1976555bc24dc4a7585806df7685540`. Observed SHA-256 is
`69ab39ce1476965ea6cf2991c574de08fd6cbf52abe3effeba41340e1ca89000`.
ZIP integrity and every extracted member's bytes are independently checked.
All 15 FLAC excerpts and the original README files are retained. The README
identifies male/female lead vocals, with accompaniment remixed to equal
vocal/accompaniment loudness and a CC BY-NC-SA 4.0 grant. This supports a narrow
clip-level **lead-Vocal positive control**, not complete shared-lead or interval
references. There are no negative Vocal controls in this source.

The [OpenPIR release](https://huggingface.co/datasets/charisreneec/OpenPIR) is
pinned at revision `30c1b021975c641300b03b4070dc1a521694e315`. Its downloaded
metadata contains **1,228 unique samples**, resolving the earlier count
uncertainty for this revision. There are **21** overlaps with the 295 cached
OpenMIC recordings; exclude the one owner-reviewed case, R06, leaving **20**.
One contains an unspecified `other instrument` reference and is excluded from
complete-set metrics. All other retained cases are scored without selecting by
new predictions. Raw metadata is preserved, including its nonstandard `NaN`
album values; evaluation uses validated sample IDs and instrument-label lists.
OpenPIR labels predominant instruments, not melody/solo roles. The cached audio
was previously inspected for presence; it is not a fresh audio holdout.

The fifteen IKA excerpts have distinct audio bytes and are separate from these
OpenMIC cases. They are not fifteen unrelated artists: several Music Delta
excerpts share a source. Training overlap of the pinned pretrained models is
not established for either source.

## Lead-Vocal positive controls

| Clip-level measure | Result |
| --- | ---: |
| Existing presence-based headline selects Vocal | 8/15 (53.33%) |
| Experimental top choice is Vocal | 13/15 (86.67%) |
| Experimental selected set includes Vocal | 15/15 (100%) |
| Displayed candidate pool includes Vocal | 15/15 |
| Abstentions | 0/15 |

Ten clips select only Vocal. Five include an additional candidate. The two
top-choice misses are E06 (Invisible Familiars) and E14 (Music Delta 80sRock),
both selecting Ney before Vocal. The publisher's coarse lead-Vocal description
does not exhaustively annotate every additional source; do not turn 15/15
inclusion into complete-set accuracy or infer false-positive rates without
negative examples. The **23 detected sections** have independently checked
decision outputs but no timed role ground truth from this source.

## Predominant-instrument proxy

The following are **predominance agreement**, not lead-role accuracy, on the
19 OpenPIR cases with complete named references. Voice maps to Vocal; other
reference names receive only the existing initial-capital display convention.
No guessed subtype/family equivalence is introduced.

| Measure | Result |
| --- | ---: |
| Existing headline matches any reference | 11/19 (57.89%) |
| Experimental top choice matches any reference | 13/19 (68.42%) |
| Selected set contains any reference | 15/19 (78.95%) |
| Selected set contains all named references | 12/19 (63.16%) |
| Candidate pool contains all references | 14/19 (73.68%) |
| Abstentions | 1/19 |

Within OpenPIR's source-derived **11-class vocabulary**, selected-set exact
agreement is **10/19 (52.63%)**, micro precision **84.21%**, recall **64.00%**,
and F1 **72.73%** (16 TP, 3 FP, 9 FN). This calculation projects predictions
into that vocabulary: **13 out-of-taxonomy predictions are unscored**, not
validated or declared correct. In particular, Electric piano is not silently
collapsed into Piano for this separate public reference; the owner's R04
acceptance remains specific to the owner-labeled case. Out-of-taxonomy
predictions and missing candidate sources remain visible in the full results.
The cohort contributes **25 detected sections**, without interval accuracy.

The ten [owner-labeled development clips](lead_role_owner_evaluation.md) remain
a separate reference group. Public OpenPIR sample R06 is excluded rather than
overwriting the owner's Vocal judgment with its different predominance label.

## Verification and next step

An independently implemented Fraction-based reader checks all 35 clip decisions
and 48 section decisions, strict boundary behavior, prompt strings, candidate
pools, the headline aggregation, input/source hashes, archive integrity and
reference-scope exclusions. Decision self-checks and scoring fixtures pass.
The full local inference collection takes **39.60 seconds**, including model
initialization; this is not hosted latency or a comparative runtime benchmark.

Vocal agreement improves in this narrow check, but the results do not establish
general lead-role accuracy, shared-lead precision, abstention correctness or
role-switch timing. Keep the fixed rule experimental. The next useful work is
candidate-miss diagnosis and independent mixed-instrument role references;
retuning the cutoff on these same examples would not establish generalization.
The broader timed MedleyDB lead benchmark still needs matching audio access.

No application tests, upload rerun, new model download, training or deployment
run for this isolated diagnostic. Production sources remain hash-identical.
Google Chrome remains the owner's required browser for browser control; the
successful download uses the newly available shell network.

## Local evidence

- [Source archive](../../output/lead-role-public-evaluation-2026-10-21/source/IKA_CI_PMD.zip)
  and [publisher record](../../output/lead-role-public-evaluation-2026-10-21/source/ika-record.json)
- [Frozen protocol and all reference cases](../../output/lead-role-public-evaluation-2026-10-21/public-protocol.json)
- [Complete reports and raw role scores](../../output/lead-role-public-evaluation-2026-10-21/public-results.json)
- [Independent verification and scores](../../output/lead-role-public-evaluation-2026-10-21/public-verification.json)
- [Frozen runner](../../output/lead-role-public-evaluation-2026-10-21/run_public.py)
  and [verifier with focused checks](../../output/lead-role-public-evaluation-2026-10-21/verify_public.py)
