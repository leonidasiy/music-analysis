# Focused lead validation and candidate diagnosis — 2026-10-21

Subsequent [public timed validation](lead_role_timed_validation.md) adds one
checksum-verified full mixture with five annotated lead intervals and evaluates
the actual 16-section output. It separates candidate availability, ranking and
section-boundary limits without changing the platform or selection rule.

Vocal is an instrument with family Vocal, scored alongside other candidates under
the same lead rules. Choir remains separate. The applied platform first builds a
presence candidate pool, then independently scores melody/solo role using raw CLAP
similarity. Presence scores and continuous coverage do not raise role scores.
The owner-fixed cutoff **>=0.35**, strict absolute gap **<0.02**, maximum three,
and empty-result `-` remain unchanged.

This investigation completes the requested focus on fresh listening and separating
missing candidates from role-ranking failures. It changes no platform code and
stops before pilot work. No chord/rhythm work, training or deployment runs.

## Six new owner reviews

Two prediction-blinded packs use cached, individually credited CC BY 4.0 OpenMIC
excerpts, unique artists and additional metadata genre coverage. The frozen order
excludes previous owner and lead-role cases; the second pack also excludes all
74 recordings from the Vocal diagnostic. Selection never uses candidate outputs.
These clips were previously inspected for instrument presence: they are new owner
role reviews, **not an untouched audio or model-training holdout**.

The [first annotation batch](../../output/lead-role-focused-validation-2026-10-21/owner-labels.json)
and [second annotation batch](../../output/lead-role-focused-review-next-2026-10-21/owner-labels.json)
were saved before inspecting their corresponding predictions. No timed references
are inferred from clip-level labels.

| Review | Owner label | Current platform selection | All-instrument experiment |
| --- | --- | --- | --- |
| N01 | Piano | Piano | Rhodes piano |
| N02 | Synth? — unsure | Kora | Kora, Guzheng |
| N03 | Acoustic guitar | Ukulele, Mandolin | Ukulele, Mandolin |
| N04 | Violin & Viola/Cello — incomplete shared identity | Violin | Violin |
| N05 | Synthesizer | Synthesizer, Electronic organ | Kora, Chime, Hammond organ |
| N06 | No clear lead (`-`) | `-` | `-` |

N02 is excluded from accuracy. N04 confirms Violin but leaves another shared
identity unresolved, so only confirmed Violin inclusion is assessed, not exact-set
accuracy. Both methods include it. **Cello and Double bass are supported** in the
Bowed strings family; **Viola is absent** from the current vocabulary. N04's Cello
score is 0.604571 versus Violin's 0.719662; the 0.115091 gap excludes Cello. This
is not evidence that the unresolved second source is definitely Cello.

On the first batch's two definite labels, the current method exactly matches one.
Acoustic guitar is in N03's pool and exceeds the cutoff (0.613110), but trails
Ukulele (0.649888) and Mandolin (0.645035); it fails the fixed gap. N05's accepted
Synthesizer is retained by the current method, with an extra Electronic organ.
N06 supplies one additional correctly rejected no-clear-lead example. This tiny,
reused corpus does not establish general accuracy or timed/shared-role accuracy.

## Diagnosing missing candidates and rankings

[Source replay and owner-case diagnosis](../../output/lead-role-focused-validation-2026-10-21/diagnosis.json)
separate these failure stages:

- R02 Vocal is absent from the displayed candidate pool. Its fused presence
  score is 0.095, below the 0.20 display gate; alias merging works. With the
  same role model and audio, its raw role score is 0.483773, above Sampler's
  0.425165. This is a presence-gate miss, not weak Vocal role similarity.
- R06 already has Vocal in the pool (role score 0.471053), but French horn
  (0.509281) and Trumpet (0.507254) outrank it. It is outside the gap.
- The other two archived voice-presence misses replay to global Vocal presence
  0.190 and 0.175. One has a section score 0.215 but fails the global gate.
  These are voice-presence references, not lead-role labels.
- Both earlier no-clear-lead judgments still receive selections. Their high
  similarities overlap accepted leads; adjusting the cutoff alone does not
  separate role ambiguity from a confident instrument-like timbre match.

Actual full-model analyses complete for three new first-pack cases plus two known
diagnostic cases in 10.12 seconds. Known-case reports match archived results
exactly after accounting for the earlier cutoff metadata. Frozen sources and
saved individual model/fusion/role outputs preserve the distinction between stages.

## Equal treatment experiment

An initial diagnostic adds Vocal to every role pool with no priority, boost or
score scaling. It completes 74 recordings in 7.71 seconds and changes five
selections. It recovers R02 but displaces the accepted R04 piano selection. This
is a diagnostic, not an applied Vocal exception.

Following the owner's clarification, the
[frozen full-vocabulary protocol](../../output/lead-role-focused-validation-2026-10-21/all-instruments-protocol.json)
scores **all 99 supported canonical instruments together**, including Vocal and
Choir, over **77 recordings / 102 original sections**. Vocabulary derives from
the existing ontology, world instruments and canonical aliases; it adds no classes.
It uses the same role prompts, raw cosine, window pooling and fixed selection
rule, without presence gating or normalization. The rule is frozen before the
N04–N06 labels. It completes in **17.82 seconds**. Restricted-pool raw scores
match archived baselines within 0.00001 and selections match exactly.

| Evidence | Current pool | All 99 instruments |
| --- | ---: | ---: |
| Earlier clear owner references included | 4/7 | 3/7 |
| Earlier complete-set exact agreement | 3/9 | 0/9 |
| Earlier no-clear-lead correct rejection | 0/2 | 0/2 |
| IKA Vocal positive inclusion | 15/15 | 15/15 |
| IKA unvalidated extra candidates | 4 | 7 |
| OpenPIR predominance proxy F1 | 72.73% | 61.11% |
| OpenPIR outside-taxonomy unscored predictions | 9 | 18 |
| Explicit voice-negative clips selecting Vocal/Choir | 0/10 | 0/10 |

Owner scoring preserves the accepted Piano/Electric piano alternative for R04,
with no new subtype equivalences. Rhodes piano is a plausible subtype match for
the piano reviews; the exact-name scores do not resolve that musical identity
question. Even allowing that possibility, the experiment loses R05's confirmed
Vocal, the partial shared Vocal in R07 and the newly reviewed N05 Synthesizer.
It changes 36 whole-recording and 52 section selections overall. It recovers all
three known voice-presence misses as voice-role predictions, but voice presence
alone does not establish those roles.

IKA has only lead-Vocal positive controls, not exhaustive shared sets or negatives.
OpenPIR is an 11-class predominance proxy, not melody-role truth; projected scoring
uses 19 complete references and leaves outside-taxonomy predictions unscored.
The earlier owner labels are development evidence. These cohorts remain separate.

The full-vocabulary change is **not adopted**. The scores need better instrument
and role discrimination before removing the candidate gate. Vocal remains subject
to the same rules as other instruments; neither special priority nor threshold
changes follow from this test. Next useful evidence is independent timed lead,
shared-lead and no-clear-lead annotation, with broad/subtype identity rules fixed
before scoring. A future role estimator comparison should preserve these failures
rather than repeatedly tune the cutoff or prompt to the inspected clips.

## Evidence and checks

- [First review protocol and scoring](../../output/lead-role-focused-validation-2026-10-21/scoring.json):
  independent Fraction-based selection, cutoff/gap boundary fixtures and set-metric
  arithmetic; preserves N02 uncertainty and the incomplete earlier shared label.
- [Second review scoring](../../output/lead-role-focused-review-next-2026-10-21/scoring.json):
  the later labels are a separate addition; the pre-label scoring artifact remains
  immutable. N05 inclusion and N06 abstention are checked; N04 is incomplete.
- [Verification](../../output/lead-role-focused-validation-2026-10-21/verification.json):
  506 selection checks, 159 source/input/audio hash and reviewer-link checks.
- [All-instrument raw results](../../output/lead-role-focused-validation-2026-10-21/all-instruments-results.json)
  and [actual second-pack baseline reports](../../output/lead-role-focused-validation-2026-10-21/next-baseline-results.json).

No new audio/model download, dependencies, training, cloud-cost measurement,
browser automation, application test suite or deployment runs in this investigation.
The platform source hashes remain unchanged. No interval accuracy is claimed.
