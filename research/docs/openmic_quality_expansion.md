# Additional instrument baseline: 75 recordings

Status: 2026-10-21. All **75/75 real local analyses** completed with the unchanged
analyzer and three existing pinned models. Complete reports, source scores,
metadata and sparse observations are archived. This expands the inspected
instrument corpus from 100 to 175 recordings; it introduces no model, prompt,
threshold, musical-standard or application change.

## Frozen selection and rights

The [manifest](../benchmarks/openmic-quality-expansion.json) excludes all earlier
100 recording IDs, audio hashes, source tracks and artists. It selects all **15
remaining eligible original-test artists**, then **60 original-train artists**
using the existing greedy coverage rule and SHA-256 identity tie-break. All 75
artists are distinct and both groups are artist-disjoint. Original test/train
partitions remain evaluation/development respectively. The selection, engine,
scoring and model identities are frozen before any prediction. These are
coverage-oriented convenience samples, not estimates of user-upload prevalence.

The existing [OpenMIC v1.0.0 rights and integrity evidence](openmic_baseline.md#source-rights-and-integrity)
applies: dataset authors Eric J. Humphrey, Simon Durand and Brian McFee;
dataset Spotify AB and MARL at NYU; [original release](https://zenodo.org/records/1432913),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Every new recording's
individual metadata license URL is also CC BY 4.0. Full artist, track, copyright,
source and license metadata are retained. Source audio is unmodified; selection,
class projection and scores are derived diagnostics. Preserve supplied credits
and notices when sharing; no endorsement or blanket clearance of third-party
rights, customer uploads or commercial model release is implied.

The previously verified 2.623 GB source archive's SHA-256, source metadata and
label CSV hashes, original partitions, selected publisher audio MD5 and member
SHA-256 all pass. Existing extraction and admission helpers are reused. The five
selection/fresh-admission/sparse-label tests pass. Audio and predictions remain
local under ignored `output/`; models load in offline mode. No cloud work runs.

## Results and the evaluation gap

Scoring preserves unanimous nonduplicate observed relevance 0/1 only. Missing,
fractional and duplicate labels are not converted to negatives; voice remains
unscored. Source vocabulary support, class projection and tied-score AP are
unchanged. The displayed metric uses actual final report rows.

| Group | Recordings | Scored pairs | Positive / negative | TP / FP / FN / TN | Disputed excluded |
| --- | ---: | ---: | --- | --- | ---: |
| Development | 60 | 154 | 52 / 102 | 44 / 8 / 8 / 94 | 23 |
| Evaluation | 15 | **2** | 1 / 1 | 1 / 0 / 0 / 1 | 23 |

No duplicate groups occur in these nonvoice observations. Evaluation's two scored
pairs are one absent accordion and one present violin on separate recordings.
No evaluation class has both labels, so **AP is undefined for every model**.
Do not present the two correct decisions as public accuracy, reliability evidence
or convergence. The remaining eligible test material cannot validate another
instrument refinement under the unchanged scoring contract. Fractional-label
scoring has not been introduced to manufacture a larger evaluation denominator.

| Ranking | Development shared-class macro AP |
| --- | ---: |
| BEATs | 0.937500 |
| EfficientAT | 0.906250 |
| CLAP | 0.839762 |
| Combined | 0.913542 |

These compare the same **16 classes**. On all 19 AudioSet-supported classes,
BEATs/EfficientAT/combined macro AP is 0.947368/0.921053/0.927193 respectively;
CLAP supports only 16. Neither comparison authorizes dropping a model. The
eight displayed false positives involve accordion, bass, clarinet and mandolin;
the eight misses involve clarinet, cymbals, drums, flute, trombone and trumpet.
Per-case disagreements and all per-class counts remain in the verification
archive for targeted follow-up. Broad labels do not validate fine taxonomy,
world instruments, section audibility or playing-technique descriptions.

This is a new baseline, not a before/after improvement experiment. Comparing its
rate with the earlier cohorts would confound recording selection with algorithm
changes. All 75 recordings are now inspected. Further acceptance work needs an
additional rights-evidenced, sufficiently annotated evaluation cohort; the old
100 and new 75 cannot be advertised as untouched validation for later tuning.
Pretraining overlap and composition independence remain unverified.

## Verification and reproduction

The independent verifier reconstructs sparse counts, exclusions, model support,
per-class tied-score AP, macro/shared AP and class denominators without the
benchmark's scoring helpers. All five outputs on every class in both groups
agree. It checks all 75 full reports against their saved displayed diagnostics,
family projections and the 95 section lists' global membership/cutoff contract.
Original source, input, audio, metadata, manifest and model identities also pass.
The engine source and complete verifier are archived with the results.

Reproduce using existing prepared/pinned model assets and a new output filename:

```sh
.venv/bin/python research/benchmarks/prepare_openmic.py --manifest research/benchmarks/openmic-quality-expansion.json
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 .venv/bin/python research/benchmark_instruments.py \
  --manifest research/benchmarks/openmic-quality-expansion.json --output output/openmic-quality-expansion-repeat.json
```

The selection driver is `output/prepare_openmic_quality_expansion.py`; independent
verification is `output/verify_openmic_quality_expansion.py`. Frozen manifest and
owner-only result artifacts:

| Artifact | SHA-256 |
| --- | --- |
| `research/benchmarks/openmic-quality-expansion.json` | `22c61c79f3270dbcfe0a7508515c35267cd5937aa03dabb57e59819e9f4015fd` |
| `output/openmic-quality-expansion-protocol-2026-10-21.json` | `a40bca8eda2193f4b0559910a22c54206405e6531b30d4ed639621d2825ea266` |
| `output/openmic-quality-expansion-baseline-2026-10-21.json` | `9513841b309fdbc2b308d71c2ce7e86821d0ed13c5912132ddb225206851fa2b` |
| `output/openmic-quality-expansion-verification-2026-10-21.json` | `4db1e31d424ed96d25b2a6f4e2a84b2df03710f94b5149005c57842627a1787d` |

The public manifest contains only source evidence and public artist/recording
metadata; audio and complete predictions are owner-only local artifacts. Engine
SHA-256 remains `1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.
No frontend/app tests, deployment, hosted reliability or paid compute checks are
needed for this data-only expansion. Release clearance and the wider quality goal
remain open.
