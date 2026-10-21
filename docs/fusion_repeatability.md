# Fusion repeatability and tied evidence

Status: 2026-10-21. **Measured; candidate not applied.** Engine SHA-256 at measurement:
`438535d7087746f76f6ab629a22342c68a5e6ad0c3c67ed926a39eaa8ea491f7`.
The [warm-runtime improvement](hpss_ratio_reuse.md) remains applied. The existing
[articulation evidence](articulation_evidence_proposal.md) and
[short-audio boundary](short_audio_repeatability.md) proposals remain unapplied.
Subsequent [instrument-result reuse](instrument_result_reuse.md) changes the
production source while preserving measured reports. This tie-policy patch still
dry-applies; use the frozen sources for its historical whole-file assertions.

## Cause and proposed decision

Fusion traverses an instrument-name set, then sorts by descending score. Equal
scores retain that initial order. Python sets are
[unordered](https://docs.python.org/3.12/library/stdtypes.html#set-types-set-frozenset);
[hash randomization](https://docs.python.org/3.12/using/cmdline.html#envvar-PYTHONHASHSEED)
can change string-hash behavior between worker processes.

This can affect evidence as well as presentation:

```mermaid
flowchart LR
    scores[Equal model scores] --> order[Different order among ties]
    order --> six[Different first six instruments]
    six --> terms[Possible articulation changes]
```

Section articulation currently uses the first six **pre-display** instruments.
They can differ from filtered rows visible in a saved report. An audit of visible
rows alone cannot establish that the same evidence reached the articulation rules.

The frozen one-line candidate changes `for name in all_names` to
`for name in sorted(all_names)`: case-sensitive lexical traversal before alias
merging and the existing stable score sort. It retains current model scores,
thresholds and the six-instrument cap. It does not establish that alphabetically
selected tied instruments are better musical evidence.

An alias tie exposes a numeric consequence. A controlled fusion-only fixture
supplies AudioSet `Piano` score 0.28, coverage 0.5, and top-ranked CLAP `piano`,
coverage 1.0. The existing CLAP tier also gives 0.28. At equal scores, alias
merging keeps the first coverage while preferring the capitalized name.
Eight current workers produce final coverage 0.5 or 1.0; the lexical candidate
consistently keeps 0.5. This is a controlled source-output fixture, not a
recording or accuracy result.

The candidate therefore defines an evidence/coverage tie policy. It is **not
applied as a presentation-only repair** under the owner's instruction to approve
changes to section standards. A patch and executable regression are ready for
review. No musical accuracy improvement is established; a broader tie-aware
evidence rule would require its own explicit decision.

## Measurements

A fixed six-second synthetic FLOAT WAV and seven equal source scores reproduce
the full DSP/report path in eight fresh workers. Only pretrained scoring is
replaced; real fusion and section articulation run normally.

| Controlled seven-instrument fixture | Current | Lexical candidate |
| --- | ---: | ---: |
| Distinct complete reports across eight seeds | 8 | 1 |
| Distinct first-six membership sets | 6 | 1 |
| Distinct articulation descriptions | 3 | 1 |

The tone and assigned instrument scores are a determinism fixture, not ground
truth for the measured onsets or musical descriptions.

All **100 existing, individually licensed OpenMIC recordings** were then run
once through the unchanged pinned three-model engine. The capture preserves
all **221 global/section fusion calls**: actual scorer returns and coverage
maps, pre-display articulation inputs, complete reports, global diagnostics,
source identities and annotation/license provenance. Manifests/audio hashes
are validated before inference. Coverage is not reconstructed from fused rows.

Both frozen engines replay those exact inputs under eight fresh hash seeds,
without rerunning models: **3,536 fusion evaluations**.

| Real-corpus replay check | Current | Candidate |
| --- | ---: | ---: |
| Fusion calls with varying ordered output | 221/221 | 0/221 |
| Recordings with varying visible global order | 5/100 | 0/100 |
| Sections with varying visible order | 5/121 | 0/121 |

Instrument membership, scores and coverage remain exactly equal as row
multisets across all replays and captures. Projected class scores also match.
This corpus does not exhibit the controlled alias-coverage variation. No
AP/precision/recall or instrument-recognition improvement is claimed.

Two sections vary in first-six membership: `134251_11520` from 4.9 seconds and
`128899_203520` from 4.6 seconds. Their actual DSP was rerun for every distinct
conditioning set using licensed local audio. Original inputs first reproduce
the captured articulation exactly; all alternatives yield the same articulation
in these two sections. This does not negate the synthetic description changes
or establish that other tied recordings are unaffected.

Sorting traversal alone resolves all observed fusion variation. Independent
family lookup or numeric DSP variation is unnecessary to explain these cases.
No global hash-seed setting or disabled hash randomization is proposed.

## Regression and evidence

This command was run and fails on the current engine:

```sh
HF_HUB_OFFLINE=1 .venv/bin/python output/replay_hashseed_reports.py \
  analyzer.py output/hashseed-report-repro-2026-10-21.json
```

It succeeds against the frozen candidate. The proposed repository test uses
four fresh workers and compares complete reports, global diagnostics and
pre-display inputs. It fails on the current engine and passes on the candidate.
The two-file patch dry-applies. No application/test file changed in this round;
the application suite was not repeated for an unapplied change.

Owner-only ignored artifacts, mode 0600:

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `output/hashseed-report-repro-2026-10-21.json` | 308,044 | `91ab3900298e3a28b58aa69f3b8bdbc5f6077cb156cdbdf1d74904443b8eb1a9` |
| `output/hashseed-report-candidate-2026-10-21.json` | 308,385 | `b1c48615634dc55b0069a060f6190d4114489d816bc3ff55e6120709562db236` |
| `output/fusion-seed-replay-inputs-2026-10-21.json` | 56,029,769 | `132eab2774553d587e43c1347ad71325c70c645dd699ed723d4b115ef2817897` |
| `output/fusion-seed-comparison-2026-10-21.json` | 79,652,710 | `eb9c5d9e0027ac524f3e20ace2f077e1e19ed329ce22e7e9929e907f3d630a93` |
| `output/fusion-alias-tie-coverage-2026-10-21.json` | 11,052 | `cf64b2e408ff66968957476f93029a0de84b3115ac830520d03ef77b6501e9b3` |
| `output/fusion-order-proposed-tests-2026-10-21.json` | 7,626 | `705ac2bc649dac871b59b74b0ec6b0558e3765721b3ea8a5cb0b5dd5baef7e8c` |
| `output/stable-fusion-order-with-tests.patch` | 2,928 | `457d7f849cb9ca137b95afd6589b203edbc78d57c3731bb858188d67666829a3` |
| `output/fusion-repeatability-verification-2026-10-21.json` | 996 | `72097fa14c1947f91349e595a4cea6cf6241bdbb82b1a03f06bf3aba2c873282` |

Archives embed predictions, exact source/coverage returns, frozen engine/driver/
test sources, seeds, package/model identities, provenance, failed/passing logs
and conditioned articulation comparisons. Drivers create outputs exclusively;
select fresh paths when reproducing. The capture runs authorized local pretrained
inference; subsequent replay and synthetic checks load no models. No new data,
training, dependency, cloud work, deployment or spending occurred. Browser/PDF
rendering and population accuracy were not evaluated. This investigation does
not establish the platform-wide relative 5% stopping condition.
