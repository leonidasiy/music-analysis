# OpenMIC original release inspection

Inspected locally on 2026-10-20. The original release contains mixed underlying
audio licenses despite its dataset-level CC BY 4.0 grant. **933 of 20,000** metadata
rows explicitly point to CC BY 4.0 for the individual recording. This provides a
concrete candidate pool for the next mixed-music instrument diagnostic; it does
not clear all 20,000 recordings or establish their current rights-holder status.
This page preserves the initial prefix-only inspection. The subsequent [60-recording baseline](openmic_baseline.md) verifies the complete archive, admits selected audio and implements partial-label scoring. Initial limitations below describe the earlier inspection, not the current baseline.

## Evidence acquired

The [creator repository](https://github.com/cosmir/openmic-2018) identifies
[the original release](https://zenodo.org/records/1432913),
`openmic-2018-v1.0.0.tgz`. Its opening tar members include the acknowledgement,
CC BY 4.0 legal text, class map and CSV files before the large feature/audio data.
A local HTTPS tar-stream read stopped after `openmic-2018-metadata.csv`; it did
not download the full 2,623,376,754-byte archive. Therefore the publisher's whole
archive MD5 and final gzip checksum have **not** been verified. The inspected
files' observed byte lengths and SHA-256 hashes are recorded in
[the inspection evidence](../benchmarks/evidence/openmic-release-inspection.json).
Files remain in ignored `output/openmic/inspection/`.

The actual release acknowledgement credits Spotify AB and MARL at NYU and states
CC BY 4.0 for the dataset. Its license file identifies Attribution 4.0
International. Attribution: Eric J. Humphrey, Simon Durand and Brian McFee,
*OpenMIC-2018: An Open Dataset for Multiple Instrument Recognition*, ISMIR 2018.
Retain applicable recording credits/terms separately from this dataset credit;
the original metadata includes NC, ND, SA and public-domain designations too.
Neither the companion code's MIT license nor the dataset-level grant is treated
as an override of those underlying audio terms. See
[the CC BY 4.0 conditions](https://creativecommons.org/licenses/by/4.0/legalcode.en).

## Actual schemas and counts

- Metadata CSV: 20,000 rows with 20,000 distinct `sample_key` and `track_id` values.
  Fields include `artist_name`, `track_title`, `track_url`, `track_copyright_c`,
  `track_copyright_p`, `license_title`, `license_url` and `start_time`.
  Exact URL `http://creativecommons.org/licenses/by/4.0/` occurs in **933** rows.
  This is a count in the archived release, not a claim of universal current rights.
- Aggregated-label CSV: **41,534** rows with `sample_key`, `instrument`,
  `relevance`, `num_responses`. Each recording has **1–8** annotated classes,
  rather than all 20; 8,412 recordings have only one. There are **12,743** rows
  with relevance strictly between zero and one.
- Among the 933 CC BY 4.0 metadata rows, there are **1,891** aggregated labels:
  773 with relevance 0, 554 with relevance 1, and **564** between 0 and 1. Labels
  outside the observed classes cannot be interpreted as negatives.
- Individual-response CSV fields are `sample_key`, `worker_id`, `worker_trust`,
  `channel`, `instrument`, `response`. Relevance is not an independently
  adjudicated musical truth. Original responses permit disagreement review;
  retain them locally and avoid exposing annotator identifiers in public reports.

These derived counts came from Python's standard-library CSV reader, with checks
for row counts, unique sample identities and license counts. File hashes and
license-URL counts are preserved in the evidence JSON. No application parser,
new dependency or partial-label score was implemented during this inspection.

For example, recording `001383_134400` identifies Parsley Flakes,
*Remember, Forget*, start 134.4 seconds, and CC BY 4.0. This is a metadata example,
not an admitted case or proof of exhaustive instrument annotation. Its original
recording page is retained in the evidence; older source URLs may no longer resolve.

## Requirements subsequently implemented in the instrument baseline

1. Acquire/verify source audio and release integrity, retain per-recording
   credits/terms and original label rows, and apply the
   [publisher's corruption/label errata](https://github.com/cosmir/openmic-2018#errata).
   The inspected prefix does not establish which audio files are intact.
2. Read the actual train/test partition files, group related artists/recordings,
   and select source cases before viewing model predictions. Current uniqueness
   of track IDs alone does not rule out duplicate music or artist overlap.
3. Define the source-class to report-label mapping, including broad guitar/bass
   labels and the unscored voice class. Do not claim precise-instrument agreement
   from a broad family match or treat missing report taxonomy classes as negatives.
4. Use masked scoring for observed classes only, retain fractional relevance and
   individual disagreement, and state any decision rule before evaluation.
   Do not silently round relevance or feed sparse positives into our existing
   exhaustive `expected.instruments` metric. Report per-class counts, exclusions
   and mapping limits rather than one audience-wide percentage.

OpenMIC has no compatible tempo/key ground truth for those tasks. The separate
[GuitarSet diagnostic](guitarset_baseline.md) provides the first acoustic
reference-agreement results, with substantial errors and limited coverage.
Public examples, hosted privacy obligations and model/package release terms
remain separate in [the rights review](../../docs/music_rights_and_accuracy.md).
