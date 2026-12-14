# Lower lead cutoff and expanded local evaluation — 2026-10-21

The owner asks to lower the cutoff so appropriate leads can pass, then test more
recordings and sections. The local diagnostic now uses **0.34 raw role similarity**,
with the existing strict **<0.05 absolute gap** and maximum three leads. All
**78 additional recordings and 129 sections** complete. Independent selection
checks pass. This setting is experimental; the production analyzer and headline
are unchanged.

## Cutoff decision

The lowest reference-matching candidate already admitted by the gap rule in the
owner-reviewed sections is R05's Vocal at **0.343642**. The provisional **0.34**
cutoff retains that candidate and every other previously gap-eligible reference
candidate in all 13 reviewed sections. A higher setting such as 0.45 would retain
the accepted piano but suppress that Vocal candidate in a shorter section.

Each selected candidate must meet the cutoff and lie strictly less than 0.05
below its section's highest raw lead score. Equality with the cutoff is eligible;
equality with the 0.05 gap is excluded. Empty or wholly below-cutoff candidates
display **`-`**. No normalization raises weak role scores, and presence, coverage
and persistence do not enter this decision. CLAP cosine similarities remain
uncalibrated similarities, not probabilities.

Lowering the cutoff does not repair an absent candidate or one outside the
permitted gap. In the ten owner-reviewed development clips, the prior
single-candidate comparison remains 2/7 matches for the existing headline and
3/7 for the fixed role prompt using accepted identities. Multiple candidates
include an acceptable reference in 5/7; that is inclusion, not accuracy. Both
reviewed unclear clips still receive predictions at 0.34. This explicitly
prioritizes retaining appropriate candidates over suppressing those unclear
examples, following the owner's latest direction.

## Additional recordings

The mixed cohort is the first 60 unused cases in the previously frozen shuffled
OpenMIC order, excluding all ten owner-reviewed clips. It has 60 distinct artists
and 53 source genre tags, including overlapping tags. It is not selected by model
predictions or treated as an independent fresh holdout: these cached recordings
were previously inspected for instrument presence.

The longer cohort contains all 18 cached solo recordings from the existing
GuitarSet DSP manifest, from six performers. These are related acoustic
performances, not 18 independent mixed compositions. The filenames and source
identity are not converted into melody-role or timed section ground truth.
Existing [OpenMIC provenance](openmic_baseline.md) and
[GuitarSet provenance](guitarset_baseline.md) remain applicable; no new source
audio, model or external service is acquired.

| Cohort | Recordings | Sections | `-` | One candidate | Two candidates | Three candidates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Mixed excerpts | 60 | 76 | 4 | 37 | 25 | 10 |
| Longer acoustic controls | 18 | 53 | 0 | 47 | 6 | 0 |
| Total | 78 | 129 | 4 | 84 | 31 | 10 |

The 60 mixed excerpts provide 600 seconds of audio; the longer recordings total
510.4 seconds. Three mixed sections abstain because their top raw role score is
below 0.34; one has no displayed instrument candidate. An empty presence-filtered
candidate set is not evidence that no musical lead exists.

Every acoustic section includes Acoustic guitar. Five additionally include
Mandolin, and one includes the generic Guitar label. These are useful source
identity checks and warnings about extra/overlapping candidates, not validation
of shared lead roles or exhaustive reference agreement.

## What performance is established

All 129 section outputs follow the threshold, strict top-relative absolute gap,
maximum-three and `-` rules. Each section uses its own detected candidates and
its own audio embeddings from the actual integrated analyzer. Those normalized
audio/text embeddings implement CLAP's cosine calculation; they do not rescale
the resulting candidate scores relative to each other. Text embeddings are
reused per fixed instrument prompt, and matching section audio embeddings are
reused from the presence encoder without copying presence scores into role scores.

Local median recording runtimes are **0.85 seconds** for mixed excerpts and
**5.30 seconds** for longer acoustic recordings. The complete collection,
including an interrupted attempt and repair, takes **180.48 seconds**. The
180-second budget is checked at recording boundaries; the final recording
finishes just beyond it. These are local workflow measurements, not comparative
speedups, hosted latency or cloud cost.

There are **no independent lead-role references for these additional 78
recordings**. Musical lead accuracy, abstention correctness, shared-lead precision
and role-switch timing therefore remain unmeasured. Runtime and candidate
coverage must not be reported as prediction accuracy. The ten owner-reviewed
clips remain development diagnostics, with their original labels and amendments
preserved separately.

## Recovery and verification

After 66 completed recordings, the first runner encounters a rounded section end
beyond the decoded sample length when looking up an audio embedding. Its failed
state, protocol and results are preserved. A separately frozen repair runner
clips the lookup to the actual decoded end, reuses the 66 completed results
exactly, and completes the remaining 12 within the remaining case-boundary budget.
This is a diagnostic-runner repair; production audio processing does not change.

Eight focused decision checks cover the lower cutoff, exact boundary behavior,
weak scores despite full presence, comparison to the top rather than neighboring
scores, empty input and the three-lead limit. An independent Fraction-based
reader verifies every output against raw similarities, source candidate sets,
fixed prompts and rendered `-` strings. All source/audio hashes match, the 66
reused results agree exactly, and all 78 planned cases are present in order.
No application tests, upload rerun, training or deployment are necessary or run
for this isolated diagnostic; production files remain hash-identical.

Next obtain independent melody/solo and shared/unclear references for a broader
mixed recording cohort, including timed role changes. Score the fixed 0.34 rule
against those labels before changing it again or integrating section lead fields.
Keep candidate misses and extra/overlapping identities visible. No general
accuracy or calibrated-confidence claim is supported by this expansion alone.

The subsequent [public dataset assessment](lead_role_public_datasets.md) finds
released timed lead annotations for MedleyDB, with access required for its full
audio, and predominant-instrument proxy datasets. This source search does not
add independent labels to the 78 recordings or change the results above.

## Local artifacts

- [Fixed 0.34 decision and focused checks](../../output/lead-role-expanded-2026-10-21/decision.py)
  and [retention check on the 13 reviewed sections](../../output/lead-role-expanded-2026-10-21/cutoff-verification.json)
- [Original protocol](../../output/lead-role-expanded-2026-10-21/protocol.json)
  and [preserved interrupted collection](../../output/lead-role-expanded-2026-10-21/results.json)
- [Repair protocol and cache provenance](../../output/lead-role-expanded-2026-10-21/protocol-v2.json)
  and [all 78 completed reports and section predictions](../../output/lead-role-expanded-2026-10-21/results-v2.json)
- [Independent verification and cohort counts](../../output/lead-role-expanded-2026-10-21/verification.json)
  and [verifier](../../output/lead-role-expanded-2026-10-21/verify.py)

The [first owner-reviewed lead diagnostic](lead_role_diagnostic.md) retains the
original comparison, scoring amendments and abstention tradeoff.
