# Pretrained chord model readiness

**Subsequent result:** the owner requested adoption after the completed local
trial. Consonance-ACE is now integrated; primary agreement is 46.16%, versus
42.48% previously. See the [integration evidence](consonance_ace_benchmark.md)
and [detailed researcher report](chord_model_research_report.md). The source-only
readiness review below is preserved as historical evidence.

Reviewed 2026-10-21. This is a source review only; no package, checkpoint, or
media was downloaded, and no inference was run.

## Decision

Pretrained audio chord models are promising enough to evaluate before any
expensive training, but the evidence does not prove that one clears Sonic
Microscopy's threshold on its exact 60-recording cohort. The current local
baseline is 42.4768% duration-weighted performed-track `mir_eval` triad
agreement (secondary tetrads: 34.3404%). Keep that approved triad score as the
decision metric. Under the selected policy, a zero-shot result above 60% means
stop and avoid expensive pretraining or fine-tuning. A result below 60% is a
reason to diagnose model, data, and label fit; it does not automatically justify
training.

Consonance-ACE is the most promising deployable candidate found: its authors
provide a pretrained checkpoint and inference CLI. Its aggregate complex-chord
scores do not establish recall for individual rare qualities such as `sus2`,
`sus4`, or specific seventh types.

## What current results establish

| Evidence | Relevant result | Practical limit |
| --- | --- | --- |
| [Consonance-ACE paper and repository](https://arxiv.org/abs/2509.01588) · [checkpoint/inference instructions](https://github.com/andreamust/consonance-ACE) | 72.7% triads, 60.8% tetrads, 66.0% sevenths on RWC-Pop and USPop, using duration-weighted `mir_eval`; the repo includes a checkpoint and inference CLI under an MIT license (no separate checkpoint terms stated). The decomposed model predicts root, bass, and chord tones instead of selecting from a flat chord bank. | Different recordings and split from Sonic Microscopy; no GuitarSet evaluation or class-wise breakdown. Python 3.11 environment is documented; CPU runtime is not reported. |
| [SheetSage2 report](https://arxiv.org/abs/2610.05336) · [model card and weights](https://huggingface.co/m-a-p/SheetSage2) | Reports 64.50% duration-weighted Maj/min `mir_eval` recall on all 113 JAAH recordings and 90.08% on osu2017. Public weights and inference code are available. | Maj/min is a narrower target than the project's full triad metric. Its model weights are marked CC BY-NC 4.0, so it is not a straightforward product candidate where commercial use matters. No GuitarSet test is reported. |
| [ChordFormer paper](https://arxiv.org/abs/2502.11840) · [MIREX 2026 results](https://www.music-ir.org/mirex/wiki/2026%3AAudio_Chord_Estimation_Results) · [participant's MIREX report](https://chordict.com/labs/mirex-2026-audio-chord-estimation) · [author repository](https://github.com/mwaseemrandhawa/ChordFormer) | The paper separates frame-weighted from class-wise accuracy: 78.77% frame-wise versus 38.84% class-wise in its large-vocabulary evaluation. The participant's report gives MIREX 2026 results of 80.01% Maj/min and 69.02% sevenths on Billboard2013, but 52.10% and 39.61% on JSIR jazz. It remains a strong published option for richer chords. | Aggregate scores mask the long tail and domain drop. The official MIREX results page was indexed by search but returned a server error on direct opening during this review. The author repo exposes checkpoints but no license, and its README calls for manual CPU changes. |
| [BTC-HCQT GuitarSet benchmark](https://github.com/marcusfkelley/btc-hcqt/blob/main/BENCHMARK.md) | A recent reproducible `mir_eval` benchmark reports 80.9% root and 64.6% sevenths for baseline BTC on held-out GuitarSet; its HCQT variant ties it. | Dataset-proximate, but it does not report the approved triad score for this project's 60-track cohort. Treat its results as supporting evidence, not a substitute for the local metric. |

The 2026 MIREX participant reports also show that newer entries can exceed 60%
on Billboard or Yamaha pop data while falling well below it on JSIR jazz,
especially for sevenths. These benchmark outputs are not a comparable prediction
for the local GuitarSet score.

## Evaluation rule

If a pretrained candidate is later approved for inference, score the same 60
cached recordings with the frozen duration-weighted performed-track
`mir_eval` triad protocol and compare directly with 42.4768%. Report tetrads as
secondary, and add a supported-class or complex-chord breakdown so a strong
overall weighted score cannot hide weak rare-quality recognition. Only a result
above 60% on that primary metric satisfies the current no-expensive-training
policy; published weighted scores, macro class averages, and sevenths results
answer different questions.
