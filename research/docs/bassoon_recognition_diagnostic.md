# Bassoon recognition trace and description experiment

Status: 2026-10-21. The [TinySOL baseline](tinysol_baseline.md) omits Bassoon
from all 15 selected Bassoon reports. Actual local reanalysis reproduces all 15
misses with the unchanged pinned models. This is an isolated-note diagnostic,
not evidence that all three models have a Bassoon category or fail identically.

## Where the target disappears

The capture preserves complete reports and exact score/coverage returns for all
22 global/section fusion calls. Independent replay reproduces those calls and
the final displayed global instrument rows; comparison against the original
baseline ignores only row ordering within tied scores.

| Boundary | Observed result on 15 Bassoon recordings |
| --- | --- |
| Existing vocabulary | Bassoon is allowed and has a CLAP prompt. Neither AudioSet tagger has an exact Bassoon category. |
| CLAP native ranking | Bassoon ranks 4th–23rd; its rounded cosine trails the best description by 0.060–0.224. |
| CLAP coverage | Zero in every clip: no window puts Bassoon within the existing 0.05 margin of its best description. |
| Fusion | All 15 target rows are rejected by the existing coverage requirement. |
| Final displayed reports | Bassoon appears in 0/15; this is an actual report omission, not merely an internal candidate difference. |

CLAP's top description is conga in 11 clips, saxophone in two, tabla in one and
kora in one. These ranks and uncalibrated similarities do not establish a
percussion false-positive rate or explain the model's learned representation.

A causal probe changes **only Bassoon's returned coverage to 1.0**, replaying
the unchanged fusion code with all actual source scores. All 15 target rows then
enter fusion; 11 reach the existing 0.20 display cutoff. Four remain below it
(0.156, 0.169, 0.178 and 0.199). Thus coverage is the immediate rejection point;
rank-tier scoring can also prevent display. This probe invents coverage solely
to isolate the rejection. It is not a proposed fix or evidence for lowering a
threshold: no negative observations were evaluated.

## One description change, rejected

Before candidate inference, the runner declares one substitution:

```diff
- a recording of a bassoon
+ a recording of a bassoon playing music
```

Only that text-embedding column changes. The canonical name, full vocabulary,
other text embeddings, pinned weights, audio windows, AudioSet returns, fusion
rules and display cutoff stay fixed. Baseline/candidate use the same actual
audio embeddings. The production text cache remains byte-identical.

| Diagnostic | Baseline | Candidate |
| --- | ---: | ---: |
| Positive Bassoon coverage | 0/15 | 0/15 |
| Bassoon in final global instrument list | 0/15 | 0/15 |

The target's rounded cosine increases in five clips, without recovering any
detection. The candidate is rejected. Relative increase from a zero baseline is
**undefined**, not 0% or an infinite gain. Independent verification replays all
30 CLAP outputs from preserved audio/text embeddings and all 15 candidate fusion
outputs. The target never enters candidate fusion, so no subsequent report
filter can recover it; a complete candidate articulation/report run is unnecessary
for rejecting this failed recognition change.

All clips were already inspected. There are no negative labels, fresh validation,
mixture results or overall accuracy claims here. This rules out this wording,
not all prompt refinement or a model replacement. Any promising successor needs
a separately frozen evaluation on other licensed clips and mixed recordings,
including false positives, before adoption. No production change is supported
by these results; the broader quality goal remains active.

## Reproducible evidence

The local capture/evaluation drivers and verifiers embed their sources in the
owner-only ignored JSON artifacts. They refuse overwrite and verify audio,
baseline and engine hashes. Existing TinySOL attribution and rights evidence
remain in the linked baseline and manifest; this run adds no audio or license.

| Artifact in `output/` | SHA-256 |
| --- | --- |
| `tinysol-bassoon-trace-2026-10-21.json` | `126b24b067c09343ff1ad54a8ee6b1a9a7e0c6d8483300f70bfd11389ba06f22` |
| `tinysol-bassoon-trace-verification-2026-10-21.json` | `dcba1488f5894658238dee994b743c1b02efbdbc8eef39925893e7acb57fcf40` |
| `tinysol-bassoon-description-2026-10-21.json` | `b69881dce16e21480db5eb37969213214ac68ddacef54b9786708024f974f46a` |
| `tinysol-bassoon-description-verification-2026-10-21.json` | `5bac8aba13e499b9db7a8abb43de627a6231b86c4ef40772b997d89b6de648fa` |

Drivers: `output/trace_tinysol_bassoon.py`,
`output/verify_tinysol_bassoon_trace.py`,
`output/evaluate_bassoon_description.py` and
`output/verify_bassoon_description.py`. All four execute successfully with
`HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv/bin/python <driver>`.
Use new output names for another collection. No application/frontend test suite,
deployment, training or cloud compute ran for this diagnostic-only change.
Production engine SHA-256 remains
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.

## Sound-description follow-up: positive gains fail the controls

Three further descriptions are declared before text inference, reusing the
preserved audio embeddings for all 15 inspected Bassoon clips. Each replaces
only the original Bassoon column and preserves its canonical identity:

| Variant | Description after `a recording of ` | Target displayed |
| --- | --- | ---: |
| Baseline | `a bassoon` | 0/15 |
| Mechanism | `a bassoon, a low pitched double reed woodwind instrument` | **15/15** |
| Sustained | `a bassoon playing sustained musical notes` | 13/15 |
| Resonance | `a bassoon with a deep resonant tone` | 13/15 |

Yamaha's [description of the reed mechanism](https://www.yamaha.com/en/musical_instrument_guide/bassoon/mechanism/mechanism003.html)
and [instrument overview](https://www.yamaha.com/en/musical_instrument_guide/bassoon/)
inform the mechanism and resonance wording. Sustained-note wording reflects the
diagnostic's content. These descriptions are experimental queries, not claims
that every Bassoon note is low or sustained, or that these sources validate CLAP.
The independent screen verifier reconstructs all **60 target cosines and coverage
values** from the captured audio/text embeddings using a separate CPU reduction.

The frozen selection rule chooses maximum target-display count, baseline winning
ties. It selects **Mechanism before control inference**. The control run then
uses all 216 original TinySOL clips: the 15 inspected Bassoon clips and 201 clips
with other source identities. Both variants traverse actual `analyzer.analyze`,
including section articulation and final family/display projections. Exact model
window results are shared between variants to avoid duplicate audio inference.
Neither the threshold nor a corpus admission/scoring rule changes. These are
inspected controls, not fresh validation.

| Existing supported-target display measure | Baseline | Mechanism |
| --- | ---: | ---: |
| Bassoon | 0/15 | 15/15 |
| Alto Saxophone | 11/15 | 6/15 |
| Accordion | 15/19 | 13/19 |
| Oboe | 4/15 | 0/15 |
| Other eight supported identities | 95/122 | 95/122 |
| All supported identities | **125/186** | **129/186** |

The net gain is four detections, **3.2% relative** (`(129−125)/125×100`), or
2.15 percentage points. Fifteen detections are gained and eleven existing ones
are lost. Bassoon's zero baseline still has no defined relative increase.
Tuba/Viola remain the same 30 unsupported cases and are not counted as misses.

Bassoon additionally appears in **112/201 other-instrument clips**, versus
14/201 under baseline. This is a descriptive count, not a newly scored
false-positive rate: the original protocol does not derive exhaustive absence
annotations from these identity labels. Total displayed rows actually fall
920→817, so the problem is not simply a longer output list. The query alters
competition between CLAP descriptions, coverage and fusion tiers; unchanged
non-Bassoon raw cosines do not guarantee unchanged final instrument lists.

**Disposition: reject Mechanism.** Positive-target gains alone fail to show
overall benefit: net supported-target improvement is below the owner's greater-
than-5% relative threshold and three source categories regress. Do not select one
of the other variants retrospectively using these control outcomes or call a
subsequent fit fresh validation. No additional fresh recordings were processed
after the selected candidate failed these controls. This result does not exhaust
model improvements or prove whole-platform convergence.

Independent verification replays **650 baseline/candidate fusion calls**, checks
all **432 complete reports'** global/family projections and **418 section
projections**, and independently recomputes every group/count. It confirms exact
AudioSet returns, unchanged other-instrument raw CLAP cosines and unchanged
articulation numeric metrics. **44 section articulation descriptions change**;
they are preserved, without claiming accuracy for either description. The
collector also checks unchanged key/tempo/chord/dynamics and other non-instrument
report fields. Production engine and text cache remain byte-identical.

Additional owner-only artifacts in ignored `output/`:

| Artifact | SHA-256 |
| --- | --- |
| `tinysol-bassoon-sound-descriptions-2026-10-21.json` | `823e62b3a392a5138d3a2da32fe3a809eaa4736c6bb86c0aee0441ad347cda59` |
| `tinysol-bassoon-sound-screen-verification-2026-10-21.json` | `ea2051cc179d55ca4056910e3fede7347ff337992e19335ff9e4491aa4fe8c68` |
| `tinysol-bassoon-description-controls-2026-10-21.json` | `2721a9291991ccd72b1a9cae23ce9d617fbf1f379aa7de212abbf7fe910c81ae` |
| `tinysol-bassoon-description-controls-verification-2026-10-21.json` | `eedff65a6038aca97f9a7f89f93a62baeb2f73c0cc0047b925d26ec2886c625c` |

Drivers are `output/screen_bassoon_sound_descriptions.py`,
`output/verify_bassoon_sound_screen.py`,
`output/evaluate_bassoon_description_controls.py` and
`output/verify_bassoon_description_controls.py`. All execute successfully offline.
Artifacts embed their complete sources, declarations, per-case inputs and
outputs. No dependency, checkpoint, training, deployment or paid compute is added.


## Retained-query successor

A subsequent [family-description refinement](clap_family_descriptions.md) keeps
all original queries and adds metadata-derived descriptions. It passes mixed-clip
controls, separate frozen validation and actual production-encoding replay, and
is adopted locally. The rejections and unchanged-engine statements above describe
the earlier experiments; they are not the disposition of this successor.
