# Drum-performance rhythm diagnostic

Status: 2026-10-21. A fixed Groove MIDI Dataset selection broadens the acoustic-guitar
tempo diagnostics. All 193 paired cases and independent replays finish. The
median-aggregation candidate worsens both source types and is rejected;
the production tempo estimator, report schema and musical scoring standards remain
unchanged. This is local DSP evaluation, without model training or paid services.

A later [percussive-only onset comparison](percussive_tempo_comparison.md) also
fails the same 193-recording diagnostic: guitar mean error falls only 1.38%
relative, while drum error rises 0.98% and guitar comping regresses. The candidate
is rejected; the production tempo path remains unchanged.

## Source, rights and selection

Google LLC publishes [GMD v1.0.0](https://magenta.tensorflow.org/datasets/groove)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The recordings
are human performances rendered on an electronic drum kit, with metronome tempo
labels. They complement guitar recordings; they do not represent mixed songs.
The original [paper](https://arxiv.org/abs/1905.06118v2) is by Jon Gillick,
Adam Roberts, Jesse Engel, Douglas Eck and David Bamman, ICML 2019.

The frozen metadata selection includes all 47 validation and 77 test **beat** performances
whose metadata duration fits the existing 300-second pilot cap. It excludes fills
from this steady-beat diagnostic and one 305.406445-second validation beat. No
prediction determines admission. Nine selected MIDI performances have an empty
`audio_filename` in the original CSV: four validation and five test. They remain
explicit source-media exclusions, distinct from model abstentions. The available
audio diagnostic therefore has **115 recordings: 43 validation and 72 test**.
Original CSV rows, splits, drummer/style labels and MIDI identities are preserved
in [the manifest](../benchmarks/groove-rhythm.json).
Four test drummers play the same ten reference patterns; results are not independent
compositions or proof of performer-disjoint generalization. Short beat examples
remain included; unavailable estimates are counted separately from numeric errors.

Original WAV/MIDI/CSV bytes are unchanged. Derived selection, resampling and
predictions imply no endorsement. Keep the supplied credits and notices in the
[archived source page](../benchmarks/evidence/groove-source-2026-10-21.html).
CC BY permits commercial reuse subject to its terms, including attribution,
a license link and identifying modifications; its
[legal text](../benchmarks/evidence/groove-license-2026-10-21.html) does not warrant
every possible third-party right. This dataset admission does not clear the
application's separate checkpoint/dependency release questions.

The MIDI-only ZIP matches the publisher SHA-256
`651cbc524ffb891be1a3e46d89dc82a1cecb09a57c748c7b45b844c4841dcc1e`.
Audio is extracted by HTTPS ranges from the original 5,111,599,714-byte GCS ZIP,
pinned to generation `1556582299849385`. Every response must match its requested
Content-Range and generation before its body is consumed. ZIP CRCs verify selected
members, whose observed SHA-256 values are retained. Original CSV and selected MIDI
must exactly match the independently verified MIDI-only ZIP.

**The publisher's whole-audio-ZIP SHA-256 is not verified:** only selected ranges
are downloaded. Per-member hashes identify observed bytes; they are not independently
published audio checksums. The generation/ETag/object metadata and this limitation
are explicit in the protocol and manifest. No audio is uploaded or redistributed.

## Frozen comparison

The candidate changes exactly one argument: `librosa.feature.tempo(...,
aggregate=np.median)` replaces the existing default mean. Onsets, the eight-second
tempogram, 120-BPM prior, search range, candidate list, abstention and one-decimal
BPM output remain unchanged. The original metadata selection and candidate source
are frozen before inference; the source-availability addendum precedes drum
inference. The original helper is also called separately to check the diagnostic
copy. No pretrained model is loaded.

Scoring reuses `benchmark.score_report`: primary error is `abs(predicted/reference − 1)`.
The separate octave-aware diagnostic tests half/original/double reference and does
not make a half-tempo prediction an exact match. Report availability and mean,
median and maximum error by original split and relevant subgroups; do not combine
different source types into a population-accuracy headline.

Across all **78 unique previously admitted guitar tempo cases**, mean exact
relative error rises **17.9536% → 20.5756%**: **14.6043% relative worsening**, or
2.6220 percentage points. Three estimates improve, six worsen and 69 stay equal.
Both comping and solo subgroup means worsen. On `05_Funk3-98-A_comp`, reference
98 BPM, the prediction changes from 95.7 to 198.8 BPM. The candidate is rejected
as a general replacement.

The completed drum comparison also worsens, with every selected supplied WAV
returning an estimate:

| Source / original split | Recordings / available | Mean exact relative BPM error, current → median | Relative worsening |
| --- | ---: | ---: | ---: |
| GMD validation | 43 / 43 | 18.9905% → 19.0810% | 0.4770% |
| GMD test | 72 / 72 | 30.8520% → 31.7696% | 2.9742% |
| GMD combined diagnostic | 115 / 115 | 26.4168% → 27.0252% | 2.3029% |
| Existing GuitarSet cases | 78 / 78 | 17.9536% → 20.5756% | 14.6043% |

On drums, one estimate improves, four worsen and 110 stay equal. Median exact
error rises 2.0833% → 2.5490%; mean octave-aware error rises 7.6968% → 8.2888%.
The drum mean increase is 0.6084 percentage points, distinct from its 2.3029%
relative worsening. No source type or original drum split supports replacement.

The current drum median error is much smaller than its mean. Individual large
errors remain important: `drummer7/session3/24` gives 136 BPM against reference
67, and `drummer1/eval_session/4` gives 161.5 against 80. The new evidence supports
targeting pulse-level errors. A future method must be frozen and tested on
additional suitable recordings; these 115 are now inspected. Reclassifying a
double-tempo output as an exact match would change the standard and still needs
owner approval.

These cases are inspected diagnostics, not fresh held-out validation, listening
adjudication, beat-timing accuracy or evidence of whole-platform convergence.

The subsequent [PLP pulse-adapter comparison](plp_tempo_comparison.md) checks a
different Fourier pulse method on this same diagnostic. Both its initial and
numerically corrected versions worsen mean BPM error on drums and guitar;
independent reconstruction verifies all 386 pulse vectors. Neither is adopted.

## Reproduction and verification

Owner-only archives and original media are under ignored
`output/groove-rhythm-2026-10-21/`. `protocol.json` embeds the collection driver;
`comparison-protocol.json` embeds both tempo sources, the comparison driver and
all original guitar manifests. Comparison archives preserve every full tempo
dictionary, annotation reference, waveform hash, onset/event stream, tempogram
hash and mean/median vector, alongside package/source identities and failures.

Local drivers:

```sh
# The initial collector stopped safely at a blank audio filename; its log/source remain.
# The availability addendum resumes that frozen selection and verifies existing WAVs.
.venv/bin/python output/resume_groove_rhythm.py
.venv/bin/python output/evaluate_rhythm_median.py freeze
HF_HUB_OFFLINE=1 .venv/bin/python output/evaluate_rhythm_median.py guitar
HF_HUB_OFFLINE=1 .venv/bin/python output/evaluate_groove_rhythm_available.py
HF_HUB_OFFLINE=1 .venv/bin/python output/verify_rhythm_median.py guitar
HF_HUB_OFFLINE=1 .venv/bin/python output/verify_rhythm_median.py groove
```

Use preserved embedded sources and new output/manifest paths when repeating;
exclusive creation protects the original evidence. Collection self-checks read a
compressed fixture through the range reader and reject ignored ranges, mismatched
generation/encoding, truncated/oversized responses and negative seeks. They run
before downloading. Independent verification reselects original CSV rows, checks
audio/annotation hashes and physical duration, rebuilds every onset/tempogram,
selects BPM bins directly from the log-prior formula without the tested tempo API,
and recomputes every score and subgroup denominator.

Both independent replays finish: **78 guitar + 115 drum cases**, with every
decoded waveform, onset stream, tempogram hash, aggregation vector, selected
BPM, per-case score and subgroup result verified. All 115 physical drum WAV
durations fit the pilot limit without truncation. The application source retains
SHA-256 `1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.

| Preserved artifact | SHA-256 |
| --- | --- |
| `protocol.json` | `de502907e8efd1c781d8e19c937ffa592240753e7e6409a0bc13b09af6bab380` |
| `admission-addendum.json` | `8aa426dad34c02a1f21e6ddf08be84d4828a2fc4139126e359b8c41a0c6afadf` |
| `comparison-protocol.json` | `d0987ebd33c4a160d2df7bc8e2d7fb398ceddfb010399ff8b7d93e92ede8462b` |
| `guitar-comparison.json` | `77026b636603bf1dd45771d829712d1632a1ab53519baf953b74c78005bd9789` |
| `guitar-verification.json` | `1f3301c7b0c79698299fd2bf979418c78aeea2024abba4bc8c3cf1bb7e8a4e32` |
| `groove-comparison.json` | `f8e3376713e36697f067a92810f0738779b35b67549534cf5a61ae9b6917a7ec` |
| `groove-verification.json` | `a94434bfee95125e3aad5b7ae6dbf0f8490eb17ec9a965647d5aee7e8f4d1133` |

The 1,372,148,234 selected original WAV bytes stay in ignored local storage.
The final manifest SHA-256 is
`3128dc8bc14aacaba9c668c7f9bc3419d83bcda9c93ec098e93c4295c5cc0171`.

The initial collector incorrectly assumed every selected MIDI row supplied audio;
it stopped at the first blank filename without replacing files. The original
124-case protocol and failed log are preserved. `admission-addendum.json` records
the nine original blank fields and the resumption source; the availability runner
filters only those fields and archives its own source alongside the unchanged
candidate and comparison protocol. No failed inference is silently excluded.

Application files are unchanged, so no application/frontend suite or deployment
was repeated for this experiment. Hosted cost/reliability, other section proposals
and commercial release clearance remain open.

## Spectral-onset median follow-up

Status: 2026-10-21. **Rejected; current tempo estimator unchanged.** This is a
different experiment from median aggregation over tempogram time above. The new
candidate changes only `onset_strength(y=y, sr=sr, aggregate=np.median)` inside
`_estimate_tempo`. It aggregates positive spectral flux over frequency bands by
median, before onset detection and tempo inference. The
[official API](https://librosa.org/doc/0.11.0/generated/librosa.onset.onset_strength.html)
documents this option; it does not establish improvement on our task. Installed
librosa 1.0.0 source is embedded as the executable authority.

The hypothesis is that median aggregation suppresses narrow-band fluctuations
while retaining broad simultaneous increases. Default mel settings, onset event
detection, three-event abstention, eight-second tempogram, 120-BPM prior, search
range, public rounding and scoring are unchanged. Candidate peak strengths and
event counts can change because their input changes. No articulation onset rule,
model weight, section purpose or reference interpretation is changed.

The protocol freezes all 78 existing guitar and 115 available drum cases before
candidate inference. These are inspected controls, not newly held-out data.
For a general replacement it requires >5% relative mean exact-error reduction in
each source corpus, no availability loss, and no regression in original splits
or guitar comp/solo groups. A pass would still need separate fresh validation
and whole-report testing. Missing estimates cannot count as error improvement.

| Source / group | Recordings | Mean exact relative BPM error, baseline → candidate | Relative change in mean error |
| --- | ---: | ---: | --- |
| GuitarSet combined | 78 | 17.9536% → 20.4761% | **14.05% worse** |
| Guitar comping | 60 | 16.1581% → 20.6534% | 27.82% worse |
| Guitar solo | 18 | 23.9384% → 19.8851% | 16.93% reduction |
| GMD combined | 115 | 26.4168% → 26.0038% | **1.56% reduction** |
| GMD validation | 43 | 18.9905% → 19.4148% | 2.23% worse |
| GMD test | 72 | 30.8520% → 29.9389% | 2.96% reduction |

All 193 recordings retain an available estimate. Guitar has three closer, nine
farther and 66 unchanged predictions; drums have two closer, five farther and
108 unchanged. On `05_Funk3-98-A_comp` (98 BPM reference), 95.7 becomes 198.8 BPM.
On `01_Rock1-90-C#_solo` (90 BPM), 184.6 becomes 89.1 BPM. The recovered example
and solo subgroup gain do not justify a general replacement that worsens guitar
and fails the >5% drum threshold. Do not retrospectively route solo audio through
the candidate using corpus labels that the application does not possess.

An independent verifier reconstructs **386 onset/tempo outputs** from the actual
decoded waveforms. It computes mel spectra and positive frame differences directly,
then applies mean/median and explicit three-frame alignment, without calling the
candidate helper or `onset_strength`. It checks event frames, tempogram hashes,
explicit pseudo-log-normal prior ranking, complete candidate peaks, original
annotations, exact errors, octave diagnostics, availability, all original splits,
playing-style summaries and the frozen rejection decision. Synthetic constant
and silence controls retain the existing abstention; a separate narrow/broad-band
matrix checks median aggregation. All checks pass.

Owner-only ignored evidence in `output/onset-median-2026-10-21/`:

| Artifact | SHA-256 |
| --- | --- |
| `protocol.json` | `7b5be81bd1ced2e1bdf41871d9419c7ec255a86a9187c51fd325171787385825` |
| `comparison.json` | `a181817ae1b6fb4c880bf6235abadd04a9d0e17e7634ccf938c3ab6a56368d9f` |
| `verification.json` | `7c33a02392590078f84b2a59ffc6fad28ec8e8dc45548ea1a1ff77cb678af00c` |

Drivers `output/evaluate_onset_median.py` and `output/verify_onset_median.py`
embed their sources, input identities and installed implementations in the
artifacts. Both execute successfully with the existing offline environment;
exclusive creation protects prior evidence, so use new paths when collecting
another run. Source media, grants and checksum limitations above still apply.
Production remains the locally refined CLAP engine
`d709931f0a2e325a00809182661989da204158d38378fc4d35ef21c824964204`.
No application/frontend test rerun or deployment is needed for this rejected
isolated experiment. This closes one onset hypothesis, not all rhythm refinements
or the broader platform stopping condition. No paid compute or training ran.

## Longer tempo-context follow-up

Status: 2026-10-21. **Rejected, production unchanged.** A single frozen candidate
changes only the tempo helper's autocorrelation window from eight to sixteen
seconds. The hypothesis is that additional repetitions improve pulse selection.
Onset evidence, event gating, aggregation, normalization, 120-BPM prior, upper
BPM filter, public rounding and existing exact-error score stay the same. No
window sweep or fitted parameter is selected after seeing the outcomes.

All 193 existing cases are retained: 78 GuitarSet recordings and 115 available
Groove recordings. This is another inspected-case diagnostic, not fresh
validation. The runner reuses complete baseline onset arrays and detected-event
indices from the independently verified spectral-onset archive. It executes the
actual frozen helper, patching just those two feature calls; every baseline
report and tempogram hash must reproduce exactly. No waveform-dependent step
remains in that helper after onset extraction. This isolates tempo context
without claiming a complete model/report replay or runtime measurement.

| Source | Recordings | Mean exact relative BPM error, current | 16-second candidate | Relative change |
| --- | ---: | ---: | ---: | ---: |
| GuitarSet | 78 | 0.179536 | 0.175911 | **2.02% reduction** |
| Groove | 115 | 0.264168 | 0.266922 | **1.04% increase** |

Guitar estimates get closer on two recordings, farther on two and remain equal
on 74. Drum estimates get farther on one and remain equal on 114. All 193 still
produce estimates. Guitar comping mean error increases 4.89%, while solo error
falls 17.57%; development and additional-recording groups worsen 10.32% and
19.16%. The historical `fresh_recordings` group improves 21.39%, but those 24
recordings are already inspected and cannot now establish independent validation.
Groove validation stays equal and test error rises 1.43%. The predeclared general
retention requirement—greater than 5% relative error reduction in each source,
without split/style regressions—fails. The isolated candidate is not applied.

The frozen protocol's shorthand “range” refers to the unchanged upper filter:
a longer autocorrelation array inherently represents additional long lags/lower
BPM bins. Those bins are not silently removed or treated as an unchanged numeric
minimum. Candidate code has exactly the declared 8→16 window replacement.
This experiment changes no adopted pulse-level interpretation or scoring policy.

Independent verification reconstructs all **386** tempograms with explicit
linear-ramp padding, sliding windows, Hann weighting, autocorrelation and max
normalization, without the tested tempogram API. It verifies exact array hashes,
then reproduces public BPM and candidate peaks from the explicit prior formula,
without the tempo-selection API. It also checks source/annotation identities,
all per-case scores and split/style summaries, constant/silent abstention,
retention failure and unchanged engine bytes. Low-level autocorrelation, Hann
window and peak-finding routines are shared and disclosed in the verifier.

Owner-only evidence under ignored `output/tempo-window-2026-10-21/`:

| Artifact | SHA-256 |
| --- | --- |
| `protocol.json` | `d149f7fe08ce9c2398a97866953165abb45f6bdaaa0eb231bf065b28469b1c9c` |
| `comparison.json` | `7a04aeae62a6424057d36e72e27df70bc75ca7f7bcafafab7c92e786c04fb472` |
| `verification.json` | `346492aee03602363b38891e00eadddee94b3ecf0527d5a250f1b069d78ad740` |

The protocol embeds `output/evaluate_longer_tempo_window.py` and frozen sources;
the verification embeds `output/verify_longer_tempo_window.py` and its score
checker. Production remains engine SHA-256
`d709931f0a2e325a00809182661989da204158d38378fc4d35ef21c824964204`.
No model inference, new dependency, application test run, cloud work or whole-
platform convergence claim occurs. Prior dataset attribution and limitations
remain applicable; no source audio is modified or redistributed.
