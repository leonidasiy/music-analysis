# Music-focused CLAP checkpoint — local comparison

The music-focused checkpoint is **rejected as a drop-in replacement** for the
current instrument model. It increases observed false positives and misses, and
reduces raw CLAP and combined ranking performance in every inspected cohort.
Production models, prompts, fusion rules and evaluation standards remain unchanged.
This experiment ran locally on 2026-10-20 without training, new dependencies,
deployment or paid compute.

## Candidate and rights evidence

LAION's [model card](https://huggingface.co/laion/larger_clap_music) describes
`laion/larger_clap_music` as music-focused and declares Apache-2.0. We tested the
publisher's Transformers artifact at revision
`a0b4534a14f58e20944452dff00a22a06ce629d1`. Its 776,444,665-byte
`pytorch_model.bin` matches the publisher's LFS SHA-256:
`5c289311f4a030d768af7ffbfdecd01b008aa64824211899a4e59f4f9d154fd1`.
The downloaded card, repository response, revision URLs, all file hashes and
processor/tokenizer/configuration files are preserved with the experiment.

The full 193,913,882-parameter model loads through our installed Transformers
dependency with no missing, unexpected, mismatched or error keys. No upstream
training package, conversion, NumPy downgrade or application dependency was added.
The candidate and current processors produce identical tokens and attention masks
for all 71 production prompts, and have identical audio-feature configuration.
We nevertheless use the candidate's own official processor. Both text and audio
features are normalized and passed through the existing scoring path.

A declared model license is separate from rights to recordings. The
[upstream project](https://github.com/LAION-AI/CLAP#dataset-format) explicitly
discusses copyright restrictions on training material. We have not established
training-set exclusion of these evaluation recordings, traced every training
right, or completed release notice packaging. The converted publisher artifact's
declared license is not interchangeable with metadata for a different upstream
checkpoint. This diagnostic does not close the separate
[commercial release questions](../../docs/commercial_licenses.md).

## Fixed comparison

The candidate and protocol were fixed before inference. We reused all **100
previously inspected** recordings from the [pilot](../benchmarks/openmic-pilot.json)
and [follow-up](../benchmarks/openmic-fusion.json), retaining their separate cohort
summaries. The saved current-model baselines are the post-tail, post-fusion reports
from the [matched regression comparison](instrument_fusion_repair.md).

Each input has an individual CC BY 4.0 recording grant, retained artist/title,
source/copyright/license metadata and verified audio hash. No new audio was
admitted. Attribution: Eric J. Humphrey, Simon Durand and Brian McFee,
*OpenMIC-2018: An Open Dataset for Multiple Instrument Recognition*, ISMIR 2018;
dataset Spotify AB and MARL at NYU,
[original release](https://zenodo.org/records/1432913),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Audio is unmodified; our checkpoint comparison and scoring are derived. Retain
supplied notices when sharing; no endorsement or warranty of third-party rights
is implied. Complete original evidence remains in the two frozen manifests.

The candidate runs through `analyzer.analyze`, with only its CLAP loader and
in-memory text embeddings substituted. All 71 descriptions, windows, canonical
names, relative-score transform, coverage rules, fusion and display rules stay
fixed. Candidate reports identify the actual experimental checkpoint. The
production text cache is never used for candidate embeddings or overwritten.

Scoring reuses the existing 19-class projection: only explicit, nonduplicate,
unanimous relevance 0/1 observations are scored. Unknown, fractional/disputed,
duplicate groups and voice remain unscored. Unsupported source vocabulary is not
zero. Each ranking comparison uses identical supported pairs and AP classes.

## Results

| Cohort | Clips / scored observations | Current TP / FP / FN / TN | Music candidate TP / FP / FN / TN | Raw CLAP AP, current → candidate | Combined AP, current → candidate |
| --- | ---: | --- | --- | ---: | ---: |
| Pilot development | 30 / 112 | 43 / 4 / 5 / 60 | 44 / 10 / 4 / 54 | 0.8321 → 0.5730 | 0.9298 → 0.9118 |
| Pilot evaluation | 30 / 84 | 24 / 3 / 4 / 53 | 24 / 10 / 4 / 46 | 0.8722 → 0.5951 | 0.9688 → 0.9062 |
| Follow-up evaluation | 40 / 54 | 19 / 3 / 2 / 30 | 17 / 4 / 4 / 29 | 0.8646 → 0.7720 | 0.9375 → 0.8542 |

Across all 250 observed decisions, true positives are 86 → 85,
false positives 10 → 24, misses 11 → 12, and true negatives 143 → 129.
The independent comparison archive retains all 25 changed observed decisions
across 22 clips. Raw AP has 16/15/8 eligible classes by cohort; combined AP has
19/16/8. Do not average the cohort AP values as one accuracy figure.

All 100 reports also have unscored name changes: 1,149 additions and 166 removals,
counting each name within each recording. These are listening-review counts,
not verified false positives or improvements. OpenMIC's sparse annotations cannot
settle the world-instrument suggestions.

The candidate fails this fixed production configuration; this does not establish
that every music-focused model or possible calibration would fail. It provides
no reason to replace the current checkpoint, train this candidate, or consume
fresh evaluation recordings validating this configuration. General audience
accuracy and the owner's platform-wide improvement target remain unverified.

## Verification and preserved artifacts

All 100 full candidate reports completed. Before inference, checks matched every
baseline's manifest, input bytes, source hashes, package versions and model assets.
During inference, BEATs and EfficientAT scores, key/tempo estimates and candidates,
chords, meter and dynamics were exactly equal to their saved baselines. Both
production source hashes and text-cache bytes remained unchanged.

An independent assert-based analysis recomputed every cohort summary and changed
decision, checked class/pair denominators, and separately counted displayed
decisions directly from full reports and sparse references. It also verified
processor/token equality and artifact permissions. No application test suite was
rerun because no application code changed. Local timing is not a counterbalanced
latency experiment or a cloud-cost measurement.

Ignored, owner-only (0600) archives:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `output/clap-music-inspected-2026-10-20.json` | 23,732,262 | `4dcc987b76745895c0ae4c6a1e85f281a82cdfaf9564ba19a087f67f659a33d6` |
| `output/clap-music-comparison-2026-10-20.json` | 26,784 | `0b7052638b029a78ce2fd58feb5f509d64480712b66df8957a87c4b038464a2a` |

The prediction archive embeds its complete driver source, frozen protocol,
manifests, baseline identities, publisher repository metadata, candidate file
hashes/configuration, actual package versions and full predictions/diagnostics.
The comparison embeds its complete analysis source and effective model config.
The local drivers are `output/evaluate_clap_music.py` and
`output/summarize_clap_music.py`; candidate assets are under
`output/clap-music-discovery/`. Reproduction needs the matching source/model assets
and baseline archives described above. Preserve existing outputs and choose new
driver output paths when rerunning; no production model setting is changed.

Continue with concrete model-specific error analysis and licensed listening
references, then evaluate one justified change at a time. Fine-tuning remains
deferred until a persistent error pattern, suitable training rights and separate
evaluation data justify it. Changes to a section's purpose or standards require
the owner's approval first.
