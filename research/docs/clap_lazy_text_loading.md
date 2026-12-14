# CLAP text loading — local comparison, 2026-10-21

Deferring CLAP's text-model construction until an embedding-cache miss is now
**applied locally**, following the owner's clarification to retain beneficial
changes already implemented even below 5%. The measured local request latency
reduction is **1.02% relative**. The greater-than-5% rule remains the refinement
stopping threshold; it is not a minimum retention requirement for such changes.
No model, prompt, score, instrument ordering or musical standard changes.

## Frozen comparison

The isolated candidate preserves `_load_clap()`'s default full-model return for
direct benchmark callers. Instrument analysis requests the audio model first;
the text model is constructed only if the existing exact-key text cache misses.
Six new mocked loader/cache tests and six existing model-asset tests pass.
Three focused instrument-fusion fixture errors reproduce on both frozen baseline
and candidate; they are not repaired or counted as passing here.

The workload was selected before predictions: two existing licensed recordings
from each of the OpenMIC pilot, OpenMIC expansion and GuitarSet manifests. The
selection retains their original license, attribution and annotation references;
no new audio or model was downloaded. Each arm used the same pinned local models
and a separate copy of the same valid 99-description embedding cache.

Each arm received one excluded warmup. Three rounds then produced **18 paired
uploads**, alternating arm order and reversing case order in the middle round.
Every upload used the actual Flask route and a fresh analysis subprocess. Timing
includes the whole local test-client request. Both arms fixed `PYTHONHASHSEED=0`
to isolate the existing unrelated tie-order variation, without sorting reports
or changing production policy.

| Metric | Existing loader | Candidate |
| --- | ---: | ---: |
| Sum of six per-recording median request times | 39.157836 s | 38.759136 s |
| Successful timed uploads | 18/18 | 18/18 |

All 18 paired complete reports match exactly, including list order; the two
warmup reports also match. Temporary-upload cleanup and lock release pass.
Relative reduction is `(39.157836082 − 38.759135834) / 39.157836082`.
Round reductions are 1.76%, 1.12% and 0.65%; GuitarSet's final round regresses
1.71%. No significance or general speedup claim follows from this small sample.

## Verification and limits

An independent verifier checks the frozen source/cache hashes, pinned asset
preflight, original media bytes and geometry, manifest references, ordered pairs,
report equality, cleanup flags and timing arithmetic. Its malformed-input
self-checks pass. See the [verification artifact](../../output/clap-lazy-text-2026-10-21/verification.json),
[protocol](../../output/clap-lazy-text-2026-10-21/protocol.json) and
[complete comparison](../../output/clap-lazy-text-2026-10-21/comparison.json).

The verification artifact SHA-256 is
`eb6f0ecaae8a6f039a35603d59eb3080a10b5fec7ae72de347f21455b361ed3c`.
The experiment's baseline analyzer SHA-256 is
`09e75ad718511772ee0414a8f937191e2cb1935d1cb4010ef6f9a171a8a2f9b8`.

## Application after the owner's clarification

The original experiment and independent verification remain unchanged: their
greater-than-5% gate is still false. The later
[application record](../../output/clap-lazy-text-application-2026-10-21/application.json)
records the owner-directed retention decision separately. The exact archived
two-file patch changes `analyzer.py` and adds six loader/cache regressions.
All **150 Python tests** and the existing Node frontend harness pass in the
actual project tree.

Two additional real Flask uploads, with separate initially absent embedding
caches, return HTTP 200 and produce exactly equal complete reports, cache keys
and embedding tensors. Both release the analysis lock and leave complete cache
files. This tests the real cache-miss path without changing the project cache;
see the [cache-miss check](../../output/clap-lazy-text-2026-10-21/cache-miss-check.json).
The analyzer SHA-256 at that application step is
`cfa416129d35cb0ff736cdc717c0fcd6794a83a8ee07a78bdce19fc769813158`.
The later [chord-template retention](chord_template_reuse.md#current-status--retained-after-owner-clarification)
keeps this loader change and verifies a combined real upload with an exactly
equal complete report.

These are fresh worker processes with warm on-disk caches on one local machine,
using six already inspected convenience-sample recordings. This does not measure
cold installation, memory savings, cloud costs, hosted reliability, musical
accuracy or platform-wide convergence. The original decision left the candidate
unapplied; the later authorization and checks above supersede that disposition.

Lead-role detection is a separate, still unvalidated task. Its conditional
[section-by-section display requirement](lead_instrument_ties.md#section-by-section-display-requirement)
uses each section's own melody/solo result, preserving the other instrument rows.
