# Public benchmark corpus discovery

Reviewed 2026-10-20, including direct source acquisition after network access was
enabled. GuitarSet's original record API confirms a CC BY 4.0 dataset grant; twelve
recordings and original tempo/key annotations are now admitted for an acoustic
diagnostic. See [the baseline, limitations and reproduction](guitarset_baseline.md).
Public availability alone does not establish audio or annotation rights.

These diagnostics do not represent the general product audience. OpenMIC now adds
[a 60-recording instrument baseline](openmic_baseline.md), with verified source audio,
original partitions, artist-disjoint selection and masked scoring. A
[full-report prompt comparison](quality_followup.md) adds 40 further recordings,
excluding all earlier artists/tracks/audio: 100 OpenMIC recordings are now inspected.
Only individually
CC BY 4.0 recordings are admitted. The [expanded DSP comparison](dsp_quality.md) adds
24 fresh acoustic recordings. Keep synthetic checks separate and withhold broad
accuracy claims pending wider evaluation and listening review.

## Shortlist and admission decisions

| Candidate / primary evidence | Useful slice | Annotation and rights issues | Decision |
| --- | --- | --- | --- |
| [GuitarSet v1.1.0](https://zenodo.org/records/3371780), [creator's site](https://guitarset.weebly.com/), [paper](https://archives.ismir.net/ismir2018/paper/000188.pdf) | Acoustic guitar tempo/key; the versioned record adds key annotations. Use the microphone capture for an ordinary recording workflow. | Tempo is based on the recording click track. Chords include instructed labels and automatically derived performed labels; neither is an independently hand-timed chord reference. The official repository lists known timing errors. The original Zenodo API explicitly declares CC BY 4.0 for this version; the exact metadata is retained with attribution and hashes. | Admitted the initial twelve recordings and 24 additional recordings for DSP comparison, for tempo/key only. Publisher archive checks, original annotations, errata exclusions and grouped splits are recorded in the fixed pilot manifest; results remain a narrow diagnostic. |
| [Freesound Loop Dataset release](https://zenodo.org/records/3967852), [publisher's current description](https://mtg.github.io/mtg-toolbox/sample-packs/freesound-loop-dataset/), [author's evaluation notes](https://github.com/aframires/freesound-loop-annotator/blob/master/docs/index.md) | Electronic loop tempo/key, with human annotations available for a subset. | The release separates expert annotation JSON from algorithm analysis and uploader metadata; do not use algorithm outputs as independent truth. Audio licenses are per sound in `FSL10K/metadata.json`. The publisher's newer page labels the resource CC BY-NC 4.0; annotation-license scope and the relationship to per-file grants need resolution for a commercial project. | Conditional candidate. Admit only files with evidenced applicable audio AND annotation rights. Preserve annotator disagreements; do not replace them with uploader BPM or algorithm key labels. |
| [Slakh2100](https://www.slakh.com/) | Controlled synthetic mixtures with aligned MIDI and known instrument programs. | The creators explicitly publish Slakh2100/Flakh2100 under CC BY 4.0. Synthesized mixtures are not real performances; MIDI programs are not exhaustive labels in our report vocabulary. The project warns of duplicated MIDI sources. | Useful later diagnostic complement, not the first real-recording baseline. Check exact release provenance/attribution, split duplicate MIDI sources together and review vocabulary mapping before scoring instruments. |
| [Groove MIDI Dataset v1.0.0](https://magenta.tensorflow.org/datasets/groove) | Human electronic-kit performances with session metronome tempos. | Google LLC's CC BY 4.0 grant covers the dataset. Preserve attribution and modifications. Repeated patterns/performers limit independence; electronic-kit audio differs from mixed songs. Selected generation-pinned ZIP members have CRC/observed SHA checks; the whole audio ZIP's publisher checksum is unverified. | [Fixed 124 validation/test MIDI beat performances](groove_rhythm_diagnostic.md), within the existing pilot duration cap: 115 supplied WAVs and nine explicit missing-audio exclusions. Keep fills outside this steady-beat slice and distinguish unavailable predictions from missing source media. |
| [OpenMIC-2018 creators' repository](https://github.com/cosmir/openmic-2018), [creator's dataset grant](https://github.com/cosmir/openmic-2018/blob/master/acknowledgement.md) | Instrument recognition on mixed music, filling a gap left by isolated guitar/loops. | Spotify AB explicitly makes the dataset available under CC BY 4.0. The release includes its license file and per-recording audio license metadata; that dataset grant must not be assumed to override underlying audio terms. Its sparse instrument labels need mask-aware evaluation, rather than our current exhaustive-list precision/recall. The repository records corrected labels for several corrupted source files. | Admitted and evaluated 60 individually CC BY 4.0 recordings; complete archive/selected audio integrity verified, source partitions retained, artists split and named class projection recorded. Masked metrics exclude unknown, disputed and duplicate source-label groups. Do not feed sparse labels into exhaustive `expected.instruments`. See the instrument baseline. |

[GiantSteps](https://github.com/GiantSteps/giantsteps-tempo-dataset) is a useful
electronic-music reference, but its official repository points to Beatport previews
and download scripts. That does not demonstrate a public audio license. Defer it
until applicable audio rights are evidenced; do not infer rights from the
annotation repository.

The sources establish the recorded grants and limitations, not blanket legal
clearance. In particular, a paper license is not treated as its dataset's grant.
The earlier network acquisition failure was resolved; the original GuitarSet
record response, ZIP files and selected recordings have now been inspected.

See [the rights and accuracy review](../../docs/music_rights_and_accuracy.md) for the
primary legal sources, claim audit and proposed OpenMIC evaluation contract.
No deployment or cloud spending occurred.
