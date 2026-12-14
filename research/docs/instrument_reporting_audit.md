# Instrument reporting: final outputs and internal evidence

Status: 2026-10-21. **Two isolated candidates evaluated; neither applied.**
The actual serialized reports already satisfy the no-generic-row rule. A new
focused regression protects that behavior and the documented Choir exception.
All 18 related instrument tests pass. Production engine remains at SHA-256
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.

## What was tested

A controlled scorer-return fixture supplies Guitar 0.80 and Acoustic guitar 0.01.
Current family suppression removes Guitar because its child exists; Acoustic
guitar then falls below the 0.20 display cutoff. The first candidate allows only
children meeting that existing cutoff to suppress their parent. It fixes this
generated example for Guitar, Drum kit and Mallet percussion, including tests just
below and exactly at the cutoff. No new threshold or label was fitted.

The fixed comparison replays all 221 global/section calls from the existing 100
licensed OpenMIC recordings. The candidate does not improve observed instrument
decisions or combined ranking. Added names lack sufficient annotations to establish
that they are correct. It remains an isolated experiment.

Inspecting this replay also found generic taxonomy labels in **internal fused
candidates**. An initial diagnostic incorrectly called 442 such entries public
violations and a second candidate removed them earlier in the whitelist. That
diagnostic overlooked `analyze()`'s existing `_GENERIC_ONLY` filter, applied to
global reports and benchmark diagnostics before section/global intersection.
The existing report regression already passed before this candidate; only the
new, inappropriate assumption about the internal whitelist failed.

**Correction:** the earlier archive's `vocabulary_violations: 442→0` counts
pre-display candidates, not prohibited report rows. Its
`eligible_as_contract_repair: true` flag is invalid and superseded by the final
boundary audit below. No production change or accuracy claim is justified by it.
The failed and successful research artifacts are preserved instead of rewritten.

## Final-boundary evidence

The authoritative audit reads the complete original reports, checks their family
rows and all 121 section lists, and reproduces their exact final projection from
the captured fusion outputs. It then applies that same final-report projection
to each candidate. Original media hashes, individual recording-license metadata,
source identity and the original reference observations are verified.

| Metric | Current | Child-cutoff suppression | Earlier whitelist filtering |
| --- | ---: | ---: | ---: |
| Actual/projected public generic rows | 0 | 0 | 0 |
| Scored displayed errors, same 250 observations | 21 | 21 | 21 |
| Relative displayed-error reduction | — | 0% | 0% |

Every cohort's TP/FP/FN/TN and combined macro AP remain unchanged: pilot development
43/4/5/60 and 0.929825; pilot evaluation 24/3/4/53 and 0.968750; follow-up evaluation
19/3/2/30 and 0.937500. Counts are checked directly from final displayed names,
independently of the existing summarizer. Missing, disputed, duplicate and voice
observations retain their established exclusions. AP uses its original cohort
class denominators; it is not pooled into audience accuracy.

For the earlier-whitelist candidate, all 121 section articulations are recomputed
with actual local DSP. Original inputs first reproduce every saved articulation
exactly. Numeric measurements remain identical, but first-six instrument membership
changes in 111 sections and descriptions change in **39/121**. These are changed
descriptions, not adjudicated corrections. Removing internal taxonomy evidence
therefore changes the articulation evidence rule and would require a separate
owner decision and musical evaluation before adoption. Neither this change nor
the child-cutoff candidate is promoted as a demonstrated improvement.

## Regression and provenance

The retained [regression](../../tests/test_instrument_vocabulary.py) exercises the
actual `analyze()` path with controlled model returns and generated audio. Strong
generic scores do not appear in global, section or family rows; Choir and
Electronic organ remain, and unfused diagnostic evidence is unchanged. It does
not require the internal whitelist to exclude taxonomy evidence. The first fixture
used inactive Music box; it was corrected to already-supported Electronic organ,
without expanding the vocabulary. Failed fixtures/logs remain under `output/`.

The 100 recordings retain the original [OpenMIC rights, credits and sparse-label
limitations](openmic_baseline.md). Audio is unmodified; no new acquisition,
external inference, training, dependency, deployment or cloud work occurs.
No full application suite, browser check or real-model upload was rerun: production remains
unchanged and the retained change is one report regression plus documentation.

Owner-only ignored artifacts:

| Artifact | SHA-256 |
| --- | --- |
| `instrument-family-threshold-2026-10-21/comparison.json` | `71b0eadd636c6d0f79588d77989332d820251d9854c7eecc737cbd715d258e0c` |
| `instrument-vocabulary-repair-2026-10-21/comparison.json` | `948edf9478d1c37d1bb7c2ebf1e646281e908daa93333fdbea192cdb19089f59` |
| `instrument-vocabulary-repair-2026-10-21/verification.json` | `21c13ddf8c2304f893555b3b73d0393704016705034a39d1e06d3937d3132864` |
| `instrument-report-boundary-audit-2026-10-21.json` | `ca98c72a1662562e6b8afe823685538b023e62e068e1e7913b434388c115b403` |

Paths are relative to `output/`. The final audit embeds its executable driver,
input identities, actual final generic exclusion set, every projected global and
section list, corrected counts and explicit disposition. Its source is
`output/audit_instrument_report_boundary.py`. The section audit retains every
before/candidate articulation and the original source returns remain hash-linked.
These narrow results do not establish whole-platform convergence.
