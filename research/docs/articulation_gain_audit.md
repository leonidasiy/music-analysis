# Section articulation at different gains — 2026-10-21

No new articulation rule or standard is applied. The audit measures what happens
when the same decoded recording is multiplied by a positive gain, while section
boundaries and the original pre-display instrument inputs stay fixed. It does
not establish which articulation predictions are musically correct.

## Results

The existing 100 licensed OpenMIC recordings supply 121 sections and 363 helper
outputs at gains 1, 0.01 (−40 dB) and 0.0001 (−80 dB). These are correlated
variants, not 363 independent recordings. No tagger inference, new audio,
training, remote processing or production changes were used for this audit.

| Compared with original gain | −40 dB | −80 dB |
| --- | ---: | ---: |
| Sections with changed flatness | 101/121 | 121/121 |
| Sections with changed onset rate | 0/121 | 110/121 |
| Sections with changed median onset gap | 0/121 | 91/121 |
| Sections with changed percussive/harmonic ratio | 0/121 | 3/121 |
| Sections with changed sustain fraction | 0/121 | 0/121 |
| Sections with changed rendered terms or details | 0/121 | 95/121 |
| Sections with changed verdict | 0/121 | 27/121 |

At −40 dB all changes are confined to the serialized flatness value, which the
current page/PDF does not render or use to select terms. At −80 dB the rendered
changes affect 80 of the 100 recordings; 27 sections change the term names as
well as their verdict, while the larger 95 count includes detail-only changes.
The already approved peak-relative RMS calculation keeps sustain unchanged.

## Interpretation

Librosa's [flatness calculation](https://librosa.org/doc/1.0.0/api/generated/librosa.feature.spectral_flatness.html)
floors spectral power at an absolute `amin=1e-10` before its mean ratio. The
[onset path](https://librosa.org/doc/1.0.0/api/generated/librosa.onset.onset_strength.html)
also includes log-power conversion with an absolute floor before peak picking.
The app adds a fixed `1e-9` to the harmonic mean in the P/H denominator. These
operations can break ideal gain invariance; source mechanisms and exact output
paths are recorded in the [source review](../../output/articulation-gain-source-review-2026-10-21.md).

The separate [generated controls](../../output/articulation-gain-controls-2026-10-21.json)
show why stability is not an accuracy target by itself. Seven known windowed
notes produce 13 detected events at original gain and seven at −80 dB. Restoring
the original event count would worsen that particular control. The controls use
empty instrument conditioning and do not validate real-instrument articulation.
Exact digital silence retains its approved unavailable result at all gains.

No relative improvement percentage is claimed: there is no candidate or human
accuracy reference in this diagnostic. The extreme-gain variants preserve
float32 samples; the results do not model quantization, noise, clipping or every
real quiet upload. Onset calibration needs suitable onset references, rather
than assuming that the louder copy's detections are correct. A different floor,
unavailable-value rule or term-selection standard still needs owner approval.

## Evidence and collection history

The frozen helper/caller match the current implementation despite the independent
loading and template optimizations. Normal-gain results match 118 old report
objects plus the three exact approved nullable-gap corrections. Original audio,
decoded waveforms, conditioning, intervals, onsets and complete helper outputs
are hash-identified. The original strict collection stopped on the known old
one-second-gap default; its checkpoint remains preserved.

The corrected collection saves all 100 cases, then fails during derived counting
because reused rows have the older result schema. Its raw archive remains
`interrupted`; it is not relabeled successful. The separate archive-only
[finalization](../../output/articulation-gain-audit-2026-10-21/v2/finalization.json)
validates the saved measurements and derives counts from the pinned manifest,
without rerunning measurements or changing the original protocol. See also the
[v2 protocol](../../output/articulation-gain-audit-2026-10-21/v2/protocol.json)
and [raw results](../../output/articulation-gain-audit-2026-10-21/v2/comparison.json).
The [independent verification](../../output/articulation-gain-audit-2026-10-21/v2/verification.json)
passes source/media, 118+3 expected-output, prefix, onset-routing, all stored
metric/visible-output delta and finalization checks. Its malformed-order,
missing-case, tampered-report and numeric/null self-checks also pass. The
verification artifact SHA-256 is
`7a2ba383f577172aabd61bc9b55ca7106d72888d60ba629f5191b16fb46ccca9`.
This is not a full three-model rerun, accuracy gain, performance measurement or
platform-wide convergence result.
