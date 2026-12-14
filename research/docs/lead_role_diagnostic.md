# Ten owner-reviewed lead-role clips — 2026-10-21

The local comparison completes all ten recordings. With the owner's accepted
piano/electric-piano equivalence, the existing headline matches **2/7** clear
single-lead judgments and one fixed role-conditioned CLAP candidate matches
**3/7**. The owner corrects L003 to **no clear lead**; L003 and R01 stay outside
that denominator. R07 stays a shared lead with confirmed Vocal and **possible**
Accordion. No uncertain identity or interval annotation is invented.

The owner's multiple-lead and abstention rules are implemented and checked in
the local diagnostic. They are **not applied to the production analyzer or UI**:
the candidate still misses lead identities, overselects accompaniment and does
not reliably identify unclear passages. These ten reused development examples
do not establish general accuracy or justify section-level adoption.

## Settled owner decisions

- Vocal remains its own instrument and family. Lead evidence must be distinct
  from evidence that an instrument is present, loud or persistent.
- Select at most three leads. Each additional score must be **strictly less than
  0.05 score points** below the highest score, comparing each directly to the top.
  This is an absolute gap, not a relative 5% rule or a chain of adjacent gaps.
- A lead must also meet an absolute lead-evidence cutoff. If all scores are below
  it, display **`-`**. Equality with the cutoff remains eligible. Do not rescale
  weak scores, normalize the strongest candidate to one, or boost a score because
  an instrument persists through a section.
- The current diagnostic uses raw CLAP cosine similarities. These are **not
  calibrated probabilities**. Presence scores, their relative logistic transform
  and window coverage do not enter the new role decision.

The cutoff is permitted to be adjusted, but no production value is selected by
this diagnostic. The owner subsequently asks to lower it so appropriate leads
can pass: the [expanded diagnostic](lead_role_expanded.md) fixes a provisional
**0.34** cutoff, retaining every previously gap-eligible reference candidate
in the reviewed sections. This is a development setting, not a calibrated
probability or a production adoption. Other instrument rows and their ordering
remain unchanged.

## Clip-level comparison

The candidate uses the existing pinned CLAP checkpoint and exactly one prompt
per detected section instrument: `The main melody or solo in this music is
performed by {source}.` Vocal uses `a singer`, Choir uses `a choir`, and other
sources use `the {instrument name}`. Scores are maximum raw cosine similarity
across the existing audio windows. No reference identity is added to a candidate
set, and no prompt sweep, probability normalization or Vocal priority is used.

| Clip | Owner reference | Existing headline | Single role candidate |
| --- | --- | --- | --- |
| L001 | Vocal | Oud | Vocal |
| L002 | Synthesizer | Drum machine | Drum machine |
| L003 | No clear lead, corrected | Synthesizer | Synthesizer |
| R01 | No clear lead | Drum | Synthesizer |
| R02 | Vocal | Synthesizer | Sampler |
| R03 | Saxophone | Saxophone | Saxophone |
| R04 | Piano; Electric piano accepted | Piano | Electric piano |
| R05 | Vocal | Koto | Acoustic guitar |
| R06 | Vocal | Trombone | French horn |
| R07 | Shared: Vocal and possibly Accordion | Tabla | Vocal |

Without the owner's later electric-piano acceptance, literal exact-name counts
are 2/7 for both methods. The 3/7 result incorporates that explicit acceptance;
it does not assert that the piano's physical subtype was independently verified.
The original labels, inference protocol and raw results remain intact. Separate
amendment records preserve the L003 correction and R04 acceptance after the
initial collection. This is amended development evidence, not a preregistered
holdout result. No interval boundaries or reviewer qualifications are inferred.

The whole-clip multiple-candidate sets include an accepted identity in **5/7**
clear single-lead examples before abstention. That is reference inclusion, **not
accuracy**: adding candidates also adds unvalidated instruments. R02's Vocal is
absent from the displayed section candidates, so a role reranker cannot recover
it. R05 and R06 contain Vocal but rank another instrument higher. These are
different presence and role-ranking failures.

## Section-specific rule check

The follow-up analyzes **all 13 detected sections using their own audio slices**
and their own displayed candidates. It does not copy the whole-clip result into
shorter sections. No full-clip reuse condition matches exactly in this collection;
all 13 sections receive their own role inference. The owner supplied clip-level
judgments, so these outputs have no independently timed reference accuracy.

The strict 0.05 gap gives the following experimental sets before a cutoff:

| Clip | Section, seconds | Experimental leads |
| --- | --- | --- |
| L001 | 0–10 | Vocal, Acoustic guitar |
| L002 | 0–6.6 | Drum machine |
| L002 | 6.6–10 | Sampler, Drum machine |
| L003 | 0–10 | Synthesizer, Sampler |
| R01 | 0–10 | Synthesizer |
| R02 | 0–10 | Sampler, Synthesizer |
| R03 | 0–6.5 | Saxophone |
| R03 | 6.5–10 | Saxophone |
| R04 | 0–10 | Electric piano, Piano |
| R05 | 0–4.1 | Acoustic guitar, Vocal, Guitar |
| R05 | 4.1–10 | Acoustic guitar, Guitar, Vocal |
| R06 | 0–10 | French horn, Trumpet, Vocal |
| R07 | 0–10 | Vocal, Banjo, Tabla |

The R07 set does not recover the possible Accordion, which is absent from the
candidate list. Closely ranked instruments therefore do not establish shared
melodic roles. Piano and Electric piano can also be competing descriptions of
one source; selecting both does not prove two physical leads.

## Abstention feasibility

The raw-score cutoff implementation passes checks for weak scores remaining
weak despite high presence/coverage, strict gap equality, cutoff equality,
comparison with the top rather than a neighbor, empty candidates and the
three-lead limit. It never normalizes the scores or uses instrument persistence.

An exploratory check covers **84** observed score boundaries and their next
representable values. There is a direct obstacle to a useful universal cutoff:
R01's unclear clip has a top role similarity of **0.526052**, while the best
accepted R04 piano similarity is **0.456268**. A threshold high enough to reject
R01 necessarily rejects that correct piano prediction. Lowering the cutoff to
retain the piano leaves R01 selected. Threshold tuning cannot repair the missing
Vocal candidate or establish that close competitors are shared leads.

No cutoff is fitted or applied to production by this original probe. The later
owner-selected priority of retaining appropriate leads is implemented with the
provisional 0.34 setting in the expanded diagnostic, while preserving this probe.
Next work should improve and
independently validate role evidence and its ability to abstain, including
presence misses, source-identity alternatives, shared leads and unclear music.
Use independent recordings and timed references before calibrating confidence
or claiming section accuracy. Do not keep sweeping this prompt on these ten clips.

## Verification and evidence

The integrated ten-clip collection takes **19.69 seconds**; the section follow-up
takes **7.43 seconds**. Both finish within their fixed 180-second case-boundary
budgets. These are local diagnostic runtimes, not measured production speedups.
The existing frontend harness renders all ten real reports and agrees exactly
with the recorded headline aggregation, including L003's stable Synthesizer /
Theremin tie. Independent checks verify all 13 section memberships, prompts and
score-gap decisions. No production code changes, model downloads, training,
cloud operations or deployment run; no application-suite rerun is needed for
these diagnostic and documentation changes.

Detailed artifacts live under ignored `output/`:

- [Original inference protocol](../../output/lead-role-diagnostic-ten-2026-10-21/protocol.json)
  and [complete reports, source diagnostics and role scores](../../output/lead-role-diagnostic-ten-2026-10-21/results.json)
- [Original owner labels](../../output/lead-role-review-three-2026-10-21/owner-labels.json),
  [L003 correction](../../output/lead-role-review-three-2026-10-21/owner-labels-amendment-01.json),
  [seven additional labels](../../output/lead-role-review-seven-2026-10-21/owner-labels.json)
  and [R04 acceptance](../../output/lead-role-review-seven-2026-10-21/owner-labels-amendment-01.json)
- [Actual frontend verification](../../output/lead-role-diagnostic-ten-2026-10-21/verification.json)
- [Section protocol](../../output/lead-role-diagnostic-ten-2026-10-21/section-protocol.json),
  [section scores](../../output/lead-role-diagnostic-ten-2026-10-21/section-results.json)
  and [independent follow-up verification](../../output/lead-role-diagnostic-ten-2026-10-21/followup-verification.json)
- [Abstention implementation and self-checks](../../output/lead-role-diagnostic-ten-2026-10-21/threshold_probe.py)
  and [all threshold diagnostics](../../output/lead-role-diagnostic-ten-2026-10-21/threshold-probe.json)

The original [Vocal presence check](vocal_lead_validation.md) remains separate
from this first musical-role diagnostic.
