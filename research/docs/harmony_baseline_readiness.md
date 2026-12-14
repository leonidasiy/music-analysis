# Chord and meter evidence — unchanged-engine snapshot

Status: 2026-10-20. Current predictions for all 36 existing GuitarSet recordings
are now archived. No application estimator, section purpose, quality standard,
acceptance threshold or interpretation of the owner's >5% rule changed. The
[section-coverage repair](refinement_round_1.md#approved-coverage-fixes) was later
approved and applied; the snapshot below preserves the earlier unchanged engine.

Subsequent work: the [broader meter diagnostic](meter_refinement.md) admits the
original creator-licensed ARTBeaT audio and preserves 25 predictions, including
explicit 7/8 references. A paired weak-beat-trimming experiment on those 25 and
these 36 GuitarSet recordings yields no net literal-match improvement and is
rejected. MIDI headers are not used as meter truth. Historical discovery and
snapshot results below remain unchanged.

## What the references support

The original [GuitarSet documentation](https://guitarset.weebly.com/) distinguishes
instructed lead-sheet chords from performed chords. Performed roots and boundaries
still come from the lead sheet; beat/downbeat references follow the recording click
track. See the creators' [paper, sections 4–5](https://ismir2018.ismir.net/doc/pdfs/188_Paper.pdf).

Inspection of the fixed [36-recording manifest](../benchmarks/guitarset-dsp.json)
found 18 comping/solo pairs. Both chord tracks have identical data within **every
pair**. They cannot provide independent audio-specific chord truth for the solos.
All beat-position observations specify four quarter-note beats per bar. These
are useful diagnostic references with limited scope; listening adjudication and
other meters remain necessary.

Each mode contains the same 176 instructed chord intervals / 510.6728 seconds:

| Literal instructed quality | Intervals per mode | Seconds per mode |
| --- | ---: | ---: |
| Major/minor | 140 | 438.0770 |
| Dominant seventh | 24 | 48.3972 |
| Half-diminished seventh | 12 | 24.1986 |

There are no instructed `N` intervals in this selection. Performed annotations
include suspensions, omissions, altered chords, inversions and explicit pitch sets.
A simple string-prefix reduction would lose important distinctions. No chord
comparison or reduction was selected in this round. Published
[chord evaluation tools](https://mir-eval.readthedocs.io/latest/api/chord.html)
offer multiple comparison alphabets and duration weighting; choosing one does
not settle which annotation is perceptually valid. No new evaluation dependency
was installed.

## Current predictions, without a new scoring policy

The engine emits only major/minor triads and `N`, with approximately 0.372-second
chord frames. Its existing meter output was `4/4` on **13/36** recordings:

| Existing selection | Mode | Recordings | Output was `4/4` |
| --- | --- | ---: | ---: |
| Development | Comping | 6 | 3 |
| Development | Solo | 6 | 2 |
| Additional recordings | Comping | 12 | 4 |
| Additional recordings | Solo | 12 | 4 |

Other outputs were `2/4`, `3/4`, `5/4`, `7/8`, `9/8` and `12/8`; no output was
missing. This exact output/reference count flags meter estimation for investigation.
The all-4/4 corpus cannot establish discrimination among meters. The engine and
advertised behavior were not changed to fit these observations. Chord-recognition,
progression-summary, boundary, inversion and voicing accuracy remain unscored.

A subsequent [constant-template normalization experiment](chord_template_reuse.md)
preserves chord/report outputs but saves only 0.11% of the fixed full-analysis
workload. It is rejected; this does not introduce a chord-scoring policy or close
the recognition-evidence gap.

The subsequent [chord timing diagnostic](chord_timing_diagnostic.md) finds a
synthetic timing-bias improvement under an experimental midpoint convention.
Its audit of these 36 recordings preserves chord/phrase sequences but does not
score their timing against the ambiguous annotations. The convention remains
unapplied and needs a separate decision.

The current snapshot preserves **498 comping and 827 solo chord runs**, both
original annotation tracks, their metadata and exact labels/timestamps. A specialist
checked reference identities/hashes and continuous positive prediction intervals.
Future overlap comparisons must use precise chord/JAMS endpoints: `duration_s`
is rounded and differs from precise reference ends by up to roughly 0.05 seconds.
Do not choose a boundary tolerance after inspecting which tolerance improves a score.

## Collection and verification

New [collection tooling](../benchmarks/collect_harmony.py) runs the existing local
`analyzer.analyze()` with instrument inference temporarily replaced by an empty
result. Chord/meter computation precedes that call in the inspected engine. Only
`duration_s`, `chords`, `main_chord_progression` and `time_signature` are retained;
the artifact explicitly identifies itself as an incomplete DSP snapshot. It must
not be used as a full instrument report or model-serving latency measurement.

All input audio and annotations are hash-checked before inference. Exclusive
output creation preserves prior evidence. Atomic checkpoints retain completed
cases after interruption. The artifact embeds the manifest, complete original
JAMS text, engine/runner/helper source and hashes, Python/platform and numerical/
audio package versions. The original licensed audio is unchanged. Existing
[GuitarSet credits, license evidence and limits](dsp_quality.md) apply; no audio was
uploaded, redistributed or used for training.

All **36 cases completed**. Their chord/meter fields exactly match six available
full-model baseline reports with the same engine source. An initial collection
was repeated after adding environment provenance; all 36 prediction/reference
pairs stayed exactly equal. Four focused tests passed, covering immutable evidence,
source-hash failures before inference, incomplete annotations/duplicate IDs,
interruption recovery, restricted snapshot fields and restoration of the ensemble.
`analyzer.py` stayed byte-identical throughout this round.

Main artifact, ignored and owner-only 0600:
`output/harmony-snapshot-2026-10-20.json`, 60,106,327 bytes, SHA-256
`b0defd9aab7581497cca78cda4e86058138c48796097daccccdc885dd7d630ad`.
The earlier snapshot remains preserved at
`output/harmony-predictions-2026-10-20.json`; it predates the extra environment fields.

With the existing prepared media:

```sh
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmarks/collect_harmony.py --output output/harmony-repeat.json
HF_HUB_OFFLINE=1 .venv/bin/python -m unittest discover -s tests -p test_harmony_archive.py
```

Use a new output path. To prepare all 36 inputs from the existing checksum-pinned
archives first:

```sh
.venv/bin/python -c "from pathlib import Path; from research.benchmarks.prepare_guitarset import prepare; prepare(Path('research/benchmarks/guitarset-dsp.json'))"
```

## Raw annotation alignment, without an accuracy policy

Added 2026-10-21. [Archive-only alignment tooling](../benchmarks/align_harmony.py)
now overlays both original chord tracks with the current and experimental
[midpoint-timing predictions](chord_timing_diagnostic.md). It preserves literal
reference strings, every track's original JAMS index/metadata/confidence, precise
intervals and both sets of predictions. It performs no audio access, inference,
label canonicalization, chord reduction, confidence filtering, track selection,
boundary tolerance or accuracy scoring. No pending proposal is applied.

The actual local CLI produces **144 tables** from 36 recordings × two original
tracks × two engine versions, containing 4,195 positive raw-label pair cells:

| Original chord track | Intervals across 36 recordings | Distinct raw labels | Union duration, summed per recording |
| --- | ---: | ---: | ---: |
| First (JAMS index 14 in this corpus) | 352 | 36 | 1,021.3456 s |
| Second (JAMS index 15 in this corpus) | 352 | 95 | 1,021.3456 s |

These are the existing 18 comping/solo pairs, with the previously described
reference dependencies, not independent compositions. The second track's richer
labels are retained intact; raw table cells are not labeled correct/incorrect.
Reported pair-overlap totals can exceed common union coverage if input intervals
overlap. Gaps, uncovered time and literal `N` predictions remain distinct; missing
annotations are not silently converted into no-chord labels. Original reference
intervals outside the prediction span are preserved rather than trimmed away.

For each track, across all 36 recordings, the current prediction/reference union
overlap is 1,021.345537 s. Reference-only time is about 0.000063 s and
prediction-only time about 0.000314 s. These are small endpoint discrepancies,
not recognition scores or an inferred musical tolerance. The rounded report
duration is never used as a denominator. Candidate coverage is materially the
same; this audit does not establish whether its reassigned labels are better.

An independent endpoint-sweep verifier reproduces all 144 tables and 4,195 cell
durations, union coverage and unmatched time, without using the pair-intersection
implementation. It also checks both source-archive identities, every original
track and prediction, source provenance and the unchanged application engine.
The alignment archive contains the necessary observations/predictions for replay
without the original audio or the large source archives. Five new focused tests
and all four existing harmony-archive tests pass. Coverage includes precision,
unreduced labels, overlapping/gapped/empty intervals, malformed inputs, provenance,
offline replay and overwrite protection. No application/browser test is claimed
for this benchmark-only change.

With the existing local archives, choose a new output filename:

```sh
.venv/bin/python research/benchmarks/align_harmony.py \
  --snapshot output/harmony-snapshot-2026-10-20.json \
  --comparison output/chord-midpoint-real-audit-2026-10-21.json \
  --output output/harmony-alignment-repeat.json
.venv/bin/python -m unittest discover -s tests -p 'test_harmony_*.py'
```

Owner-only evidence, under ignored `output/`:

| Artifact | SHA-256 |
| --- | --- |
| `harmony-raw-alignment-v2-2026-10-21.json` | `08571cb97f9bcd385dbd7d5e798167cc5be16fe00de3e87dfcb923814d8e13b5` |
| `harmony-raw-alignment-verification-v2-2026-10-21.json` | `446e2334f464247a646361600ae282f4314f3cb2f3b92c117a083fd8a6677671` |

The verifier source is embedded and retained at
`output/verify_harmony_alignment.py`. This extension strengthens inspectable
comparison evidence; a primary chord alphabet, appropriate reference policy and
listening adjudication remain unresolved. It proves no accuracy gain or
greater-than-5% convergence. No new dependency, data acquisition, redistribution,
training, cloud work or deployment occurs; the original corpus attribution/grant
and limitations remain applicable.

## Broader-meter source discovery, not corpus admission

Google publishes [Groove MIDI](https://magenta.withgoogle.com/datasets/groove)
under CC BY 4.0, with human drum performances and aligned drum-kit audio. Its
MIDI-only archive includes metadata and a matching license notice. A metadata-only
download matched the publisher SHA-256
`651cbc524ffb891be1a3e46d89dc82a1cecb09a57c748c7b45b844c4841dcc1e`.
No WAV was downloaded, MIDI rendered, case selected, or inference performed.

The verified `info.csv` has 1,150 rows: 1,138 in 4/4, five in 3/4, one in 5/4,
one in 5/8 and five in 6/8. All 12 non-4/4 rows belong to the original training or
validation splits, from only three drummers; none belongs to the test split.
Consequently, the original test split alone does not supply the missing meter
coverage. A future study needs an explicit sampling/split design and waveform/
annotation admission. Drum-only synthesized timbre also limits generalization to
mixed recordings. The current engine does not propose 5/8.

Attribution for discovery: Google LLC; Jon Gillick, Adam Roberts, Jesse Engel,
Douglas Eck and David Bamman, *Learning to Groove with Inverse Sequence
Transformations*, ICML 2019. Retain the supplied CC BY 4.0 notice and source credits
for any future covered use; the grant does not warrant every third-party right.
The verified source ZIP and metadata inspection remain under ignored
`output/groove-discovery/`. This discovery adds no release permission or quality claim.

[ARTBeaT](https://audiolabs-erlangen.de/resources/MIR/2024-ARTBeaT) is another
creator-published CC BY 4.0 candidate with designed rhythmic challenges including
7/8, 11/8 and changing tempo. At this snapshot, no archive had been downloaded or
admitted. Variable-tempo
and ambiguous examples would need a task contract before scoring a global estimate.

Next: obtain the pending owner decisions, then establish the approved comparison
policy and broader references before changing chord or meter estimators. Preserve
comping/solo distinctions and annotation alternatives; do not count repeated
progression families as independent compositions. This snapshot improves evaluation
readiness; it is not a demonstrated recognition gain or platform convergence.
