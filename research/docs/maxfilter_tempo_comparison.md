# Maximum-filter tempo comparison

Status: 2026-10-21. **Experiment complete and independently verified; retention
gate failed; no production change.** The test compares the current
`librosa.onset.onset_strength` default (`max_size=1`) with the same call using
`max_size=3`. The experiment did not implement the complete SuperFlux algorithm.

## Question and method

The hypothesis was that a three-bin local maximum along the frequency axis
would suppress onset flux caused by pitch movement and reduce tempo errors. The
[librosa SuperFlux tutorial](https://librosa.org/doc/latest/auto_tutorials/03-advanced/plot_superflux.html)
demonstrates `max_size=3` in its vibrato-suppression example; the
[librosa 0.11 onset-strength API](https://librosa.org/doc/0.11.0/generated/librosa.onset.onset_strength.html)
defines `max_size` as the local maximum-filter size in frequency bins, with `1`
disabling the filter. These references support the mechanism and parameter
choice; they do not establish tempo improvement.

Only `max_size` changed. The waveform, mean aggregation, lag, FFT, mel and hop
settings, onset detector, three-event abstention rule, eight-second tempogram,
120 BPM prior, search range, rounding, peak selection and report contract were
held fixed. The candidate onset envelope was supplied only to the tempo helper.
No meter or articulation result was part of this comparison.

The frozen set contains 78 licensed, previously inspected GuitarSet tempo cases
and 115 available licensed Groove MIDI Dataset (GMD) beat cases from the fixed
validation and test splits. This was not fresh validation. The source
partitions and existing admission rules were retained. No outcome-based
exclusions were made. The two corpora are reported separately.

## Results

The metric is the existing benchmark's exact relative BPM error,
`abs(prediction / reference - 1)`. Values below are the arithmetic mean across
recordings, shown as fractions; the relative changes are percentages. Every
case retained a tempo estimate, but errors increased in both source groups.

| Source group | Cases | Available, before → after | Mean exact relative error, before → after | Relative error change | Paired cases: closer / farther / equal |
| --- | ---: | ---: | ---: | ---: | ---: |
| GuitarSet | 78 | 78 → 78 | 0.17953577258559095 → 0.1933022926722534 | +7.67% | 3 / 9 / 66 |
| GMD | 115 | 115 → 115 | 0.26416820939409497 → 0.27821083188996215 | +5.32% | 0 / 7 / 108 |

The subgroup checks also report a higher mean exact error in all but fresh
performance validation. Availability was unchanged in every subgroup.

| Cohort / subgroup | Cases | Available, before → after | Mean exact relative error, before → after | Relative error change |
| --- | ---: | ---: | ---: | ---: |
| GuitarSet comp | 60 | 60/60 → 60/60 | 0.1615813856 → 0.1691840197 | +4.71% |
| GuitarSet solo | 18 | 18/18 → 18/18 | 0.2393837293 → 0.2736965358 | +14.33% |
| GuitarSet development | 12 | 12/12 → 12/12 | 0.2168571849 → 0.2844853901 | +31.19% |
| GuitarSet additional recordings | 22 | 22/22 → 22/22 | 0.1124609955 → 0.1187782199 | +5.62% |
| GuitarSet fresh performance validation | 20 | 20/20 → 20/20 | 0.2066594545 → 0.1813972694 | −12.22% |
| GuitarSet fresh recordings | 24 | 24/24 → 24/24 | 0.1997572105 → 0.2259453300 | +13.11% |
| GMD validation | 43 | 43/43 → 43/43 | 0.1899046953 → 0.1948690469 | +2.61% |
| GMD test | 72 | 72/72 → 72/72 | 0.3085200303 → 0.3279843979 | +6.31% |

The predeclared gate required more than a 5% mean-error reduction in each source
group, no loss of availability, and no mean-error regression in original splits
or comp/solo groups. The candidate meets only the availability condition, so the
gate fails (`gate_passes=false` in the archive). This result does not support
replacing the current tempo onset envelope.

## Independent checks and limits

The verifier independently reconstructed both onset envelopes and tempo results
for all 193 cases (386 source/candidate reconstructions), checked original
annotations and waveform identities, and recomputed the score dictionaries and
source, split and playing-style summaries. It explicitly checks the three-bin
frequency-axis maximum and edge padding with a matrix control. Silence and
constant-input controls abstain in both versions. The comparison records that
the experiment left its captured engine unchanged.

These are previously inspected examples, not a claim of general tempo accuracy,
statistical significance or production benefit. No whole-report or deployed
workflow, cloud cost or reliability comparison was run.

## Reproduction and artifact identities

The standalone drivers are [`evaluate_maxfilter_tempo.py`](../../output/evaluate_maxfilter_tempo.py)
and [`verify_maxfilter_tempo.py`](../../output/verify_maxfilter_tempo.py). The
owner-only artifacts under ignored `output/` preserve the frozen protocol,
paired predictions and independent verification:

| File | SHA-256 |
| --- | --- |
| `output/maxfilter-tempo-2026-10-21/protocol.json` | `e9809cb3f0cd06f3a3cbd50813786bf6f5b45ef1d095ea66f01c83e68800a7ae` |
| `output/maxfilter-tempo-2026-10-21/comparison.json` | `76d07612aac3b0820ad3b5143f49c9dcb03fa8e61bad1a2d6d423f86c261359d` |
| `output/maxfilter-tempo-2026-10-21/verification.json` | `5e49fab116cb82b78a13648d2ba3d5e92b9de32e7debc67b5ea64069e7de7bf1` |
| `output/evaluate_maxfilter_tempo.py` | `0bd0f920f7247a5e43927804a8b73d65985a75a4fa7bd8fdd7674d5947ac437b` |
| `output/verify_maxfilter_tempo.py` | `8eace7ffcc6881df4c24b7fde77f77df72d521a9ccf8598f81dc55929f0e8121` |

The verifier records the captured engine SHA-256 as
`58e0e2047901f54bdc1b31b8d14d19374a1783e34f6a17cd8378e41d6da6eac9` and
confirms that production source was unchanged during the experiment. Preserve
these artifacts as historical evidence; repeat runs should write to new paths.
