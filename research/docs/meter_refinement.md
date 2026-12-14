# Meter refinement — broader references and a rejected trimming change

Status: 2026-10-20. Disabling weak-beat trimming extends sampled beat grids but
does **not** improve literal meter-reference counts. The candidate is rejected.
Application estimators, musical definitions, vocabulary and standards remain
unchanged. This round does not establish platform-wide convergence.

Follow-up: [peak-normalizing the accent channels](#peak-normalization-follow-up)
improves the initial counts, but loses matches on additional recordings and is
also rejected. All 103 paired outputs are independently replayed from archives.

The later [partial-bar centering experiment](#partial-bar-template-centering)
corrects a synthetic score inconsistency but changes no labels or reference-match
counts across the same 103 cases. It is not adopted as an accuracy improvement.

## Source and reference evidence

Rico Rosenbusch's [ARTBeaT dataset](https://audiolabs-erlangen.de/resources/MIR/2024-ARTBeaT)
contains 25 short examples designed to challenge rhythmic analysis. Its original
[README](../benchmarks/evidence/artbeat-readme-2026-10-20.md) and included
[LICENSE](../benchmarks/evidence/artbeat-license-2026-10-20.txt) grant CC BY 4.0.
The creator-linked HTTPS download is 57,496,054 bytes, observed SHA-256
`55d29f0ea5c42c5babfaad6eb30e8b41d5deda9efe8b92694d8bba86a6b7edc3`.
ZIP CRCs and selected-member hashes were checked. No independent publisher
checksum was located; this is a reproducible observed identity.

Attribution: **ARTBeaT Dataset © 2024 Rico Rosenbusch**, *Automated Real-Time Beat
Tracking: Response Time and Confidence Analysis*, Bachelor Thesis, FAU, 2024;
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Original WAV/CSV/MIDI bytes are unmodified. Selection, reference metadata and
diagnostics are derived; no endorsement is implied. Retain supplied notices.
The grant does not warrant every third-party right or close separate
[commercial release questions](../../docs/commercial_licenses.md).

The [manifest](../benchmarks/artbeat-meter.json) was frozen before predictions.
All 25 examples are preserved; only four explicitly stated, fixed creator meters
in the current vocabulary receive literal output/reference counts:

| Original ID | Creator meter | Current output | Untrimmed output |
| --- | --- | --- | --- |
| `16_ARTBeaT_Odd_beat7` | 7/8 | 7/8 | 7/8 |
| `17_ARTBeaT_Odd_doom7` | 7/8 | 3/4 | 5/4 |
| `22_ARTBeaT_Polyrhythm_94` | 4/4 | 5/4 | 5/4 |
| `23_ARTBeaT_Deception_102` | 4/4 | 2/4 | 2/4 |

The creator-described 11/8 example is unsupported and remains unscored; other
changing/unstated global meters also remain unscored. Original CSV beat times are
preserved without introducing a matching tolerance or global-tempo score.
**Do not use MIDI headers as meter truth:** both reviewed 7/8 examples contain
the MIDI 4/4 meta event `ff580404021808`. The creator's README/site supplies the
intended meter. Raw MIDI is archived separately, not treated as corroboration.
One creator's related, designed challenges cannot establish general audience
accuracy or independent compositions. All examples are now inspected.

## Paired experiment

In example 23 the current meter grid's last beat is at 8.847 seconds of 19.559,
excluding most of the second-half deception from accent analysis. Example 17
has 4.021 seconds beyond its last beat. These are grid extents, not continuous
coverage: the accent sampler also includes two analysis frames around each point.

The [librosa documentation](https://librosa.org/doc/main/api/generated/librosa.beat.beat_track.html)
and [tutorial](https://librosa.org/doc/latest/auto_tutorials/03-advanced/plot_dynamic_beat.html)
describe weak leading/trailing beat trimming. A read-only music-production review
recommended testing that flag alone. Before candidate inference, the protocol
fixed all 25 ARTBeaT and 36 existing GuitarSet recordings. Only the meter call
changes to `librosa.beat.beat_track(..., trim=False)`. Patterns, phase ranking,
normalization, RMS/onset mixing, minimum beat count and output contract stay fixed.

| Diagnostic | Literal references | Current matches | Untrimmed matches |
| --- | ---: | ---: | ---: |
| ARTBeaT, explicit supported fixed meters | 4 | 1 | 1 |
| GuitarSet, all references 4/4 | 36 | 13 | 13 |

Two GuitarSet solos become correct while two previously correct solos become
incorrect. Seven labels change in each dataset, including unscored and wrong-to-wrong
changes. Example 23's last beat extends to 18.855 seconds without correcting its
2/4 output; example 17's extends to 23.963 seconds but its estimate is still wrong.
More grid span is insufficient evidence of better meter recognition. **Retain the
production setting.** These are inspected-case diagnostics, not fresh validation,
statistical significance or an approved interpretation of the >5% stopping rule.
Reinterpreting 2/4 versus 4/4 equivalence, changing groupings, or adding an uncertainty
decision rule requires the owner's approval before changing that standard.

## Checks and reproduction

All 25 baseline cases and 61 paired cases completed, without instrument inference,
training, new dependencies or production edits. Source/package/input hashes were
checked and every paired baseline label exactly matched its preserved snapshot.
Separate assert-based verification replayed counts/transitions, checked beat extents
and MIDI warning bytes, and confirmed unchanged engine bytes. No application test
suite was rerun because application code did not change.

Ignored, owner-only 0600 archives embed complete drivers, sources, frozen protocols,
input identities, original annotations and predictions/diagnostics:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `output/artbeat-meter-baseline-2026-10-20.json` | 380,075 | `f0b0c4d1f10221f5a5be89df36daeeef4afa60c365b3c53bb1be3b101e5dddc8` |
| `output/meter-trim-comparison-2026-10-20.json` | 1,413,173 | `ec58efe80c3bb5d1f02fc28117f5af3e503d7e67cf1a31e99474f5536822a9be` |
| `output/meter-trim-verification-2026-10-20.json` | 13,284 | `e2eb77a75d06f1a5d9100455f6cc19956a177de86593304e4b212b7145ebb83a` |

Local drivers are `output/collect_artbeat_meter.py`, `output/evaluate_meter_trim.py`
and `output/verify_meter_trim.py`. Reuse trusted archived source with matching inputs
and new output paths. The paired run also needs the earlier GuitarSet snapshot and
media. The original source page and frozen selection driver identity remain in
ARTBeaT baseline provenance. Original annotations are read from the verified ZIP.

After downloading the creator-linked ZIP to
`output/artbeat-discovery/ARTBeaT_Dataset.zip`, the existing ZIP preparer can extract
the fixed WAV files without a new framework, network call or inference:

```sh
.venv/bin/python - <<'PY'
import json
from pathlib import Path
import tempfile
from research.benchmarks.prepare_guitarset import prepare

manifest = Path('research/benchmarks/artbeat-meter.json').resolve()
data = json.loads(manifest.read_text())
assert data['dataset_license'] == 'CC BY 4.0'
archive = dict(path=str((manifest.parent/data['archive']['path']).resolve()),
               sha256=data['archive']['sha256'], members=[
    dict(name=case['archive_member'], sha256=case['audio_sha256'],
         path=str(manifest.parent.parent.parent/case['audio_path']))
    for case in data['cases']])
with tempfile.TemporaryDirectory() as directory:
    preparation = Path(directory)/'manifest.json'
    preparation.write_text(json.dumps(dict(archives=[archive])))
    prepare(preparation)
print('Prepared fixed ARTBeaT WAV files; existing identical bytes preserved.')
PY
```

## Peak-normalization follow-up

The existing accent sampler takes the maximum of onset strength and linear RMS
without first putting those channels on comparable scales. The next experiment
tests one specific repair: divide each complete channel by its own maximum
before the unchanged local-maximum fusion. An all-zero channel stays zero.
Beat tracking, trimming, patterns, phase ranking, minimum beat count, meter
definitions and literal-reference scoring remain fixed. Peak outliers can still
distort this normalization; no fitted weights or thresholds were introduced.

The candidate and its first 61-case protocol were saved before inference. After
inspecting those results, the exact candidate was frozen for a separate follow-up:
all 22 additional recordings from the [previous rhythm validation](rhythm_model_comparison.md)
and all 20 from the [pulse-selection follow-up](pulse_selection_followup.md),
excluding the original 36 GuitarSet cases. All 42 selected inputs have unchanged
CC BY 4.0 source/annotation evidence and verified audio/JAMS hashes. Original
JAMS beat-position annotations specify 4/4 throughout. No new download, training,
model loading, dependency, paid compute or production change occurred.

| Cohort | Literal references | Current matches | Peak-normalized matches |
| --- | ---: | ---: | ---: |
| Initial ARTBeaT | 4 | 1 | 2 |
| Initial GuitarSet | 36 | 13 | 15 |
| Additional previous rhythm-validation recordings | 22 | 10 | 7 |
| Additional previous pulse-follow-up recordings | 20 | 6 | 6 |

The initial GuitarSet gain comprises four corrections and two regressions.
ARTBeaT example 17 becomes 7/8, correcting the earlier 3/4 estimate. On the
additional 22 recordings, one correction is outweighed by four regressions;
the other 20 have one correction and one regression. **Reject production
adoption:** the initial gain does not carry through the additional comparison.
Do not pool these different cohorts into a general accuracy claim.

The additional recordings were previously inspected for tempo, not fresh
general-audience evaluation. They are all comping guitar, with overlapping
performers/progression families and only 4/4 references. ARTBeaT has only four
admitted literal references. Neither these counts nor the initial relative gain
establish statistical significance or the owner's >5% stopping condition.
The result rejects this normalization recipe, not every possible use of loudness
or a specialist meter model. Subsequent work needs a concrete error hypothesis
and separate evaluation; broader musical standards still require owner approval.

### Verification and preserved evidence

All 103 pairs completed. Independent archive-only verification reconstructed the
channel normalization, local accent maxima, z-scores, every pattern/phase score
and selected label. It checked identical baseline/candidate beat grids, input
hashes, unchanged source identities, cohort counts and all corrections/regressions.
The candidate fragment also has assert-based silence, finite-output, unit-peak
and channel-rescaling checks. No application test suite was rerun because
application files did not change.

An initial diagnostic attempt stopped after 24 cases: it incorrectly assumed
onset/RMS locals exist on the unchanged fewer-than-eight-beats early return.
The interrupted archive and driver are preserved. Only that diagnostic check
was fixed; the completed runs use exactly the same candidate estimator source.

Ignored owner-only (0600) artifacts, with complete drivers/protocols, input
identities, original-reference provenance, raw/normalized streams and rankings:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `output/meter-peak-normalization-comparison-complete-2026-10-20.json` | 9,899,589 | `67cf16547a8c90ab46fde7cd603dc1533c20c4c9a5bb6540d6cf37265a6187f1` |
| `output/meter-normalization-followup-2026-10-20.json` | 228,618,052 | `7651650e7474adfcb2fe3355162607bfd04ded01d44c1906646b031db95c3b49` |
| `output/meter-normalization-verification-2026-10-20.json` | 17,169 | `98fee261682d2139057f139a9de91a8ae35a68e70bf59a3b80ff32052e0ad7f5` |

Local sources: `output/evaluate_meter_peak_normalization_complete.py`,
`output/evaluate_meter_normalization_followup.py` and
`output/verify_meter_normalization.py`. Reproduction requires matching archived
sources, packages, prior artifacts and licensed media; use new output paths.
Production `analyzer.py` remains at SHA-256
`be74ef3286444c2a7ed52a5a81fa7913d02a9a43e72816a95db7a153a7749dfa`.

## Partial-bar template centering

Status: 2026-10-21. **Rejected as an accuracy improvement; production unchanged.**
The current meter function is AST-identical to the archived estimator above,
although unrelated approved repairs and runtime reuse have changed the whole
engine to SHA-256
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.

A controlled replay through the actual function supplies nine beat positions,
17 sampled accents and an exact repeating 4/4 template. Its best 4/4 score is
0.9952968612 rather than approximately 1. The template is standardized over a
complete bar before resizing; a final incomplete bar can give the resized vector
a nonzero mean. The observed accents, however, are centered over their actual
length. This is a scoring-consistency diagnostic, not a wrongly recognized song:
the original selected label is already 4/4.

The first fixture supplied only eight beat positions, which produces 15 accent
positions and excludes 4/4 under the existing two-template-length rule. Correcting
the fixture to nine beats reproduces the intended score discrepancy; no estimator
or eligibility rule changed to make it reproducible.

Before corpus replay, the protocol fixes one change: subtract the resized
template's mean immediately before the existing cosine expression. Beat grids,
captured onset/RMS streams, eight templates, phase enumeration, minimum length,
label tie handling, literal references and report contract remain unchanged.
Eight exact-template controls then score approximately 1; short-input early return
and zero-accent finite scores also pass. These controls do not establish musical
accuracy, confidence calibration or a reason to promote a score-only improvement.

All 103 archived cases are included, with 82 admitted literal references. Media,
annotation provenance and the CC BY 4.0 grants above are reused. No new recordings,
audio decoding, instrument-model inference, training or external processing is
needed: baseline stream replay must first reproduce every archived accent/ranking.

| Existing cohort | Literal references | Current matches | Recentered matches | Relative match increase |
| --- | ---: | ---: | ---: | ---: |
| ARTBeaT supported fixed meters | 4 | 1 | 1 | 0% |
| Original GuitarSet | 36 | 13 | 13 | 0% |
| Original GuitarSet, comping subset | 18 | 7 | 7 | 0% |
| Original GuitarSet, solo subset | 18 | 6 | 6 | 0% |
| Additional previous rhythm validation | 22 | 10 | 10 | 0% |
| Additional previous pulse follow-up | 20 | 6 | 6 | 0% |

The comping/solo rows partition the original 36; they are not extra recordings.
**All 103 labels remain identical**, including the 21 unscored ARTBeaT examples.
The declared retention rule requires more than 5% relative match improvement in
each scored cohort with no subgroup decrease. It fails. There is no justification
for adopting this as a user-facing quality improvement or acquiring fresh audio
to confirm a gain absent from the inspected data.

Independent verification reconstructs all **12,648 phase scores** using explicit
indexing instead of `roll`/`resize` and separate elementwise summation instead of
the application's dot product. It verifies every ranking and selected label,
original JAMS meter observations/creator references, selected WAV hashes, archive
chain, one-factor source difference, group counts and relative changes. All pass.
The phase count consists of correlated calculations, not independent examples.

Owner-only ignored artifacts retain the frozen protocol, source, controls,
predictions, accents, references and executable runners:

| Artifact | SHA-256 |
| --- | --- |
| `output/meter-partial-centering-2026-10-21/protocol.json` | `6992aa2b6807530f9cb0e0859623fcb0d2f9e5ace89da04f02fab603a816feff` |
| `output/meter-partial-centering-2026-10-21/comparison.json` | `96b914b7ca21de79ba5f7b7ca9351f94330a51deb365d045851a761079ceb2cc` |
| `output/meter-partial-centering-2026-10-21/verification.json` | `04532c35942bee60d3bafd7d3b23871cfa0beaf712c5a6a39c2947f510fb4340` |

Local drivers are `output/evaluate_meter_partial_centering.py` and
`output/verify_meter_partial_centering.py`; reproduction requires the matching
archived DSP streams and verified media identities, using new output paths.
No production edits, application test run, deployment or cloud work occurred.
The rejected arithmetic change does not resolve pulse-level errors, inadequate
templates, broader reference coverage or the pending musical-standard decisions;
whole-platform convergence remains unproven.

## Mean-onset beat tracking

Status: 2026-10-21. **Rejected; production unchanged.** The current production
meter path tracks beats from median-pooled onset strength, while its accent
measurements and the tempo estimator use mean pooling. Sharing a beat envelope
might seem more consistent, but consistency alone does not establish accuracy.

Before inference, a protocol freezes all 103 previously inspected recordings,
their existing literal-reference masks, source/media hashes, package identities
and complete engine source at SHA-256
`58e0e2047901f54bdc1b31b8d14d19374a1783e34f6a17cd8378e41d6da6eac9`.
Only the meter beat tracker's input changes from median to mean onset strength;
the standalone fallback receives the equivalent mean envelope. Accent fusion
still uses the original mean onset and RMS. Beat settings, templates, phases,
eligibility, tie handling and reference interpretation stay unchanged.

Both variants run on the actual decoded float32 waveforms. All current baseline
predictions reproduce the previous archives, and the candidate's standalone and
shared-feature paths agree on every recording. No instrument-model inference,
training, new recordings or musical-standard change occurs.

| Existing cohort | Literal references | Current matches | Mean-onset matches | Relative match increase |
| --- | ---: | ---: | ---: | ---: |
| ARTBeaT supported fixed meters | 4 | 1 | 1 | 0% |
| Original GuitarSet | 36 | 13 | 10 | −23.08% |
| Original GuitarSet, comping subset | 18 | 7 | 6 | −14.29% |
| Original GuitarSet, solo subset | 18 | 6 | 4 | −33.33% |
| Additional previous rhythm validation | 22 | 10 | 7 | −30.00% |
| Additional previous pulse follow-up | 20 | 6 | 5 | −16.67% |

The comping/solo rows partition the original 36. There are 82 admitted literal
references; 21 ARTBeaT examples remain unscored. Across all 103 recordings,
23 predicted labels change. The declared rule requires more than 5% relative
match improvement in every scored cohort without subgroup decreases. It fails;
the candidate is rejected rather than promoted for matching the tempo pipeline.
These previously inspected, correlated cohorts do not prove general musical
accuracy or whole-platform convergence.

Independent verification replays the beat tracker 206 times from the exact saved
float32 mean/median envelopes. It reconstructs every beat/midpoint grid and
standardized accent stream, then all 12,648 phase scores using explicit template
indexing and separate elementwise summation. Rankings agree within `2e-12` for
summation roundoff; every selected label agrees exactly. This tolerance is only
for the independent score calculation, not a relaxation of report comparisons.
Original media hashes, JAMS beat-position references/creator reference masks,
source/package identities, archive chain, cohort counts and relative changes
also pass. The engine remains byte-identical.

Owner-only ignored artifacts preserve the frozen protocol, exact input streams,
full diagnostics and executable collection/verification sources:

| Artifact | SHA-256 |
| --- | --- |
| `output/meter-mean-onset-2026-10-21/protocol.json` | `150d9e632c1171f5c7a45fcbc2c3fb48ae6f18057904070ede70fceb8d68b455` |
| `output/meter-mean-onset-2026-10-21/comparison.json` | `2bd55d3e6953fbaa67709dce5bcbe7d4f41e26efbbb1a6f2ad6432743b2973eb` |
| `output/meter-mean-onset-2026-10-21/verification.json` | `37132b2e9e7d784e96c61c642c9b4aecc8b23e92134e7003463bfc0bd969d976` |

Drivers: `output/evaluate_meter_mean_onset.py` and
`output/verify_meter_mean_onset.py`. Reproduction requires the matching source,
packages, prior archives and licensed local media, using new output paths.
No application tests were rerun for this isolated, rejected experiment. No
deployment, hosted reliability test or cloud-cost measurement occurred.
