# MusicNet validation readiness

Checked 2026-10-21. **Conditional, not admitted.** No MusicNet audio, note
annotations, model, or new accuracy result was acquired. This is a source and
metadata audit after the current OpenMIC validation pool was exhausted.

## Primary release and observed metadata

The [original version 1.0 release](https://zenodo.org/records/5120004) describes
real classical performances with score-aligned instrument/note annotations and
reports an estimated 4% labeling error. Its
[record API](https://zenodo.org/api/records/5120004) declares CC BY 4.0, while the
description distinguishes underlying Creative Commons and public-domain recordings.
This supports further inspection; it is not our individual-recording admission
manifest or a new source of definitive instrument-absence labels.

The publisher-MD5-verified
[metadata CSV](https://zenodo.org/api/records/5120004/files/musicnet_metadata.csv/content)
contains **330 unique recording IDs, 32 distinct source strings and 21 ensemble
strings**. Its fields are `id`, `composer`, `composition`, `movement`, `ensemble`,
`source`, `transcriber`, `catalog_name` and `seconds`. There is no per-recording
license URL or recording-source URL. Names of performers, sources or ensembles
alone do not establish a particular recording grant or time-local audibility.

Observed duration metadata puts 130 recordings within the existing 300-second
pilot cap and 200 above it. This is not a decoded-duration check. The original
WAV/note archive is 11,097,394,998 bytes; reference MIDI is a separate 2,601,302-byte
archive. Only the 43,775-byte metadata file and small release JSON were downloaded.
No audio archive prefix, excerpt or transcoding is claimed.

## Concrete rights and measurement limits

One source named in the release description, the Isabella Stewart Gardner Museum,
currently publishes its music library under **CC BY-NC-ND 4.0** with commercial-use
and modification restrictions. See its
[own audio terms](https://www.gardnermuseum.org/organization/rights-reproductions).
This is a specific reason to trace original recording grants instead of treating
all MusicNet audio as newly relicensed by a repository metadata field. It does
**not** identify which individual MusicNet files are covered by those current
terms, invalidate historical irrevocable grants, or establish that the entire
release is unusable. Existing project policy excludes unresolved NC material
from this commercial-development workflow.

Likewise, a note not present in an aligned score does not automatically prove
that an instrument is inaudible. Alignment errors, omitted parts, note tails and
ensemble-name ambiguity must remain separate from our model's errors. Do not
fabricate OpenMIC-style crowd response counts, declare unlisted classes negative,
or reuse OpenMIC's individual-license validator by falsifying its metadata.

The existing `project_scores`/AP computations can score explicit supported
observations, but `benchmark_instruments.validate_manifest` deliberately validates
the OpenMIC source contract. A future MusicNet collector needs its own source
validation and an agreed annotation projection before comparisons, while keeping
the existing OpenMIC benchmark intact. No section purpose, negative-label policy,
reference tolerance or production instrument vocabulary changes here.

## Next action and preserved evidence

Keep MusicNet behind a **per-recording provenance and annotation audit**. Establish
an original commercially compatible recording grant for each proposed source,
then verify actual audio/annotation identities and assess label coverage. Freeze
source/work/performance group exclusions and excerpt boundaries before predictions.
Unresolved rows remain unadmitted; do not replace them with an unreviewed mirror
or assume a derivative release fixes upstream rights.

Local ignored evidence:

| Path in `output/musicnet-discovery/` | SHA-256 |
| --- | --- |
| `zenodo-5120004.json` | `1de9ea2c1de3e6ca3b97fe615039bfb341d30464410a1b380018a0674cc88ac5` |
| `musicnet_metadata.csv` | `1308d938bafb594e3b0471f2bdda3630da352f881857f265f92114cf398de7ca` |
| `inspection.json` | `bf3282b649be0dfe822c350c1ed15d9089718d464dd27237ef9d02e5b7f01da7` |

The CSV matches publisher MD5 `1caef62cee9c875235e62aac368b49d8`.
`output/inspect_musicnet_metadata.py` asserts the source file list, checksums,
unique IDs, field schema, durations and count conservation; its source is embedded
in the inspection artifact. Output creation is exclusive. The original recording
archive MD5 is published but **not locally verified**, since no archive was fetched.

Attribution for future admitted material must preserve its original recording
credits and grants as well as the dataset authors: John Thickstun, Zaid Harchaoui
and Sham M. Kakade, *Learning Features of Music from Scratch*, ICLR 2017;
[original paper](https://arxiv.org/abs/1611.09827). This research is not a commercial
release clearance. No contact, new account, audio inference, training, deployment,
paid service, application change or benchmark-scoring change occurred.
