# Chord recognition evaluation — approved measurement contract

Status: 2026-10-21. The owner's instruction to run the benchmark approves the
scoring standard and isolated evaluator installation below. The local run is
complete: see [the final metrics report](final_quality_metrics.md). Performed-track
agreement improves 49.0974% → 49.5916% (1.0066% relative). No application estimator
or reporting behavior changed in this benchmark run. The proposal below preserves
the decision's original rationale and scope.

## Decision requested

Use **duration-weighted triad agreement with GuitarSet's performed-chord track**
for the next local chord diagnostic, on comping recordings only. Report the
instructed-track comparison separately. Use the official `mir_eval==0.8.2`
evaluator in an isolated evaluation environment, without adding it to production
dependencies. This proposal includes obtaining that evaluation package after
approval; no new audio, model, training, cloud work or spending is requested.

This establishes what a chord improvement percentage means for this diagnostic.
It does not change the product's major/minor/`N` vocabulary, validate extended
chord recognition, or establish general popular-music accuracy.

## Reference findings

The creators distinguish instructed lead-sheet chords from performed labels
inferred from note annotations, while retaining lead-sheet roots and segmentation.
They are useful but dependent references. See the [GuitarSet description](https://guitarset.weebly.com/).

The new full-archive audit checks the existing checksum-pinned annotation ZIP:

| Observation | Verified result |
| --- | ---: |
| Comping recordings | 180 |
| Comping/solo pairs with identical data in both chord tracks | 180 / 180 |
| Performed-chord observations in comping recordings | 2,160 |
| Distinct literal performed labels | 588 |
| Observations with null confidence | 2,160 / 2,160 |
| Explicit `N` or `X` performed labels | 0 |

Track identity is verified through metadata, rather than inferred solely from
its array index. In this release, index 15 explicitly describes semi-automatic
transcription with manual verification and sheet-derived roots/segmentation;
index 14 has the instructed labels. Original strings and track metadata remain
preserved. Null confidence is not a zero-weight annotation or a reason to discard
a difficult interval.

The four current GuitarSet manifests cover 27 of 30 lead sheets. The other three
(`Jazz3-137-Eb`, `Rock3-148-C`, `SS2-107-Ab`) already occur in the pinned earlier
key-profile protocol. There is no lead sheet unexposed across those sources.
Thus, additional recordings here must not be advertised as a fresh composition
holdout. Shared progression families and performers further limit independence.
The first scoring run should use the existing 18 comping recordings in the
36-recording harmony snapshot, without outcome-based case selection. Other
material remains separate descriptive evidence, not an invented untouched test.

## Proposed measurement contract

The official [triad comparison](https://mir-eval.readthedocs.io/latest/api/chord.html#mir_eval.chord.triads)
compares the root and chord content through the augmented fifth, ignoring bass
inversion and higher extensions. Duration weighting measures the fraction of
labeled time that agrees. For illustration:

| Reference | Prediction | Triad comparison |
| --- | --- | --- |
| `A:7` | `A:maj` | Match; does not validate the seventh |
| `A:min` | `A:maj` | Mismatch |
| `A:dim` | `A:min` | Mismatch |

These distinctions follow the [pinned evaluator implementation](https://raw.githubusercontent.com/mir-evaluation/mir_eval/0.8.2/mir_eval/chord.py).
Suspended, diminished, augmented and incomplete reference sonorities must not
be silently forced into major/minor or removed because our detector lacks them.

Preserve precise original endpoints and the approved prediction intervals. Use
no timing collar selected after seeing scores. Within labeled reference time,
missing predictions count as disagreements; reference gaps remain unlabeled and
are reported separately. `N` is scored only when explicitly annotated, so this
corpus alone cannot validate no-chord detection. Unexpected or invalid labels
stop scoring with context instead of being silently omitted.

Save matched seconds, labeled seconds, gaps/exclusions and per-recording results.
The primary aggregate is total matching duration divided by total labeled
duration; also report performer/style breakdowns and the per-recording mean.
Do not switch aggregates after seeing a favorable result. Archive both original
reference tracks and report their scores separately, without pooling the solo
duplicates or selecting whichever track makes a candidate look better.

For a candidate, report relative score increase as
`(candidate − baseline) / baseline × 100`, and percentage points separately.
A zero baseline has no defined relative increase. For example, 40% to 42% is
5% relative and two percentage points; it does not exceed the strict >5% rule.
Retain beneficial already-implemented changes under the owner's current policy;
the threshold governs whether to continue that refinement path. Report subgroup
tradeoffs and compatibility checks when judging overall benefit. A diagnostic
percentage is not statistical significance or platform-wide convergence.

## Evaluator and rights

`mir_eval` is not installed in the current application environment. Release 0.8.2
is available from the [maintainers' release](https://github.com/mir-evaluation/mir_eval/releases/tag/0.8.2).
Its [MIT license](https://github.com/mir-evaluation/mir_eval/blob/0.8.2/LICENSE.txt)
requires retaining the notice. Its [release dependencies](https://raw.githubusercontent.com/mir-evaluation/mir_eval/0.8.2/setup.cfg)
are NumPy, SciPy and decorator. Use an evaluation-only installation, record the
package hash/version and preserve the notice; do not upgrade the pinned runtime
or add optional display/docs packages. Evaluation can then run offline, without
uploading audio. Installation compatibility and artifact size remain unverified
until the approved package is obtained.

Existing GuitarSet attribution, source hashes and CC BY 4.0 evidence remain in
[the corpus review](key_profile_comparison.md#selection-annotation-provenance-and-rights).
The audit neither redistributes recordings nor clears the separate commercial
release questions. Suitable independent listening adjudication remains necessary
before promoting these dependent references into a general accuracy claim.

## Local evidence and scope

[Reference inventory](../../output/chord-reference-policy-2026-10-21.json), SHA-256
`819a0d9a674157c6511998ee18bed35f65b7bf0e58fe04d3f4d6db66523f32eb`;
the ignored, owner-only artifact embeds its
[executable driver](../../output/audit_chord_reference_policy.py), source identities,
all 180 paired annotation hashes, metadata and literal-label counts. Assertions
verify the pinned annotation ZIP and earlier protocol, metadata, finite positive
intervals, pair identities, counts and unchanged application sources.

The original reference-audit turn decoded no audio, ran no models, installed no package and changed no
application code. The subsequent approved benchmark implements and tests the
evaluator and reruns current DSP on all 18 agreed comping recordings. Instead of
inventing another estimator candidate, it measures the already-applied midpoint
repair against the preserved earlier predictions, verifying exact equality of
current and archived repaired chords. Its below-5% gain stops this timing
refinement path under the owner's policy. Lead-role and articulation evaluation
remain separate open work.
