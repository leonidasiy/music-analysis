# TinySOL isolated-note baseline

Status: 2026-10-21. **216/216 actual local analyses complete** with the unchanged
engine and existing pinned BEATs, EfficientAT and CLAP models. This supplements
the [175-recording OpenMIC diagnostic](openmic_quality_expansion.md); it does not
replace mixture evaluation, introduce a section standard or show improvement.

## Source and selection

[TinySOL release 6.0](https://zenodo.org/records/3685367), DOI
10.5281/zenodo.3685367, licenses its dataset and recording contents under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The release records
IRCAM authorization for this subset; other SOL releases have different terms.
Credit TinySOL's authors, Carmine-Emanuele Cella, Daniele Ghisi, Vincent Lostanlen,
Fabien Lévy, Joshua Fineberg and Yan Maresz. Exact publisher creator rows, source,
rights description and notices remain in the [release evidence](../benchmarks/evidence/tinysol-zenodo-3685367.json).
Audio/metadata are unmodified; our selection, predictions and projections are
derived diagnostics. Retain attribution, notices, source/license links and
modification information when sharing. This is content-admission evidence,
not blanket commercial model/customer-upload clearance. See the separate
[primary-source corpus review](instrument_corpus_research.md).

The publisher-MD5-verified 1,026,917,185-byte archive and CSV are pinned. Actual
metadata has **2,913 rows, 14 instruments and five folds**, unlike the older
2,478-clip description. Before inference, selection fixes one minimum
SHA-256(`tinysol-note-diagnostic-v1/` + source path) example per nonempty
instrument × official fold × dynamic stratum: **216 clips**. This includes rare
`p` strata. Pitch, string, instance and retuning flags stay intact. The selected
WAVs are mono 44.1 kHz PCM16; measured durations are 1.315–12.135 seconds, rather
than assuming the publisher's approximate 2–10-second description as a limit.

The [manifest](../benchmarks/tinysol-pilot.json) preserves each selected original
CSV row, exact source path, member/audio hashes, source license and frozen
protocol. Extraction writes only selected regular-file bytes to generated local
paths; it does not execute archive entries or use member paths as destinations.

## Expected identity in the final displayed list

Twelve source identities have explicit existing output names. Target aliases
only respell source identity (for example, Contrabass → Double bass and Clarinet
in Bb → Clarinet). Tuba and Viola lack existing exact categories and remain
**unsupported**, not counted as misses or credited from a related family.

| Source instrument | Target shown / supported clips |
| --- | ---: |
| Accordion | 15/19 |
| Alto Saxophone | 11/15 |
| Bassoon | **0/15** |
| Cello | 15/15 |
| Clarinet in Bb | 12/15 |
| Contrabass | 13/15 |
| Flute | 12/17 |
| French Horn | 5/15 |
| Oboe | 4/15 |
| Trombone | 9/15 |
| Trumpet in C | 15/15 |
| Violin | 14/15 |
| Bass Tuba / Viola | Unsupported: 15 clips each |
| Supported identities combined | **125/186** |

The target appears in 67.20% of supported clips. This is literal **target-display
coverage**, not overall instrument accuracy: other displayed names are retained
but not adjudicated as false positives, related families do not receive credit,
and there is no new acceptance gate. Raw source/combined target scores are
preserved separately; a missing source category is `null`, not a fabricated zero.
Bassoon, for example, has CLAP vocabulary evidence but no matching AudioSet
source category; its lack of final detections needs diagnosis rather than an
assumption that every model failed identically. No model or prompt is changed.
The subsequent [causal trace and description experiment](bassoon_recognition_diagnostic.md)
locates rejection at zero CLAP coverage in all 15 cases and rejects one wording
change after it recovers no detections. It leaves production unchanged.
A later [sound-description screen and complete control comparison](bassoon_recognition_diagnostic.md#sound-description-follow-up-positive-gains-fail-the-controls)
recovers Bassoon 0→15/15 but loses eleven other targets; the total changes only
125→129/186 (3.2% relative), and that candidate is also rejected.

All original folds remain visible: target shown 22/37, 25/37, 24/38, 27/37 and
27/37 supported clips. Dynamic-group results are 36/60 `pp`, 46/60 `mf`, 41/60
`ff` and 2/6 `p`. These are different selected notes, not matched gain trials.
The samples share a studio corpus; fold labels do not establish new performers,
recording sessions, compositions or absence from model training. Ordinary solo
notes do not validate masking, arrangements, electronic sounds, song key/tempo,
section labels or articulation descriptions. These clips are now inspected;
further tuning needs a separately frozen check on other clips and mixture data.

## Verification and artifacts

Independent verification reselects all strata from the original CSV, checks all
216 input hashes/annotations, reconstructs target-name matches against actual
public lists and raw source scores, and recomputes every group denominator.
All full reports, family projections and **209 section lists** pass. The source
and model identities remain frozen, and complete reports/diagnostics are archived.
Collector checks cover matching and absent aliases; unsupported identities stay
explicitly excluded. No app/frontend regression run is needed for this data-only
baseline; actual local analysis is exercised on all 216 inputs.

| Artifact | SHA-256 |
| --- | --- |
| Source audio archive | `a537e5de4f64edf0a56032369f66fc76adcb67db875e466f54cad2999e00364c` |
| Original CSV | `925727f1036cb3d574856470be6b04af5c9961102902a23cc8eafc7907d040da` |
| `output/tinysol-pilot-protocol-2026-10-21.json` | `b3116f02b2c0cd96d57e842ee3409f60ffc9457dd08f2c0f10ba0e36524fab45` |
| `research/benchmarks/tinysol-pilot.json` | `3e7880ef863c3c2709604d58ba0d15fe0e844cfed3bf6af062db391bab1fbeee` |
| `output/tinysol-pilot-baseline-2026-10-21.json` | `c48d786b523150f0a11c119ed7d503b028a8d4911dc4d2244e9574662821e1da` |
| `output/tinysol-pilot-verification-2026-10-21.json` | `7c9698b0686888475d1ff7ddd3953d83930d4460a5575091c4c20b3002245ae6` |

Executable drivers are `output/freeze_tinysol_pilot.py`,
`output/run_tinysol_pilot.py` and `output/verify_tinysol_pilot.py`. Their full
sources are embedded in the frozen artifacts. Model loading used offline mode;
no training, deployment or cloud work ran. Engine SHA-256 remains
`1bbab83e1f5cb24a27d42550e73ff33b7e821b4e2ff07ab561c1414664e733a4`.
The wider evaluation and greater-than-5% stopping condition remain unproven.
