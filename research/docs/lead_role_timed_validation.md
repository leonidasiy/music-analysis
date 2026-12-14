# Timed lead-role validation — 2026-10-21

**Stage closed:** the owner questions the value of more lead-scoring tests.
The current evidence is sufficient to complete the requested validation and
failure diagnosis. Further ranking/timing comparisons are optional future work,
not pending completion requirements. A subsequent local window comparison
finished before this clarification; its raw outputs are retained without accuracy
scoring or adoption. The platform and fixed settings remain unchanged.

The current platform completes a new public, timestamped lead evaluation on
**one 177.141-second mixture**, producing **16 actual sections**. Across
**175.926 annotated seconds**, the released lead is included for **80.82%**
of the time; exact agreement under the release's single-lead policy is **33.56%**.
The reference instrument is in the candidate pool throughout annotated time.
The misses come from ranking/gap exclusions, with a separate temporal-granularity
limitation. No platform change follows. Cutoff **>=0.35**, strict gap **<0.02**
and maximum three remain fixed.

This continues the agreed priorities: independent lead validation and diagnosis
of missing candidates versus role-selection failures. Chord/rhythm improvements,
training, deployment and public-pilot work remain outside this investigation.

## Audio acquisition and reference integrity

The public [MedleyDB sample](https://zenodo.org/records/1438309) is a 415,502,011-byte
tar.gz. Its download hits the fixed 120-second budget after 61,852,004 bytes,
so the **full archive checksum is not verified**. However, its first mixture,
`Phoenix_ScotchMorris_MIX.wav`, is complete and matches the individual MD5
**2205695a64e9b5c49569fd4389a918d8** in the
[mirdata MedleyDB index](https://zenodo.org/records/14007914/files/medleydb_melody_index_5.0.json?download=1).
The index itself matches the MD5 **c8fa74205aec7917b1d977c93b2950da** specified by
[mirdata's loader](https://github.com/mir-dataset-loaders/mirdata/blob/master/mirdata/datasets/medleydb_melody.py).
The incomplete archive is removed; only the verified 31.25 MB mixture and small
metadata/provenance files remain. No stems are extracted or supplied to a model.

The song is selected by archive order, completion within the download budget,
checksum agreement and annotation overlap, before observing model output.
It is previously untested in our lead collections, not a randomly sampled corpus
or a guaranteed exclusion from pretrained-model training data.

The [lead annotation release](https://github.com/Sonata165/LeadInstrumentDetection/blob/87bc0e6709cb6d7fc783cf1793b6c76e5effdfbd/datasets/MedleyDB/metadata_song.json)
is pinned to commit **87bc0e6709cb6d7fc783cf1793b6c76e5effdfbd**. Its five intervals
alternate Violin and Flute; original metadata associates track 3 with violin
and track 2 with flute. The source names map directly to supported identities.
The song's source metadata identifies World/Folk and acoustic-guitar accompaniment.

[MedleyDB's terms](https://medleydb.weebly.com/downloads.html) specify noncommercial
research and CC BY-NC-SA 4.0. This is local research, with no redistribution or
commercial deployment. The annotation repository's MIT license does not replace
audio terms. Source pages, license text and hashes are saved in the
[acquisition record](../../output/lead-role-medleydb-2026-10-21/acquisition.json).

## Fixed protocol and actual workflow

The [protocol](../../output/lead-role-medleydb-2026-10-21/protocol.json) freezes source
hashes, mixture identity, annotation mapping, thresholds and scoring before
inference. The existing complete analyzer receives the original mixture, without
annotation-informed crops, segmentation or candidate additions. The actual
serialized report supplies the primary section predictions. Its whole-recording
headline is Violin and is reported descriptively: sequential leaders across the
song are not scored as simultaneous shared leads.

Scoring splits time at both reference and predicted-section boundaries. It
excludes 1.215 seconds of unlabeled time, including small annotation gaps; these
are **not** no-clear-lead references. Duration-weighted set metrics count
instrument-seconds rather than treating sections as independent songs. Reference
inclusion and candidate-pool coverage are reported separately from exact sets.

The previously fixed all-99-instrument rule is also replayed on the same predicted
sections as a diagnostic. It uses the same raw scores and selection rule without
a presence gate or any Vocal-specific exception. Restricted raw scores match the
actual report within 0.00001, and restricted selections match exactly. It remains
unapplied and does not modify the primary report.

| Duration-weighted result | Actual platform | All-99 diagnostic |
| --- | ---: | ---: |
| Reference included | 80.82% | 28.49% |
| Top-one reference included | 55.40% | 23.61% |
| Exact predicted set | 33.56% | 20.48% |
| Candidate pool covers reference | 100% | 100% |
| Precision | 46.09% | 14.37% |
| Recall | 80.82% | 28.49% |
| F1 | 58.70% | 19.11% |

The release assigns one lead at a time. Extra predictions count as mismatches
under that policy, **not independently adjudicated false shared musical roles**.
Source identities are scored directly; no new broad/subtype equivalences are
inferred. This dataset cannot establish shared-lead or no-clear-lead accuracy.

The actual full-song analysis takes 30.71 seconds locally; analysis plus the
all-99 diagnostic takes 35.92 seconds. This single run includes process/model
initialization and is not a latency benchmark or cloud-cost estimate.

## What the errors establish

The actual report includes the reference for **142.188 seconds**, missing it for
**33.738 seconds**. Every missing reference has an existing role score above
0.35 but falls outside the 0.02 gap or top-three cap. Lowering the cutoff alone
would recover none of these misses. No presence-pool miss occurs on scored time.

Violin is included for 126.088/136.288 annotated Violin seconds; Flute for
16.100/39.638 annotated Flute seconds. During the 105.2–113.1 predicted section,
Violin scores 0.598273 and Flute 0.532262, although Flute is the released lead for
7.681 seconds of that section. During 129.2–134.7, Banjo scores 0.642095 while
Flute remains in the pool. These distinguish role ranking from missing classes.
The extra Banjo/Mandolin selections also show timbre/role confusion; lowering the
cutoff would not demote them.

Three predicted sections contain different released lead identities. In
62.6–80.0, a 4.788-second Flute interval occurs between Violin intervals. Another
change occurs inside 105.2–113.1 and another inside 134.7–157.7. A post-hoc,
reference-informed upper-bound calculation gives **93.99%** as the best possible
exact agreement for any one constant set per existing section: at least 10.575
seconds cannot match. This is a descriptive ceiling, **not an achieved model
result** or a changed primary metric. The actual 33.56% is much lower, so timing
alone does not explain the errors. [Boundary diagnosis](../../output/lead-role-medleydb-2026-10-21/diagnosis.json).

The useful next development comparison is better role discrimination and time
resolution, preserving these fixed failures and the earlier owner examples.
Candidate-only expansion and further decimal cutoff tuning are unsupported by
this evidence. Shared-lead/no-clear-lead validation still requires explicit
independent labels; no gaps or presence tags are substituted for them.

## Verification and limits

- [Raw actual report and diagnostic scores](../../output/lead-role-medleydb-2026-10-21/results.json)
- [Fraction-based interval scoring](../../output/lead-role-medleydb-2026-10-21/scoring.json),
  with fixtures for lead changes, extra candidates, unlabeled gaps and missing
  prediction coverage.
- [Independent verification](../../output/lead-role-medleydb-2026-10-21/verification.json):
  an integer millisecond grid reproduces weighted counts and F1 across 351,852
  scored mode/millisecond points; 33 source/input/audio hash checks pass.
  Those points are computational checks, not independent music samples.

This is one song and two lead identities, not broad genre accuracy. The source
and all primary platform source hashes remain unchanged. No new models, training,
cloud work, deployment, frontend checks or full application test suite run.
The actual analyzer workflow and relevant scoring/hash checks complete.
