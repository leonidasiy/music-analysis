# Shared DSP feature reuse

Status: 2026-10-21. **Applied locally.** Five exact-input reuse changes reduce
warm processing time **5.47% relative** on the fixed 20-recording workload.
Measured complete reports remain identical; this is a runtime improvement, not
an accuracy improvement or a change to musical standards.

## Applied changes

1. Decode mono float32 audio once at its native rate, then independently resample
   to the existing four rates. Keep the extra-second duration probe, validation
   order and native-frame cropping; release the native buffer afterward.
2. Retain raw 512-hop key chroma and take every sixteenth column for the existing
   8,192-hop chord detector, with its original infinity normalization.
3. Share the 512-hop log-mel spectrum between tempo and meter. Preserve separate
   mean and median onset reductions: meter's beat tracker still uses the median,
   while tempo and meter accents still use the mean.
4. Use section articulation's existing STFT for spectral flatness as well as HPSS.
5. Reuse mandatory global onset times for section articulation only when the
   section covers the exact complete waveform and requires no one-second padding.
   Partial or truncated sections retain independent onset detection.

Standalone helper calls retain their original computation paths. No model,
prompt, musical threshold, chord timing, nullable metric, report field, dependency
or production tie policy changes. Existing pilot upload/runtime limits remain.

## Fixed paired result

The same previously frozen 20 licensed recordings run three alternating AB/BA
pairs each with shared loaded, pinned models. Models warm before measurement;
loading and artifact writes are excluded. No other download or audio experiment
runs concurrently. Timing includes decoding, DSP and instrument inference.

| Cohort | Recordings | Sum per-recording median seconds, before | After | Relative time reduction |
| --- | ---: | ---: | ---: | ---: |
| OpenMIC pilot | 8 | 6.38354 | 5.92164 | 7.24% |
| OpenMIC follow-up | 6 | 3.27077 | 2.82559 | 13.61% |
| GuitarSet | 6 | 13.64561 | 13.27769 | 2.70% |
| Combined | 20 | **23.29992** | **22.02493** | **5.47%** |

Relative reduction is `(before − after) / before × 100`. Combined round-total
reductions are **5.29%, 5.64%, 5.50%**. All cohorts improve; GuitarSet alone does
not exceed 5%. All **60 paired complete reports / 120 reports**, diagnostics and
actual source-score returns match exactly, including row order, plus warmups.

An initial four-part bundle without global onset reuse reached only **4.9479%**
and was rejected without rounding up. The previously rejected individual
[decode](single_decode_experiment.md) and
[chroma](chord_template_reuse.md#keychord-chroma-reuse-follow-up) experiments remain
historical results; the measured five-part combination is the retained change.
These refinements reuse an already examined workload, so this is descriptive
local evidence rather than an independent population estimate.

## Correctness and workflow checks

- Exact complete DSP reports on **136 existing licensed recordings plus 12
  generated silence, constant and tonal cases**, with instrument inference
  replaced by the same empty result in both engines.
- The earlier decoder-prefix audit covers 136 licensed inputs and 168 generated
  codec, sample-rate, duration, nonfinite and invalid-input cases. The applied
  decoder prefix is identical to that audited candidate. These include expected
  validation errors and do not claim full ultrashort-input model support.
- Shared onset preflight preserves all mean/median arrays, event and beat grids
  exactly on 20 real plus three generated signals.
- Five focused reuse regressions and the complete **130-test Python suite pass**.
  Two existing missing-sample fixtures now inject at the resampling boundary;
  their original reuse-prevention assertions remain intact.
- Before/after real local Flask multipart uploads run isolated workers with all
  pinned models offline. Complete reports match exactly. A fixed test-only hash
  seed controls cross-process row order without changing production tie policy.
  Temporary-file/lock cleanup and 50 MiB / 300-second / 600-second limits pass.

The initial applied suite's two failures were fixture assumptions about four
decoder calls; the failed run and corrected passing run are retained.
Engine SHA-256 changes from
`d709931f0a2e325a00809182661989da204158d38378fc4d35ef21c824964204` to
`58e0e2047901f54bdc1b31b8d14d19374a1783e34f6a17cd8378e41d6da6eac9`.

Owner-only evidence under ignored `output/`:

| Artifact | SHA-256 |
| --- | --- |
| `dsp-reuse-bundle-v2-runtime-2026-10-21.json` | `fb611a0979bc817c3e5f563139f7748bc429c09cbfc0c51e0ebcfa7e2d2a971b` |
| `dsp-reuse-bundle-v2-verification-2026-10-21.json` | `49e305d596a257cc0efb7d8938b5462d54568a27a46dd4136f7660e47acb4788` |
| `dsp-reuse-bundle-v2-controls-2026-10-21/comparison.json` | `d18e62d07682534d765721307b4188a7c90fe524fe9bfd91dd28dd462d0caf66` |
| `dsp-reuse-bundle-v2-upload-before-2026-10-21.json` | `85087ac4196626ce88075366124f6d0ad405d6ab92ac45e5cf0719d6252d08e5` |
| `dsp-reuse-bundle-v2-upload-after-2026-10-21.json` | `70e5ff9f5f6da8c2a9eea486a76c446c734058f3a80e536110589aed56e74db6` |
| `dsp-reuse-bundle-v2-applied-verification-2026-10-21.json` | `3f486b711d8c8431eff98b96712d101e88508f67fb151a042b697ec076224676` |

`dsp-reuse-bundle-v2-applied-verification-2026-10-21.json` checks the actual
application source, frozen comparisons, decoder-prefix identity and passing log.
Historical verifiers' `production_unchanged` flags describe their isolated stage,
before application. Pending [semantic repairs](quality_repair_bundle.md) remain
separate; their old patch needs rebasing before a future staged run.

No new musical-accuracy, cold-start, long-track, peak-memory, hosted reliability
or Modal cost result is established. No cloud work, training, new model access,
audio redistribution, commercial license clearance or whole-platform convergence
is claimed.
