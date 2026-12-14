# BabySlakh source-identity diagnostic draft

Status: 2026-10-21. **The fixed 92-stem collection is complete and independently
verified.** All 92 completed without analysis errors; 89 declared source targets
appear in the final report (96.74% nominal target-display coverage). This supplements the existing positive-only
[TinySOL source-identity diagnostic](tinysol_baseline.md), separately from
real-recording instrument evaluation. It changes no application behavior,
section purpose, vocabulary, acceptance threshold or release standard.

## Verified baseline result

| Publisher source role | Declared target displayed / completed |
| --- | ---: |
| Acoustic Bass | 2/2 |
| Acoustic Guitar | 10/10 |
| Acoustic Piano | 18/18 |
| Clean Electric Guitar | 15/15 |
| Distorted Electric Guitar | 12/12 |
| Electric Bass | 17/17 |
| French Horn | 1/1 |
| Oboe | 1/3 |
| Orchestral Harp | 1/1 |
| Organ | 8/9 |
| Trombone | 1/1 |
| Trumpet | 3/3 |
| **Total** | **89/92** |

The missing declared targets are Organ on `Track00018-S02`, and Oboe on
`Track00016-S08` and `Track00019-S06`. These identify cases for listening and
source-patch review, not proven perceptual errors. Other displayed instruments
have no absence labels here, so this result must not be called 96.74% instrument
accuracy. It also says nothing about melody/solo role detection.

The verifier reconstructed all 92 selections and exclusions, original archive
order, target matches, model scores, family projection, section membership and
denominators. It checked 1,114 sections and 17 source-MIDI groups, along with the
preserved 45/46-case checkpoint prefixes and protocol/device chain. It passed
while the original engine was still frozen; only then was the approved quality
patch applied to the application. No paired improvement or convergence follows.

| Completed artifact | SHA-256 |
| --- | --- |
| [Final baseline](../../output/babyslakh-discovery/source-identity-baseline-resumed-v2.json) | `4e95461c31c64f8b60cd763b1a5a748cebfc6d1a7c00bbd0cbc8c6015ad92554` |
| [Independent verification](../../output/babyslakh-discovery/source-identity-baseline-resumed-verification.json) | `c17c5e25da130e9d62ca603e2404e358ad9d07ccf381c716e16b120a16678bd2` |

The preparation and collection chronology below preserves the original protocol
and interrupted attempts. Its earlier pending language describes those stages.

## Question this can answer

Does the final report name a synthetic stem's declared source instrument?
This is nominal **target-display coverage**, not perceptual instrument accuracy.
Source patches and MIDI programs do not prove an instrument is recognizable to
listeners or audible in a mixture. Do not count other displayed names as false
positives or treat unresolved sources as negatives.

The [completed package audit](slakh_validation_readiness.md#full-waveform-and-creator-patch-audit)
identifies 209 actual stems. Full, unchanged recordings avoid introducing a crop
or MIDI-to-audibility rule. The existing 300-second limit admits 177 stems;
32 stems belonging to the three longer tracks are excluded. Of the 177,
**92 have proposed direct category projections**, and 85 remain unresolved.
Selection uses source evidence only; model outputs have not been inspected.

| Publisher catalog role | Proposed existing report category | Stems within limit |
| --- | --- | ---: |
| Acoustic Bass, specifically `jazz_upright.nkm` | Double bass | 2 |
| Acoustic Guitar | Acoustic guitar | 10 |
| Acoustic Piano | Piano | 18 |
| Clean Electric Guitar | Electric guitar | 15 |
| Distorted Electric Guitar | Electric guitar | 12 |
| Electric Bass | Bass guitar | 17 |
| French Horn | French horn | 1 |
| Oboe | Oboe | 3 |
| Orchestral Harp | Harp | 1 |
| Organ | Organ | 9 |
| Trombone | Trombone | 1 |
| Trumpet | Trumpet | 3 |

The catalog's Electric Piano role includes `scarbee_clavinet_full.nkm`;
its group name cannot establish an exact electric-piano identity. This draft
leaves that whole role unresolved. Drums, chromatic percussion, pipe, saxophone,
choir, brass/string ensembles and synth roles also receive no automatic category
projection. These exclusions are mapping uncertainties, not claims that our
models lack every corresponding category.

## Proposed collection and interpretation

For each admitted stem, preserve its full report and BEATs, EfficientAT, CLAP and
combined global diagnostics. Match the proposed category literally, ignoring
case, against the final `global_instruments` list; related categories receive
no credit. A missing raw source vocabulary stays `null`. Retain failures and
their denominators rather than dropping them from a success percentage.

Report source-role and track breakdowns as well as totals. Multiple stems from
one composition are correlated, not independent songs. This inventory is a
baseline proposal, **not** a development/evaluation split. Keep source MIDI and
publisher duplicate groups together and freeze grouped splits before tuning.
The 92 full stems contain 21,505.559 seconds of audio; this is an input workload,
not a runtime or cloud-cost estimate. Existing pinned models and local processing
would be used, with no training, model acquisition, paid compute or redistribution.

No AP, absence-label accuracy, confidence calibration, broad musical accuracy
or >5% adoption decision follows from this positive-only diagnostic. Dataset
attribution and upstream MIDI/composition provenance limits remain as documented
in the [rights review](slakh_validation_readiness.md#slakh-releases-grant-and-access).

## Reproducible preparation

Owner-only, ignored local manifest:
[`source-identity-proposal.json`](../../output/babyslakh-discovery/source-identity-proposal.json),
SHA-256 `783f3abdfcc3b490215626ffb82ec8e22b38ebfb6ec4e98d37aff8a803f6d87a`.
It preserves all 209 stem identities, exact source hashes/sample counts,
metadata, proposed targets and exclusion reasons, frozen input-audit hashes and
the complete preparation driver. All target names exist in the current output
whitelist. Input hashes, unique identities and the 177-stem duration denominator
are asserted before writing. The driver exclusively creates its destination;
it cannot silently overwrite the proposal or run inference.

## Original collection protocol and history

The separate collector started on exactly those 92 full stems, using the
unchanged engine `58e0e204…` and existing hash-verified checkpoints offline.
The frozen collection protocol is
[`source-identity-collection-protocol.json`](../../output/babyslakh-discovery/source-identity-collection-protocol.json),
SHA-256 `56391b1a8757939a824cdda7209b59ae4bcdcb7fab25da2310c5d439b2753f9b`.
It preserves the original proposal, source snapshots, model/package identities,
release evidence, source MIDI IDs, publisher duplicate groups and complete driver.

The archive SHA-256 is checked before inference. Each selected regular member's
bytes, WAV geometry and sample count are checked before analysis. One generated
local filename is used at a time; its temporary WAV is deleted after the report.
Original archive audio remains unchanged. Complete reports and global model
diagnostics are checkpointed atomically after every attempt in
[`source-identity-baseline.json`](../../output/babyslakh-discovery/source-identity-baseline.json).
Failures remain in the attempted denominator. The local collector does not
measure the HTTP route, hosted timeout, queue or cloud costs.

`output/verify_babyslakh_identity_baseline.py` is prepared to independently
reconstruct catalog projections, input identities, final target matches, source
scores, family/section projections, group identities and all denominators.
It requires a finished 92-case collection and has **not passed yet**. No conclusion
about improvement, held-out performance or convergence follows from the live
partial checkpoint. No production source changed while the collection runs.

### Interrupted collection and verified resumption

The original process was confirmed absent after an interruption. Its checkpoint
still said `running`, but contained 45 completed, error-free cases. The state
field alone was not treated as evidence of a live worker. The original checkpoint
remains unchanged at SHA-256
`16cd8c1839260af1bcb073e9ab49c9137d2f474fdd70751bf963bb8b5c63a641`.

Resumption checks all frozen source snapshots, package versions, pinned assets,
MPS device, complete archive hash and original input evidence before inference.
It excludes completed members and processes only the remainder in archive order.
No completed recording is analyzed again.

The first resumer completed case 46, then its checkpoint-isolation self-check
failed: the new result shared the prior checkpoint's list, so appending also
changed the in-memory comparison list. This was a collector bookkeeping error,
not an analysis failure. Its terminal artifact, full driver and protocol are
preserved. All 46 cases are error-free; its first 45 match the original exactly.
The second resumer copies the list before appending, with an executable isolation
self-check, and preserves all 46 completed cases. Its process was confirmed live
at 47/92 completed with no recording errors at its first inspection. It later
finished all 92; the verified result above supersedes this partial checkpoint.

| Preserved artifact | SHA-256 |
| --- | --- |
| `source-identity-baseline-resumed.json` — first resumer's terminal 46-case artifact | `d3b93ef66325335eb7626ec59b677a418c1375a4d8a1dc49112551eb2d69694d` |
| `source-identity-resume-protocol.json` | `f8795dfb0e4bf8191c34e5db236f807b76e68cac7c87875e08765f4f5ec9c2c0` |
| `source-identity-resume-protocol-v2.json` | `75260435502d499c5dbde8e24c742ef458f0601692a453004da2bdb8885c05ee` |

All paths above are under ignored `output/babyslakh-discovery/`. The current
atomic checkpoint is `source-identity-baseline-resumed-v2.json`; the original
checkpoint is intentionally untouched. Full resume sources are embedded in their
respective protocols. There is no uninterrupted-runtime or cloud-cost claim.

`output/verify_babyslakh_identity_baseline_resumed.py` is prepared for the final
92-case result. In addition to the original verifier's checks, it requires both
the original 45-case and recovered 46-case prefixes to match exactly and checks
the resume-protocol chain and complete archive hash. It subsequently passed on
the terminal successful collection while the source was still frozen; see the
verified result above.
