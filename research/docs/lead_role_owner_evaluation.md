# Owner-label evaluation and public download status — 2026-10-21

The [completed public evaluation](lead_role_public_evaluation.md) verifies the IKA
archive and runs 35 recordings / 48 sections using IKA and cached OpenPIR
references. That evaluation does not change the owner-provided labels or scores
reported here.

The ten previous listening judgments are consolidated as owner-provided labels,
with their original sources and both amendments preserved. These clips were
already used in development,
including choosing the provisional cutoff; they are not an independent holdout
or official dataset annotations. No reviewer qualification is inferred.

The saved real-model predictions are rescored with **0.34 raw similarity**,
strict **<0.05 absolute gap** below the highest score, and at most three leads.
No new model inference or threshold tuning is needed. Production is unchanged.

## References and scoring

| Review | Owner reference | Experimental clip output |
| --- | --- | --- |
| L001 | Vocal | Vocal; Acoustic guitar |
| L002 | Synthesizer | Drum machine |
| L003 | No clear lead, corrected from Synthesizer | Synthesizer; Sampler |
| R01 | No clear lead | Synthesizer |
| R02 | Vocal | Sampler; Synthesizer |
| R03 | Saxophone | Saxophone |
| R04 | Piano; Electric piano accepted as an alternative | Electric piano; Piano |
| R05 | Vocal | Acoustic guitar; Vocal; Guitar |
| R06 | Vocal | French horn; Trumpet; Vocal |
| R07 | Shared lead: Vocal confirmed, Accordion possible | Vocal; Banjo; Tabla |

Seven clips have a single named lead, and two have an explicit no-clear-lead
judgment, represented as an empty reference set for scoring. R07 remains a
partial reference: confirmed Vocal is recovered, but uncertain Accordion is not
promoted to confirmed truth. R07 is excluded from complete-set metrics.

For R04 only, Piano and Electric piano predictions collapse to one accepted
identity when scoring. This implements the owner's alternative-identity
acceptance, without changing raw outputs or treating them as two shared sources.

| Method | Exact matches / 9 complete clips | Micro precision | Micro recall | Micro F1 |
| --- | ---: | ---: | ---: | ---: |
| Existing presence-based headline | 2/9 | 22.22% | 28.57% | 25.00% |
| Experimental top choice | 3/9 | 33.33% | 42.86% | 37.50% |
| Experimental multi-lead output | 2/9 | 31.25% | 71.43% | 43.48% |

The top choice matches **3/7** clear single-lead clips, versus **2/7** for the
existing headline. Multiple predictions include an accepted lead in **5/7**,
but include 11 additional identities across the nine complete clips. Inclusion
therefore is not exact-set accuracy. Both unclear clips receive predictions:
**0/2 correct abstentions**, with **0/7 false abstentions** on clear single leads.

The candidate pool contains the reference in 6/7 clear clips. R02's Vocal is
absent before role ranking; L002's Synthesizer is present but lies outside the
permitted score gap. Lowering the cutoff again cannot repair either case under
the existing decision rule. No new tuning is performed.

All **13 saved sections** pass independent Fraction-based selection checks under
the fixed rule. Clip-level labels do not supply timed reference boundaries, so
section accuracy remains unmeasured. These scores also do not label the separate
78-recording expansion or validate calibrated probabilities.

## Public dataset acquisition

Following the [public dataset assessment](lead_role_public_datasets.md), the
first small acquisition considered was the
[IKA CI Pop Music Dataset](https://zenodo.org/records/7060282), a publicly listed
8.4 MB archive of 15 short vocal-led excerpts. Its publisher lists archive MD5
`c1976555bc24dc4a7585806df7685540`; the acquisition attempt checks that value
before saving any archive. This is a narrow Vocal control, not a diverse
instrumental/shared-lead benchmark.

The initial acquisition did not obtain an archive, verify a checksum or produce
an official-dataset accuracy result. The subsequent
[public evaluation](lead_role_public_evaluation.md) records successful acquisition,
archive verification, inspected audio/metadata and the fixed evaluation inputs.
Broader timed MedleyDB evaluation still requires
matching audio access. Its single-lead annotation policy does not establish
complete shared-lead or no-clear-lead truth.

## Evidence

- [Consolidated owner labels](../../output/lead-role-public-evaluation-2026-10-21/owner-labels.json)
- [Scoring protocol](../../output/lead-role-public-evaluation-2026-10-21/protocol.json)
- [Scoring results and all 13 section decisions](../../output/lead-role-public-evaluation-2026-10-21/results.json)
- [Evaluator, scoring fixtures and independent selection checks](../../output/lead-role-public-evaluation-2026-10-21/evaluate_owner.py)

Scoring fixtures cover extra predictions, missed references, correct abstention
and accepted alternative identities. Input hashes and raw evidence remain
unchanged. No application tests, upload rerun, training or deployment run for
this saved-result evaluation.
