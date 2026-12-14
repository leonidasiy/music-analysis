# Chord-recognition improvement research

**Current result:** pretrained Consonance-ACE is now applied following the
owner's explicit adoption decision. The [researcher report](chord_model_research_report.md)
documents measured gains, regressions, dataset limitations and the source/code
preprocessing discrepancy. This earlier DSP and candidate review is historical.

Follow-up: the [pretrained-model readiness review](pretrained_chord_readiness.md)
adds Consonance-ACE and newer 2026 evidence, and records the owner's above-60%
no-expensive-training policy. It updates the candidate priority below; this
earlier review and its completed DSP results remain historical evidence.

Status: 2026-10-21. The source review below is a primary-source desk review;
it contains no learned-model or external benchmark run. No packages,
checkpoints, or media were downloaded for that review. A later local benchmark
of the three installed DSP engines on 60 cached comp recordings completed
without errors; its method and detailed control results are in the
[quality plausibility report](quality_plausibility.md). Keep that local result
separate from the published-model figures summarized below. The earlier
rejected key and rhythm comparisons remain closed; see
[key-profile comparison](key_profile_comparison.md) and
[rhythm-model comparison](rhythm_model_comparison.md).

## Decision

The no-new-asset DSP comparison is complete. The same-vocabulary harmonic-only
CQT candidate used installed librosa HPSS; it reduced the primary triad score
slightly and was rejected. The flat expanded-template bank also completed and
was rejected after large overall-score regressions and one failed complex control.
The official librosa chroma tutorial applies HPSS before CQT chroma and shows
recurrence smoothing and median filtering, but reports no chord-recognition
result; a cleaner-looking chromagram was not evidence of a better local chord
score. Results are summarized below and detailed in the
[quality plausibility report](quality_plausibility.md).

The **triad-first verifier** is a separate, unimplemented design hypothesis,
not the current expanded-vocabulary candidate. It would let `sus2`/`sus4`
compete with major/minor at the triad-quality stage because suspensions replace
the third; it would consider seventh tones as an added component only when they
fit a compatible underlying triad. This follows the structural representation
in large-vocabulary chord research, which separates root, triad, bass, and extra
tones. A raw extra pitch class can also come from melody or a passing note, so
any such future candidate must score false extensions as well as recovered
ones.

The strongest source-backed learned candidates in this review are Jiang et al.
(2019) and the newer ChordFormer (2025/2026). Both
represent suspended triads and seventh components. ChordFormer has the stronger
and newer paper result, but its author repository exposes no license file and
its README says CPU use needs manual changes. Jiang's model has a more usable
PyTorch 2.x wrapper. Its author repository has a repo-level MIT license and says
pretrained models are included; the lack of separate checkpoint terms is a
scope-review uncertainty, not by itself a prohibition. ChordFormer's author
repository exposes no license, a stronger unresolved barrier. Neither paper
evaluates these models on GuitarSet comping. No model access is authorized in
this work; any checkpoint download or inference still requires separate owner
approval.

## Local baseline and evidence limits

The current engine makes 24 normalized major/minor triad templates from raw
librosa CQT chroma, compares every 16th 512-sample chroma frame (about 0.372 s
at 22,050 Hz), and median-filters the sampled sequence. `librosa==1.0.0` and
PyTorch are already project dependencies. The approved performed-track score is
49.5916% duration-weighted triad agreement on 18 GuitarSet comping recordings
(510.6728 labeled seconds); see [final quality metrics](final_quality_metrics.md).
That reference set contains no `N` labels, so no-chord performance is unknown.

The archive-only representability audit reports that the current 24 major/minor
classes plus `N` could match at most 70.9009% of those references if every
representable interval were classified correctly. This is an oracle ceiling for
the old vocabulary, not an expected result. It motivated testing expanded
qualities, but does not show that a flat template expansion can realize that
headroom; the local bank comparison below regressed. Published learned-model
scores use different songs, annotation sources, and metrics, so they must not be
presented as a projection of local gain.

Keep the approved duration-weighted `mir_eval` triad score as the primary metric
so results remain comparable to 49.5916%. For a secondary comparison,
`mir_eval==0.8.2` tetrads can distinguish supported seventh chords from triads
and compare suspended qualities. They are not exact labels for 9th/11th/13th
chords: tetrads call `encode_many(..., reduce_extended_chords=False)`, and the
official docs explicitly treat `A:7` and `A:9` as equivalent. Report detailed
extended labels with a separately defined exact-label metric and its supported
reference coverage. [mir_eval 0.8.2 chord source](https://github.com/mir-evaluation/mir_eval/blob/0.8.2/mir_eval/chord.py),
[official chord-metric docs](https://mir-eval.readthedocs.io/latest/api/chord.html).

## Completed local DSP comparison

The following results cover all 60 cached comp recordings and compare the
baseline with the two no-new-asset candidates. All three engines completed
without errors. The 60-recording aggregate is a separate cohort/result from the
approved 18-recording score above. Relative changes are against the 60-recording
baseline.

| Engine | Triad agreement (primary) | Tetrad agreement (secondary) | Decision |
| --- | ---: | ---: | --- |
| Raw-chroma major/minor baseline | 42.47680982% | 34.34041172% | Comparison baseline |
| Harmonic-only CQT | 42.15026776% (−0.76875374% relative) | 34.43244694% (+0.2680085% relative) | Rejected: primary triad result regressed |
| Flat expanded-template bank | 24.86874790% (−41.45335301% relative) | 18.39990074% (−46.41910269% relative) | Rejected: large aggregate regressions |

The expanded bank passed 4 of 5 complex-chord controls, failing by mapping
`A:min7` to `C:maj6`; all 24 clean controls passed. Recognizing those four clean
complex examples did not transfer to overall real-recording agreement. The
shared pitch classes also expose a limitation of flat chroma templates. The local run does not support
another HPSS or flat-template sweep. See the
[quality plausibility report](quality_plausibility.md) for the frozen method,
subgroup results, and control details.

## Candidate routes

| Route | What it can test | Assets, dependencies, runtime and rights | Assessment |
| --- | --- | --- | --- |
| **librosa harmonic-only CQT (completed, rejected)** | A single front-end factor under the current templates, sampling, median filter, and vocabulary. The official [enhanced-chroma tutorial](https://librosa.org/doc/latest/auto_tutorials/03-advanced/plot_chroma.html) applies HPSS to reduce transients before chroma, then demonstrates recurrence smoothing and median filtering. | No new dependency or weights. HPSS adds a spectrogram transform, median filtering, and inverse transform before CQT; it may suppress useful guitar attacks as well as percussion (engineering risk). | On the 60-recording comparison, triad agreement was 42.15026776% (−0.76875374% relative); tetrad agreement was 34.43244694% (+0.2680085%). Rejected because the primary triad score regressed. |
| **Installed DSP, flat expanded-template bank (completed, rejected)** | Compare chroma against 16 per-root quality templates: `maj`, `min`, `aug`, `dim`, `sus2`, `sus4`, `7`, `maj7`, `min7`, `minmaj7`, `maj6`, `min6`, `dim7`, `hdim7`, `1`, and `5`. This fixed bank uses qualities whose `mir_eval==0.8.2` bitmaps agree with extended-chord reduction on/off. | No new dependency or checkpoint. A flat top-score choice may over-label seventh/suspended qualities when an extra pitch comes from melody or a passing note. Ninth, 11th, and 13th labels are excluded because the selected tetrad comparison aliases these extensions. | On 60 recordings, triad/tetrad agreement fell to 24.86874790% (−41.45335301% relative) / 18.39990074% (−46.41910269%). It passed 4/5 complex controls and all 24 clean controls. Rejected; not a triad-first method. See [local results](quality_plausibility.md). |
| **Triad-first verifier (future hypothesis)** | Let `sus2`/`sus4` compete with major/minor as alternative triad qualities; consider a seventh as an added tone only over a compatible triad. | No new dependency or checkpoint, but requires a distinct decision rule and frozen output mapping. It has not been implemented or measured. | Consider only as a separate follow-up if the flat-bank results identify a clear, measurable over-labeling problem. Engineering estimate: 1–2 days including offline comparison. |
| **Chordino / NNLS Chroma** | A useful traditional baseline: tuning-aware log-CQT, NNLS note activations, user-defined chord profiles, then chord-change smoothing or HMM/Viterbi. Custom profiles can include extended qualities. The maintainers describe the decoders as simple and explicitly “non-state-of-the-art.” | No pretrained weights, but it is a native C++ Vamp plugin and host integration is additional work. Repository is GPL-2.0; assess product packaging implications. The README warns that increasing its no-chord boost quickly changes chords into `N`, which this reference set cannot evaluate. [Maintainer source and license](https://github.com/c4dm/nnls-chroma) | Defer: host integration is extra work after the local same-library DSP candidates were rejected. The isolated Jiang model benchmark is the more distinct next candidate if access is approved. |
| **madmom DeepChroma** | Pretrained DeepChroma features plus CRF sequence decoding. Its chord processor explicitly maps 12 major, 12 minor, and `N` classes; it does not expand the vocabulary to sus/sevenths. [Processor](https://github.com/CPJKU/madmom/blob/main/madmom/features/chords.py) | BSD code, but model/data files are CC BY-NC-SA 4.0; commercial use of those files requires author contact. The [release page](https://github.com/CPJKU/madmom/releases) shows an old release line. Requires new package/model assets and compatibility work. | Not a useful expanded-vocabulary route. Same-vocabulary comparison could be informative only if its old runtime is easy to isolate; otherwise defer. |
| **Essentia** | Classic `ChordsDetection` compares HPCP over a sliding window; `ChordsDetectionBeats` uses beat spans. `KeyExtractor` is a profile-based route, not a learned chord model. [Chord tutorial](https://essentia.upf.edu/tutorial_tonal_chords.html) | No chord checkpoint needed for those algorithms. Essentia's library is offered under AGPLv3; AGPL itself permits commercial use subject to its copyleft and other license obligations. The [GNU license FAQ](https://www.gnu.org/licenses/gpl-faq.en.html#DoesTheGPLAllowMoney) confirms commercial distribution is allowed under GPL terms. MTG separately offers a proprietary commercial license. Essentia's docs describe AGPL as an option for non-commercial applications, which is not a non-commercial restriction in the AGPL itself. Essentia's official pages also differ on whether model assets are CC BY-NC-ND or CC BY-NC-SA, so check exact model terms if one is considered. [Essentia licensing](https://essentia.upf.edu/licensing_information.html), [GNU AGPLv3](https://www.gnu.org/licenses/agpl-3.0.html), [model catalog](https://essentia.upf.edu/models.html). | Higher native/build and rights-review effort with no demonstrated advantage over existing DSP. The catalog review found no chord/key checkpoint to recommend; do not reopen the already-tested key-profile route. |
| **Jiang et al. / `lv-chordia`** | Structural output includes root, triad (including `sus2`/`sus4`), and seventh/ninth/11th/13th components. The authors' 301-class experiment reports 0.7719 frame-wise and 0.3475 class-wise accuracy without reweighting. The test uses 1,217 Isophonics, Billboard, and MARL songs; these are not the local acoustic-guitar references, and the aggregate results do not establish class-specific sus/seventh reliability. [Paper](https://archives.ismir.net/ismir2019/paper/000078.pdf) | The [author repository](https://github.com/music-x-lab/ISMIR2019-Large-Vocabulary-Chord-Recognition) says it contains pretrained models and links a repo-level [MIT license](https://github.com/music-x-lab/ISMIR2019-Large-Vocabulary-Chord-Recognition/blob/master/LICENSE); I found no separate checkpoint license or model card. That author-repository MIT license plus the included-model statement is positive licensing evidence; record the scope of the distributed weights during ordinary asset review, without treating the absence of separate checkpoint wording as an automatic bar. The [OpenMIRLab wrapper](https://github.com/openmirlab/lv-chordia) bundles five models (~28 MB) and modernizes inference for PyTorch 2.x. Its stated minimum PyTorch/librosa/NumPy versions are met by current project pins; it adds `pydub` and `pretty_midi`, and installs from Git rather than a current PyPI release. Its maintainer reports 2–5× real-time CPU speed; treat that as an unverified maintainer estimate. | Best distinct next model candidate for an isolated benchmark, if the owner later approves checkpoint access and the ordinary asset review. It uses a large vocabulary and has a more usable integration path than ChordFormer, but published scores are not local performance evidence. Use the recommended `submission` vocabulary, not the original authors' `full` dictionary, which they mark untested and not recommended. Medium effort, estimated 1–3 days for a pinned, isolated offline benchmark; production integration/rights review is additional. |
| **ChordFormer (newer learned model)** | A 2025/2026 Conformer model with separate root/triad, bass, seventh, ninth, eleventh, and thirteenth heads. On its 1,217-song, 301-class Isophonics/Billboard/MARL evaluation, the paper reports 0.7877 frame-wise and 0.3884 class-wise accuracy without reweighting, versus 0.7676 and 0.3315 for its CNN+BLSTM baseline. It also plots per-class recall, but these results are not local GuitarSet evidence. [Paper](https://arxiv.org/abs/2502.11840) | The [first-author repository](https://github.com/mwaseemrandhawa/ChordFormer) contains five checkpoints, but exposes no `LICENSE` file or checkpoint terms. Its README says the code is CUDA-oriented, defaults to GPU 5, and requires manual changes for CPU. It has only a small repository history; pinning and dependency/runtime work would be needed. | Best contemporary research candidate on paper, but not ready for this project's current access and license constraints. Defer pending owner-approved model access, explicit code/weight terms, and a viable CPU/package path. Estimate 3–5 days for an isolated reproducible trial after those blockers; integration is separate. |

### Interpreting the learned-model evidence

The Jiang and ChordFormer papers decompose chord symbols into musical
components, which is a better design precedent for a conservative extension
check than treating every seven-note template as an equal flat competitor. Their
papers also describe long-tail chord classes and annotation ambiguity.
ChordFormer plots held-out per-class recall, but no cited evaluation uses this
project's performed acoustic-guitar references; neither paper's benchmark is
directly comparable to the approved local triad metric.

The Jiang repo's MIT license covers “software and associated documentation
files,” and its README says pretrained models are included. The paper's CC BY
4.0 applies to the paper; it does not add a separate model-weight grant. The
wrapper also calls its package MIT and lists original research copyright
alongside maintainer copyright. This is positive evidence for the distributed
weights; the absence of a separate checkpoint/model-card statement is a
provenance and scope question to record in ordinary release review, not an
automatic legal prohibition. By contrast, ChordFormer's 2026 author repository
exposes no license, a stronger barrier to using its code or checkpoints. No
legal determination is made here.

## Decision and remaining route

Both local no-new-asset candidates are rejected. Harmonic-only CQT slightly
reduced the primary triad score; the flat expanded-template bank sharply reduced
both aggregate scores despite passing four of five complex-chord controls. No further
HPSS/template parameter sweep is justified by these results. The flat-bank
result is a rejection baseline, not evidence against all expanded-vocabulary
methods; its tied flat templates do not model structural relations between
triad quality and added seventh tones.

The most distinct next research candidate is an isolated benchmark of Jiang et
al.'s large-vocabulary model, described above. The author repository's MIT
license and statement that pretrained models are included are positive evidence,
but new checkpoint access has not been authorized. Do not download or run it
unless the owner separately approves model access; published scores remain
benchmarks from other datasets, not a local gain forecast. ChordFormer remains a
lower-priority option because its repository exposes no license and CPU use
needs manual changes. The triad-first verifier remains an unimplemented
hypothesis, with no commitment to build it.

The strict **greater-than-5% relative** rule applies only to continuing a
refinement path, not to promotion. It does not turn a regressing candidate into
a beneficial change; an implemented beneficial improvement below 5% would
still be retained under the owner's policy. All engineering-day figures in this
note are judgment-based estimates, not observed timings or schedule commitments.
