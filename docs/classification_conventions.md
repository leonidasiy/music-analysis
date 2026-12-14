# Music Analyzer — Classification Conventions (project doc)

Persistent conventions for the music analyzer (Flask :5017, audio venv).
Code implementation lives in analyzer.py (whitelist, Vocal aliases, family map).
This file records the user decisions behind them.

## Instruments
- Instruments = AudioSet-ontology whitelist plus the curated world vocabulary and canonical Vocal; no genre/scene/animal/vehicle/'Silence' tags.
- Generics never shown as rows (e.g. "Musical instrument").
- Prefer specific names over generic/family labels.
- Display instrument names with an uppercase first letter, preserving the remaining casing.
- The optional world/folk expansion is limited to the contemporary production shortlist
  in `world_instruments.json`; sources there document production-library availability
  as a proxy for relevance, not measured popularity. Core AudioSet labels remain supported.
- Tin whistle and Celtic harp are explicitly restored to the shortlist by user request.
- Marimba and Xylophone are distinct instruments with independent CLAP-derived
  fusion scores and coverage, using the existing CLAP ranking and display rules.
  AudioSet's combined `Marimba, xylophone` output stays in raw diagnostics and
  can corroborate mallet-family evidence; it is never a report instrument or an
  uncertainty candidate, and its score is not copied to either instrument.
- Owner decision, 2026-10-21: when all four decoded analysis buffers are exactly
  zero, skip instrument inference, return empty instrument/family/technique arrays
  and add `instrument_analysis: {"status": "unavailable", "reason": "digital_silence"}`.
  The lead and articulation headlines show `Unavailable`. Nonzero recordings,
  including their silent passages, and historical reports retain their existing
  behavior. See [the approved correction](../research/docs/exact_silence_instrument_proposal.md).

## Vocal policy (updated by owner, 2026-10-21)

- **Vocal** is one instrument with family **Vocal**, displayed as a standalone
  heading. This explicit direction replaces the earlier vocal-exclusion policy.
- Musical voice subtypes derive from the AudioSet Singing subtree, excluding
  Choir, plus Humming and the existing CLAP singing prompt. They merge using
  the strongest score; gender/age/style subtypes are not separate rows.
- Choir keeps its separate **Choir** instrument and family. Speech and general
  human sound-event labels remain outside the instrument list.
- A singer carrying the main melody may be the lead. Vocal participates in the
  separate CLAP melody/solo estimate used by the headline and section summaries.
  See [the integration and remaining validation limits](../research/docs/lead_role_integration.md).
- CLAP folds into the same unified list.

## Section / chart rules
- Section 1 = all instruments >=0.20; per-section = main-list ∩ section >=0.20.
- Canonical CLAP descriptions retain their maximum scores. Global and section rows
  come through fusion; raw cosine suggestions are never appended afterward. See
  [the repair and matched regression](../research/docs/instrument_fusion_repair.md).
- Family-grouped chart uses the explicit assignments in the audit below; family bar = max member score.
- Concise key/tempo ambiguity and missing-evidence reasons are shown in the quality sprint (owner decision, 2026-10-20). Instrument scores remain uncalibrated model scores; do not turn them into confidence percentages.

## Lead-role decisions (owner, 2026-10-21; applied locally)

- Lead means main melody or solo, including Vocal. Presence, loudness and
  persistence are separate evidence and must not automatically raise a role score.
- Whole-recording and section estimates may return up to **two** leads (superseding
  maximum-two owner policy, applied 2026-11-09), each strictly
  less than **0.02 absolute score points** below the highest score. Compare each
  directly to the top; this is not a relative percentage or adjacent-score rule.
  The owner selected 0.02 after comparing narrower gaps with the historical 0.05.
- Allow an absolute lead-evidence threshold and display **`-`** when all candidates
  fall below it. Each selected lead must meet the threshold; equality is eligible.
  Do not scale weak scores upward or use per-section normalization to force a lead.
- Raw CLAP role scores are similarities, not calibrated probabilities. Each selected
  lead must score **at least 0.35** (owner's subsequent cutoff decision). Presence only supplies eligible instrument
  identities; its scores and coverage do not boost or normalize role evidence.
- The headline uses whole-recording role scores, and each section uses its own
  audio. Historical reports without lead fields show **Reanalyze**. Instrument
  presence rows and their order are preserved; digital silence retains its
  **Unavailable** state. [Integration evidence](../research/docs/lead_role_integration.md) records
  the applied behavior and accuracy limits. Earlier 0.05 diagnostic archives
  remain historical evidence and are not rewritten.

## Dynamics (owner decision, 2026-10-21)

An entirely zero decoded analysis waveform has unavailable peak-relative dynamics.
Global/section measurements and section markings are JSON `null`, with
`status: "unavailable"` and `reason: "digital_silence"`; curve timestamps remain
with `db: null`. Screen and print show the unavailable state. This is an exact-zero
condition: very quiet nonzero audio and silent passages in a nonzero recording
retain numeric dynamics. Historical saved reports are not reinterpreted from
numeric zero. See [the approved contract and verification](../research/docs/exact_silence_dynamics_proposal.md).

## Feedback style
- User tests outputs against expert ground truth (e.g. jalatarang→glockenspiel, shakuhachi→pan flute) and values honest feasibility assessment over optimism; explicitly accepts added complexity if it improves accuracy.

## Roadmap
- CLAP world-music expansion: world/traditional instruments from world_instruments.json (no AudioSet node; CLAP-only taggers) — see analyzer.py `_load_world_instruments` / `_build_clap_labels`.

## Family audit

Reviewed on 2026-10-14 against the local AudioSet instrument tree, the 21 world
instruments, and the retained named mappings and acoustic uncertainty groups.
Reports use one family per instrument. This is a practical musical taxonomy, not
an implementation of the entire Hornbostel–Sachs system:

- **Keyboards** covers conventional keyboard instruments, including piano (struck
  strings), harpsichord/clavinet (plucked strings), celesta (struck metal plates),
  organs, and the tape-based Mellotron. Their interface takes precedence here.
- **Electronic instruments** covers synthesizers, samplers, drum machines, and
  theremins: their sound generation does not imply a keyboard interface. Electric
  guitars remain strings; conventional electric pianos and organs remain keyboards.
- **Free reeds** separates air-driven vibrating tongues from flute and beating-reed
  woodwinds. Accordion's keyboard does not override its free-reed identity.
- **Plucked idiophones** covers solid vibrating tines/teeth, not strings: Kalimba,
  Mbira, and music boxes. **Struck strings** covers Yangqin, a hammered dulcimer.
- **Brass** is used in the organological sense of lip-vibrated winds, independent of
  material: it includes wooden Didgeridoo, horn Shofar, and Alphorn. Saxophone and
  metal Tin whistle remain woodwinds; Suona is a double-reed woodwind.
- **Percussion** covers drums and struck, shaken, or scraped idiophones, including
  rubbed Singing bowls. Guiro and Maracas remain percussion but leave the internal
  struck-resonant group for the unpitched-idiophone group.
- **Bowed strings** includes the wheel-bowed Hurdy-gurdy. **Friction idiophones**
  separates Glass harmonica and Musical saw, which have no vibrating strings.
- **Vocal** is its own instrument and family; **Choir** retains its separate category. Bass (instrument role)
  and Musical ensemble identify a role or collection, not a specific instrument.
  Drum roll, Rimshot, Scratching, and Change ringing are techniques and are routed
  to technique tags rather than instrument rows.

The following inventory includes retained mappings that are outside the active
recognition shortlist; auditing those mappings does not expand the whitelist.
Descriptive CLAP aliases inherit the same family as their named world instrument.
Generic taxonomy nodes are omitted from this inventory and from instrument rows.

| Musical family before the display rule | Audited instrument names |
|---|---|
| Bowed strings | Cello; Double bass; Erhu; Hurdy-gurdy; Sarangi; Violin; Violin, fiddle |
| Brass | Alphorn; Bugle; Cornet; Didgeridoo; French horn; Shofar; Trombone; Trumpet |
| Choir | Choir |
| Vocal | Vocal |
| Electronic instruments | Drum machine; Sampler; Synthesizer; Theremin |
| Free reeds | Accordion; Bawu; Harmonica; Harmonium; Hulusi; Khene; Sheng |
| Friction idiophones | Glass harmonica; Musical saw |
| Keyboards | Celesta; Clavinet; Electric piano; Electronic organ; Hammond organ; Harpsichord; Mellotron; Organ; Piano; Rhodes piano; Toy piano |
| Percussion | Balafon; Bass drum; Bell; Bianzhong bell; Bicycle bell; Bodhran; Chime; Chime bell; Church bell; Conga; Cowbell; Crash cymbal; Crotales; Cymbal; Darbuka; Dhol; Djembe; Drum; Drum kit; Gamelan metallophone; Glockenspiel; Gong; Guiro; Handpan; Hang drum; Hi-hat; Jalatarang; Jalatarang (struck water bowls); Jingle bell; Maraca; Maracas; Marimba; Rattle (instrument); Singing bowl; Snare drum; Steel drum; Steelpan; Tabla; Taiko; Tambourine; Timpani; Tubular bells; Tuning fork; Vibraphone; Wind chime; Wood block; Xylophone |
| Plucked idiophones | Kalimba; Mbira; Music box |
| Plucked strings | Acoustic guitar; Banjo; Bass guitar; Celtic harp; Electric guitar; Guitar; Guzheng; Harp; Kora; Koto; Mandolin; Oud; Pipa; Qanun; Shamisen; Sitar; Steel guitar, slide guitar; Ukulele; Zither |
| Struck strings | Yangqin |
| Woodwinds | Alto saxophone; Bagpipe; Bagpipes; Bansuri; Bassoon; Clarinet; Dizi; Duduk; Fife; Flute; Ney; Oboe; Ocarina; Pan flute; Recorder; Saxophone; Shakuhachi; Shehnai; Soprano saxophone; Suona; Tin whistle; Whistle; Zurna |

### Sources for corrections and boundary cases

- [The Met: Nyonganyonga](https://www.metmuseum.org/art/collection/search/503679)
  classifies the Mbira-type instrument as a plucked idiophone;
  [Frye Art Museum's instrument notes](https://fryemuseum.org/sites/default/files/2023-11/WEB_Go%CC%81mez_Booklet_5.5x8.5_111023.pdf)
  explain the relationship between Mbira and Kalimba.
- [The Met: Yangqin](https://www.metmuseum.org/art/collection/search/500595)
  classifies it as a struck dulcimer chordophone.
- [University of Montana: Suona](https://scholarworks.umt.edu/mansfieldartifacts/43/)
  identifies it as a double-reed woodwind.
- [Smithsonian: Harmonica](https://music.si.edu/story/smithsonian-year-music-object-day-december-2-harmonica-used-aboard-gemini-6)
  identifies the free-reed mechanism.
- [Moog: Etherwave Theremin manual](https://api.moogmusic.com/sites/default/files/2022-04/Etherwave-Theremin_Manual_2022.pdf)
  documents electronic sound generation and antenna controls.
- [Yamaha: Playing the Celesta](https://www.yamaha.com/en/musical_instrument_guide/celesta/play/)
  describes its piano-like keyboard interface.
- [The Met: Shofar](https://www.metmuseum.org/art/collection/search/503949)
  classifies it as a lip-vibrated aerophone;
  [UNSW: Didjeridu acoustics](https://www.phys.unsw.edu.au/jw/didjeridu.html)
  describes its lip vibration.
- [The Met: Glass Harmonica](https://www.metmuseum.org/art/collection/search/501781)
  classifies it as a friction idiophone.

Internal acoustic uncertainty groups describe plausible sound confusions and need
not equal report families: Celesta and Yangqin can remain with resonant struck
sounds while displaying as Keyboards and Struck strings. Kalimba/Mbira no longer
share the plucked-string group or inherit plucked-string corroboration. Double
reeds no longer share the lip-vibrated brass group; free reeds have unique group
membership. Report mappings are explicit, with no keyword guessing or default
assignment to Percussion. New instrument labels must receive an explicit mapping.

### Minimum family size (owner decision, 2026-10-14)

A displayed family must contain at least three distinct supported instruments in
our recognition vocabulary. Count instruments in the whitelist, not detections in
one clip or inactive retained mappings. Exclude generic taxonomy nodes, roles,
ensembles, techniques, and descriptive aliases; Violin/Fiddle and Bagpipe/Bagpipes
count once each. Families meeting the minimum remain grouped even when only one
member is detected in a clip.

Smaller families display each instrument as its own family heading and model score
bar, with no repeated instrument row beneath it, matching Choir. The current active
standalone headings are **Kalimba**, **Harmonica**, **Accordion**, **Choir**, and **Vocal**.
Inactive retained examples such as Yangqin, Glass harmonica, and Musical saw also
receive their own report headings if enabled without enough siblings. Musical
family assignments remain available for articulation and classification reasoning;
report grouping applies the minimum-size rule separately.

Restart the analyzer and regenerate saved reports to apply these classifications.
