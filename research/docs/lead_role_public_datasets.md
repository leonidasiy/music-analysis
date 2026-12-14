# Public datasets for lead-role evaluation

Research date: 2026-10-21. This is a source and evaluation proposal; no new accuracy result, model run, bulk audio download, or production change was made.

Latest follow-up: the [public download and evaluation](lead_role_public_evaluation.md)
now succeeds. IKA supplies 15 lead-Vocal controls; 20 cached OpenMIC recordings
have separately evaluated OpenPIR predominance references. All 35 recordings and
48 detected sections complete. The fixed cutoff and production remain unchanged.
The [owner-label evaluation](lead_role_owner_evaluation.md) separately reuses ten
previous listening labels, consolidates corrections and scores the fixed rule.
Those development judgments remain distinct from official dataset references.

The strongest task match found is the **2025 MedleyDB lead-instrument annotation release**. **OpenPIR** is easier to pair with our existing OpenMIC recordings, but measures predominant instrumentation. A small independent listening batch is still needed to validate our shared-lead and `-` behavior.

## Suitable sources and limits

| Source | Reference labels | Access and fit |
| --- | --- | --- |
| [Lead Instrument Detection from Multitrack Music, ICASSP 2025](https://arxiv.org/html/2503.03232v1) and [official release](https://github.com/Sonata165/LeadInstrumentDetection) | Expert annotated lead onsets, offsets, instrument and track identity; MedleyDB covers 26 lead instrument types. | Closest lead-role task match. The paper assumes **one lead at each timestep**. Its reported model uses stems and track metadata; our mixture-only method must receive only the mixture. Published model scores are not a like-for-like comparison. |
| [OpenPIR](https://huggingface.co/datasets/charisreneec/OpenPIR) | Lists of predominant instruments for OpenMIC excerpts, including voice; JSONL metadata publicly listed. | Useful supplementary predominance benchmark with existing cached audio. It does not establish melodic/solo roles or timed role changes. Labels are CC BY 4.0; audio is obtained separately from OpenMIC. |
| [IRMAS official description](https://www.upf.edu/web/mtg/irmas) | Eleven pitched instrument classes, including singing voice. Training has one predominant label per 3-second excerpt; testing permits multiple labels per 5–20-second excerpt. | Established predominance comparison. Test annotation is a text file with one class per line. Bass, percussion and other out-of-taxonomy instruments are omitted, so an empty prediction cannot be evaluated as musical “no lead” from these labels. |

OpenPIR's inspected viewer shows, for example, sample `005375_69120` with `instrument: ["acoustic guitar", "violin"]`. This is a predominant-instrument set, not verified simultaneous melodic leadership. Its documented fields include sample identity, audio filepath, artist/title, instrument list and genres, without start/end role timestamps. The card reports 1,228 examples; the [authors' project description](https://github.com/charisrenee/InstrumentRecognitionWithDiffusion) reports 1,234. Freeze the actual downloaded revision and count before scoring rather than assuming either number. No local overlap count was established in this research pass. [OpenPIR card and schema](https://huggingface.co/datasets/charisreneec/OpenPIR).

## Concrete timed annotations

The publicly readable [song annotation JSON](https://raw.githubusercontent.com/Sonata165/LeadInstrumentDetection/main/datasets/MedleyDB/metadata_song.json) contains `lead_start`, `lead_end`, and `lead_inst` fields. For `AClassicEducation_NightOwl`, it specifies:

| Start | End | Released source label |
| --- | --- | --- |
| 00:00.000 | 01:36.619 | `8#male_singer` |
| 01:36.619 | 02:13.420 | `3#distorted_electric_guitar` |
| 02:13.421 | 02:49.364 | `8#male_singer` |

The [preprocessing source](https://raw.githubusercontent.com/Sonata165/LeadInstrumentDetection/main/data_preprocessing/segment_dataset_medley.py) produces five-second windows with 2.5-second overlap, carries multiple timed annotations when a window crosses a role change, and converts timestamps to segment-relative coordinates. **Multiple labels within a window can therefore mean sequential leads, not simultaneous shared leads.**

The paper mentions overlap and minimum-duration annotation rules but does not specify their details in the accessible methods text. An explicit musically “no clear lead” label was not verified. Unannotated gaps, silence, window overlap and non-song handling must not be relabeled as no-lead truth. The source contains `na` handling, which alone does not establish that meaning. [Paper methods](https://arxiv.org/html/2503.03232v1), [preprocessing source](https://raw.githubusercontent.com/Sonata165/LeadInstrumentDetection/main/data_preprocessing/segment_dataset_medley.py).

## Audio access and a small public option

Full MedleyDB audio requires an access request; its official terms specify noncommercial research and CC BY-NC-SA 4.0. The code repository's MIT license does not replace audio rights. A [public MedleyDB sample](https://zenodo.org/records/1438309) is downloadable at **415.5 MB**, but its exact song overlap with the new lead annotations was not inspected. [Official download terms](https://medleydb.weebly.com/downloads.html).

An immediately public, smaller option is the **[IKA CI Pop Music Dataset](https://zenodo.org/records/7060282)**: an 8.4 MB archive of 15 approximately 12-second MedleyDB-derived excerpts with lead vocals. It is CC BY-NC-SA 4.0 and was remixed to equal vocal/accompaniment loudness. This could support a narrow Vocal sanity check after verifying the archive's identifiers and annotation alignment; it cannot validate diverse instrumental leads, shared leads, or abstention. Its remix also changes the evaluated listening conditions.

## Recommended evaluation

1. Keep the experimental **0.34 cutoff**, strict **less than 0.05 absolute gap**, and **maximum three** candidates fixed before obtaining additional labels. Preserve raw cosine scores; they remain uncalibrated similarities.
2. Use MedleyDB's timed lead annotations with legally available matching mixture audio. Freeze audio/annotation revisions, hashes, song selection, label mappings and interval rules before inference. Map singer labels to Vocal; preserve Choir separately and report unsupported or ambiguous source mappings.
3. Score within reference-stable intervals; split at reference lead changes rather than treating sequential labels as shared leadership. Report top-one accuracy plus predicted-set exact match and micro precision/recall/F1. Additional candidates count as false positives where the reference policy supports a complete set. Also report candidate-pool recall so a missing instrument is distinguishable from a ranking error.
4. Keep OpenPIR/IRMAS results explicitly named **predominant-instrument** results. Exclude already tuned/reviewed examples from any claimed new holdout and separate song/artist overlap; do not turn presence tags into lead-role truth.
5. Ask the owner to independently label a small prediction-blinded batch of cached, previously unreviewed sections, permitting a named lead set, explicit no clear lead, and uncertain/not scorable. Include mixed genres. Use confirmed no-lead references for abstention precision/recall and report false abstentions on clear leads; excluded/uncertain cases remain visible. Reserve those labels for evaluation before further threshold tuning.

No access request, external contact, bulk download, or accuracy evaluation ran. Public single-lead annotations do not fully cover the product's shared-lead and no-clear-lead policy.
