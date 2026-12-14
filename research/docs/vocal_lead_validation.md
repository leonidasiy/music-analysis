# Vocal instruments and lead-role validation — 2026-10-21

**Applied locally:** Vocal is one supported instrument, with family **Vocal**.
It can appear in global/section instrument lists and the existing lead headline.
The owner explicitly replaces the earlier vocal-exclusion policy and asks that
a singer carrying the melody be identified as the lead. Choir keeps its existing
separate instrument and family. No melody-role classifier has yet been validated.

The subsequent [ten owner-reviewed lead-role diagnostic](lead_role_diagnostic.md)
is now complete, including the L003 correction, accepted R04 electric piano,
multiple-lead rule and raw-score abstention checks. It remains experimental;
no section lead method or cutoff is applied to production.
The owner's subsequent lower-cutoff request is implemented at **0.34** in the
[78-recording / 129-section expansion](lead_role_expanded.md), with no new role
accuracy claim where independent references are missing.

## Recognition and reporting

The existing AudioSet Singing subtree, excluding Choir, supplies musical voice
aliases. Its singing, chant, yodeling, rap and synthetic-singing subtypes, plus
Humming and the existing CLAP `vocals singing` prompt, merge to **Vocal**.
Speech, general Human voice, screaming and the Vocal music genre are not aliases.
Names come from the pinned ontology rather than a new guessed instrument list.

Fusion keeps the strongest subtype/source score, without adding overlapping
voice scores together. The existing 0.20 report cutoff and section/global
membership rule still apply. Raw source labels remain in diagnostics. Vocal's
family displays as one standalone heading, without a duplicate child row. The
instrumental articulation path keeps its first six instrumental inputs, so
inserting Vocal does not displace an instrument from that calculation.

No model weights, prompts, cache keys, score calibration or tie rule change.
The existing singing prompt was already encoded; it is now admitted to reports.
Choir can coexist with Vocal because the generic Singing detector does not
establish whether a voice is exclusively choral.

The headline still uses the sum of section instrument-presence scores. Vocal
participates in that calculation, but a high presence score does not establish
the melody/solo role. There is no automatic Vocal priority, new section lead
badge or claimed role accuracy. Historical saved reports require reanalysis to
gain the new instrument; their stored predictions are not rewritten.

## Completed local presence check

The fixed diagnostic uses **all 29** cached OpenMIC clips with exactly one
unambiguous voice observation: 19 positive and 10 negative. The other 266 cached
clips have missing or fractional voice labels and are unscored for this check.
The original nonvocal benchmark and its historical scores remain intact.
This separate diagnostic projects Vocal **or Choir** to OpenMIC's broad voice
label; it does not establish fine vocal identity, section labels or melodic role.

| Serialized global report | Voice detected among 19 positives | Missed positives | False detections among 10 negatives |
| --- | ---: | ---: | ---: |
| Before Vocal support, Choir still supported | 7 | 12 | 0 |
| After Vocal support | 16 | 3 | 0 |

The three misses are `058231_76800`, `007049_172800` and `115592_180480`.
This is a small, previously inspected convenience corpus; these counts are
neither population accuracy nor a lead-recognition improvement percentage.

Both analyzer versions and the protocol were frozen before collection. The
before version runs the existing pinned models; the after version receives the
exact same saved model outputs and coverage at every global/section call.
The complete report then agrees exactly after removing the newly added Vocal
rows/family, including all articulation and chord fields. Original source
diagnostics agree. The 29 pairs finish in **45.61 seconds**, below the fixed
180-second case-boundary budget. This paired runtime is not an inference speedup.

An independent reader verifies identities, sparse-label exclusions, all 29
report comparisons and confusion counts. Three high-score cases also admit an
independent exact source-maximum check. A separate actual Flask upload through
the isolated worker returns HTTP 200 and exactly matches the paired report,
including Vocal and its family, with all real models running.

Verification: the full Python suite runs **185 tests: 179 pass, six skip** for
the separate chord-evaluation environment. The Node frontend harness passes,
including Vocal as a standalone heading and headline value. A narrowly isolated
instrument-test discovery exposes an existing mocked-vocabulary/cache fixture
failure; it also reproduces against the frozen pre-change analyzer. No unrelated
fixture or production cache repair is included. The full suite passes.

## Ready for qualified listening

The first listening review uses **three clips**. The
[three-clip listening page](../../output/lead-role-review-three-2026-10-21/reviewer/review.html)
contains L001–L003 from the previously frozen shuffled order, with verified
audio hashes, preserved credits and blank references. No predictions or
presence labels determine this selection. Annotations record each clip's
melody/solo instrument and any role-change timestamps; Vocal remains a valid
lead identity. Shared lead, no clear lead,
uncertainty and unreviewed material must remain distinct. These three reused
excerpts are an initial sanity check, not an accuracy benchmark or a replacement
for broader validation. The initial clip-level labels are
**Vocal, Synthesizer, Synthesizer**, with normalized identities
[recorded separately](../../output/lead-role-review-three-2026-10-21/owner-labels.json).
These are clip-level judgments; no interval boundaries, role changes or
independent reviewer qualifications are inferred. The blank interval template
and original protocol remain intact. The amended reference for L003 is
**no clear lead**, with the original and amended records preserved.

[Seven additional clips](../../output/lead-role-review-seven-2026-10-21/reviewer/review.html)
now provide R01–R07. Selection takes the first unused clip in the frozen order
for each of seven source tags: Pop, Rock, Jazz, Classical, Folk, Hip-Hop and
Indian. Those tags can overlap and are metadata rather than listening truth;
the review page hides them and all predictions. All ten excerpts have distinct
audio hashes and artists. The seven audio hashes, durations, controls, links and
credits pass verification; their original templates remain blank. The seven
completed judgments include a shared Vocal / possible Accordion reference and
accept Electric piano as an alternative for the Piano judgment. The
[completed comparison](lead_role_diagnostic.md) preserves these distinctions.
Keep all ten as development diagnostics, without treating them as population accuracy,
interval ground truth or sufficient evidence to adopt a lead-role classifier.

The [local listening page](../../output/vocal-lead-validation-2026-10-21/reviewer/review.html)
contains all **295** retained, individually licensed excerpts in a fixed shuffled
order. It shows audio and review IDs, without predictions or presence labels.
Each source audio hash is verified. Audio links reuse cached files without
copying the recordings. [Credits and source notices](../../output/vocal-lead-validation-2026-10-21/reviewer/credits.md)
are retained alongside it; original metadata remains in the owner-side protocol.

Each reviewer should copy the blank [annotation sheet](../../output/vocal-lead-validation-2026-10-21/reviewer/annotations.csv)
and label independently before seeing predictions. Record the instrument carrying
the main melody or solo, using **Vocal** when the singer carries it. Split the
initial full-excerpt row at role changes. Preserve no lead, shared lead, uncertain
identity and unreviewed material as distinct outcomes; do not force accompaniment
or an ambiguous voice into a definite lead. Record unsupported/free-text source
identities rather than choosing only among model candidates. The sheet contains
no invented reference labels and no automatic accuracy score.

The next useful steps are:

1. The owner's ten clip-level judgments and one fixed role-prompt diagnostic
   are complete. Obtain qualified melody/solo interval labels and adjudicate disagreements for broader
   validation. The listening packet is ready; no external reviewer has been
   recruited or impersonated.
2. Freeze a scoring contract and source-grouped development/evaluation selection
   before inspecting a candidate's role results. Report coverage, unsupported
   identities, no-lead false selections, exact/coarse identity and changing leads
   separately. These previously inspected ten-second clips are diagnostic material,
   not an untouched full-song holdout.
3. The completed fixed role-conditioned CLAP comparison exposes candidate
   absence, ranking, shared-lead and abstention failures. Do not keep tuning this
   prompt on the same ten clips. Improve and independently validate role evidence;
   similarity scores are not calibrated role probabilities.
4. Apply a role method and section-specific lead display only after evidence
   establishes an overall benefit. Preserve other instrument rows and ordering.
   Do not copy a whole-track headline into every section. Add longer, independent
   mixed recordings for validation of role switches before broader claims.

The metadata audit finds 34 additional original-train clips from 32 unseen artists
under the existing admission conditions, and no remaining original-test clips
after excluding all 295 inspected artists/tracks. Their audio is not cached: the
large source archive is not retained. Reacquire the exact pinned archive and
verify its integrity before replaying acquisition.
No fresh audio, restricted research dataset, model download, training, paid
review, cloud operation or deployment is part of this work.

## Evidence

All detailed artifacts are local under ignored `output/`:

- [Frozen protocol, inputs and source hashes](../../output/vocal-lead-validation-2026-10-21/protocol.json)
- [All 29 before/after reports and exact model outputs](../../output/vocal-lead-validation-2026-10-21/presence.json)
- [Independent verification](../../output/vocal-lead-validation-2026-10-21/verification.json)
- [Actual worker verification](../../output/vocal-lead-validation-2026-10-21/worker-verification.json)
- [Python test log](../../output/vocal-lead-validation-2026-10-21/tests.log)
- [Listening-pack builder](../../output/vocal-lead-validation-2026-10-21/prepare.py),
  [paired runner](../../output/vocal-lead-validation-2026-10-21/run_presence.py),
  [verifier](../../output/vocal-lead-validation-2026-10-21/verify.py) and
  [actual upload check](../../output/vocal-lead-validation-2026-10-21/check_worker.py)

The source and media snapshots preserve this completed protocol. Builders refuse
to overwrite it; future collections need a new output directory and their own
frozen protocol. Current references remain the [lead-role investigation](lead_instrument_ties.md)
and [OpenMIC rights/provenance review](openmic_baseline.md#source-rights-and-integrity).
