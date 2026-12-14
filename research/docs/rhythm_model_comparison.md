# Rhythm model diagnostic — retain the current tempo estimator

Status: 2026-10-20. An isolated local Beat This! comparison completed on 27
GuitarSet comping recordings, including 22 additional recordings. Its simple
beat-to-BPM adapter reduces errors when half/double tempo is accepted, but worsens
mean exact-BPM error. It is not a justified direct replacement. Application code,
model assets, purposes, standards and production dependencies remain unchanged.
The [section repair](refinement_round_1.md) and interpretation of the owner's
5% stopping condition remain pending; this experiment establishes neither.

Subsequent work: the [pulse-selection follow-up](pulse_selection_followup.md)
tests onset-based refinement on 20 additional recordings with a matching
validation-fold checkpoint. It introduces new doubling errors and is rejected;
the current application estimator remains unchanged.

## Candidate and training overlap

The [authors' implementation](https://github.com/CPJKU/beat_this) predicts beat
and downbeat timestamps, rather than a global BPM or time-signature label. Their
[paper, section 4.1](https://arxiv.org/html/2407.21658v1) includes GuitarSet comping
recordings and Groove MIDI in training. Consequently, the default `final0` and
`small0` checkpoints cannot provide a clean held-out comparison on those sources.
Solos are excluded by the paper, but paired solo/comping performances share
progressions; absence of an exact solo file does not establish composition independence.

We instead chose `single_final0` with the published validation split. Its downloaded
checkpoint records `no_val=False`, `hung_data=False`, `fold=None` and GTZAN as the
test dataset. All 27 validation performance identities were included. The pinned
[v1.0 split](https://github.com/CPJKU/beat_this_annotations/blob/c3c47fd37d3074d9f8119f18bbf460f909609f22/guitarset/single.split)
is byte-identical to the current split (SHA-256
`14a3480cecfebd2dc9713620da5e5a47ff815dd696a087da4fd81b9097a98eb4`).
Only five of our previous 36 recordings match those validation comping identities.
After that five-case diagnostic, the complete validation selection was frozen
before predicting the other 22; the checkpoint and adapter stayed unchanged.
This is validation, not independent test data. Performers and progression families
overlap training, and the candidate list names mix variants while we use microphone
recordings of those performances; waveform equivalence is not claimed.

An alternative `hung*` checkpoint was not used as an overlap escape. The inspected
[current training selector](https://github.com/CPJKU/beat_this/blob/b95c8ab0c58c2d9fcfd40508ae8dffbc05ac4f5c/beat_this/dataset/dataset.py)
contains an empty regular-expression alternative that also matches GuitarSet and
Groove names. An assertion reproduced that behavior. This does not establish how
the released checkpoints were actually trained, but prevents relying on that
current selector alone to verify the advertised exclusion.

## Licensed inputs and isolated execution

The [fixed manifest](../benchmarks/guitarset-rhythm-validation.json) preserves
the original archive/member hashes, full candidate split, original tempo labels
and previous/additional recording membership. Attribution: Qingyang Xi, Rachel M.
Bittner, Johan Pauwels, Xuzhou Ye and Juan P. Bello, *GuitarSet: A Dataset for Guitar
Transcription*, ISMIR 2018; [GuitarSet v1.1.0](https://doi.org/10.5281/zenodo.3371780),
CC BY 4.0. Existing [source-grant evidence and notices](dsp_quality.md) apply.
The shared preparer verified the two already-cached archives and every extracted
WAV/JAMS. No new audio was downloaded, changed, redistributed or uploaded.
The duplicate-note erratum for `02_Funk2-119-G_comp` is recorded; note/MIDI
recognition is not evaluated. Neither reported timing-error recording is selected.
All 27 meter references are 4/4, limiting any future meter claim.

The [authors declare MIT for code and published weights](https://github.com/CPJKU/beat_this/blob/b95c8ab0c58c2d9fcfd40508ae8dffbc05ac4f5c/README.md#license),
while explicitly flagging training-file copyright/license considerations. Retained
notices and this grant do not establish complete commercial release clearance.
`single_final0.ckpt` was downloaded from the authors' listed checkpoint host:
81,065,078 bytes, SHA-256
`38b96e499575734e71f66fa27538ecc5a24f057bdd67e5228b4efff219ac95dc`.
This observed hash pins our bytes; no independent publisher checksum was located.

Three pure-Python wheels, checked against PyPI SHA-256 values, were installed only
under ignored `output/beat-this-discovery/packages`: beat-this 1.1.0, einops 0.8.2
and rotary-embedding-torch 0.9.1. Their MIT license notices are retained. Existing
PyTorch/torchaudio/NumPy/soxr were reused; `.venv` and application requirements were
not modified. The candidate loaded locally with `weights_only=True`, strict model
state loading, CPU float32 and `dbn=False`; no madmom model or external inference
service was used. No cloud work, training or spending ran.

## Comparison and results

Both methods received the same mono 22,050 Hz waveform loaded exactly as in the
application. Baseline is unchanged `analyzer._estimate_tempo`. The candidate uses
the package's minimal postprocessor, then `60 / median(diff(beat_times))` over
the whole recording. No octave correction, model tuning or meter conversion was
added. Both estimates are compared at the application's one-decimal BPM precision.

Scoring reuses `benchmark.score_report`: exact relative error is
`abs(estimate/reference - 1)`; the separately reported octave-aware error takes
the minimum against half, original and double reference tempo. This does not
change the primary product output or turn a half-tempo result into an exact match.

| Recordings | Mean exact error, current → candidate | Median exact error, current → candidate | Mean octave-aware error, current → candidate |
| --- | ---: | ---: | ---: |
| Previously inspected, 5 | 7.41% → 10.86% | 1.33% → 1.37% | 7.41% → 0.97% |
| Additional, 22 | 11.25% → 12.52% | 1.36% → 0.92% | 8.82% → 1.12% |
| All, 27 | 10.54% → 12.21% | 1.33% → 1.00% | 8.56% → 1.09% |

The candidate was closer on 13/22 additional recordings and 15/27 overall, with
no ties. Larger errors outweigh those counts: on `03_Funk1-114-Ab_comp`, it
proposes 230.8 BPM against reference 114, while the current estimator gives
112.3. Other candidate outputs are approximately half the reference. Maximum
exact error on additional recordings rises from 53.81% to 102.46%.
These results support investigating pulse-level selection, not claiming improved
exact tempo or accurate beat/downbeat timing. Beat F1, timing tolerances, meter,
continuity, changing-tempo behavior and listening adjudication were not evaluated.
No statistical significance or platform-wide convergence is established.

Candidate processing totaled 12.559 seconds for 27 recordings, plus 0.179 seconds
loading; the baseline helper totaled 0.520 seconds. These sequential, cached local
measurements exclude decoding, serialization and whole-app startup, include no
counterbalanced timing repetitions, and are not serving-cost measurements.

## Evidence and checks

Owner-only 0600 archives remain ignored under `output/`. The expanded archive
embeds the complete manifest/JAMS, engine/runner/package source, source/license
research, checkpoint identity/hyperparameters, actual environment, raw logits,
beat/downbeat timestamps and both tempo estimates. The comparison archive retains
the exact rescoring script and scores at equal report precision. Original
unrounded candidate scores are preserved in the inference archives.

| Artifact | SHA-256 |
| --- | --- |
| `beat-this-validation-2026-10-20.json` — initial five | `9f5f9ea28a707448480f0d51e576b81e74ec2ba743d0a575836d80dde79f37c5` |
| `beat-this-validation-expanded-2026-10-20.json` — all 27 | `b558f03893659041fe984633c229b82874b722fbd0fb4eaf3e1eb0d3438a453d` |
| `beat-this-comparison-2026-10-20.json` — equal-precision rescoring | `952f7d079e4e9c51ba59d6774319f095c4130f98ece7a0fba53df65979de8a0f` |

All 27 cases completed. Checks verified source/input hashes, original references,
unique case IDs, timestamp bounds/order, checkpoint split settings, artifact
permissions and exact archive-only rescoring. Replaying the minimal postprocessor
from archived logits reproduces every timestamp without audio or model weights.
The repeated five cases have exactly identical logits/timestamps and estimates.
The exploratory runner includes synthetic constant-pulse, missing-estimate and
invalid-timestamp assertions. It is preserved verbatim in each inference archive
and locally at `output/evaluate_beat_this_validation.py`; reruns require a new
output path and the isolated cached packages/checkpoint.

`analyzer.py` stayed at SHA-256
`be74ef3286444c2a7ed52a5a81fa7913d02a9a43e72816a95db7a153a7749dfa`.
No application/UI regression suite was rerun for this experiment because those
files were not changed. Further pulse-level refinements need a declared comparison
and additional suitable recordings; these 27 are now inspected. Before changing
a section's core purpose or standards, obtain the owner's explicit approval.
