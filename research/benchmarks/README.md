# Local benchmark material

Run commands below from the repository root; see the [research index](../README.md)
for layout and archival provenance notes.

Selected benchmark audio, annotations, manifests, licenses and result evidence
are retained locally. Cached-input analysis and archived-result scoring remain
available. Preparers
that verify complete source archives require downloading the exact pinned bundles
again; keep their integrity checks enabled. The BabySlakh source-identity diagnostic
is retained as results/provenance only and requires reacquiring its audio to replay.

`tinysol-pilot.json` fixes 216 isolated ordinary notes across instrument, official
fold and dynamic strata. See the [TinySOL baseline and content-rights evidence](../docs/tinysol_baseline.md).
All 216 real local analyses and independent checks pass; 125/186 supported clips
show their expected source instrument. Tuba/Viola remain unsupported. This is
separate from mixed-song evaluation and does not establish overall accuracy.
The [Bassoon trace and description experiment](../docs/bassoon_recognition_diagnostic.md)
reproduces all 15 omissions, locates the coverage rejection and rejects an
ineffective wording change without changing production.
Its [sound-description follow-up](../docs/bassoon_recognition_diagnostic.md#sound-description-follow-up-positive-gains-fail-the-controls)
recovers 15/15 Bassoon targets but loses eleven other detections. The complete
216-clip control comparison yields only 3.2% relative supported-target gain;
the candidate is rejected after independent full-report/fusion checks.

The [additional OpenMIC instrument baseline](../docs/openmic_quality_expansion.md)
uses `openmic-quality-expansion.json`: 60 additional development and all 15
remaining eligible evaluation artists, separate from the earlier 100 artists.
All 75 local analyses and independent scoring checks pass. Evaluation has only
two usable unanimous observations and no defined class AP; it cannot support an
accuracy claim or validate another refinement under the existing scoring rule.

`guitarset-pilot.json` fixes twelve GuitarSet v1.1.0 microphone recordings and
original JAMS tempo/key annotations. This is an acoustic diagnostic, not a
representative music benchmark. Audio and extracted JAMS stay in ignored `output/`.
See [the baseline and rights notes](../docs/guitarset_baseline.md).

Attribution: **GuitarSet**, Qingyang Xi, Rachel M. Bittner, Johan Pauwels,
Xuzhou Ye and Juan P. Bello, v1.1.0 (2019),
[doi:10.5281/zenodo.3371780](https://doi.org/10.5281/zenodo.3371780).
Q. Xi et al., *GuitarSet: A Dataset for Guitar Transcription*, ISMIR 2018.
The original dataset record declares
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Audio and archived annotations are unmodified; expected key labels respell flats
enharmonically using the engine's sharp names. No creator endorsement is implied.
Retain these credits, source and license links, supplied notices and modification
information if sharing the covered material. The license includes a disclaimer of
warranties and covers the licensor's applicable rights, not every third-party right.

The exact original record response and the release's linked errata, captured
2026-10-20, are retained in `evidence/`. Their hashes appear in each case's
annotation artifacts and are embedded in benchmark archives. Evidence URLs:

- https://zenodo.org/api/records/3371780
- https://api.github.com/repos/marl/GuitarSet/issues/4
- https://api.github.com/repos/marl/GuitarSet/issues/5

To reproduce, download the two original archives (about 696 MB total) into the
ignored source directory. This performs public downloads, with no cloud analysis:

```sh
mkdir -p output/guitarset/source
curl --fail --location https://zenodo.org/api/records/3371780/files/annotation.zip/content --output output/guitarset/source/annotation.zip
curl --fail --location https://zenodo.org/api/records/3371780/files/audio_mono-mic.zip/content --output output/guitarset/source/audio_mono-mic.zip
.venv/bin/python research/benchmarks/prepare_guitarset.py
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmark.py --manifest research/benchmarks/guitarset-pilot.json --output output/guitarset-baseline-new.json
```

The preparer uses no network, verifies both complete archive SHA-256 hashes, then
ZIP CRC and per-member SHA-256 before extracting only the selected files. It
accepts identical existing files and refuses to overwrite changed ones. Publisher
MD5 checks were also verified during initial acquisition; both publisher and
observed SHA-256 values remain in the manifest. Cache and verify the pinned engine
models first as described in [Phase 0](../../docs/phase0.md). Choose a new result path.
The benchmark archives full reports and original annotations for later rescoring;
it never sends these recordings to Modal or another analysis service.

## Expanded DSP diagnostic

`guitarset-dsp.json` fixes 12 development and 24 additional recordings for the
[DSP comparisons](../docs/dsp_quality.md). The evaluator verifies the same source
archives and extracts the selected audio/JAMS itself. It uses no instrument model:

```sh
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmarks/evaluate_dsp.py --split development --output output/dsp-development-new.json
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmarks/evaluate_dsp.py --split fresh_recordings --output output/dsp-fresh-new.json
```

The [chord/meter snapshot](../docs/harmony_baseline_readiness.md) collects current
predictions for these same 36 recordings and preserves both original chord
annotation tracks. It performs no instrument inference or accuracy scoring:

```sh
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmarks/collect_harmony.py --output output/harmony-new.json
```

Prepare all selected audio/JAMS first using `prepare_guitarset.prepare()` with
`guitarset-dsp.json`, as shown in the snapshot notes. Comping/solo annotations are
paired and all meter references are 4/4; these are diagnostic limits.

`align_harmony.py` overlays those archived predictions and an archived paired
comparison with every original chord track. It retains raw labels, metadata,
precise intersections and uncovered time; it neither scores chords nor chooses a
label-reduction policy. No audio or models are needed. See
[raw alignment evidence and reproduction](../docs/harmony_baseline_readiness.md#raw-annotation-alignment-without-an-accuracy-policy).

`guitarset-rhythm-validation.json` fixes all 27 comping identities in Beat This!'s
published single-split validation selection: five previously inspected and 22
additional recordings. It reuses the original GuitarSet v1.1.0 CC BY 4.0 grant,
credits above, checksum-pinned archives and shared `prepare_guitarset.prepare()`.
The full candidate split and source/member hashes are retained. This is validation,
not independent test data; candidate lists name mix variants while our audio is
microphone recordings. See [isolated model comparison, rights and preserved
artifacts](../docs/rhythm_model_comparison.md). Neither this manifest nor preparing
its media changes application models, scoring standards or deployment dependencies.

`guitarset-rhythm-followup.json` fixes 20 additional comping identities in published
Beat This! fold-6 validation, with no ID/audio overlap with the previous 58
GuitarSet cases. It preserves original GuitarSet v1.1.0 CC BY 4.0 credits/grant,
archive/member checksums and the complete candidate split. The same preparer
extracts its verified WAV/JAMS. Shared performers/progression families remain;
these are additional-performance diagnostics, not independent compositions.
See the [rejected pulse-selection refinement and reproduction](../docs/pulse_selection_followup.md).
`evaluate_pulse_selection.py` compares archived model pulses using local onset
evidence; it does not load a neural model or change the application.

## OpenMIC instrument diagnostic

`openmic-pilot.json` fixes 60 ten-second recordings with individual CC BY 4.0
metadata, original source credits/labels, source partition membership and
artist-disjoint development/evaluation assignments. Unobserved, disputed and
duplicate label groups stay unscored; voice is outside this product's instrument
policy. See [the baseline, mapping, exclusions and limitations](../docs/openmic_baseline.md).

Attribution: Eric J. Humphrey, Simon Durand and Brian McFee,
*OpenMIC-2018: An Open Dataset for Multiple Instrument Recognition*, ISMIR 2018;
dataset Spotify AB and MARL at NYU,
[doi:10.5281/zenodo.1432913](https://doi.org/10.5281/zenodo.1432913).
The dataset grant is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/);
retain each recording's artist/title/copyright/source/license metadata separately.
Audio is unchanged; our class projection/scoring is derived. No endorsement is
implied. These are evidenced grants with disclaimers, not warranties of every
third-party right or blanket permission for other release material.

The full original archive is about 2.6 GB and contains mixed underlying recording
licenses. The preparer extracts only this fixed individually CC BY 4.0 selection;
it does not admit the entire release for analysis or publication. It verifies the
full archive SHA-256 and each selected member's SHA-256, preserves identical
existing files and refuses changed files. Initial acquisition also verified the
publisher's whole-archive and selected-audio MD5 checksums.

```sh
mkdir -p output/openmic/source
curl --fail --location https://zenodo.org/api/records/1432913/files/openmic-2018-v1.0.0.tgz/content --output output/openmic/source/openmic-2018-v1.0.0.tgz
.venv/bin/python research/benchmarks/prepare_openmic.py
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmark_instruments.py --manifest research/benchmarks/openmic-pilot.json --output output/openmic-baseline-new.json
```

Choose a new output path. This diagnostic calls the local engine and reuses loaded
models, preserving each full report and independent model scores. It does not
measure browser subprocess startup costs or invoke a cloud service. Complete
source metadata, partition/license evidence, mapping, model identities and source
hashes are archived for offline rescoring; media remains in ignored `output/`.

## Music-focused checkpoint comparison

The later [music-focused CLAP checkpoint comparison](../docs/clap_music_comparison.md)
reuses all 100 inspected OpenMIC recordings and their existing grants, frozen
manifests and post-repair baselines. The candidate worsens ranking in each cohort
and increases observed false positives/misses overall; production retains the
current model. Full predictions, sparse-label comparisons, asset identities and
complete experimental drivers are preserved in ignored owner-only archives.
This introduces no new audio, production dependency or scoring standard.

## Fresh full-report prompt comparison

`openmic-fusion.json` fixes 40 further original-test excerpts, individually CC BY
4.0 and separated from all previously inspected artists, recordings and audio.
The same OpenMIC attribution and source/license notices above apply; each
recording's complete supplied metadata is retained. See the
[protocol, rejected candidate and tail-coverage repair](../docs/quality_followup.md).

```sh
.venv/bin/python research/benchmarks/prepare_openmic.py --manifest research/benchmarks/openmic-fusion.json
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmarks/evaluate_clap_fusion.py --output output/clap-fusion-new.json
```

Both variants run the existing full analysis locally, with all production text
prompts and unchanged fusion/display. Experimental embeddings stay in memory;
the production cache is untouched. The artifact freezes the paired comparison
before inference and retains all 80 reports, source-model scores and sparse-label
changes. These recordings are now inspected, not fresh data for further tuning.

Current engine behavior includes the [canonical-description and report-fusion
repairs](../docs/instrument_fusion_repair.md). Matched regression on these same
100 recordings preserves all 250 scored decisions. Earlier archives remain
historical; compare matching window behavior and source/model identities before
attributing a difference to fusion or prompts.

## ARTBeaT meter diagnostic

`artbeat-meter.json` freezes all 25 creator-published ARTBeaT examples, with
original audio/annotation hashes and explicit creator meter statements. Attribution:
ARTBeaT Dataset © 2024 Rico Rosenbusch, *Automated Real-Time Beat Tracking:
Response Time and Confidence Analysis*, FAU, 2024;
[creator source](https://audiolabs-erlangen.de/resources/MIR/2024-ARTBeaT),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Original audio/CSV/MIDI are unmodified. Derived selection/scoring implies no
endorsement; retain supplied notices, and do not infer a warranty of other rights.

Only four explicitly fixed supported meters receive literal output/reference
counts: two 7/8 and two 4/4. Changing/unstated meters and unsupported 11/8 stay
unscored. The two creator-described 7/8 MIDI files carry 4/4 header metadata;
use the creator's README/site for these meter references. All 25 are now inspected.

The [baseline, rejected trimming experiment and reproduction instructions](../docs/meter_refinement.md)
preserve 25 current outputs and 61 paired results with full source/provenance.
The original ZIP is 57,496,054 bytes, observed SHA-256
`55d29f0ea5c42c5babfaad6eb30e8b41d5deda9efe8b92694d8bba86a6b7edc3`;
there is no independent publisher checksum. The existing ZIP preparer can extract
the fixed WAV members; original annotations are read directly from the source ZIP.
No production model, new dependency, scoring standard or meter grouping changed.

The [accent-normalization follow-up](../docs/meter_refinement.md#peak-normalization-follow-up)
preserves another 103 pairs: the same 61 initial cases and 42 additional prepared
GuitarSet recordings. Initial gains fail to transfer to the additional comparison,
so the candidate is rejected. Full streams/rankings, original annotation provenance
and independent archive replay are preserved; production remains unchanged.

## Groove MIDI rhythm diagnostic

`groove-rhythm.json` preserves 124 selected electronic-kit MIDI beat performances
from GMD v1.0.0: 115 supplied WAVs and nine explicit missing-audio exclusions.
It retains creator tempo labels, original validation/test splits, observed
audio/member identities and the precise scope of checksum verification. Google
LLC publishes the dataset under CC BY 4.0; the manifest retains credits and
modification/rights notices. This is human drumming rendered by a kit, rather
than mixed-song or acoustic-kit microphone audio. The
[admission, frozen median-aggregation comparison and reproduction](../docs/groove_rhythm_diagnostic.md)
keep exact tempo errors separate from octave-aware diagnostics and unavailable
estimates. Neither the estimator nor its scoring standard changes.


## Retained instrument-query validation

`openmic-family-validation.json` freezes 60 additional licensed original-train
clips after 175 inspected selections. `openmic-retained-validation.json` freezes
a further 60 after 235, preserving individual grants, credits, source labels and
audio identities. Artist/track/ID/audio-hash exclusions and the existing unanimous
nonduplicate scoring policy stay explicit. The latter set has no comparable AP
classes; missing ranking evidence is not a zero or a pass.

The [retained CLAP family-description report](../docs/clap_family_descriptions.md)
records selection chronology, actual production encoding, mixed-recording errors
43→39 (9.3% relative), solo identity display 125→154/186, regression checks and
owner-only preserved evidence. All 295 OpenMIC selections are now inspected.

## Approved chord triad diagnostic

The [measurement contract](../docs/chord_evaluation_proposal.md) and
[completed results](../docs/final_quality_metrics.md) define performed-track
duration-weighted triad agreement, comping only, with instructed-track scores
kept separate. The frozen 18-case manifest and verified current predictions are
under `output/chord-benchmark-2026-10-21/`. They reuse existing licensed media.

`evaluate_chords.py` needs **evaluation-only `mir_eval==0.8.2`**, not a production
dependency. The isolated environment in that directory contains the official
102,794-byte wheel (SHA-256
`114cda33d8e17408c170598e0b36ed0d71ff4a2fee8eaf9e165b58ecf1c87170`),
verified against the PyPI release metadata, with its MIT notice retained. A local
`runtime.pth` references the existing pinned `.venv` packages, without upgrading
them. The environment and artifacts remain Git-ignored. After that setup:

```sh
.venv/bin/python research/benchmarks/collect_harmony.py \
  --manifest output/chord-benchmark-2026-10-21/manifest.json \
  --output output/chord-benchmark-2026-10-21/current-repeat.json
output/chord-benchmark-2026-10-21/eval-venv/bin/python research/benchmarks/evaluate_chords.py \
  --current output/chord-benchmark-2026-10-21/current-repeat.json \
  --comparison output/chord-midpoint-real-audit-2026-10-21.json \
  --output output/chord-benchmark-2026-10-21/scores-repeat.json
output/chord-benchmark-2026-10-21/eval-venv/bin/python -m unittest \
  tests.test_chord_evaluation tests.test_harmony_alignment tests.test_harmony_archive
```

Outputs refuse overwrite. The comparison asserts that current chords exactly
equal the archived applied timing repair; a future estimator change requires a
separately frozen paired protocol. Prediction overlaps count as disagreements,
including floating-point slivers; they cannot double-count matched time. Invalid
labels, overlapping reference intervals and changed provenance fail explicitly.
The scorer archives original annotations, predictions, all overlap cells,
performer/style summaries, package versions and sources. No instrument model runs
in this chord-only collection, so its runtime is not full-analysis latency.

The scorer's `score(..., metric='tetrads')` API adds a secondary diagnostic for
standard compact labels such as `Csus2` and `Cmaj7`; the CLI comparison remains
primary triads. Tetrads do not certify detailed ninth/11th/13th distinctions or
bass/inversions. The [separate 60-recording experiment](../docs/quality_plausibility.md)
archives richer-template and harmonic-only candidates; both regress overall and
remain unapplied.
