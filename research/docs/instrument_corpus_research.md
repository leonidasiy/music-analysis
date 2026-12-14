# Additional instrument-corpus research

Checked 2026-10-21 against publisher/author sources. This note addresses the
evaluation-data gap after the [175-recording OpenMIC baseline](openmic_quality_expansion.md).
It changes no production model, instrument standard or scoring policy.

## Recommendation

Use **TinySOL as a separate isolated-note diagnostic**, retaining its official
folds and provenance. It offers clear content-license evidence and known source
identity; it cannot establish accuracy on mixed commercial music. Keep the
existing OpenMIC sparse-label benchmark unchanged. **Do not import IRMAS** into
this commercial-development workflow without suitable permission. **OpenPIR
needs an annotation/timing audit** before measurement; it does not supply missing
instrument-absence labels for the current task.

## TinySOL: suitable for a bounded diagnostic

The [version-specific release, DOI 10.5281/zenodo.3685367](https://zenodo.org/records/3685367)
is version 6.0: 2,913 isolated ordinary-technique notes from 14 orchestral
instruments, described as 2–10 seconds each, mono 44.1 kHz/16-bit WAV. It provides five folds
balanced for instrumentation, pitch and dynamics. Some samples were retuned or
transposed; preserve these flags when interpreting errors. Its conditions
explicitly license the **dataset and contents under CC BY 4.0**, and record IRCAM
authorization to publish this SOL subset. This is evidence about recordings as
well as annotations, not merely the repository's descriptive metadata. The
release warns that other SOL subsets have different terms.

The API lists a **1,026,917,185-byte audio archive** (MD5
`36030a7fe389da86c3419e5ee48e3b7f`) and 317,576-byte CSV (MD5
`a86c9bb115f69e61f2f25872e397fc4a`). Pin this version rather than the
[concept DOI](https://doi.org/10.5281/zenodo.3633012) or an older description
mentioning 2,478 clips. CSV verification confirms
2,913 rows, 14 instruments and five folds.
The parent's completed [216-clip diagnostic](tinysol_baseline.md) measures selected
WAV durations of 1.315–12.135 seconds; use actual file properties rather than
treating the approximate description as a duration contract. Its current output
vocabulary lacks Tuba and Viola; those source identities remain unsupported.

**Interpretation:** isolated source identity supports instrument-detection
diagnostics without new mixture annotations. It does not test masking, simultaneous
instruments, changing instrumentation, drums, guitar, electronic timbres or
general-audience prevalence. Record any proposed mapping explicitly; avoid
silently treating a broad predicted family as a correctly recognized instrument.
Keep folds distinct before looking at predictions; these studio notes do not
establish independent performers, recording environments or pretraining exclusion.

## IRMAS: exclude pending permission

The [official UPF conditions](https://www.upf.edu/web/mtg/irmas) restrict use to
non-commercial purposes, say not to redistribute or modify, and link CC
BY-NC-SA 3.0. The additional wording and linked license are not fully aligned;
do not resolve that ambiguity by assuming broader rights. A free preview does
not by itself establish that a development evaluation is non-commercial.

IRMAS training has 6,705 three-second excerpts labeled with one **predominant**
target; other instruments may be audible. Testing has 2,874 excerpts of 5–20
seconds, potentially multiple predominant labels, restricted to 11 pitched/voice
classes; bass and percussion are outside those annotations. These are not
exhaustive presence/absence labels. Its [publisher release](https://zenodo.org/records/1290750)
lists roughly **11 GB** of compressed downloads: training 3.2 GB and testing
parts 2.3/3.4/2.1 GB. No audio was downloaded for this research.

## OpenPIR: promising labels, different task and unresolved timing

The [author dataset card](https://huggingface.co/datasets/charisreneec/OpenPIR)
licenses its new predominant-instrument/genre labels **CC BY 4.0**. Reused
artist/album metadata and underlying OpenMIC/FMA recordings retain their source
terms; this grant is not blanket relicensing of every recording. Audio is not
included. Reuse our existing OpenMIC archive, admitting only individually
rights-verified recordings and preserving source credits.

At [revision 30c1b021975c641300b03b4070dc1a521694e315](https://huggingface.co/datasets/charisreneec/OpenPIR/tree/30c1b021975c641300b03b4070dc1a521694e315),
metadata is **384,456 bytes / 1,228 records**. Direct inspection finds nine fields
and no time-boundary fields. The card describes manual start/stop selection when
predominance holds for only part of a recording. Resolve that discrepancy before
assuming annotations apply to an entire ten-second source clip.

These labels cover 11 predominant classes plus “other instrument,” after
candidate/genre filtering; unlabeled instruments can still be audible. The
[author GitHub README](https://github.com/charisrenee/InstrumentRecognitionWithDiffusion)
says 1,234 clips, differing from the pinned metadata. Preserve both provenance
and actual counts. OpenPIR reuses OpenMIC recordings, so audit overlap with all
175 inspected IDs, source tracks and artists. It is not automatically an
independent evaluation set or a substitute for sparse presence scoring.

## Attribution and next measurement

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) permits commercial
sharing/adaptation subject to its conditions. When sharing licensed material,
retain supplied creator/attribution parties, copyright/license/disclaimer notices,
source and license links, and indicate modifications; imply no endorsement and
add no downstream legal/technical restrictions. The [legal code](https://creativecommons.org/licenses/by/4.0/legalcode.en)
grants only rights the licensor can grant and provides no warranty. A Zenodo API
metadata license alone does not establish audio rights. These findings are
source-backed admission evidence, not blanket release clearance or legal advice.

The parent has now archived TinySOL release/CSV evidence, verified publisher
checksums and safe extraction, frozen a diagnostic manifest/mapping, and completed
all 216 local analyses plus independent checks. Report per-instrument source
scores and final displayed results separately. Keep isolated-note results apart
from OpenMIC mixture results; do not use them alone to approve a >5% improvement
for general music. New scoring semantics, negative-label policies or changes to
the section's purpose require the owner's decision first.

No audio, model or dependency was downloaded by this research task; no inference,
training, paid work or application change ran. The parent task separately fetched
TinySOL release evidence/metadata and then ran the separate licensed baseline.
No direct contact with dataset authors was
made; IRMAS permission and OpenPIR timing/label completeness remain unresolved.


## After the retained-query refinement

The [retained CLAP refinement](clap_family_descriptions.md) is now applied locally.
All 295 selected OpenMIC clips are inspected; its census finds no usable untouched
binary observations under the current artist/track/license/annotation policy.
Another source is needed for subsequent independent instrument promotion.
The [MusicNet metadata audit](musicnet_validation_readiness.md) retains its
recording-level rights and annotation limitations rather than admitting a whole
release from its metadata license. The [Slakh/URMP review](slakh_validation_readiness.md) keeps BabySlakh eligible
for a separate synthetic diagnostic, identifies dataset-specific CC0 evidence for
URMP, and records actual access and annotation limits. Synthetic mixtures and
real recorded ensembles must retain separate claims.
The subsequent [BabySlakh acquisition audit](slakh_validation_readiness.md#acquired-babyslakh-archive-audit)
verifies the publisher checksum, actual file inventory and media headers, then
decodes one mixture and its ten stems. All 20 tracks' rendered/saved flags
contradict actual files; four MIDI sources have no stem audio. Keep this source
evidence separate from unestablished audible-instrument labels and accuracy.
