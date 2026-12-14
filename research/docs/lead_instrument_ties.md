# Lead instrument ties — 2026-10-21

Subsequent owner approval: [lead-role platform integration](lead_role_integration.md)
adopts separate melody/solo estimates with cutoff 0.34 and strict absolute gap
below 0.02. This supersedes the interim decisions below; this investigation and
its archives remain historical evidence.

Latest owner update: [Vocal support and role-validation preparation](vocal_lead_validation.md)
adds **Vocal** as an instrument with family **Vocal**, replacing the earlier
vocal-exclusion policy. Vocal can participate in the existing headline; no
melody-role model or tie rule is adopted. The investigation below remains
historical evidence. Its original archives are not silently reinterpreted.

Owner decision, 2026-10-21: keep the current **Lead instrument** label pending
melody-role validation. The proposed interim label correction is not approved
and is not applied. This decision does not validate the existing score sum as a
melody/solo estimate or authorize a new tie rule.

The owner subsequently approved one explicit exception: [new entirely zero
recordings](exact_silence_instrument_proposal.md) show unavailable lead and
articulation headlines. Nonzero lead calculations, tie handling, other instrument
ordering and the melody-role validation requirement remain unchanged.

## Finding

The user-defined meaning of **Lead instrument** is the instrument carrying the
main melody or solo. The current page does not estimate that role. It sums each
instrument's displayed section scores, then shows the largest total; this score
is not duration-weighted. The [walkthrough](../../docs/project_walkthrough.md) already notes
that the existing summary does not identify a melody line or prove which player
is musically leading.

The historical report check found **2 exact headline ties across 295 completed
report executions**. All 295 had unique audio SHA-256 values, track IDs, artist
IDs and canonical report hashes across the five frozen archives. This is
descriptive of those archives, not an estimate for the current analyzer or user
uploads. The archived engines have two different source hashes. Their tie
counts were 0/100 for `be74ef…` and 2/195 for `1bbab8…`.

| Completed archive | Reports | Exact top ties |
| --- | ---: | ---: |
| Fusion repair pilot | 60 | 0 |
| Fusion repair follow-up | 40 | 0 |
| OpenMIC quality expansion | 75 | 1 |
| OpenMIC family validation, baseline reports | 60 | 0 |
| OpenMIC retained validation, baseline reports | 60 | 1 |
| **Total** | **295** | **2** |

The two ties are:

| Clip | Exact section-score totals | Current stable-order headline | Archived CLAP instrument-identity score |
| --- | --- | --- | --- |
| `107483_226560` | Synthesizer 0.501 = Theremin 0.501 | Synthesizer | Synthesizer 0.377; Theremin has no CLAP candidate score |
| `079744_92160` | Guzheng 1.046 = Koto 1.046 | Guzheng | Guzheng 0.443; Koto 0.441 |

CLAP's scores here are the existing max-pooled, rounded instrument-label
similarities. Its label set can distinguish Guzheng from Koto by instrument
identity, but it has no Theremin score in the first tie. Neither comparison says
which candidate carries the melody or solo. The two OpenMIC references contain
only sparse instrument-presence observations; neither has a role label that can
adjudicate the choice. The OpenMIC scoring limits are described in the
[baseline](openmic_baseline.md).

## Call sites and limits

In [index.html](../../index.html#L852), the headline aggregation uses
`instrumentName()`-normalized names and adds every score in
`d.sections[*].instruments`. It does not use `global_instruments`. It sorts by
descending total and takes the first row. Equality is exact: there is no epsilon.
The ECMAScript sort is stable, so an exact tie keeps the first encountered name
in the Map—section order, then row order. Other global and section instrument
order is unaffected by the headline calculation.

This is an instrument-presence signal. Current section lists are already filtered
by the report's existing display and global-membership rules. The separate
articulation path in [analyzer.py](../../analyzer.py#L846) uses
`instruments[:6]` from that list. A headline-only tie rule will not change that
first-six articulation behavior.

The pinned checkpoint is `laion/clap-htsat-unfused` at revision
`8fa0f1c6d0433df6e97c127f64b2a1d6c0dcda8a`. The app compares normalized audio
and text embeddings for instrument-description prompts. Hugging Face describes
CLAP as contrastive learning between audio and natural-language descriptions in
its [Transformers CLAP documentation](https://huggingface.co/docs/transformers/model_doc/clap).
It follows that a role-specific prompt might rank candidates, but that score
would still be a similarity estimate, not role truth; this is an inference from
the model objective and the lack of role annotations. OpenMIC supplies instrument
presence, while BabySlakh supplies source/stem and MIDI program identities.
Neither labels which source plays the main melody or solo. GuitarSet's comping
and solo labels describe one guitar performance, so they cannot adjudicate a
choice among instruments in a multi-instrument mix.

## Section-by-section display requirement

The owner also requests the lead instrument in each section's instrument
breakdown **if the melody/solo analysis works**. A validated implementation must
use each section's own melodic-role result, since the lead can change over time;
it must preserve the other instrument rows and their ordering. Repeating the
whole-track headline in every section would not meet this requirement. Whole-track
tie results alone also would not establish section-level role accuracy. This
conditional display is authorized, but no role model has passed evaluation yet
and no section lead field or badge is implemented by this diagnostic.

## Candidate benchmark and rights boundary

MedleyDB v1 is a closer semantic match than instrument-presence datasets: the
official documentation says **108 of the original 122 multitracks have melody
annotations**. Its Melody 1 annotation follows the predominant melodic line
from one source; Melody 2 records the predominant melodic stem over time in
`Stem_Intervals`; Melody 3 retains all melodic sources ranked by prominence.
Stem metadata supplies instrument labels. These annotations identify melodic
sources, though Melody 2 still selects one source at a time and none of these
labels guarantees a distinct solo role in every passage. [MedleyDB's annotation
documentation](https://medleydb.weebly.com/description.html) describes these
definitions and limits.

The dataset maintainers state that MedleyDB is for **non-commercial research
only** under CC BY-NC-SA 4.0. Full audio files are restricted on Zenodo and
require an access request; the maintainers also ask users not to republish the
dataset, in whole or part, without their consent. The catalog includes material
from several outside sources, so this review treats those terms as a
research-only path, not blanket clearance for commercial/product use or a
conclusion that every right needed for another intended use is covered. See the
[official licensing and download terms](https://medleydb.weebly.com/downloads.html)
and [restricted Zenodo record](https://zenodo.org/records/1649325). No request or
audio download was made.

A separate 2025 MedleyDB v1 lead-annotation release is available from its
[authors' repository](https://github.com/Sonata165/LeadInstrumentDetection),
with frame-level source labels. Its [paper](https://smcnus.comp.nus.edu.sg/archive/pdf/2025/2025_Lead_Instrument_Detection_from_Multitrack_Music_final.pdf)
defines lead as the instrument capturing attention through dominant auditory
presence. That is useful adjacent supervision, but it does not cleanly match the
user's main-melody/solo definition. The repository's MIT software license also
does not by itself resolve rights in the upstream MedleyDB recordings.

IRMAS is not role ground truth: its official [dataset description](https://www.upf.edu/web/mtg/irmas)
defines labels as predominant instrument(s) present (training examples target a
single predominant instrument), not which source carries the melody or solo.

Thus, an explicit melodic-source cohort does exist for a **non-commercial
research evaluation**, subject to the stated access and use terms. No role
annotations accompany the two historical OpenMIC tie cases, no audio was
accessed here, and no exact-tie subset or performance result has been
established. A commercial/product evaluation cohort is not established by
these sources.

## Recommendation

Do not auto-select a musical role from these two archived examples. The same
pinned CLAP could compare role-conditioned prompts for the **exact tied headline
candidates** without changing any instrument rows or ordering. The archived tie
cases have no role labels; MedleyDB offers a possible non-commercial research
evaluation cohort, but no exact-tie set or CLAP result has been evaluated on it.
A different model has the same validation gap and would add cost before there is
evidence it helps.

The smallest honest headline behavior, if an exact tie needs handling, is to
leave every nontied headline as it is and show `Unclear — tied: A · B` for exact
maximum ties in their existing order. That changes only the headline and avoids
claiming an unmeasured lead role. If a non-commercial research evaluation is in
scope, the next step is to obtain MedleyDB access and check whether any examples
match the exact headline-tie condition before comparing a fixed CLAP role-prompt
template. Any exact CLAP tie or unsupported candidate would remain unclear. No
model, prompt, threshold, training data or production selection change is
justified by this diagnostic alone.

The requested meaning is settled as main melody/solo. The owner subsequently
selected keeping the current label pending validation, rather than applying an
interim label correction. The `Unclear — tied: …` recommendation above remains
unapplied; no alternative tie rule is approved.

## Frozen evidence

The [comparison](../../output/lead-only-ties-2026-10-21/comparison.json) records each
report execution, source engine, audio/report hashes, headline result and exact
tie candidates. Its input report archives are hash-fixed in the
[protocol](../../output/lead-only-ties-2026-10-21/protocol.json). The independent
JavaScript verifier replays the frontend aggregation over all 295 reports and
checks accumulation, stable tie order, empty input and a one-ULP score difference
without a tolerance. The analyzer remained at SHA-256
`58e0e2047901f54bdc1b31b8d14d19374a1783e34f6a17cd8378e41d6da6eac9`.

| Artifact | SHA-256 |
| --- | --- |
| `comparison.json` | `ee4b7908743235b8c074d98372a80d253674229093742f4732ebb6e2a2a97345` |
| `protocol.json` | `29c4adba368be5a0751337f1f34330ad0b31ec1f8680660f98e34716523b196a` |
| `verification.json` | `c4043384c6f16cd620fd5df53fe0e0ac6df4f753f5c5fdc9d5e97e5af2667e1b` |
| `driver.py` | `26265d02f6aa2d02d99e4b1fd9bb55094c8f07f66afec819eb7a5e6437500dd0` |
| `verify.cjs` | `1c76a116122f75d8cfaba0add4bfe7ec318e4bc6a7b30fb7af59180f99a748b8` |

No CLAP inference or new model download was run. This check does not validate
role prompts, overall lead accuracy, the current live tie rate, or articulation's
separate first-six evidence rule.
