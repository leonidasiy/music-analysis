# Quality improvements: plausibility, effort and validation

Status: 2026-10-21. The owner requests deeper research and permits moving on
when effort does not justify likely benefit. They subsequently approve richer
chord recognition, including suspended and seventh chords, **conditional on
validated overall benefit**. This authorizes changing the supported chord
vocabulary; it does not establish that a candidate works.

## Decisions supported by the evidence

| Area | Plausible path | Decision and reason |
| --- | --- | --- |
| Chords | Better harmonic features; a richer vocabulary; eventually a sequence model that distinguishes roots and chord components | Run one inexpensive harmonic-only comparison and one separate expanded-template baseline. Existing dependencies and local licensed media make rejection cheap. A learned-model trial is a larger follow-up, not an assumed upgrade. |
| Key | Better pitch features or a trained global-key model | Defer another profile/representation sweep. Prior CQT/CENS/FFT, harmonic and alternative-profile comparisons already show subgroup or candidate-ranking regressions. New work needs a distinct hypothesis and more suitable references; see [key evidence](key_profile_comparison.md). |
| Tempo | Learned beat events plus a reliable choice of pulse level | Defer another adapter tweak. Beat This! already lost on exact BPM locally; better octave-aware scores did not fix half/double-tempo errors. The author's [model guidance](https://github.com/CPJKU/beat_this#available-models) also requires checking training overlap. See [local comparison](rhythm_model_comparison.md) and [rejected pulse selector](pulse_selection_followup.md). |
| Melody/solo lead | Evaluate role-conditioned existing-model prompts against melodic-source labels | Defer automatic selection. Instrument-presence labels cannot validate this role. MedleyDB provides melodic-source annotations but has [noncommercial research terms and access requirements](https://medleydb.weebly.com/downloads.html); the [existing review](lead_instrument_ties.md) remains applicable. Neither prominent sound nor instrument score alone proves melody/solo. |
| Musical structure | Chroma/timbre recurrence and novelty, followed by section-label evaluation | Technically plausible with installed libraries, but it needs a different benchmark and the owner's section-standard decision before calling sections verse/chorus. The [official Laplacian segmentation example](https://librosa.org/doc/0.11.0/auto_examples/plot_segmentation.html) implements recurrence-based segmentation; it does not certify semantic verse/chorus labels. Defer that claim. |
| Listening/correction workflow | Improve inspection of existing results and compare existing reports | Lower inference cost than adding models. Current free-text corrections already accept complex chord labels separately from predictions. Reference comparison remains a useful next implementation task if the current decoder experiments fail; it should reuse reports and clearly retain their uncertainty. Its user value still needs pilot feedback. |

The [primary-source model review](quality_model_research.md) compares Chordino,
madmom, Essentia, Jiang's large-vocabulary model and ChordFormer. Published
percentages use other datasets and scoring rules and cannot forecast a local
gain. Estimated integration days are engineering judgments, not measurements.
Fine-tuning remains premature: a compatible pretrained comparator and a suitable
evaluation corpus should come first. No new checkpoint, package or third-party
recording is obtained in this research round; synthetic controls are generated
locally.

## Where the current chord errors come from

The archive-only audit uses exactly the earlier 18 comping recordings, original
performed annotations, all 510.6728 labeled seconds and official `mir_eval==0.8.2`.
For each reference interval, an oracle may pick whichever label agrees best.
This uses the answers themselves, so these ceilings are **representational
capacity, not an achievable score or an expected improvement**.

| Diagnostic on performed references | Current actual agreement | Current-vocabulary oracle | Expanded-standard oracle |
| --- | ---: | ---: | ---: |
| Primary triad agreement | 49.5916% | 70.9009% | 89.4948% |
| Secondary tetrad agreement | 38.9871% | 50.4431% | 79.8277% |

Under the current vocabulary, **148.6011 seconds** are unrepresentable in the
primary metric, accounting for **57.73% of its remaining error time**. Another
108.8209 seconds could agree within the current vocabulary but do not. This
supports testing richer labels while showing that representation alone will
not fix everything. A richer output list can also create false complex chords.

The primary triad metric intentionally ignores higher extensions. The secondary
official tetrad metric distinguishes a seventh from the corresponding triad and
handles suspended qualities, but it still ignores bass/inversion and aliases
certain ninth/11th/13th spellings. Those distinctions must not be advertised as
validated by this score. Neither metric has `N` ground truth in this corpus.

The audit preserves both instructed/performed tracks, recording/style/performer
breakdowns, exact label vocabularies, package/source identities and original
annotations in `output/chord-error-budget-2026-10-21.json`, with its driver
`output/audit_chord_error_budget_2026_10_21.py`. Assertions check known sus/seventh
examples, original score reproduction and error-budget identities. It performs
no audio decoding or model inference.

## Completed bounded experiment

The experiment uses all 60 unique comping recordings already cached through the
three canonical GuitarSet manifests: the original 18 and 42 additional recordings.
All are previously inspected in other diagnostics and share composition families;
the additional group is not a fresh independent holdout. No recording is chosen
based on the new candidate's predictions.

Baseline and two separate frozen variants run complete DSP with instrument
models skipped. The harmonic-only candidate changes the input to chord chroma;
the key branch remains untouched. The expanded candidate changes the template
bank alone, using 16 standard qualities whose evaluator representations preserve
the relevant pitch classes. It includes sus2/sus4 and seventh qualities, without
claiming detailed ninth/11th/13th detection. Timings, median smoothing and report
structure remain fixed. All non-chord report fields must agree within pairs.

Primary performed triads, secondary performed tetrads, instructed references,
style/performer/cohort results, synthetic controls and runtime are kept separate.
The owner's >5% relative rule controls whether to continue refinement; beneficial
implemented changes below it remain eligible for retention. Regressions and
serving cost still matter to the overall-benefit judgment.

All **60/60** recordings completed under all three engines, without engine or
scoring errors. The comparison covers **1,832.6404 labeled seconds** per engine;
no failed recordings are removed. All 18 original baseline chord predictions
replay exactly, and all 120 paired non-chord report assertions pass.

| Performed references, all 60 | Baseline | Harmonic-only | Relative change | Expanded templates | Relative change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary triad agreement | 42.4768% | 42.1503% | −0.7688% | 24.8687% | −41.4534% |
| Secondary tetrad agreement | 34.3404% | 34.4324% | +0.2680% | 18.3999% | −46.4191% |

The harmonic primary change is **−0.3265 percentage points**; expanded templates
lose **17.6081 percentage points**. These relative changes use the same all-60
baseline. Its lower score than the earlier 49.5916% is due to the larger cohort,
not a changed production estimator. The original 18 still score exactly 49.5916%.

| Performed primary, separate cohorts | Recordings | Baseline | Harmonic-only | Expanded templates |
| --- | ---: | ---: | ---: | ---: |
| Original diagnostic | 18 | 49.5916% | 48.0833% | 27.6903% |
| Additional cached performances | 42 | 39.7284% | 39.8584% | 23.7788% |

Harmonic-only gains slightly on the additional group but loses on the original
group. It improves primary agreement for three performer groups and one style
(singer-songwriter), while the others regress. Expanded templates regress on
primary agreement for **every performer and style group**. Its secondary gain
for bossa nova does not offset the aggregate loss. Instructed-track scores are
also archived: baseline/harmonic/expanded triads are 52.0342%/52.3858%/26.3796%,
and tetrads 48.1275%/48.4720%/16.4337%. These secondary readings do not replace
the predeclared performed primary metric.

All 24 clean major/minor controls score exactly under all three engines. The
expanded bank gets four of five known complex controls exactly: `Csus2`,
`D#sus4`, `G7`, and `Fmaj7`. It calls `Amin7` **`Cmaj6`**, which has the same
pitch classes. This illustrates why synthetic capability is insufficient and
why a root/context-aware method is a distinct hypothesis. The archive's complex
control pass flag checks both triads and tetrads, while the written protocol
requires tetrads; the pass/fail decision is identical for these five controls.
Quiet controls and digital silence remain separate diagnostics, not exclusions.

The expanded bank recovers some seventh/suspended reference time, but loses much
more established triad time. On plain major references, secondary agreement falls
**77.11% → 30.23%** over 620.2614 seconds; plain minor falls **71.37% → 26.05%**
over 201.4468 seconds. Plain dominant-seventh agreement reaches only 22.37%,
major-seventh 31.13%, minor-seventh 2.74%, sus2 4.90%, and sus4 7.63%.
These are duration recall-like figures against the specified reference quality,
not precision or general-song accuracy. No `N` reference occurs in the real set.

Summed local analysis-call times over the 60 real recordings are baseline
**129.1694 s**, harmonic-only
**190.0505 s**, and expanded **121.9397 s**. Harmonic-only uses about **47.13%
more** time in this run. Rotating engine order reduces order bias, but these are
single local DSP-only observations with instrument inference skipped, not cloud
costs or a repeated full-workflow speed benchmark.

**Decision: reject both candidates and stop these two refinement paths.** Neither
demonstrates overall benefit; this is not rejection of a positive gain below 5%.
Keep the existing estimator and all previously applied beneficial changes.
Do not tune another flat-bank variant against these inspected outcomes. A pinned,
isolated trial of the MIT-distributed Jiang large-vocabulary model is the best
distinct model comparison identified by the research, before fine-tuning. It
requires separately authorized model access and ordinary asset review; it is
not a promised improvement or a production adoption decision. If that trial is
deferred, reuse existing reports for a reference-comparison workflow rather than
spending more time on small chord-template sweeps.

## Archive and verification

The complete local experiment is retained under
`output/quality-plausibility-2026-10-21/`: `protocol.md`, `protocol.json`,
`freeze.py`, `run_comparison.py`, immutable `frozen/` engines/scorers, controls,
and `results.json` with complete reports, original annotations, scores, timings,
source identities and failures. Outputs are created exclusively with private
file permissions and checkpointed through the existing artifact writer.
The earlier failed preflight reserved no inference results: a `Path` serialization
error was fixed before any analyzer call, preserved, then the protocol was frozen.

Protocol SHA-256:
`4d5115813e3d3b527328d25ed33359c4d6bfecfa364c6ea22989c5be46bbae80`.
Finished results SHA-256:
`aae53e8082138cd5ffaa2a38102d67cddd5d6b7adbaa711544ec5ec3d3b62a71`.
The frozen scorer is the version imported before inference. Two later workspace
wording edits change only its module description and invalid-metric error text;
the frozen bytes and recorded hash remain intact. No analysis engine changed.

An independent read-only audit rescored all 720 real case/role/metric/variant
combinations and all 192 control comparisons from archived predictions. Every
case score and cohort/style/performer aggregate matches within 1e-10. It also
checks input/source/report hashes, the unchanged denominators and baseline replay,
all 120 non-chord assertions and private result permissions. Per-quality bucket
figures above are descriptive extractions, not a separate precision validation.

## Small applied compatibility repair

The recurring-progression chart previously interpolated report chord strings
directly into HTML. It now uses the existing escaping helper for visible text,
the accessible label and tooltip. This preserves current outputs and prepares
the same UI for safe complex-label rendering. A focused fixture covers `Csus2`
and `Cmaj7`, interval seeking, and a label containing HTML. The Node frontend
harness passes. The evaluator now accepts the official standard shorthand
qualities and offers explicit triad/tetrad comparisons; 14 related tests pass in
the isolated evaluation environment. Application dependencies are unchanged.
