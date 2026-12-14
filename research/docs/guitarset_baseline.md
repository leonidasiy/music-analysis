# First real-music baseline: GuitarSet acoustic tempo/key

Evaluated locally on 2026-10-20 using the real Flask upload route and all three
pinned models. All **12/12** uploads completed, but the reference key matched the
top result in only **4/12** recordings and appeared in the top five in **8/12**.
Median raw tempo error was **1.33%**, while five recordings had large tempo errors.
These are agreement counts on related acoustic excerpts, not general product
accuracy or evidence of professional reliability. No detector, threshold or
selection was tuned using these predictions.

## Rights and provenance

The original [GuitarSet v1.1.0 record](https://zenodo.org/records/3371780) and its
[API metadata](https://zenodo.org/api/records/3371780) identify the audio/JAMS
release and explicitly declare **CC BY 4.0**. The exact API response is retained
in `research/benchmarks/evidence/guitarset-zenodo-3371780.json`, with its hash and original
text embedded in the benchmark archive. This resolves the earlier acquisition
and missing-license-evidence limitation; it does not rely on Zenodo's default
license, a software license, a paper notice or a third-party mirror.

Attribution: **GuitarSet**, Qingyang Xi, Rachel M. Bittner, Johan Pauwels,
Xuzhou Ye and Juan P. Bello, v1.1.0, 2019,
[doi:10.5281/zenodo.3371780](https://doi.org/10.5281/zenodo.3371780).
Q. Xi et al., *GuitarSet: A Dataset for Guitar Transcription*, ISMIR 2018.
Audio and archived annotations are unmodified. Expected key labels respell flats
using enharmonically equivalent sharp names to match the engine; modes are kept.
No endorsement is implied. Retain credits, supplied notices, source/license links
and modification information when sharing the covered material. The
[CC BY 4.0 grant and disclaimer](https://creativecommons.org/licenses/by/4.0/legalcode.en)
cover the licensor's applicable rights and provide no ownership/noninfringement
warranty. Public examples and customer uploads still need their own review.

The original `annotation.zip` (39,132,574 bytes) and `audio_mono-mic.zip`
(656,927,981 bytes) both match the publisher's MD5 checksums. Their observed
SHA-256 hashes, exact URLs and selected member hashes are fixed in
[the manifest](../benchmarks/guitarset-pilot.json).
Original JAMS and the metadata/errata evidence are archived with each case.
[Reproduction commands and verified extraction](../benchmarks/README.md)
keep audio and JAMS in ignored `output/`, outside source control. No audio was
sent to an external analysis service and no paid/cloud computation ran.

## Selection, labels and exclusions

The fixed selection covers all six source performers, five source musical styles
(Bossa Nova, Funk, Jazz, Rock and Singer-Songwriter), and both comping/solo versions
of six selected lead sheets. Recordings are roughly 22–44 seconds. Selection
preceded predictions. These are acoustic guitar recordings; style names do not
make them dense/vocal/electronic production examples.

The [creators' description](https://guitarset.weebly.com/) explains that performers
share generated lead sheets/progression templates, with related comping and solo
versions. These twelve recordings are **not twelve independent compositions**.
The manifest groups entire progression families together: progression 1 is marked
`tuning` (4 cases), and 2/3 `evaluation` (8). No tuning occurred before this run.
All results are now visible: future tuning requires fresh data for an independent
validation claim. Absence from pretrained models' training data is unverified.

Reference tempo comes from the original JAMS `tempo` observation; global key from
`key_mode`. Both contain one whole-excerpt observation per selected case. These
are dataset references, not independently adjudicated perceptual truth. Source
confidence fields are not treated as calibrated probabilities. Original key
spellings and all annotations are retained. Relative/locally changing keys and
metrical alternatives may be musically defensible and need listening review.

The release links [timing errata](https://github.com/marl/GuitarSet/issues/5)
(`04_BN3-154-E_comp`, `04_Jazz1-200-B_comp`) and a
[duplicate-note report](https://github.com/marl/GuitarSet/issues/4)
(`02_Funk2-119-G_comp`). Those recordings are absent from this fixed selection;
we did not silently edit source annotations. Exact issue responses are retained.

Only tempo and key were scored. Chords have instructed versus performed methods;
the creators describe performed chords as derived from note annotations with
lead-sheet roots/segmentation. A timeline metric and annotation-method decision
are needed before scoring them. Instrument presence, meter, techniques and
sections are unscored; a dataset named GuitarSet is not an exhaustive annotation
of every sound audible in its recordings.

## Per-recording results

`Top 1` and `Top 5` indicate exact agreement with the dataset's global key after
enharmonic spelling conversion; they give no partial credit for related keys.
Tempo error is `abs(predicted / reference - 1)`. Half/double-aware error is archived
separately and does not treat thirds, triplets or all possible metrical readings
as matches. An HTTP success measures completed processing, not correct analysis.

| Recording | Split | Reference BPM | Predicted BPM | Raw tempo error | Original key | Top predicted key | Top 1 | Top 5 |
| --- | --- | ---: | ---: | ---: | --- | --- | --- | --- |
| 00_BN1-129-Eb_comp | tuning | 129 | 129.2 | 0.16% | Eb major | D# major | yes | yes |
| 00_BN1-129-Eb_solo | tuning | 129 | 129.2 | 0.16% | Eb major | G minor | no | no |
| 01_Funk2-108-Eb_comp | evaluation | 108 | 143.6 | 32.96% | Eb minor | G# minor | no | no |
| 01_Funk2-108-Eb_solo | evaluation | 108 | 143.6 | 32.96% | Eb minor | G# minor | no | no |
| 02_Jazz3-150-C_comp | evaluation | 150 | 152.0 | 1.33% | C major | A minor | no | yes |
| 02_Jazz3-150-C_solo | evaluation | 150 | 152.0 | 1.33% | C major | E minor | no | yes |
| 03_Rock1-130-A_comp | tuning | 130 | 129.2 | 0.62% | A major | A major | yes | yes |
| 03_Rock1-130-A_solo | tuning | 130 | 129.2 | 0.62% | A major | A minor | no | yes |
| 04_SS2-88-F_comp | evaluation | 88 | 129.2 | 46.82% | F minor | F minor | yes | yes |
| 04_SS2-88-F_solo | evaluation | 88 | 184.6 | 109.77% | F minor | D# major | no | no |
| 05_Rock3-117-Bb_comp | evaluation | 117 | 117.5 | 0.43% | Bb major | A# major | yes | yes |
| 05_Rock3-117-Bb_solo | evaluation | 117 | 78.3 | 33.08% | Bb major | G minor | no | yes |

| Subgroup | Cases | Top-1 key agreement | Top-5 coverage | Median raw tempo error |
| --- | ---: | ---: | ---: | ---: |
| Tuning progression | 4 | 2/4 | 3/4 | 0.39% |
| Evaluation progressions | 8 | 2/8 | 5/8 | 32.96% |
| Comping | 6 | 4/6 | 5/6 | 0.97% |
| Solo | 6 | 0/6 | 3/6 | 17.15% |

Subgroups overlap; do not add their denominators. Small and confounded style,
performer and progression groups cannot establish causal differences. The raw
maximum tempo error is 109.77%; for that 88→184.6 case, half/double-aware error
is 4.89%. Correcting octave interpretations alone would still leave the other
large errors. No new accuracy pass threshold was chosen after inspecting results.

## Failure review and product consequence

- Sparse guitar rhythms can yield a different pulse level. Both 108 BPM clips
  return 143.6 BPM, and a 117 BPM solo returns 78.3 BPM; these are not fixed by
  the current half/double metric. A low median alone would conceal these cases.
- Key profiles can favor related or different pitch centers. The two C-major
  Jazz clips return A minor and E minor; comping and solo readings often differ.
  Review reference intent and perceived tonality before labeling every mismatch
  an unequivocal musical error. Candidate coverage is not calibrated confidence.
- All six solo clips miss the dataset key at rank one in this sample. This is a
  workflow concern worth testing on more recordings, not a population estimate.
- Successful processing is not musical reliability. Existing report language is
  experimental, and now explicitly mentions substantial errors in this small
  acoustic benchmark. We withhold general accuracy and professional-reliability
  claims; no detector changes were made to improve this baseline retrospectively.

Next expand into rights-evidenced mixed/vocal/electronic music with compatible
annotations. [OpenMIC release inspection](openmic_release_inspection.md) identifies a CC BY 4.0
recording candidate pool; audio/partition verification, mapping and partial-label
scoring remain open. It cannot validate tempo/key. Add separate
licensed references and human adjudication for those tasks before changing public
claims. A3/A4's representative evaluation and Phase 0's overall exit remain open.

## Verification and artifact identity

The actual offline upload/model workflow completed 12/12, with 116.481 seconds
summed per-request wall time (8.559–11.614 seconds per request on this machine).
This is local timing, not Modal usage or a cloud cost estimate. Full schema-2
archive: `output/guitarset-baseline-2026-10-20.json` (ignored, owner-only 0600).
SHA-256: `4b6dd7fd2e79268545e182ac7b31ea065d2a115640b86aa668b356da60868d08`.
All saved metrics were recomputed without ML; source hashes, embedded manifest
hash and all original annotation/evidence hashes matched. Corpus checks verified
subgroup coverage, decoded mono WAVs, annotation derivation and progression split
isolation. The archive contains full predictions and evidence, not source audio.

The Node frontend checks passed after updating the report limitation text.
All 50 Python tests passed, including three new preparation tests: selected-only
extraction/repeatability, changed archive/member rejection and preservation of
changed destination files. Existing analyzer initialization emits unrelated
unclosed-JSON-file ResourceWarnings; these were not changed. No Docker build,
clean uncached model preparation, hosted checks, general-audience evaluation or
independent musical adjudication was performed. See the separate
[commercial release review](../../docs/commercial_licenses.md) and
[rights/privacy review](../../docs/music_rights_and_accuracy.md) for remaining release work.
