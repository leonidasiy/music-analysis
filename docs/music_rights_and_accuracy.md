# Music rights and accuracy review

Reviewed 2026-10-20. This source-backed engineering review uses Singapore legal
sources as an example jurisdiction. Applicability depends on the operator,
hosting regions and target markets. It is not a certification of legal compliance
or a legal opinion on every possible upload.

## Decisions supported by the research

Keep the selected approach: licensed benchmark material, local evaluation, public
pages/examples only with publication rights, and invite-only live analysis.
Creative Commons assesses a use's purpose, rather than simply whether the
operator is an individual or a company. Resolve the intended use or obtain
separate permission before relying on an NC grant. A commercial operator's
internal experiment is not automatically a commercial use.
[Creative Commons FAQ](https://creativecommons.org/faq/#does-my-use-violate-the-noncommercial-clause-of-the-licenses).

Music can involve separate rights in compositions, lyrics, sound recordings and
performances. A public-domain composition or a software license does not settle
rights in a particular recording. Record the relevant grant for the actual audio
and separately for imported annotations.
[IPOS introduction](https://www.ipos.gov.sg/about-ip/copyright/introduction-copyright/),
[IPOS example on public-domain music and protected recordings](https://ask.gov.sg/ipos/questions/clgwkj3850002mi084dt7t6c3).

CC BY 4.0 allows commercial reuse, subject to its conditions. When sharing covered
material, retain supplied credits/notices, link the source and license, and
identify modifications. Do not imply endorsement or add restrictions on licensed
rights. The grant covers rights the licensor can grant; it provides no warranty
that all third-party rights are cleared. Preserve the original terms, attribution
and transformations in the corpus archive; reassess before publishing audio,
annotation excerpts or reports that reproduce licensed material.
[CC BY 4.0 legal code, sections 2–5](https://creativecommons.org/licenses/by/4.0/legalcode.en).

Singapore permits copying for computational data analysis subject to conditions,
including lawful access, limits on other uses and restricted sharing. That is not
a general permission to publish music as a demonstration or to accept arbitrary
unlawfully sourced uploads. This benchmark uses licensed recordings and does
not depend on applying that exception. Cross-border hosting or
reliance on an exception for customer uploads needs a jurisdiction-specific
assessment before release.
[IPOS guidance](https://ask.gov.sg/ipos/questions/clglxzrrv00f8l4082ur0u5to),
[Copyright Act 2021, section 244](https://sso.agc.gov.sg/Act/CA2021?ProvIds=pr244-).

## Corpus admission findings

Current follow-up: [40 further individually CC BY 4.0 OpenMIC recordings](../research/docs/quality_followup.md)
were admitted with the same source/rights evidence and fresh-artist/audio checks.
The total is now 100 inspected OpenMIC recordings; the initial 60-case baseline
below remains preserved. This extends the diagnostic, not release clearance.

| Source | Established evidence | Disposition |
| --- | --- | --- |
| OpenMIC-2018 | The creators' [acknowledgement](https://github.com/cosmir/openmic-2018/blob/master/acknowledgement.md) explicitly states a Spotify AB CC BY 4.0 dataset grant. This is stronger evidence than the companion code's MIT license. The [release layout](https://github.com/cosmir/openmic-2018#download-the-dataset) includes a separate license file and per-recording license metadata. | Original release license and CSVs inspected: 933/20,000 individual metadata rows point to CC BY 4.0; other underlying terms vary. See [inspection](../research/docs/openmic_release_inspection.md). Sixty individually CC BY 4.0 recordings now have a verified, artist-disjoint local instrument diagnostic. Unknown, disputed and duplicate label groups are excluded; full predictions/provenance are retained. See [instrument baseline](../research/docs/openmic_baseline.md). |
| GuitarSet v1.1.0 | The original [record API](https://zenodo.org/api/records/3371780) explicitly declares `cc-by-4.0` for the dataset containing microphone audio and JAMS. Its exact response is retained in `research/benchmarks/evidence/guitarset-zenodo-3371780.json`. Both original ZIPs match publisher MD5 checks and are pinned by SHA-256. | Thirty-six microphone recordings admitted across the initial diagnostic and [expanded DSP comparison](../research/docs/dsp_quality.md) under that grant; original JAMS and errata retained. See [the baseline](../research/docs/guitarset_baseline.md). This does not establish audience-wide accuracy or clear every third-party right for publication. |
| Freesound Loop Dataset | The [release](https://zenodo.org/records/3967852) has per-audio terms and separate human/algorithm annotations; the [publisher's current page](https://mtg.github.io/mtg-toolbox/sample-packs/freesound-loop-dataset/) identifies CC BY-NC 4.0. | Pending resolution of annotation terms and selected audio terms for the intended use. Do not substitute an algorithm's output for human reference labels. |
| Slakh2100 | The [creators](https://www.slakh.com/) identify CC BY 4.0. Audio is synthesized from MIDI. | Eligible candidate for a separate synthetic diagnostic after artifact review; cannot establish real-recording accuracy. |
| GiantSteps / Beatport previews | [Creator repository](https://github.com/GiantSteps/giantsteps-tempo-dataset) provides a preview downloader; that is not an audio reuse grant. | Excluded from this licensed-material corpus unless an applicable grant is evidenced. |

**Acquisition update:** network access was enabled after the earlier DNS failures.
The original GuitarSet v1.1.0 metadata, annotation ZIP and microphone ZIP were
acquired and inspected. The record explicitly declares CC BY 4.0; this conclusion
uses the original dataset grant rather than the paper, code or a mirror. The
selected recordings, original annotations, source hashes, credits, errata and
split assignments are fixed in [the pilot manifest](../research/benchmarks/guitarset-pilot.json).
Media and full prediction archives stay in ignored local storage. OpenMIC's
original record API also confirms its dataset CC BY 4.0 grant. Its original
license, metadata and label CSVs were subsequently inspected; [findings and file
hashes](../research/docs/openmic_release_inspection.md) confirm mixed audio licenses and partial
labels. The subsequent [instrument baseline](../research/docs/openmic_baseline.md) verifies the complete archive and admits sixty individually CC BY 4.0 recordings, preserving original partition, license and annotation evidence. No rights holder was contacted and no paid material or cloud computation was used.

## Accuracy findings and the next evaluation

The synthetic evidence below is now supplemented by the [initial acoustic baseline](../research/docs/guitarset_baseline.md),
[expanded DSP comparisons](../research/docs/dsp_quality.md) and a [60-recording instrument diagnostic](../research/docs/openmic_baseline.md).
None establishes general music accuracy. The existing A2 synthetic archive was inspected and rescored without
model calls:

| Signal | Reference tempo | Report tempo | Key result |
| --- | --- | --- | --- |
| C-major triad + clicks | 120 BPM | 117.5 BPM | C major |
| A-minor triad + clicks | 90 BPM | 89.1 BPM | A minor |
| Clicks, no intended key | 150 BPM | 152.0 BPM | C# major, despite no intended key |

Source: `output/a2-synthetic-verified-2026-10-20.json` (ignored by Git). The two
triad key matches are smoke checks, not evidence for a real-music percentage. Key
profile similarity is not probability. Instrument evidence now covers selected observed broad classes in the OpenMIC diagnostic; meter, technique and musical structure remain unscored. GuitarSet key agreement uses its global
annotation, not independently adjudicated perceptual answers. The public workbench/report now states
the experimental status and explains that the estimator can propose a key when
no clear tonal key is present. The quality sprint retains the original point algorithms, adds candidates/ambiguity and abstains on unusable pitch profiles or too few onsets. This does not reliably detect all unpitched audio.

OpenMIC provides partially labeled instrument presence/absence, not exhaustive
instrument lists. Its [paper](https://brianmcfee.net/papers/ismir2018_openmic.pdf)
and [class map](https://github.com/cosmir/openmic-2018/blob/master/class-map.json)
support a mixed-recording instrument diagnostic. The completed baseline implements the following admission/scoring requirements; broader sampling and human adjudication remain open:

1. Inspect the release license, per-track terms, attribution, corrected labels
   and published partitions. Record exact release identity and hashes. Select
   recordings only after the rights evidence is present; document exclusions.
2. Retain original crowd responses, label coverage and disagreements. Do not
   interpret unannotated instruments as absent or threshold ambiguous responses
   silently. The current `expected.instruments` metric assumes an exhaustive
   list and **must not be used for these partial labels**.
3. Define an explicit mapping from the source classes to report labels, including
   group-versus-specific cases such as guitar or bass. Voice is outside the
   current product's instrument output and needs an explicit unscored disposition.
   Preserve unknown classes and denominator exclusions. Add masked per-class
   true/false-positive/negative counts before claiming an instrument score.
4. Keep excerpts from one source track together, respect the published partition
   and check duplicate/artist overlap before calling a sample independent. Save
   the first predictions before using errors to tune. Report per-class and
   subgroup counts; a convenience subset is not audience-wide validation. Check
   available model-training provenance too: held-out here means withheld from
   project tuning, not proven absent from pretrained models' training data.

Tempo/key require their own licensed annotated recordings; OpenMIC's instrument
labels cannot evaluate them. Normalize key spellings without erasing musical
ambiguity. Retain exact key/top-five agreement separately from any optional
relationship-weighted score: [mir_eval's key metric](https://mir-eval.readthedocs.io/latest/api/key.html)
gives partial credit for related keys, which is a different question. Report tempo
error separately from our existing half/double-tempo-aware error.

For chord timelines, use aligned reference intervals and duration-weighted
agreement, with a declared vocabulary and exclusions, following the
[mir_eval chord evaluation contract](https://mir-eval.readthedocs.io/latest/api/chord.html).
The current sustained-triad fraction is insufficient. A major/minor/no-chord
evaluation cannot validate extended chords. Verse/chorus detection, exact
instrument activity, meter and techniques need separately annotated tasks.

## Before hosted access or public examples

This table records unresolved release work; it does not authorize a deployment or
pretend the local preview already satisfies every obligation.

| Area | Concrete remaining evidence/action |
| --- | --- |
| Upload rights | Explain the intended processing, require an appropriate authorization basis for uploads, and provide an operator contact for rights complaints before inviting external users. A declaration alone cannot clear another person's rights. Do not add streaming-service downloaders or publish uploaded recordings. |
| Public samples | Use original owner-controlled examples or files with evidenced publication rights. Publish source/creator/license and modification credits alongside each example. Keep source audio separate from reports; review any copied annotation content as well. |
| Personal data | Identifiable voices may be personal data. Map audio, filenames, reports, access logs, browser storage, processors and hosting locations. Personal operation is not sufficient evidence that a public service falls within a personal/domestic exemption. Establish the applicable basis, notice, contact, security, retention, request and incident handling before hosted processing. |
| Retention and transfers | Request-scoped temporary-directory cleanup is implemented, but abrupt process/host failure is not a proven deletion guarantee. Verify crash cleanup and provider log/backup retention, choose necessary retention periods and assess overseas processing before writing a privacy promise. The browser retains the last audio/report independently. |
| Accuracy and marketing | Keep claims specific to tested outputs and disclose relevant limitations. Do not advertise general accuracy percentages, calibrated confidence, verse/chorus recognition or professional reliability from synthetic smoke tests or a small corpus. |
| Code and weights | Keep the separate [commercial license review](commercial_licenses.md) open for mirror checkpoint provenance, applicable notices and the actual image/dependency artifacts. A corpus license does not clear engine assets. |

The privacy concerns above follow the PDPC's guidance that identifiable audio can
be personal data and its obligations overview; applicability depends on the actual
operation. The organisation definition includes individuals, while a separate
personal/domestic exclusion exists. We have not established that exclusion here.
[PDPC audio guidance, section 4](https://www.pdpc.gov.sg/-/media/files/pdpc/pdf-files/legislation-and-guidelines/final-advisory-guidelines-on-pdpa-for-selected-topics-31-august-2018.pdf),
[PDPA definitions](https://sso.agc.gov.sg/Act/PDPA2012?segment=mnc),
[PDPA section 4](https://sso.agc.gov.sg/Act/PDPA2012?ProvIds=pr4-.),
[PDPC obligations](https://www.pdpc.gov.sg/-/media/Files/PDPC/PDF-Files/Resource-for-Organisation/Data-Protection-Obligations-under-the-PDPA.ashx?la=en),
[PDPC cloud-services guidance, chapter 9, revised May 2024](https://www.pdpc.gov.sg/-/media/files/pdpc/pdf-files/advisory-guidelines/ag-on-selected-topics/advisory-guidelines-on-the-pdpa-for-selected-topics-%28revised-may-2024%29.pdf).

The accuracy-claim work follows CCS's guidance to substantiate product claims and
make material limits clear. Musical-estimation agreement is separate from the
PDPA's accuracy obligation for personal data.
[CCS quality-related claims guide announcement](https://www.ccs.gov.sg/media-and-events/newsroom/announcements-and-media-releases/ccs-issues-guide-to-help-businesses-make-clear-and-accurate-product-claims/).

The first OpenMIC source/audio/partition verification and partial-label baseline are now complete.
Next review the observed disagreements by listening, evaluate broader recordings and
validate any prompt/fusion changes before promoting them. The acoustic and instrument
diagnostics close limited A3/A4 slices; representative evaluation remains open. If an audio/annotation grant stays ambiguous, use another documented
grant or obtain clarification from the rights holder. A grant is not a general
compliance certification.

Verification for the subsequent acquisition/evaluation is recorded in
[the baseline report](../research/docs/guitarset_baseline.md). The earlier copy-only review passed
frontend checks and synthetic archive rescoring; those were not real-music evidence.
