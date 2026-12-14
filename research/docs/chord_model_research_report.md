# Consonance-ACE research and evaluation report

**Review date:** 2026-10-21  
**Status:** pretrained Consonance-ACE remains in the analysis pipeline; no training or fine-tuning was performed or authorized. This report records the evidence and limits; it is not a legal certification or a general-accuracy claim.

**Vocabulary follow-up (Modal v11, runtime `a1e9319`):** product decoding now emits major/minor labels only,
with `X` (displayed **Unclear**) for unsupported harmony and `N` for the model's
no-chord prediction. Seventh chords, suspensions, extensions and bass inversions
are no longer emitted as distinct predictions. The pretrained checkpoint is
unchanged. The historical benchmark sections below describe the earlier native-label decoder;
they must not be presented as measured accuracy of the reduced vocabulary. The
[2026-10-22 abstention comparison](chord_abstention_comparison.md) separately
measures the current reduced decoder: 54.05% performed triad agreement and 7.32%
unclear time on the same inspected corpus. Five relaxations mostly fill rejected
time incorrectly, so the existing 0.50 pitch threshold and rules are retained.

## Preliminary limitation: seventh and extended chords

The latest retained hop-2,048 run's
[native reference-quality slices](../../output/chord-hop-2026-10-21/quality-slices.json)
show the following duration-weighted tetrad agreement on performed references:

| Reference quality | Recordings containing quality | Labeled seconds | Tetrad agreement |
| --- | ---: | ---: | ---: |
| Plain major | 45 | 691.990 | 83.32% |
| Plain minor | 25 | 210.614 | 81.86% |
| Major seventh | 16 | 132.124 | 40.75% |
| Dominant seventh | 28 | 197.865 | 35.16% |
| Minor seventh | 17 | 122.996 | 17.75% |
| Half-diminished seventh | 13 | 51.919 | 31.40% |
| Suspended second | 11 | 46.404 | 0.00% |
| Suspended fourth | 9 | 24.304 | 5.33% |

These results support omitting seventh detail as well as sus/voicing detail in
the product. They measure agreement over **reference-labeled time**, not the
precision of every emitted seventh label. They come from the same inspected
60-recording, guitar-only corpus, with dependent performances and notation and
reference-construction limitations; they do not establish mixed-instrument
accuracy or justify a new universal reliability threshold.

The reduction retains the predicted root and requires a detected root pitch and
exactly one major/minor third above the existing 0.5 pitch threshold. A detected
altered fifth, conflicting thirds, or insufficient evidence returns `X` rather
than forcing a major/minor reading or treating unsupported harmony as no chord.
The existing missing-fifth tolerance remains. Extensions/inversions are omitted
when a supported major/minor reading exists, so an actual seventh may be shown
only as its underlying major/minor chord. `X` is excluded from recurring
progressions. This sacrifices sometimes-correct seventh information, does not
repair root or timing errors, and may increase abstention. Simpler labels alone
are **not evidence of improved recognition accuracy**; historical tetrad scores
remain preserved and cannot validate the reduced output's seventh recognition.

**Pre-reduction hop follow-up:** the completed [hop comparison](chord_hop_comparison.md)
retains hop 2,048. Its native-label performed triads/tetrads are **55.77%/51.12%**,
versus this report's original hop-512 result of 46.16%/40.46%. All 60 cases and
720 independent score checks complete. The historical model comparison below
is preserved; six recordings and some reference-quality slices regress in the
new comparison, and training-cache provenance remains unknown.

## Finding

Across the frozen 60 GuitarSet recordings, performed triads rise from 42.48% to 46.16% and tetrads from 34.34% to 40.46%; every sampled style and performer improves on primary triads. Root agreement slips from 63.00% to 61.95%, funk triads remain at 18.46%, and instructed tetrads fall from 48.13% to 41.60%.

The primary score misses the owner's 60% no-training target. The pretrained model remains, but no training or fine-tuning is authorized. This small, repetitive guitar corpus is neither a fresh holdout nor a human-agreement estimate.

## Model and published research

Consonance-ACE predicts chord tones, root, and bass separately using consonance-weighted label smoothing. The paper uses ChoCo's Isophonics/McGill Billboard annotations for train/validation and RWC Pop/USPop for test. It describes 20-second excerpts at 50% overlap and −5 to +6 semitone augmentation. GuitarSet is outside that published evaluation. ([ACE paper, §§3–4](https://arxiv.org/html/2509.01588); [ChoCo dataset paper](https://doi.org/10.1038/s41597-023-02410-w))

| Published paper result | Standard task result for “Ours, Decomposed, Consonance” |
| --- | ---: |
| Root | 84.0% |
| Triads / Tetrads / Sevenths | 72.7% / 60.8% / 66.0% |

These published scores use different data and do not predict local checkpoint performance.

Its four-annotator CASD analysis discusses annotation disagreement; it does not estimate GuitarSet's ambiguity. ([ACE paper, §3.1](https://arxiv.org/html/2509.01588); [Koops et al. on CASD](https://eprints.soton.ac.uk/431806/))

## Checkpoint, architecture, and inference

The integration pins [official source](https://github.com/andreamust/consonance-ACE/tree/d17633aea4e68e616e735d09df97b97ae3428e71) at commit **d17633aea4e68e616e735d09df97b97ae3428e71** and checkpoint SHA-256 **6ab1a314366fefb3d09e351ae7cb7f826a9e0718e94e7ff164df844ba7bcd954** (57,624,994 bytes). The [inference adapter](../../chord_model.py) verifies the hash and hyperparameters, removes the training-only similarity buffer, and loads every remaining tensor without missing or unexpected keys. Adapter parity is bitwise for CQT and forward tensors at 512 hop; all 60 native label sequences match upstream inference.

Architecture hyperparameters are input/projection 144; six Conformer layers; four heads; feed-forward width 1,024; depthwise kernel 31; convolution-first; group normalization off; dropout 0.4; positional encoding on (5,000 × 144). Checkpoint vocab sizes are simplified 50, root 13, bass 13, mode 8, major/minor 26, one-hot chord tones 12, and complete 170. Output heads are 12 chord-tone, 13 bass, and 13 root.

Saved loss/training metadata: learning rate 0.0008; root/bass/chord weights 1.0/1.0/2.0; minimum-note weight 0.05; smoothing alpha 0.075; mir_eval-on-validation false. The local model has 4,540,118 parameters and 721,734 buffers. Default PyTorch gradient flags do not indicate training: inference runs in eval mode with no optimizer or gradient update.

The pinned [trainer config](https://github.com/andreamust/consonance-ACE/blob/d17633aea4e68e616e735d09df97b97ae3428e71/ACE/trainer.gin) specifies batch 32, eight workers, seed 8031, augmentation, 85/15 train/validation, 100-epoch maximum, bf16 on one CUDA device, and top-three `val_loss` checkpoints with ten-epoch patience. The [loader](https://github.com/andreamust/consonance-ACE/blob/d17633aea4e68e616e735d09df97b97ae3428e71/ACE/dataloader.py) groups chunks by track, selecting Isophonics/Billboard caches for training and MARL for test. Yet model config minimum-note weight is 2.0 versus 0.05 in checkpoint metadata, and the checkpoint lacks feature/cache provenance. This is a release recipe, not proof of this checkpoint's training.

Inference uses peak-normalized mono audio at 22,050 Hz, 144 CQT bins, hop 512, 20-second chunks, activation threshold 0.5, minimum chord duration 0.5 seconds, and no beat synchronization. The paper specifies hop 2,048; pinned dataset-generation config also uses 2,048 but 10-second windows. The trainer points to an absent cache and the checkpoint does not record hop, CQT framing, cache provenance, or training excerpt duration. Parity at 512 therefore establishes fidelity to released inference code, not training-feature fidelity. The effect is unmeasured. See the separate [preprocessing and decoder source review](chord_preprocessing_findings.md).

Decoder behavior also matters for interpretation. The implementation argmaxes root and bass, thresholds chord activations at 0.5, and emits a Harte chord; the upstream decoder inserts a perfect fifth in some triad cases when its activation is absent. It removes chord segments shorter than 0.5 seconds. The upstream API pads the final chunk and leaves predictions beyond audio end; all 60 raw outputs contain such tails (0.4–19.5 seconds, median 11.2 seconds, 647.9 seconds in total). Production clips intervals to the exact audio duration. That is a boundary fix, not evidence that the raw upstream output was duration-safe.

## Local benchmark and metric contract

The 60 cached GuitarSet compings comprise original 18 plus additional 42, six performers and five styles (Funk 15, singer-songwriter 13, Jazz 12, Bossa Nova 10, Rock 10). They cover 27 source-track/lead-sheet contexts repeated one to four times. GuitarSet has six players and 30 lead sheets across five styles, three progressions and two tempi. No new audio was acquired. Frozen-manifest v1.1.0 audio and JAMS carry CC BY 4.0 attribution ([Zenodo record](https://zenodo.org/records/3371780)); see the [project rights review](../../docs/music_rights_and_accuracy.md). ([Dataset page](https://guitarset.weebly.com/); [Xi et al., ISMIR 2018](https://ismir2018.ismir.net/doc/pdfs/188_Paper.pdf))

Primary metric: performed-track, duration-weighted triad agreement. Secondary: performed tetrads, instructed triads, instructed tetrads. All 60 predictions were scored on both reference tracks (240 comparisons) using mir_eval 0.8.2 and full reference-labeled overlap: **1,832.6404 pooled seconds**, not a mean of recording percentages. ACE outputs and reference extensions, inversions, and interval labels remain native; only the historical baseline's compact Cmaj/Cmin symbols are reversibly represented as equivalent Harte major/minor labels. No labels or failed cases are dropped, and no boundary collar is used.

Agreement is total correctly labeled seconds divided by total reference-labeled seconds, pooled across recordings. Missing predictions and ambiguous prediction overlaps count wrong; overlapping reference intervals or unsupported labels raise errors rather than disappearing from the denominator. Prediction tails outside annotated time cannot improve the score. The preserved references contain no `N`/`X` chords, so this cohort does not measure correct abstention on genuinely chord-free passages.

The approved triad/tetrad comparisons do not compare bass as a separate inversion field: C major, C/E, and C/G receive the same credit. In mir_eval 0.8.2, triads compare bitmap indices 0–7 (root through fifth); tetrads compare all 12 bits. Encoding includes slash bass, so chord-tone inversions are equivalent but a non-chord-tone bass can affect score. Upper extensions are parsed as supplied, without reduction to a canonical label. The [pinned chord API](https://github.com/mir-evaluation/mir_eval/blob/0.8.2/mir_eval/chord.py) defines these details.

| Track and metric | Frozen baseline | Applied ACE | Change |
| --- | ---: | ---: | ---: |
| Performed triads — primary | 42.48% | 46.16% | +3.69 percentage points; +8.68% relative |
| Performed tetrads | 34.34% | 40.46% | +6.12 points; +17.82% relative |
| Instructed triads | 52.03% | 52.67% | +0.63 points; +1.22% relative |
| Instructed tetrads | 48.13% | 41.60% | −6.52 points; −13.55% relative |

Both cohorts improve on performed triads and tetrads: the original 18 gain 5.24 and 9.95 points; the additional 42 gain 3.08 and 4.64 points. Every sampled style and performer improves on primary triads, though not every individual case does. The all-60 applied production replay matches the official trial to rounding and preserves all non-chord report fields except the expected model attribution. It does not change the evaluation data or score definition.

## Where agreement is weakest

The independent duration partition below explains why a 46.16% triad score is not just a seventh-chord omission problem. The labels are assessed only where the performed reference supplies a chord. A predicted N is an observed no-chord output over reference-labeled time; it is not proof that the audio itself is silent or ambiguous.

| Outcome over performed-reference time | Seconds | Share |
| --- | ---: | ---: |
| Exact tetrad agreement | 741.51 | 40.46% |
| Triad agreement, tetrad/extension differs | 104.49 | 5.70% |
| Same root, wrong triad | 289.30 | 15.79% |
| Wrong root | 469.65 | 25.63% |
| Predicted N | 227.69 | 12.42% |
| Missing prediction | <0.001 | <0.01% |

Root agreement is 61.95%, below the baseline's 63.00%, despite higher triad and tetrad scores. Remaining triad errors are mainly predicted N, wrong roots, and same-root quality errors; the gains do not show general root-estimation improvement.

There is also a label-semantics limitation worth isolating: ACE decodes interval-form Harte labels while mir_eval 0.8.2 parses the supplied shorthand/interval encoding directly, without reducing upper extensions. A source check found Harte prettification leaves C:(1,9,5) explicit, maps C:(1,3,5,b7,9) to C:9, and maps C:(1,4,5) to C:sus4. The frozen raw predictions contain ten segments across nine unique labels with explicit upper degrees, including A:(1,9,5), C#:(1,9,5), C#:(9,b5,b7), C:7(b9), and F:maj6(9)/9. This makes representation-sensitive mismatches plausible, but their effect on the aggregate score has not been quantified. Retain the approved scorer and test aliases as a separate diagnostic; do not revise headline metrics without a separately approved scoring standard.

Controlled calls confirm both current metrics score `C:9` against `C:7` as 1, and `C:maj(9)` against `C:maj` as 1. They score `C:(1,9,5)` against `C:sus2` as 0, but against `C:5` as 1: the explicit upper ninth is discarded with `reduce_extended_chords=False`. Thus these metrics do not independently verify every upper extension, and the same pitch-class interpretation can receive different scores depending on notation. These examples diagnose the frozen evaluator; they do not quantify how much of the observed low sus score comes from this effect.

| Style | Cases | Labeled seconds | ACE triads | Baseline triads | ACE tetrads | Predicted N |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bossa Nova | 10 | 241.5 | 32.57% | 23.55% | 22.95% | 6.26% |
| Funk | 15 | 505.3 | 18.46% | 16.26% | 14.63% | 27.36% |
| Jazz | 12 | 275.2 | 34.70% | 34.68% | 29.02% | 15.03% |
| Rock | 10 | 300.2 | 70.96% | 66.70% | 65.75% | 5.39% |
| Singer-songwriter | 13 | 510.4 | 71.61% | 67.34% | 65.61% | 3.29% |

Funk has the lowest score and highest predicted-N share, plus 40.50% wrong-root time. Style, player technique, progression, chord vocabulary, arrangement, and repeated source material are intertwined, so these are descriptive slices.

| Reference group | Seconds | ACE triads | ACE tetrads | Baseline triads / tetrads |
| --- | ---: | ---: | ---: | ---: |
| Major family including extensions | 907.9 | 63.78% | 56.62% | 60.83% / 53.48% |
| Minor family including extensions | 374.5 | 44.65% | 38.72% | 44.89% / 38.39% |
| Dominant 7/9/11/13 family | 236.7 | 33.58% | 27.58% | 24.52% / 0.00% |
| Interval-defined or other | 183.9 | 8.18% | 7.58% | 0.00% / 0.00% |
| Suspended | 70.7 | 2.79% | 0.00% | 0.00% / 0.00% |
| Diminished / half-diminished | 51.9 | 6.13% | 6.13% | 0.00% / 0.00% |

Narrow plain major and minor labels score about 73% and 67% at triad level; broader major/minor families include extensions and are harder. Dominant 7/9/11/13 references cover 236.7 seconds: ACE scores 33.58% triads and 27.58% tetrads, versus the template baseline's 24.52% and 0.00%. Baseline tetrads are zero because the old template emits only major/minor labels. ACE still misses most dominant-reference time at tetrad level. Major-seventh/minor-seventh qualities are grouped under major/minor in this diagnostic.

A separate coarse pitch-count slice reports triad/tetrad agreement of 8.66%/8.03% for two encoded pitch classes (173.6 seconds), 60.45%/56.60% for three (1,071.7 seconds), 34.84%/23.02% for four (525.7 seconds), and 0%/0% for five (61.6 seconds). These bins mix chord types and styles; pitch count is not a clean complexity or ambiguity measure.

The five lowest-scoring performed recordings are:

| Recording | Style / player / cohort | ACE / baseline triads | Reference seconds |
| --- | --- | ---: | ---: |
| 04_Funk1-97-C_comp | Funk / 04 / original 18 | 0.0% / 0.0% | 29.69 |
| 03_Jazz3-150-C_comp | Jazz / 03 / additional 42 | 0.0% / 0.0% | 25.60 |
| 04_Funk2-119-G_comp | Funk / 04 / additional 42 | 4.2% / 3.9% | 32.26 |
| 04_Jazz2-110-Bb_comp | Jazz / 04 / additional 42 | 5.6% / 20.5% | 34.90 |
| 05_Funk3-98-A_comp | Funk / 05 / additional 42 | 6.3% / 37.9% | 39.18 |

No one has adjudicated these cases by listening or compared alternative expert labels. They are candidates for future error analysis, not evidence that the model or the reference is correct.

## What the scores establish, and what they do not

The result beats the earlier major/minor template on this inspected set under approved inversion-invariant metrics, and shows the tetrad tradeoff, lower root agreement, error composition and style gap. The scorer audit reproduces pooled duration and scores. The paper does not list GuitarSet, but checkpoint/cache provenance is incomplete, so training-set independence is unverified.

It does not establish performance on mixed pop, piano, full-band/live recordings, arbitrary voicings, uploads or new songs. All 30 GuitarSet lead sheets appeared in earlier local selections, so repartitioning them cannot create a holdout. No confidence intervals were computed; future uncertainty estimates should cluster source tracks.

GuitarSet's instructed chords transcribe the lead sheet; performed chords derive from note annotations with lead-sheet segmentation and roots. Performed labels are not independent multi-rater consensus, so a mismatch may involve the model, note-derived labels, lead-sheet convention, voicing, or alignment. CASD does not identify ambiguous GuitarSet labels. Performed tetrads improve 6.12 points while instructed tetrads fall 6.52 points; keep the two outcomes separate.

The subsequent [hop comparison](chord_hop_comparison.md) measures the 2,048-vs-512 effect, but the checkpoint's training grid remains unresolved. Package-version drift and CUDA/MPS performance are also unmeasured; timings here are CPU-only and use short excerpts.

## Reproduction and integration record

The run used Python 3.12.10, PyTorch 2.14.1, torchaudio 2.11.0, librosa 1.0.0, NumPy 2.5.4, SciPy 1.18.1, mir_eval 0.8.2, Harte Library 0.4.5, music21 10.5.0, and Lark 1.3.1. Inference totaled 25.48 CPU seconds (median 0.408, max 0.672); first load was 0.045 seconds. This is not an upload latency guarantee. CUDA and MPS were not measured; current selection uses CUDA if available, otherwise CPU.

The process disabled Weights & Biases; the reviewed inference closure has no telemetry or remote-inference call, and no audio left the machine. The MIT-licensed upstream repository includes the checkpoint, but the reviewed commit has no separate weight-license statement. This is a documentation uncertainty, not evidence of a training-data prohibition. See [asset/license review](consonance_ace_assets.md).

Production replay covers all 60 reports, preserves non-chord fields except model attribution, and clips padded tails. Validation ran 179 Python tests: 173 passed and six evaluation-marked tests were skipped. Fifteen isolated evaluation tests passed, covering C:maj/C:maj/3/C:maj/5 inversion equivalence, labels, and interval boundaries. The 60-report replay mocks instrument inference; it checks chord integration and report preservation, not a fresh full raw-audio instrument-model run.

## Prioritized research questions

| Priority | Question and falsifiable test | Decision value |
| --- | --- | --- |
| 1 — completed | The [paired hop comparison](chord_hop_comparison.md) tests all 60 cases with other settings fixed, preserving predictions, source/lead-sheet-clustered results, subgroup scores and runtime. | Hop 2,048 is retained locally at 55.77% primary agreement; the gain does not prove which grid generated the hidden training cache. |
| 2 | For confirmatory evidence, use new or previously uninspected source material; group every performer, key, take, and version of each source/lead sheet into a single split. Report source-clustered intervals and both instructed/performed tracks. | Repartitioning these inspected 30 lead sheets is not a fresh holdout; new material is required for a stronger generalization estimate. |
| 3 | Blindedly review a preregistered sample of N predictions, wrong roots, same-root quality errors, and tetrad-only misses; ask multiple qualified annotators to mark chord, boundary, and alternate plausible labels. | Separates reference construction/alignment issues from model errors, and quantifies ambiguity instead of inferring it from low scores. |
| 4 | Audit Harte prettification and mir_eval 0.8.2 on controlled pitch-class-equivalent label pairs, then count potential aliases in the frozen outputs without changing the approved scores. | Measures notation sensitivity separately; any new scoring standard requires its own approval. |
| 5 | Tune the threshold and 0.5-second event filter on a validation set grouped by lead sheet, then freeze them before scoring a distinct source-track test set. | Tests whether low funk/N and short-event failures respond to inference settings without test-set tuning. |
| 6 | Evaluate on an independently sourced, rights-cleared non-guitar or mixed-instrument corpus, and separately test CPU, CUDA, and Apple MPS builds on fixed audio. | Establishes whether the current acoustic-guitar result transfers and whether device/runtime support is operationally adequate. |

Items 2–6 remain proposals; item 1 is complete. Its follow-up uses existing local audio and inference only, without training, cloud processing, scorer changes or threshold tuning. No training is authorized. The 60% no-training target remains unmet at the current 55.77%.

## Artifact index

The [official trial archive](../../output/consonance-ace-trial-2026-10-21/REPORT.md) preserves protocol, hashes, raw predictions, logs, and case scores. Final scores and replay are in [production-scores.json](../../output/consonance-integration-2026-10-21/production-scores.json) and [pipeline.json](../../output/consonance-integration-2026-10-21/pipeline.json); adapter parity is in [parity_report.json](../../output/consonance-adapter-2026-10-21/parity_report.json). Error analysis is in the [diagnostic report](../../output/chord-error-diagnostic-2026-10-21/REPORT.md) and its JSON.

The companion [evidence manifest](../../output/chord-research-report-2026-10-21/evidence_manifest.json) records the pins, key artifact hashes, metric totals, and runtime versions. Re-running the research scoring checks from the repository root, in an environment with mir_eval 0.8.2, is:

~~~bash
output/chord-benchmark-2026-10-21/eval-venv/bin/python output/chord-error-diagnostic-2026-10-21/diagnose_errors.py
output/chord-benchmark-2026-10-21/eval-venv/bin/python output/consonance-ace-trial-2026-10-21/verify_evaluator.py
~~~

To re-score the already generated production reports without running inference, use:

~~~bash
output/chord-benchmark-2026-10-21/eval-venv/bin/python output/consonance-integration-2026-10-21/score_pipeline.py
~~~

These checks read cached artifacts. Re-running inference requires the isolated model environment, local cached audio/annotations, and a new run ID.

## References

1. Andrea Poltronieri, Xavier Serra, and Martín Rocamora. “[From Discord to Harmony: Decomposed Consonance-based Training for Improved Audio Chord Estimation](https://arxiv.org/abs/2509.01588).” ISMIR 2025.
2. [Official Consonance-ACE repository at the reviewed commit](https://github.com/andreamust/consonance-ACE/tree/d17633aea4e68e616e735d09df97b97ae3428e71), including inference code, model config, training config, and license.
3. Qingyang Xi, Rachel M. Bittner, Johan Pauwels, Xuzhou Ye, and Juan Pablo Bello. “[GuitarSet: A Dataset for Guitar Transcription](https://ismir2018.ismir.net/doc/pdfs/188_Paper.pdf).” ISMIR 2018; [dataset page](https://guitarset.weebly.com/).
4. J. de Berardinis, A. Meroño-Peñuela, A. Poltronieri, and V. Presutti. “[ChoCo: a Chord Corpus and a Data Transformation Workflow for Musical Harmony Knowledge Graphs](https://doi.org/10.1038/s41597-023-02410-w).” Scientific Data 10, 641 (2023).
5. H. V. Koops et al. “[Annotator subjectivity in harmony annotations of popular music](https://eprints.soton.ac.uk/431806/).” Journal of New Music Research 48(3), 2019.
6. Colin Raffel et al. “[mir_eval: A Transparent Implementation of Common MIR Metrics](https://colinraffel.com/publications/ismir2014mir_eval.pdf).” ISMIR 2014; [official chord source at 0.8.2](https://github.com/mir-evaluation/mir_eval/blob/0.8.2/mir_eval/chord.py).
7. Anmol Gulati et al. “[Conformer: Convolution-augmented Transformer for Speech Recognition](https://arxiv.org/abs/2005.08100).” Interspeech 2020.
