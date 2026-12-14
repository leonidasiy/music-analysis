# Slakh validation readiness and URMP alternative

Research date: 2026-10-21. This is a source/annotation readiness review, not an accuracy result or a new scoring policy. The initial research read small public pages, repository JSON and release API metadata without acquiring audio. The subsequent local BabySlakh acquisition and audit are recorded below; no inference, training or paid service ran.

## Recommendation

Keep Slakh eligible for a **separate synthetic instrument diagnostic**, as already proposed in [benchmark corpus](benchmark_corpus.md) and [rights and accuracy notes](../../docs/music_rights_and_accuracy.md). Its creators publish an explicit dataset grant; no directly conflicting noncommercial restriction was found in the inspected primary sources. BabySlakh is the smallest official acquisition candidate. Do not use it as replacement evidence for real-recording accuracy, or automatically turn MIDI programs into exhaustive audible-instrument labels.

Investigate URMP next for a real-recording complement. Its dataset-specific Dryad record has a CC0 grant and its creators describe recording the musicians themselves. First retrieve its separately published documentation/package notices and establish a reproducible excerpt annotation audit. Download access remains partly unverified. Neither candidate currently supplies a ready, validated label mask in Sonic Microscopy's vocabulary.

## Slakh releases, grant and access

The [creator project source](https://github.com/ethman/Slakh/blob/bc84207152469a207aa998d9460d9f7ac49c96a9/README.md#license) identifies **Slakh2100 and Flakh2100 as CC BY 4.0 datasets**, and asks users to cite Ethan Manilow, Gordon Wichern, Prem Seetharaman and Jonathan Le Roux, *Cutting Music Source Separation Some Slakh: A Dataset to Study the Impact of Training Data Quality and Quantity*, WASPAA 2019. This is a content grant, separate from the code's MIT license. Preserve creator credits, release DOI/license and excerpt/resampling modifications in any future manifest. The [original paper](https://arxiv.org/abs/1909.08494) describes synthetic sample-based mixtures, not recordings of full live performances.

The exact official download metadata inspected was:

| Resource | Exact version / file | Bytes and publisher MD5 |
| --- | --- | --- |
| [Slakh2100 record](https://zenodo.org/records/4599666), [API](https://zenodo.org/api/records/4599666) | DOI `10.5281/zenodo.4599666`; API version string literally `slack2100-redux` (publisher spelling); `slakh2100_flac_redux.tar.gz` | 104,322,767,708; `f4b71b6c45ac9b506f59788456b3f0c4` |
| [BabySlakh record](https://zenodo.org/records/4603870), [API](https://zenodo.org/api/records/4603870) | DOI `10.5281/zenodo.4603870`; landing page says v2, API has no explicit version field; `babyslakh_16k.tar.gz` | 882,818,115; `311096dc2bde7d61c97e930edbfc7f78` |

Both APIs explicitly return `metadata.license.id = cc-by-4.0`. BabySlakh contains Track00001–Track00020, with 16 kHz WAV audio; the full release uses mono 44.1 kHz/16-bit FLAC. Each inspected release API advertises one compressed archive, not per-track downloads. Consequently the official small subset avoids the roughly 104 GB download, but selecting a few archive members does not itself imply proportionally small network transfer. At this initial research stage, archive integrity, member paths, package notices and audio had not been checked; the subsequent BabySlakh audit below supersedes that acquisition status. [BabySlakh description](https://zenodo.org/records/4603870), [full release description](https://zenodo.org/records/4599666).

The [upstream Lakh creator](https://colinraffel.com/projects/lmd/#license) also publishes a CC BY 4.0 collection grant, but states that the MIDI files were scraped from public internet sources, that he did not transcribe them, and that inconsistent copyright metadata prevents reliable individual authorship attribution. Preserve this provenance limitation; do not claim independently verified composition/arrangement clearance. This is not evidence of a conflicting Slakh restriction or a reason to reject metadata-only inspection. It also does not authorize importing unrelated commercial recordings or redistributing Kontakt sound libraries.

Flakh uses the same source MIDI with FluidSynth/TimGM6mb. The creator explains that its noise/normalization behavior required a different mixing process; the unsplit MIDI is rendered for its mixture. Its stems must therefore not silently inherit Slakh's sum-of-stems assumption. No separately downloadable official Flakh archive/version/checksum was verified in this review; the [generation repository](https://github.com/ethman/slakh-generation#flakh--using-fluidsynth) says its Flakh generation scripts are not released there. Do not synthesize a substitute and call it the published release. [Creator construction description](https://github.com/ethman/Slakh/blob/bc84207152469a207aa998d9460d9f7ac49c96a9/README.md#flakh).

## Duplicate control and annotation limits

The [creator split documentation](https://github.com/ethman/slakh-utils/blob/3f62d6a4b0e5952237dd5178ac3513e42161ec0a/splits/README.md) distinguishes:

- `Slakh2100-orig`: original splits with MIDI duplicates across partitions.
- `Slakh2100-split2`: all 2,100 tracks retained, duplicate MIDI grouped into one partition; 1,500/375/225 train/validation/test.
- `Slakh2100-redux`: 1,710 retained tracks, 1,289/270/151; duplicate copies omitted. The Zenodo archive still contains an `omitted` directory, so “redux archive” does not mean every contained track is eligible.

Freeze the publisher split and duplicate maps rather than split clips randomly. A metadata-only check of [pinned `duplicates.json`](https://raw.githubusercontent.com/ethman/slakh-utils/3f62d6a4b0e5952237dd5178ac3513e42161ec0a/splits/duplicates.json) found 20 distinct source MIDI IDs in BabySlakh's first 20 tracks, but seven tracks have partners elsewhere: 00004→01939; 00009→01728/00450; 00010→00049; 00011→00470; 00013→00521; 00014→00256; 00017→00299. This checks published exact-MIDI groups, not all near duplicates or pretrained model overlap. Retrieved bytes had SHA-256 `7ef78e04fea1d14b9fdc95a9759d53e82b036c69d7bdd584f12029f265b19128`.

The [metadata schema](https://github.com/ethman/slakh-utils/blob/3f62d6a4b0e5952237dd5178ac3513e42161ec0a/README.md#metadata) supplies source UUID, stem names, `audio_rendered`, `midi_saved`, `inst_class`, `is_drum`, `program_num`, program/patch names, integrated loudness and gains. Source ordering is not guaranteed, and the original combined MIDI can differ from the per-stem MIDI actually rendered. Prefer the latter for timing. These describe generation provenance; they do not establish that a stem is active or perceptually identifiable in a chosen crop. Some sources were skipped.

The [publisher program table](https://github.com/ethman/slakh-utils/blob/3f62d6a4b0e5952237dd5178ac3513e42161ec0a/midi_inst_values/general_midi_inst_0based.json) uses zero-based program keys and a separate synthetic drum entry, including broad categories such as Piano, Guitar and Bass. Mapping those to acoustic/electric subtypes or individual drum instruments requires patch/audio evidence. Do not equate a broad program class with every child label in our existing report taxonomy.

Before scoring, the smallest complete audit is:

1. Freeze exact release/API/license bytes, creator credit, source MIDI UUID, publisher split/duplicate group, selected member names and hashes. Inspect notices and reject any concrete incompatible terms or integrity mismatch; do not invent a legal gate absent such evidence.
2. Inspect one mixture with **all its rendered stems**, matched per-stem MIDI and metadata. Verify sample alignment and mixture construction before using stem evidence. Record exact crop times, resampling and all exclusions before model inference.
3. Review active stems and mixture audibility for that crop, independently of predictions. Retain ambiguous or unmappable labels as unknown. A silent crop from one stem does not prove that another stem/patch cannot emit that category; MIDI inclusion alone does not prove an audible positive.
4. Produce an explicit proposed mapping/observed-label mask and have its semantics reviewed before introducing absence or audibility scoring. Preserve existing report names/families and score rules. If only source identity is justified, report positive-target diagnostics, without invented false positives or ranking AP.
5. Freeze development/validation groups by source MIDI before any prompt selection; keep full predictions and annotation decisions. Treat first-20 convenience sampling and synthetic production as limitations, even if measured improvement exceeds 5% relative.

Defer scoring if stem alignment, rendered identity, excerpt audibility or category mapping cannot be supported. A new human-audibility threshold or different definition of “instrument present” would be a standards decision, not a routine corpus import.

## URMP: real-recording alternative

The [creator page](https://labsites.rochester.edu/air/projects/URMP.html) describes 44 classical ensemble arrangements assembled from individually recorded performances. This is actual acoustic performance audio, but it is not an unrestricted genre/population sample or a simultaneous live ensemble. Its linked [documentation](https://labsites.rochester.edu/air/projects/URMP/URMP_doc.pdf), last updated February 2018, gives the full piece/track roster, `AuMix`/`AuSep` naming, 48 kHz/24-bit mono audio, per-track note onsets/pitches/durations and pitch trajectories. Its 13 instrument names are violin, viola, cello, double bass, flute, oboe, clarinet, saxophone, bassoon, trumpet, horn, trombone and tuba. No percussion/vocal roster or canonical train/test split was found in the inspected creator documentation.

The [dataset-specific API](https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.ng3r749) returns DOI `10.5061/dryad.ng3r749`, dataset ID **27408**, version **1**, version/resource ID **27489**, publication date 2019-03-20 and **CC0-1.0**. Its abstract explicitly includes individual audio recordings and mixed audio/video, and the record lists the deposited archive; this grant is attached to that dataset, not inferred from a generic website footer. The landing page's Dataset JSON-LD independently attaches the same license. [Record](https://datadryad.org/dataset/doi%3A10.5061/dryad.ng3r749).

| File metadata | Exact size / publisher MD5 | Download endpoint advertised by API |
| --- | --- | --- |
| [`Dataset.tar.gz`, file 99348](https://datadryad.org/api/v2/files/99348) | 12,097,672,571 bytes; `8452b1a734fad6f3c10bd19940bc09b4` | `https://datadryad.org/api/v2/files/99348/download` |
| [`README_for_Dataset.tar.pdf`, file 99349](https://datadryad.org/api/v2/files/99349) | 168,924 bytes; `6b29bc5744a7b013f79f3baf57b4913a` | `https://datadryad.org/api/v2/files/99349/download` |

The [current Dryad terms](https://datadryad.org/terms#terms), updated May 20, 2025, distinguish submitted datasets under CC0 from other site content under CC BY, and require submitter authority/noninfringement representations. They disclaim Dryad's own warranties. These current terms are supporting context, not a claim that the exact wording applied to the 2019 submission. The [creator paper §IV](https://bochenli.github.io/publication/li2018creating.pdf) states that the 22 instrumentalists signed consent forms and were compensated. It also says the 44 arrangements derive from 28 pieces/19 composers and selected/rearranged 8notes scores. The consent forms themselves and individual score rights were not inspected; do not claim every underlying right independently verified.

The creator page contains a [sample ZIP link](https://labsites.rochester.edu/air/datasets/URMP_sample.zip), but a HEAD check returned **HTTP 404** during this review. It is an unavailable link, not a verified small acquisition route. The separately accessible roster PDF still permits metadata-only inspection. The Dryad landing README endpoint (`/downloads/file_stream/99349`) returned HTTP 403; its API download returned HTTP 401 in this research process. The API 401 was also observed independently; retained evidence includes [request status](../../output/urmp-discovery/document-requests.json), [dataset metadata](../../output/urmp-discovery/dataset.json), [archive metadata](../../output/urmp-discovery/file-99348.json) and [README metadata](../../output/urmp-discovery/file-99349.json). Its saved [creator PDF](../../output/urmp-discovery/creator-document.pdf) is 168,944 bytes, SHA-256 `4d5b738821717effe0bd50b1243f4ab33ecb119a6e32fffd6a1175f1b30ec10d`; the deposited README is advertised as 168,924 bytes. These are not byte-identical files. Archive-internal restrictions/notices remain uninspected; no such restriction was found or inferred. No credentials, registration form or access controls were bypassed.

URMP's note/F0 annotations can identify candidate active intervals, but do not replace a review of audible instruments in the mixture. Group arrangements of the same piece together; check shared performers and reused stems before creating a supposedly independent split. Repeated composition titles are already visible in the roster. Preserve unsupported viola/tuba or ambiguous generic saxophone labels as unscored where the current vocabulary cannot express the source identity accurately. The next concrete step is a bounded metadata/package-notice inspection and one full stem/mixture annotation audit, then a proposed frozen mapping/mask for review. Do not run inference first and choose crops based on the resulting errors.

At the end of that initial research, Slakh/BabySlakh archive contents, URMP package notices and actual recordings remained unverified. No real-recording accuracy result or legal clearance conclusion follows from that review.

## Acquired BabySlakh archive audit

The subsequent download of the exact official BabySlakh archive
completes locally. Its **882,818,115 bytes** match the publisher MD5
`311096dc2bde7d61c97e930edbfc7f78`; observed SHA-256 is
`6490dc83d8b59ccbe7e9e0304023af8e585d2065f9a5f5921952a273fac4a9b0`.
The [saved release response](../../output/babyslakh-discovery/zenodo-4603870.json)
preserves the dataset-specific CC BY 4.0 declaration. Attribution and the source
MIDI provenance limitations above still apply. Audio is not redistributed.

Streaming inspection hashes all 487 regular files in 548 members, checks safe
relative paths and rejects links; no `extractall` is used. The archive contains
20 track metadata files, **229 actual PCM WAV files** (20 mixtures and 209
stems), 233 MIDI files, and five verified AppleDouble metadata sidecars.
Four sidecars have `.wav` extensions; the fifth is `._metadata.yaml`. Extension
counts alone therefore overstate audio. No README/license/copying/notice-named
member was found; no conflicting internal notice was observed. This does not
independently clear every underlying composition, patch or recording right.

The audit exposes reference-data problems before predictions:

- Every one of the 20 tracks sets all `audio_rendered` and `midi_saved` flags to
  false despite containing stem audio and MIDI. Those flags cannot select actual
  rendered sources in this package.
- Four per-stem MIDI files have no matching stem WAV: Track00014/S11,
  Track00015/S06, and Track00016/S12/S14. No actual stem WAV lacks corresponding
  MIDI. All present stem identifiers are represented in their track metadata.
- All WAV headers agree with their own mixture's sample count, mono 16 kHz
  format and 16-bit sample width. Header alignment alone does not establish
  musical synchronization, active intervals or audibility.

Track00001's full mixture and all ten actual stems are decoded locally:
3,864,916 samples each, **241.55725 seconds**. Their decoded sum is close to,
but **not exactly equal to**, the mixture: maximum absolute residual
0.000396728515625 and residual RMS 0.0001766396543728577, versus mixture RMS
0.10025841288140078. These are observed normalized sample differences; no
unverified quantization or resampling explanation is adopted. The audit does
not test all tracks' sample-level construction, per-stem MIDI timing, perceptual
masking or musical label correctness.

Preserved owner-only evidence under ignored `output/babyslakh-discovery/`:

| Artifact | SHA-256 |
| --- | --- |
| `archive-audit.json` | `f1d547f7ec7d0f607d359c372b2729087fd60f89260d787ab74483a7ff2be336` |
| `file-header-audit.json` | `7d020a3e7eef2257e5bcd67c4aeff7f0cc62d59b721474c67d2ac49bf453e4c2` |

Both archives embed their drivers. `output/audit_babyslakh_archive.py` rechecks
the complete archive MD5/SHA, hashes members and decodes Track00001.
`output/check_babyslakh_file_headers.py` checks all media headers, sidecar magic,
metadata hashes, stem identities and discrepancies against that inventory.
Its initial streaming-wave attempt failed because Python's WAV reader needed a
seekable input; the completed run uses one member's bytes in memory. No reference
labels or package data were changed to make the check pass.

Next inspect per-stem MIDI identities/timing and propose a supported source
mapping independently of model predictions. Do not turn missing WAVs, false
metadata flags or broad MIDI categories into absence labels. Any new audibility
or negative-label standard still needs the owner's review. Synthetic diagnostics
remain separate from real-recording validation; URMP audio/package access and
MusicNet individual-source rights remain unresolved.

## Packaged MIDI identity and timing audit

The next local audit parses **all 233 supplied MIDI files**: 20 original combined
files and 213 per-stem files, of which 209 have actual audio. Nine files use
standard MIDI format 0 and 224 use format 1. All use supported positive PPQN
timing. Original combined files remain separate evidence; they are not substituted
for per-stem rendered-source MIDI.

Across per-stem files, observed program events agree with each non-drum metadata
program, and note-channel evidence agrees with the drum flags. No stem has a
program change after tick zero or an empty note-on stream. The **112,135 note-on
events and 112,135 note-off events** also balance by channel/pitch in temporal
order, with no unmatched offs or unclosed ons. These findings support source-file
identity; a MIDI program number still does not establish the timbre of its sampled
patch or the instrument's perceptual presence in a mixture.

Tempo changes are integrated from ticks into seconds. Every audio-backed stem's
final MIDI note-off is within its WAV duration. This checks file extents, not
sample-accurate MIDI/audio synchronization. There are **1,677 sustain-controller
events**, including 827 with nonzero values. Note-off time must not be reused as
acoustic sound-end time: pedal state, sample releases and effects remain outside
this event audit. No crop, audible-positive mask, absence label, new vocabulary
mapping or accuracy metric is adopted.

No MIDI dependency was added. The local reader validates chunk lengths, track
counts, variable-length integers, channel data, running status, tempo events and
end-of-track markers; unsupported asynchronous/SMPTE data or conflicting tempos
would fail with the member path. Hand-built fixtures cover running-status
velocity-zero offs, a tempo change, empty notes, malformed/truncated data and
the maximum standard variable-length integer. The official
[MIDI specification page](https://midi.org/standard-midi-files-specification) and
the publisher's [Mido reader implementation](https://github.com/mido/mido/blob/main/mido/midifiles/midifiles.py)
were consulted; neither is added to the application.

A separate verifier recomputes event counts and channel/pitch balances and uses
exact rational tempo integration to check times within 1 ns. It checks all
member hashes against the prior archive inventory and conserves the 233/213/209
file counts. It **shares the parsed event stream**, so this is independent
reduction verification, not a second binary MIDI decoder or an audio-alignment
test.

Owner-only evidence under ignored `output/babyslakh-discovery/`:

| Artifact | SHA-256 |
| --- | --- |
| `midi-audit-protocol.json` | `6abd46f622e2ba11e876a26fa357b702a1b9e4d52614a85f7bd734942516a745` |
| `midi-audit.json` | `f2aa2b8a3ad1308a5323e4ac4e7b71b351d0b1c4efc2f89e4cdcf202cc82cdb4` |
| `midi-audit-verification.json` | `fa8b5fee46fae2c7cd758a199a4eee30dc7ec6adac7b0080ede6fb5266d9ad96` |

Drivers are `output/audit_babyslakh_midi.py` and
`output/verify_babyslakh_midi_summary.py`; their complete sources are embedded
in the corresponding artifacts. Production engine bytes remain unchanged.
The remaining annotation task is a prediction-independent source/patch and
MIDI/audio alignment review, followed by an explicit proposed mapping for any
scored diagnostic. Real-recording validation and release-rights limitations above
remain open; no model inference, training, redistribution or cloud work ran.

## Full waveform and creator patch audit

The next audit decodes **all 229 actual WAVs**, checks their original member
hashes and compares all 20 mixtures with their 209 present stems. Every decoded
file is mono 16 kHz PCM16 and contains digital nonzero samples. This establishes
file contents, not perceptual audibility or correctness of instrument labels.
All 226 metadata stem declarations are retained separately:

```mermaid
flowchart LR
    A[226 metadata stems] --> B[209 WAV plus MIDI]
    A --> C[4 MIDI without WAV]
    A --> D[13 metadata only]
    B --> E[209 named patches; decoded nonzero audio]
    D --> F[Literal patch name None; no WAV or per-stem MIDI]
    E --> G[Audible interval and benchmark mapping review remains]
```

The thirteen metadata-only entries account for **every** literal `plugin_name:
"None"`; none of the 209 actual audio stems has that patch value. They must not
be scored as audible positives from their metadata program alone. The four
missing WAVs noted earlier remain a separate package discrepancy; neither kind
of missing source creates an exhaustive negative label for the mixture.

Three full tracks exceed the already approved 300-second pilot limit:

| Track | Exact decoded duration |
| --- | ---: |
| Track00012 | 307.7456875 seconds |
| Track00017 | 313.7480625 seconds |
| Track00020 | 347.7536875 seconds |

The other 17 fit that limit. This audit reads all files locally; it does not crop
tracks, alter the pilot limit or admit a benchmark selection. Any later crop
needs its own reference review rather than inheriting whole-track MIDI labels.

### Digital sample extents and mixture construction

For each audio-backed stem, exact rational tempo integration locates its first
MIDI note-on and final note-off. Digital nonzero sample times are compared without
a fitted tolerance or amplitude threshold:

- **101/209** stems have nonzero samples before the first MIDI note-on.
- **208/209** have nonzero samples at or after the final note-off.
- First-nonzero minus first-note-on offsets range from **−4.660192** to
  **+22.0673779167 seconds**; 101 are negative, three zero and 105 positive.
- Last-nonzero-end minus final-note-off offsets range from **−6.2327330208** to
  **+12.544943875 seconds**. The sample end is exclusive.

These are digital extents, not measured attack delays, audible sound boundaries
or proof that every internal event is aligned or misaligned. Low-level noise,
rendered note behavior, release, effects and synchronization have not been
separated as causes. The earlier sustain-event caveat still applies. A nonzero
sample is not a listening judgment, and note-off is not acoustic sound end.

All 20 mixtures have the same sample count as each of their own stems, but none
is the exact integer-sample sum of its packaged stems. Signed residuals across
tracks range from **−1 to +17 PCM16 sample units** (maximum absolute normalized
difference `17/32768 = 0.000518798828125`). Complete per-track residual histograms,
squared sums and hashes are preserved. Track00001's earlier residual result is
consistent with this audit. No unverified quantization/resampling explanation or
new acceptable-error threshold is adopted.

### Creator catalog and numbering evidence

All 226 declared program names/classes match the previously pinned publisher
[General MIDI lookup](https://github.com/ethman/slakh-utils/blob/3f62d6a4b0e5952237dd5178ac3513e42161ec0a/midi_inst_values/general_midi_inst_0based.json).
Its entry 128 is the creator's drum sentinel, not an extra standard MIDI program.
This lookup validates metadata spelling/number consistency; it does not establish
the rendered patch's perceptual identity.

The separate pinned generation-source review uses commit
`e6454eb57a3683b99cdd16695fe652f83b75bb14` and the creator's
[strict patch definitions](https://github.com/ethman/slakh-generation/blob/e6454eb57a3683b99cdd16695fe652f83b75bb14/instr_defs_metadata/komplete_strict.json).
All **87 distinct audio-backed patch names** occur in that catalog. A literal
catalog-program comparison fails for 101/209 audio sources; applying the
generator's documented `max(program − 1, 0)` conversion makes **all 209 pairs
consistent**. Both literal and converted role lists remain in the artifact.
This is nominal configuration evidence, not proof that this exact example file,
configuration and commit produced the release. Do not reinterpret those 101
literal mismatches as erroneous source labels or model mistakes.

The pinned [generator](https://github.com/ethman/slakh-generation/blob/e6454eb57a3683b99cdd16695fe652f83b75bb14/render_by_instrument.py)
sets the string `"None"` and skips before writing per-stem MIDI when no patch
definition is available, consistent with the thirteen metadata-only entries.
It supplies patch selection/provenance context, not independent timbre or
audibility adjudication. No source category is mapped into Sonic Microscopy's
vocabulary in this audit, and no instrument accuracy number is produced.

### Verification and next boundary

A second decoder uses Python's standard-library WAV reader rather than
SoundFile, verifies all PCM bytes, independently computes sample statistics from
histograms, and reconstructs every mixture residual with int32 sums. It checks
exact sample bounds against separately integrated rational MIDI event times.
All **229 files, 20 mixtures and 226 metadata identities** pass. This shares the
previously audited MIDI parser output; it is not a second binary MIDI parser or
an internal-note alignment/listening test.

The patch verifier independently builds inverted program/patch membership sets,
checks all identities and verifies five downloaded source files against their
Git blob identities. An initial assertion assumed a commit-alias tree response
would carry the canonical tree ID; a separately retrieved canonical tree proves
the same complete entries. The initial verifier source is preserved. No source
data or candidate interpretation changed for that correction.

Owner-only artifacts under ignored `output/babyslakh-discovery/`:

| Artifact | SHA-256 |
| --- | --- |
| `waveform-audit-protocol.json` | `7303944446af5a8980a14882cc2dfe942974ce1f08b28b1976ce157275f8e487` |
| `waveform-audit.json` | `88215709223bddc9e5269d410deb9d54cb7e78bbfec44c476668c5ec5256ac5f` |
| `waveform-audit-verification.json` | `a3e650d73a185568053d4e61527452ab588ebfd8945ed079a7e45acac0e5d17a` |
| `patch-catalog-audit.json` | `f41baf92f490bfcb2f66d22957a9830db7f0d5106f52f39659466ea36ff377b1` |
| `patch-catalog-verification.json` | `9dcf19324eb216f1a32e31fb65f9bbcc1e2c826631579e383d63878fc89053b4` |

Drivers are `output/audit_babyslakh_waveforms.py`,
`output/verify_babyslakh_waveforms.py`, `output/audit_babyslakh_patch_catalog.py`
and `output/verify_babyslakh_patch_catalog.py`; complete sources are embedded.
The source API responses, definitions, generator, README and license snapshots
are retained under `generation-source/`. No sample libraries are downloaded or
redistributed. Existing dataset attribution and underlying-rights limits remain;
this source-code review adds no commercial release clearance.

Next review supported rendered-source identities and internal-event/audio
alignment before proposing a crop/positive-label mask. Any audibility, absence
or vocabulary standard still needs separate review. No model inference, training,
application change, app-test rerun or cloud work occurs. Engine SHA-256 remains
`58e0e2047901f54bdc1b31b8d14d19374a1783e34f6a17cd8378e41d6da6eac9`;
real-recording accuracy and whole-platform convergence remain unestablished.
