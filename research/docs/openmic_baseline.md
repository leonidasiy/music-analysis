# First instrument diagnostic: OpenMIC, 60 recordings

The fixed local run completed **60/60** recordings using the pinned BEATs,
EfficientAT and CLAP assets, after correcting the AudioSet ID translation bug.
It establishes an inspectable instrument baseline, not audience-wide accuracy.
No weights, production prompts or detection thresholds were trained or tuned.
The instrument evidence does not establish the reliability of key/tempo, chords,
sections, meter or playing techniques.

## Source, rights and integrity

Source: [OpenMIC-2018 v1.0.0](https://zenodo.org/records/1432913),
[doi:10.5281/zenodo.1432913](https://doi.org/10.5281/zenodo.1432913).
Attribution: Eric J. Humphrey, Simon Durand and Brian McFee,
*OpenMIC-2018: An Open Dataset for Multiple Instrument Recognition*, ISMIR 2018;
dataset Spotify AB and MARL at NYU. The creator's dataset grant and actual included
license identify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Underlying recording terms are separate: each of the selected recordings also has
an individual CC BY 4.0 URL in the release metadata. Retain the supplied artist,
track, copyright, source and license information in the manifest when sharing.
Source OGGs are unmodified; class projection and scoring are derived diagnostics.
No creator endorsement is implied. The grant contains disclaimers and does not
warrant all third-party rights. This research does not clear customer uploads,
public samples or the application/model release obligations.

The complete 2,623,376,754-byte archive matches publisher MD5
`e4ccf187e2bb5ab2e115416e8aafe7f4`. Its SHA-256 and each selected member's SHA-256
are fixed in [the manifest](../benchmarks/openmic-pilot.json). A complete tar/gzip
stream was read, both original partitions and checksum files inspected, and each
selected OGG checked against the included publisher audio MD5. The extractor
verifies the full archive SHA-256 and selected member SHA-256 before use. Only the
selected audio is extracted. Media, source CSVs and full predictions stay in
ignored `output/`; anonymized annotator IDs are not included in the manifest.

The manifest embeds the release API response, creator README/errata, original
license, acknowledgement, class map and partition text with hashes. It retains
complete selected metadata and original aggregated-label strings, plus hashes
of the source CSV files. This supersedes the earlier prefix-only
[release inspection](openmic_release_inspection.md).

## Selection and scoring declared before predictions

The 60 ten-second recordings were fixed before inference: 30 from the original
train partition for development and 30 from the original test partition for
evaluation. Evaluation was selected first; development excluded those artists.
Each selected recording has a different artist ID and source track; all 60 audio
hashes differ. The deterministic greedy rule favors coverage of observed unanimous
class/label pairs, with a SHA-256 identity tie-break. It is a bounded diagnostic,
not a random sample of listeners' uploads. Known corrupted track IDs are excluded
using the creator README. Artist identity and byte hashes cannot rule out covers,
shared compositions or acoustically duplicated music. Pretrained training overlap
has not been established. Both splits are now inspected; future tuning needs
fresh validation.

The source has sparse labels. **Only explicitly observed relevance 0 or 1** is
used for binary metrics. Missing classes remain unknown; fractional crowd
relevance remains in the archive but is unscored. Source validation found **244
duplicate recording/class groups** (266 extra rows) in the full aggregated CSV.
Three such groups occur in this selection, including an accordion group with
both `1.0` and `0.98205`. All duplicate groups are retained and entirely excluded,
including agreeing duplicates; no row is silently selected or merged. This policy
was fixed after the admission check stopped and before any model ran.

Voice is unscored under the owner's existing product policy. The mapping covers
19 OpenMIC instrument classes using named AudioSet/CLAP aliases and maximum member
scores. Guitar excludes bass guitar; violin/fiddle is one class. These are broad
class projections, not validation of every fine instrument or world instrument.
The exact mapping is archived; broad bass, piano, drums and mallet group boundaries
remain potential confounds requiring listening/source-taxonomy review.

Dense source scores and the combined pre-display ranking receive non-interpolated
average precision (AP), grouping ties at one threshold. Classes require both a
positive and a negative observation; one-sided classes are not given a misleading
AP. CLAP's current prompts support 16/19 mapped classes, excluding cymbals, organ
and trombone. Comparisons use the **same supported classes and observed pairs**.
The combined score uses the existing production fusion, including absent suppressed
candidates as zero when a source supports that class. The final displayed list
receives presence/absence counts at the existing 0.20 display rule. Source scores
remain transformed or cosine scores, not calibrated probabilities. AP measures
ranking and is not the probability that an upload is correctly analyzed.

## Results

| Model/ranking | Development shared-class macro AP | Evaluation shared-class macro AP |
| --- | ---: | ---: |
| BEATs | 0.9219 | 0.9556 |
| EfficientAT | 0.9219 | 0.9333 |
| Current CLAP | 0.8321 | 0.8722 |
| Combined output before display cutoff | 0.9167 | 0.9667 |

Development comparison covers 16 classes; evaluation covers 15. Do not compare
those split-level numbers as if their denominators were identical. All-model
per-class scores, unsupported classes and exclusions are retained in the artifact.
The AudioSet-only/combined full class macro AP uses 19 development classes and
16 evaluation classes; these differ from the shared-class comparison above.

| Final displayed output | Development | Evaluation |
| --- | ---: | ---: |
| Scored observed pairs | 112 | 84 |
| Positive / negative references | 48 / 64 | 28 / 56 |
| TP / FP / FN / TN | 43 / 4 / 5 / 60 | 24 / 3 / 4 / 53 |
| Precision on these observed pairs | 43/47 (91.5%) | 24/27 (88.9%) |
| Recall on these observed positives | 43/48 (89.6%) | 24/28 (85.7%) |
| Disputed nonduplicate groups excluded | 4 | 11 |
| Duplicate groups excluded | 2 | 1 |

Most classes have only one to five positive observations. Three evaluation classes
have one-sided evidence; missing classes and excluded groups are not included in
the scored denominators. Coverage-oriented selection and unanimous-only scoring
can favor easier cases. These small numbers do **not** justify a public accuracy
percentage, reliable fine-instrument claims or dropping a model. The results do
not support assuming that all three instrument models are poor because the
separate acoustic key/tempo diagnostic had errors.

Evaluation mismatches worth listening to, not automatically adjudicated errors:

| Recording | Observed class | Displayed disagreement |
| --- | --- | --- |
| 013081_188160 | banjo | displayed despite negative reference |
| 055720_514560 | banjo | omitted despite positive reference |
| 067415_111360 | clarinet | omitted despite positive reference |
| 071382_372480 | trumpet | omitted despite positive reference |
| 116877_96000 | accordion | displayed despite negative reference |
| 124264_65280 | bass | displayed despite negative reference |
| 132475_195840 | cymbals | omitted despite positive reference |

In several omitted cases the source ranking still separates the class correctly;
this distinguishes a display/fusion issue from a need to retrain models. Human
review of audibility, source label boundaries and practical usefulness remains
necessary before changing thresholds or promoting claims.

## Concrete translation fix

Eight legacy overrides disagreed with the canonical AudioSet IDs. The override
table has been removed; the bundled ontology agrees with **all 527** actual model
class IDs/names. Unknown IDs remain unmapped and excluded, and missing/malformed
local ontology data fails rather than fetching a replacement during analysis.

| AudioSet ID | Incorrect legacy name | Canonical name |
| --- | --- | --- |
| /m/07y_7 | Drum kit | Violin, fiddle |
| /m/046dlr | Drum | Alarm clock |
| /m/026t6 | Bass drum | Drum |
| /m/03qtq | Gong | Hi-hat |
| /m/01qbl | String section | Cymbal |
| /m/03m5k | Guitar | Harp |
| /m/042v_gx | Plucked string instrument | Acoustic guitar |
| /m/0k65p | Singing | Hands |

Both [AudioSet's ontology](https://github.com/audioset/ontology) and the bundled
[EfficientAT class metadata](https://github.com/fschmid56/EfficientAT/blob/main/metadata/class_labels_indices.csv)
support the corrected mapping. This is a deterministic label-translation repair,
not a newly measured before/after model-accuracy gain. Older saved reports retain
their original predictions; reanalyze to apply the repair. The earlier GuitarSet
key/tempo measurements are unaffected because those tasks use DSP.

## Reproduction and artifact

See [source-download and preparation commands](../benchmarks/README.md).

```sh
.venv/bin/python research/benchmarks/prepare_openmic.py
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmark_instruments.py \
  --manifest research/benchmarks/openmic-pilot.json --output output/openmic-baseline-repeat.json
```

This local diagnostic calls `analyzer.analyze` and reuses loaded models between
cases. It archives each complete report and the unfused BEATs, EfficientAT, CLAP,
combined and displayed global scores. Browser uploads still use the isolated
worker; this diagnostic timing is neither upload-worker latency nor cloud cost.
The existing Flask synthetic benchmark checks the separate upload path.

Artifact: `output/openmic-baseline-2026-10-20.json`, 11,353,624 bytes, owner-only
0600. SHA-256: `4d22cb2a621498012b4fe92c318c7f499bb71120150380e7f0a65382b080986a`.
All 60 completed; summed local case wall time was 62.451 seconds. The artifact
embeds model assets, complete manifest/provenance and source/package identities;
it can be rescored without model inference or source audio. Checkpoints preserve
finished cases during a caught interruption; abrupt termination may leave the
last saved state marked running. Neither resumability nor hosted reliability is
promised. No fine-tuning, deployment, paid computation or independent listening
adjudication was performed.
