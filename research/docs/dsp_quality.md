# DSP quality sprint: evidence before replacement

The existing key and tempo estimators remain the production point estimators.
Two plausible key changes and a tempo-prior change did not establish an accuracy
improvement. This sprint instead adds measured tempo alternatives, an explicit
key disagreement warning, and abstention when the signal supplies no usable
pitch profile or too few detected onsets. These changes improve how limitations
are presented; they do **not** establish generally accurate key/tempo detection.

## Source and fixed selection

[GuitarSet v1.1.0](https://zenodo.org/records/3371780), by Qingyang Xi,
Rachel M. Bittner, Johan Pauwels, Xuzhou Ye and Juan P. Bello, is declared
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) by the original
[release API](https://zenodo.org/api/records/3371780). Attribution/citation:
Q. Xi et al., *GuitarSet: A Dataset for Guitar Transcription*, ISMIR 2018;
[doi:10.5281/zenodo.3371780](https://doi.org/10.5281/zenodo.3371780).
The release metadata and credits, publisher archive checksums, observed SHA-256
hashes, individual WAV/JAMS hashes and original key/tempo references are retained.
No audio or original annotation was modified. Expected key labels use equivalent
sharp spellings to match the engine. No endorsement is implied. CC grants cover
the licensor's applicable rights and include disclaimers, rather than warranting
all third-party rights; retain the supplied notices and attribution when sharing.

The [fixed manifest](../benchmarks/guitarset-dsp.json) contains the original
12 inspected recordings as development data and **24 additional recordings**
from 12 previously uninspected lead sheets, both comping and solo. Selection was
archived before any new predictions: for each of six performers, choose two
styles from a rotating five-style list, then the alphabetically first available
lead sheet, excluding every already inspected/selected lead sheet across
performers and the known timing/duplicate-note errata. All five source styles
are represented. Selection did not depend on predicted values.

The additional recordings share generated progression families with the old
selection. They provide a **fresh-recording diagnostic**, not independent
composition families, a representative popular-music sample or proof of absence
from pretrained training data. Global JAMS key/tempo labels express dataset
references; listening adjudication remains necessary for ambiguous metrical or
tonal readings. Instrument, chord, meter, technique and section quality were not
scored here. See [the initial baseline](guitarset_baseline.md) for annotation
methods, errata and wider limitations.

## Predeclared comparisons and results

Key comparisons used the same Krumhansl profiles with: existing frame-normalized
CQT chroma; unnormalized CQT chroma (energy-weighted across time); and CQT chroma
after harmonic/percussive separation. Normalization changes which frames dominate
but does not add a new trained model. The official
[chroma CQT documentation](https://librosa.org/doc/0.11.0/generated/librosa.feature.chroma_cqt.html)
describes column normalization, and
[harmonic extraction](https://librosa.org/doc/0.11.0/generated/librosa.effects.harmonic.html)
describes the separation operation.

Tempo compared the existing librosa onset-autocorrelation estimator and its
120 BPM pseudo-log-normal prior with the documentation's uniform-prior example
(`scipy.stats.uniform(30, 300)`, support 30–330 BPM; the estimator's existing
320 BPM search bound still applies). These are experimental priors, not product
validity limits. See the official
[tempo API](https://librosa.org/doc/0.11.0/generated/librosa.feature.tempo.html).
No prior was optimized against either split. All alternatives were declared
before the additional recordings were evaluated; the old 12 informed the decision
to retain the existing point algorithms, which the new 24 then checked.

| Key representation | Development top 1 | Development top 5 | Fresh top 1 | Fresh top 5 |
| --- | ---: | ---: | ---: | ---: |
| Existing normalized CQT | 4/12 | 8/12 | 12/24 | 19/24 |
| Energy-weighted CQT | 4/12 | 9/12 | 11/24 | 20/24 |
| Harmonic-only normalized CQT | 4/12 | 8/12 | 12/24 | 19/24 |

| Tempo prior | Split | Median raw error | Mean raw error | Maximum raw error |
| --- | --- | ---: | ---: | ---: |
| Existing 120 BPM prior | Development 12 | 1.33% | 21.67% | 109.74% |
| Uniform | Development 12 | 33.33% | 58.98% | 226.26% |
| Existing 120 BPM prior | Fresh 24 | 2.13% | 19.98% | 105.08% |
| Uniform | Fresh 24 | 3.59% | 40.76% | 216.66% |

Raw error is `abs(predicted / reference - 1)` with **unrounded** DSP outputs;
small differences from the earlier Flask archive reflect its one-decimal report
rounding. No post hoc pass threshold was introduced. Medians conceal substantial
errors, so the mean and maximum are shown too. Candidate coverage is not accuracy
of the first estimate or a calibrated probability.

## Production contract

The application now uses `_estimate_key` and `_estimate_tempo` in `analyzer.py`.
The existing `key`, `key_candidates` and `tempo_bpm` fields remain, with these
explicit behaviors and additional fields:

- `key_status`: `estimated`, `ambiguous` when frame-normalized and energy-weighted
  chroma favor different keys, or `unclear` for a constant signal/numerically flat
  pitch-class profile. The latter returns `key: {key: "Unclear", score: 0}` and an
  empty candidate list. `key_reason` describes the basis.
- `key_score_margin`: difference between the first two rounded similarity scores;
  it is **not** a confidence value. `key_alternative` contains the energy-weighted
  top candidate and its method. The primary estimate/ranking is unchanged.
- `tempo_status`: `unclear` with `tempo_bpm: null` and no candidates if fewer than
  three onsets are detected. Three events supply two intervals, the minimum used
  here for a recurring-pulse proposal; this is a conservative reporting rule,
  not a universal perceptual boundary or an accuracy guarantee. Constant/DC
  signals bypass onset analysis too. `techniques.tempo_bpm` shares the nullable
  result. Existing consumers must display an unclear result rather than `null BPM`.
- Otherwise `tempo_status` is `estimated`. `tempo_candidates` contains up to five
  actual local maxima of the mean onset tempogram as `{bpm, strength}`, ranked
  by autocorrelation strength. They are measured alternatives, not arbitrary
  doubled/halved numbers. Their order can differ from the primary point estimate,
  which includes the original tempo prior. Strengths are not probabilities.
  `tempo_reason` explains pulse-level ambiguity.

On the fresh 24 recordings, **all key and rounded tempo point estimates matched
the original algorithms**. Four key reports were marked ambiguous (one matched
the reference key); the other 20 were estimated (11 matched). No recording met
the abstention rules. Nine errors among the 20 `estimated` cases demonstrate that
this status must not be displayed as confident/certain.

Silence, constant/DC input, a flat chroma matrix and a steady sine's false tempo
are now handled explicitly. **General unpitched detection remains unresolved**:
a pure 440 Hz sine can still receive an A-major key; a click train can receive
a key candidate marked ambiguous. One pitch does not establish a musical key,
and disagreement does not identify percussion reliably. We did not invent a
spectral threshold or promote a weak classifier to solve those cases. Sparse
rhythms may also be withheld despite a human hearing a pulse. These limitations
need task-specific evidence before broader abstention rules are introduced.

## Reproduction and evidence

Download the two original archives using the existing
[GuitarSet commands](../benchmarks/README.md). Then:

```sh
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmarks/evaluate_dsp.py \
  --split development --output output/dsp-quality/development-repeat.json
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmarks/evaluate_dsp.py \
  --split fresh_recordings --output output/dsp-quality/fresh-repeat.json
HF_HUB_OFFLINE=1 .venv/bin/python -m unittest discover -s tests -p test_dsp_quality.py
```

The runner verifies both complete archive SHA-256 hashes before extraction,
checks every selected member, preserves changed destination files, and only
reads local licensed audio. It never calls the instrument models, Modal or an
outside analysis service. Output creation is exclusive; an interrupted run can
leave a partial checkpoint and must not be called complete. Each completed
artifact embeds its selection, expected references, full candidate predictions,
source hashes and librosa version. Original JAMS/metadata remain in local ignored
source archives and the initial selection archive; the portable manifest pins
their exact bytes. Results and audio stay under ignored `output/`.

Recorded artifacts from 2026-10-20:

| Artifact | Cases | SHA-256 |
| --- | ---: | --- |
| `output/dsp-quality/development.json` | 12 | `4c7ccb5c22b7b70b2b4c417926fb26b59794ed929ad1e8ae3d81f95c676c619a` |
| `output/dsp-quality/fresh-recordings.json` | 24 | `b0d77218a7a58e63bc5c28977005645d045652bf4f1fe8c9d251e82e6e7c5b70` |
| `output/dsp-quality/fresh-quality.json` | 24 | `ed1f6f3413435c64d51f73582a2613f94bead543b2e704dab58fe7ca35b163cc` |

The first two archive the pre-change comparisons; the third additionally records
production quality fields for all 24 fresh recordings. The original selection
archive embeds complete JAMS and the original publisher metadata. The committed
manifest contains the same selected identities and member hashes in compact form.

Seven focused tests passed: silence/DC, numerically flat chroma, representation
disagreement without changing the primary key, fewer-than-three-onset abstention,
real periodic-click tempo equivalence/alternatives, steady-tone tempo abstention,
and C-major triad key equivalence. No fine-tuning, new dependency, billable
compute, independent listening review or general-audience accuracy claim was made.
