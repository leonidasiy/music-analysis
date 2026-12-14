# CLAP prompt diagnostic — 2026-10-20

Follow-up: a [full-production comparison on 40 fresh recordings](quality_followup.md)
found two additional observed misses and lower combined AP. The template was
rejected for production. The restricted ranking results below remain historical.

A fixed wording change improved this small instrument-ranking diagnostic:
`the sound of {instrument} playing in music` increased evaluation macro average
precision (AP) from **0.8722 to 0.9222** across the **same 15 classes**, 30 recordings
and 68 scored sample/class pairs. **Production prompts remain unchanged.** This
is evidence for a larger, controlled prompt/fusion experiment, not general
instrument accuracy, calibrated confidence or a validated production replacement.

## Protocol fixed before predictions

The [CLAP documentation](https://huggingface.co/docs/transformers/model_doc/clap)
describes audio/text embeddings, making instrument-description wording a relevant
experiment. We reused the exact pinned `laion/clap-htsat-unfused` checkpoint,
processor, windowing and cosine similarity, without training or changing weights.
Nineteen canonical instrument names already supported by the baseline CLAP queries
map to 16 of OpenMIC's 19 scored nonvoice classes. No new synonyms/classes were
added. Cymbals, organ and trombone remain unsupported in this comparison.

These three templates were declared before inference and before examining
experimental evaluation results:

| ID | Template |
| --- | --- |
| featuring | `a music recording featuring {instrument}` |
| playing | `the sound of {instrument} playing in music` |
| audible | `a recording with audible {instrument}` |

The unchanged baseline also competed. Highest development macro AP wins, with
baseline winning exact ties and declaration order breaking ties among variants.
The selected template and timestamp were saved **before evaluation inference or
scoring**. Only the selected new template was evaluated; we did not choose the
best evaluation wording after seeing its results.

Data are the same 60 fixed, rights-evidenced CC BY 4.0 OpenMIC recordings as the
[instrument manifest](../benchmarks/openmic-pilot.json), with 30 development and
30 evaluation recordings and artists separated between splits. Original
partitions, metadata, attribution, licenses, source evidence, audio hashes and
annotation strings are retained in that manifest and the experiment archive.
Credit: Eric J. Humphrey, Simon Durand and Brian McFee, *OpenMIC-2018: An Open
Dataset for Multiple Instrument Recognition*, ISMIR 2018; dataset Spotify AB and
MARL at NYU, [original release](https://zenodo.org/records/1432913),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Audio is unmodified;
our query/mapping/scoring is derived. No endorsement is implied. The grant does
not warrant all third-party rights; retain supplied notices when sharing.

We reused `benchmark_instruments.summarize` and its mapping: only observed,
unanimous relevance 0/1 labels are scored; unknown labels, disputed annotations,
duplicate sample/class groups and voice are excluded. Missing vocabulary is
unsupported, not a fabricated zero. Both baseline and variants round cosine to
three decimals, max-pool matching aliases and use AP with tied-score thresholds.
Full unrounded variant cosines are also archived. Comparisons use identical
supported class/sample pairs. No display threshold or calibrated probability is
involved.

## Results and denominators

| Development candidate | Macro AP | AP classes | Scored pairs | Recordings |
| --- | ---: | ---: | ---: | ---: |
| Existing baseline | 0.8321 | 16 | 94 | 30 |
| featuring | 0.8300 | 16 | 94 | 30 |
| **playing — selected** | **0.9583** | **16** | **94** | **30** |
| audible | 0.8196 | 16 | 94 | 30 |

The 94 development pairs contain 41 positive and 53 negative observations.
Evaluation has 68 pairs across 15 classes: 23 positive and 45 negative.
Synthesizer has only one positive and no negative evaluation observation, so its
AP is undefined and excluded for **both** methods. The other three vocabulary
classes remain unsupported in both splits. Across all 19 declared nonvoice
classes, 18/15 unanimous development/evaluation observations are unsupported;
4/11 disputed observations and 2/1 duplicate sample/class groups are excluded.
These categories explain missing evidence rather than inventing negative labels.

| Evaluation class | Positive / negative | Baseline AP | Selected AP |
| --- | ---: | ---: | ---: |
| Accordion | 2 / 2 | 0.7500 | 0.8333 |
| Banjo | 1 / 2 | 0.3333 | 0.5000 |
| Bass | 1 / 3 | 0.5000 | 1.0000 |
| Mandolin | 1 / 4 | 0.5000 | 0.5000 |
| Other 11 evaluated classes | 18 / 34 | 1.0000 each | 1.0000 each |
| **Macro across 15 classes** | **23 / 45** | **0.8722** | **0.9222** |

The improvement comes from three classes with very few positive examples. Several
classes have a single positive. AP can therefore change sharply when one item
moves rank; no statistical significance or population accuracy is claimed.
The selection deliberately balances observed labels rather than representing
real-user prevalence. Absence from pretrained training data is unverified.

## Reproduction and checks

After preparing the licensed pilot and completing its baseline:

```sh
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmarks/evaluate_clap_prompts.py \
  --output output/clap-prompts-repeat.json
HF_HUB_OFFLINE=1 .venv/bin/python -m unittest discover -s tests -p test_clap_prompts.py
```

The runner refuses an incomplete/failed baseline, changed mapping/model assets,
audio checksum changes, different class support or an existing output path.
It saves template declarations, selection policy, development selection timestamp,
full predictions, manifest/provenance, package identities and source hashes.
Text is encoded once; local audio is encoded once per case and reused across
candidate texts. It never calls the production text-embedding cache helper.

The actual run completed all 60 recordings, preserved the production text-cache
SHA-256, and verified installed package versions match the baseline. Artifact:
`output/clap-prompts-2026-10-20.json` (887,985 bytes, owner-only 0600), SHA-256
`784b3f6779271c15dc475e3fa16a77240d972b6ccc23b5357ba1504af76ae287`.
Five focused tests passed: template declarations, baseline/tie selection,
existing-name support, identical sparse masks without mutating baseline data,
and rejection of missing predictions/changed class support.

The restricted query set cannot establish performance on the full world-instrument
vocabulary, subtype distinctions or production fusion/display decisions. Changing
all production descriptions also changes CLAP's relative score transformation;
that behavior was not validated here. No production prompt, model, audio license,
or cloud resource changed. Independent listening review and broader
licensed evaluation remain necessary before adopting a public quality claim.
