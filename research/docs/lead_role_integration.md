# Lead-role platform integration — 2026-10-21

The owner approves adopting the **0.02 absolute gap** and incorporating the
feature into the platform. The local analyzer, upload reports and frontend now
use separate melody/solo estimates for the whole-recording headline and each
section. This supersedes the earlier decision to keep the presence-based headline
pending further validation. It does not establish general musical-role accuracy.

Subsequent owner decision: the current cutoff is **0.35**, with the strict 0.02
gap unchanged. The real-model integration evidence below was collected at 0.34
and remains historical. See the [cutoff review](lead_role_cutoff_review.md).

## Applied behavior

- Each selected instrument must have raw CLAP cosine similarity **>=0.35** and
  be strictly **<0.02 absolute score points** below the highest candidate. Compare
  every candidate directly to the top, retaining at most **two** (owner's
  superseding maximum-two policy, applied 2026-11-09). Cutoff equality
  qualifies; gap equality does not. Empty selections display **-**.
- Presence supplies candidate identities only. Role scores are not boosted by
  presence, loudness, coverage or weak competing candidates, and are not
  normalized into probabilities. Existing presence rows and their order remain.
- The headline scores the whole recording; sections score their own audio.
  Candidates are the union of final displayed section instruments, or the global
  list for recordings too short to have sections. A section uses only its own
  displayed candidates. Missing presence candidates cannot be recovered here.
- The pinned CLAP checkpoint is unchanged. The prompt is
  `The main melody or solo in this music is performed by {source}.`
  Vocal uses `a singer`, Choir uses `a choir`, and other names use `the {name}`.
  Scores retain the maximum cosine over the existing audio windows. Audio
  embeddings are reused with presence inference; role text embeddings are reused
  within an analysis. No new dependency or model weights are introduced.
- JSON includes `lead_instruments` and raw `lead_scores` globally and in every
  section. Global `lead_analysis` records the rule and score type. Existing upload,
  persistence and export paths carry these fields. The screen and print use the
  same report. Historical reports without role fields display **Reanalyze**.
  Entirely digital-silent audio retains **Unavailable** and skips instrument models.
- Vocal remains instrument **Vocal**, family **Vocal**, displayed once; Choir
  remains separate. No family, articulation or chord policy changes here.

## Verification

The 9-November maximum-two correction is output-policy compliance, not a new
acoustic model or an accuracy gain. Six focused tests and complete reports from
sixteen current full-app executions verify the selector, report metadata and
section/global limits. Earlier accuracy results below retain their original
three-name/cutoff scopes unless explicitly stated; they are not evidence of the
current capped policy's generalization.

The [frozen integration protocol](../../output/lead-role-integration-2026-10-21/protocol-v2.json)
fixes the current sources and all 45 distinct audio inputs before inference:
the ten owner-reviewed recordings and 35 public-reference cases. The completed
[real-model results](../../output/lead-role-integration-2026-10-21/results-v2.json)
cover **45 recordings / 61 sections**, in **53.04 seconds** locally. All raw role
scores match their earlier diagnostic values within 0.00001, and selections match
an independent rational-number implementation of the 0.34/0.02 rule. Removing
only the new lead fields leaves each report exactly equal to its archived report.
This checks presence lists, families, articulation, chords and DSP output together.

A real multipart FLAC upload through Flask and its analysis subprocess returns
HTTP 200 and exactly the expected integrated report, apart from the uploaded
filename. The request takes **9.96 seconds** locally; it is not a performance
comparison or a cloud-cost measurement. The
[frontend verifier](../../output/lead-role-integration-2026-10-21/frontend-verification.json)
renders and exports all 45 reports plus that upload response: **46 reports /
62 sections**. Headlines, section leads and JSON role fields match their reports.

- Python discovery: **191 tests run, 185 passed, six skipped**.
- Frontend harness: passed, including multiple leads, abstention despite strong
  presence, legacy reports, escaping and malformed lead-label handling.
- Focused Python tests cover strict boundaries, top-relative selection, maximum
  count, nonfinite scores, empty candidates, error propagation, embedding reuse,
  and separate section audio without presence-score inflation.
- The [independent verifier](../../output/lead-role-integration-2026-10-21/verification.json)
  also checks the platform source against the frozen local source hashes
  and scores the available owner and Vocal references. No remote deployment ran.

An initial unit run failed because a fixture assumed resampling produced exactly
432000 samples; librosa produced 432001. The corrected assertion allows one sample
for the full buffer while retaining exact section-boundary checks. The initial
real-model parity attempt stopped at its first exact report comparison without
retaining that report. Follow-up root/frozen diagnostic reports match, and the
completed second run passes all 45 exact comparisons. The original failed
`results.json`, `run.py`, protocol and log remain alongside the successful
versioned artifacts; the first difference could not be localized or reproduced.

## Accuracy limits and next step

At the adopted gap, the seven clear owner references are included in **4/7**
selected sets, versus **5/7** at 0.05. Across nine complete owner judgments, extra
predictions fall from **11 to eight**, while missed references rise from **two to
three**. Exact sets match **3/9**, and neither unclear clip is correctly rejected.
The tighter gap drops the reviewed R06 Vocal but retains R05 Vocal. The partly
identified shared Vocal/possible Accordion clip remains excluded from complete-set
metrics. These reused development judgments do not form an independent holdout.

All **15/15** public IKA lead-Vocal controls still include Vocal; **13/15** rank it
first. Extra candidates fall from five to four. This source supplies no Vocal
negatives or complete shared/section references. OpenPIR remains a predominance
proxy, with its original taxonomy limits; it cannot establish melody-role accuracy.
The [public evaluation](lead_role_public_evaluation.md) preserves the original
0.05 results. Historical diagnostic scripts and decisions are unchanged.

Next collect independent timed labels for changing leads, shared leads and unclear
passages across mixed genres. Keep instrument-presence recall separate from role
selection accuracy. The 0.02 choice is the owner's accepted trade-off, not a
statistically established optimum. No training, deployment or cloud-cost checks ran.
