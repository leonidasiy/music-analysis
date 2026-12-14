# Quality follow-up — tail coverage and full-report prompt validation

Subsequent work: [canonical-score and report-fusion repairs](instrument_fusion_repair.md),
with a matched 100-recording regression comparison. Historical results below are preserved.

The follow-up fixes omitted audio at the end of instrument-analysis windows and
rejects the proposed CLAP wording as a production change. The existing prompts,
models, fusion rules and display threshold remain in place. No training, new
dependency, deployment or paid computation was used.

## Instrument analysis now includes the recording's end

Previously, an 11-second recording produced only a 0–10 second instrument window;
a 13-second recording produced 0–10 and 2.5–12.5 seconds. The remaining audio was
never presented to BEATs, EfficientAT or CLAP. The shared window helper now adds
one final full-length window ending at the last sample when needed. This also
applies to each analyzed section. Short, exact-length and hop-aligned inputs keep
their previous windows; there is no duplicate final window.

Three focused tests cover all model sample rates, exact/unaligned/maximum-pilot
length boundaries, continuous coverage and a mocked BEATs event present only in
the final sample. A real 11-second WAV upload, silent until its final one-second
C-major triad, completed through Flask's isolated worker with HTTP 200 in 7.088
seconds. That checks processing, not instrument-recognition accuracy. Artifact:
`output/tail-upload-2026-10-20.json` (owner-only 0600).

The extra window can increase runtime, particularly for clips just over ten
seconds. This is a coverage repair, not measured population accuracy improvement.
Key/tempo/chord processing is unaffected. Saved reports retain old predictions;
reanalyze to apply the repair.

## Paired prompt experiment: retain the current wording

The [earlier restricted-vocabulary experiment](clap_prompt_experiments.md)
selected `the sound of {instrument} playing in music`. This follow-up fixed that
single candidate before inference and tested it through the full production path:
all **71 text prompts**, including world-instrument descriptions and duplicates,
original canonical names, relative score transformation, fusion, section handling
and final displayed reports. Leading articles were removed from the original
prompt suffix before inserting it into the selected template. No new classes,
descriptions, thresholds or model weights were chosen from these results.

Text embeddings for both variants were held in memory, leaving the production
text cache unchanged. The runner reused `analyzer.analyze`, independently ran both
variants on every case, and archived each full report and unfused source scores.
Actual installed package versions and code/model hashes are recorded. BEATs and
EfficientAT outputs, key/tempo, chords and dynamics were identical in every pair.

### Fresh recordings, rights and sparse labels

The [frozen manifest](../benchmarks/openmic-fusion.json) admits **40 additional
original OpenMIC test recordings**, each from a different artist. It excludes all
60 previously inspected recording IDs, source tracks, audio hashes and artists.
Selection uses observed class/label coverage with deterministic hash tie-breaking,
excluding duplicate label groups, disputed labels, voice and published corrupted
tracks. It was frozen before any predictions. This remains a convenience sample;
artist/byte separation cannot establish independent compositions or absence from
pretrained training data. Both old and new selections are now inspected.

Each recording's source metadata carries an individual CC BY 4.0 URL. The original
archive SHA-256, publisher whole-archive MD5 and selected audio MD5/SHA-256 were
verified. Original credits, copyright/source/license fields, annotations and
release/partition evidence are retained. Source OGG audio is unmodified.
Attribution: Eric J. Humphrey, Simon Durand and Brian McFee, *OpenMIC-2018: An Open
Dataset for Multiple Instrument Recognition*, ISMIR 2018; dataset Spotify AB and
MARL at NYU, [original release](https://zenodo.org/records/1432913),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Our selection, prompt
substitution and scoring are derived; no endorsement is implied. Retain supplied
notices when sharing. These grants do not warrant every third-party right or
close the application's separate [release-license questions](../../docs/commercial_licenses.md).

Scoring reuses the original named class mapping and sparse-label rules: only
explicit nonduplicate unanimous relevance 0/1 observations are binary references.
Missing labels remain unknown, disputed labels are excluded, and unsupported
source vocabulary is not zero. The selection has **54 scored observed pairs**
(21 positive, 33 negative), 14 disputed observations and no duplicate groups.
Raw CLAP supports 48 of those pairs; six are unsupported. Eight classes have both
labels for AP: bass, cello, drums, mallet percussion, mandolin, piano, saxophone
and violin. Comparisons use the same classes and pairs for both variants.

### Results and disposition

| Measure on this fresh diagnostic | Current prompts | Candidate wording |
| --- | ---: | ---: |
| Displayed TP / FP / FN / TN | 19 / 3 / 2 / 30 | 17 / 2 / 4 / 31 |
| Raw CLAP macro AP, same eight classes | 0.8646 | 0.8568 |
| Combined macro AP, same eight classes | 0.9375 | 0.8542 |

Every changed scored display decision:

| Recording | Observed class/reference | Candidate change |
| --- | --- | --- |
| `040107_26880` | mallet percussion, positive | Detected → omitted |
| `118495_130560` | bass, positive | Detected → omitted |
| `154442_49920` | accordion, negative | Displayed → omitted |

The candidate removes one observed false positive but adds two observed misses,
and the ranking measures decline. **Production keeps the current prompts.** The
earlier restricted ranking improvement does not transfer to these full reports.
Both the recordings and query set differ from the earlier experiment, so this
does not isolate which difference caused the reversal.

There were also 117 added and 121 removed **unscored display names across cases**;
all 40 reports had some unscored display change. These are review counts, not
false positives or verified corrections. Sparse OpenMIC annotations cannot settle
the many additional world-instrument suggestions. No significance, general
accuracy or reliable world-instrument claim follows from these small results.

## Reproduction and checks

After obtaining the original source archive as described in the
[benchmark instructions](../benchmarks/README.md):

```sh
.venv/bin/python research/benchmarks/prepare_openmic.py --manifest research/benchmarks/openmic-fusion.json
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmarks/evaluate_clap_fusion.py --output output/clap-fusion-repeat.json
```

Choose a new artifact path. The optional selection-audit script
`research/benchmarks/select_openmic_fusion.py` expects the original metadata, aggregated
labels, audio checksums and test-partition CSVs in `output/openmic/inspection/`;
their source hashes must match the first manifest. It refuses to overwrite the
frozen selection. Normal reproduction uses the supplied fixed manifest directly.

The actual paired run completed **40/40 cases, 80 full reports**. Artifact:
`output/clap-fusion-2026-10-20.json`, 17,684,924 bytes, owner-only 0600, SHA-256
`d35674e9eab573beb781f58bc8c97d6f9eb29b09268728c319b09080eb6f6123`.
Exact rescoring, current source/package/model identities, embedded evidence,
audio hashes, prior-selection separation and unchanged production cache were
checked. Local summed analysis time was 42.622/37.187 seconds for baseline/candidate;
baseline always ran first, so these are not a fair latency comparison or cloud costs.

All 81 Python tests passed; five prompt tests were rerun after correcting the older
experiment runner to record actual runtime package versions rather than copying
historical versions. A read-only specialist reviewed the paired protocol and
independently validated admission of the actual 40 recordings before inference.

Next investigate fusion/display behavior separately, especially duplicate
canonical descriptions and raw suggestions appended after fusion. Preserve this
baseline before changing those rules, and obtain listening review of concrete
disagreements. Further template search against these now-inspected recordings
would not be fresh validation.
