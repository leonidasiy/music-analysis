# Sonic Microscopy: product overview and walkthrough

This guide explains the working product, user experience, technology and
measurement limits. It describes the repository as reviewed on October 20, 2026.

For a quick introduction, read sections 1–3. Sections 5–6 explain the results and
technology.

- [1. The product in one minute](#1-the-product-in-one-minute)
- [2. Who might use it, and for what?](#2-who-might-use-it-and-for-what)
- [3. A first-user walkthrough](#3-a-first-user-walkthrough)
- [4. Running the project](#4-running-the-project)
- [5. What each report section means](#5-what-each-report-section-means)
- [6. How the technology works](#6-how-the-technology-works)
- [7. Privacy, retention and deployment boundaries](#7-privacy-retention-and-deployment-boundaries)
- [8. Codebase map and integration paths](#8-codebase-map-and-integration-paths)
- [9. Deployment and evaluation limits](#9-deployment-and-evaluation-limits)
- [10. Troubleshooting and maintenance reference](#10-troubleshooting-and-maintenance-reference)

## 1. The product in one minute

**Sonic Microscopy turns an uploaded music recording into an interactive analysis
report.** A user can explore likely instruments, hear individual passages, inspect
estimated key, tempo, meter and harmony, and see how the recording's energy changes
over time. Reports can be printed or saved as PDF, and the same analysis can be
generated as JSON for use by other software.

The user provides an existing audio file. The app analyzes the mixed recording;
it does not require separate instrument tracks. Analysis runs on the computer or
server hosting the app, using downloaded models and conventional audio signal
processing. There is no external inference API in the analysis workflow.

The current implementation is a focused workbench suitable for demonstrations
and a controlled pilot. It has an interface, a shared analysis engine, local and
cloud deployment paths, browser persistence, and automated regression checks. It
does not yet contain the account, billing, job management, shared library, or
measurement systems of a commercial service serving many customers.

### What a user receives

| Output | What it helps the user understand |
|---|---|
| Instruments grouped into families | Which sound sources are likely present somewhere in the recording |
| Section cards with audio playback | How instrumentation, texture and energy vary between passages |
| Key and five ranked key candidates | A starting point for harmonic analysis or playing along |
| Tempo and estimated time signature | A starting point for understanding rhythmic organization |
| Main recurring chord progression | A compact summary of recurring major/minor harmony |
| Dynamics curve and section markings | Where the recording becomes relatively quieter or louder |
| Playing-technique descriptions | Whether a passage has sustained, detached, plucked, bowed or percussive characteristics |
| PDF and JSON outputs | A shareable report or structured data for further work |

These are analysis estimates. Instrument percentages, key correlations, dynamics
values and chord coverage measure different things; they are explained in section 5.

## 2. Who might use it, and for what?

The clearest current use is **assisted listening**: turning an unfamiliar recording
into an organized set of observations that a person can inspect and verify by ear.

| Potential audience | Example workflow using current features | Boundary to explain |
|---|---|---|
| Producers and arrangers | Inspect a reference track's likely instrument palette, harmonic loop and energy changes | It does not recover the production session, plugins, MIDI or individual stems |
| Music educators and learners | Discuss key, meter, instrument families and contrasting passages while listening | Estimates require musical judgment; there is no note-level score transcription |
| Composers and sound designers | Investigate unfamiliar timbres and possible traditional instruments | Similar acoustic sounds and sampled instruments can be confused |
| Music analysts and editorial teams | Produce a consistent first-pass report and retain it as PDF or JSON | There is no collaborative review or catalog management interface |
| Researchers and tool builders | Use the shared pipeline to generate structured observations on local files | There is no included accuracy benchmark, experiment tracker or batch service |

For a commercial discussion, describe the current offering as **an interactive
music-analysis workbench**. The site's headline, “Every instrument. Every note,”
is broader than its implemented behavior: the app does not identify every note or
guarantee every instrument.

The repo supports a demo of these workflows. It does not establish which audience
will pay, how frequently they will use it, or whether its estimates meet their
quality requirements. Those questions need customer and listening evidence.

## 3. A first-user walkthrough

### Step 1: Open the running app

For a local installation, open `http://127.0.0.1:5017` after starting the server.
For Modal, use the deployment's HTTPS URL and the configured app credentials.
The browser page is the interface; the server performs the analysis.

### Step 2: Choose a recording

Drag an MP3 or WAV into the upload area, or select **Choose a file**. The file
picker accepts audio formats generally, but backend decoding and browser playback
must both support the chosen format. MP3 or WAV is the simplest starting point.

For a demonstration, use a recording you can discuss confidently by ear, with
audible instruments, a reasonably clear pulse and a changing arrangement. Start
with a short excerpt rather than a whole catalog. Clips shorter than three seconds
do not produce section cards under the current segmentation rules; very short or
silent inputs are not a useful demonstration of the pipeline.

Download iCloud or other cloud-drive placeholders before selecting them. The app
needs readable audio bytes, not just a filename visible in Finder.

### Step 3: Wait for the report

Analysis starts automatically. The page shows a busy state and disables further
file selection in that page until the request completes. It does not provide a
measured percentage of model execution or a reliable time remaining.

The first request can also download and load models. Later requests reuse loaded
models and cached CLAP text embeddings. Longer recordings and more detected
sections generally require more processing because instrument analysis runs on
both the full recording and individual sections.

One analysis runs at a time in the supplied server configuration. Another request
receives a busy response; it is not placed in a queue.

### Step 4: Read the summary, then inspect passages

The top summary presents estimated key, tempo, dynamic range, section count, lead
instrument and an articulation label. Move through the six report sections below
it, using the navigation links to jump between them.

Expand a section card to see its instruments, playing-technique descriptions and
relative dynamics. Play the passage to compare the report against what you hear.
The player uses the original mixed audio; it does not solo a detected instrument.

Each player provides play/pause, restart, a section-relative seek slider, elapsed
time and volume. Playback stops at the section end. Only one section plays at a
time; collapsing its card pauses it. These boundaries use browser timing and are
not sample-accurate editing cuts.

After starting a section, keyboard shortcuts are available:

| Key | Action |
|---|---|
| Space | Play or pause the selected section |
| Left / Right | Seek backward or forward five seconds within the section |
| Up / Down | Adjust volume by five percentage points |
| M | Toggle mute |

Focused controls retain their usual keyboard behavior. Seeking and volume changes
also work while paused.

### Step 5: Save or return later

Select **Export PDF**, then **Save as PDF** in the browser print dialog. For the
intended layout, use A4, enable background graphics, and disable browser headers
and footers. Printing expands section details and omits audio controls. It does
not rerun the analysis or embed playable audio in the PDF.

After a successful analysis, the browser saves the report and original audio
together in IndexedDB. Reopening the same app URL in the same browser profile
restores the last saved analysis, including section playback. A successful new
analysis replaces it; there is no report gallery.

This storage does not synchronize across devices or browser profiles. Clearing
site data, storage eviction or private-browsing behavior can remove it. A storage
failure leaves the current report usable and displays a notice, but the newest
analysis may not be available on the next visit. Export reports you need to keep.

### A short demonstration

1. Explain that the product analyzes a mixed recording into a navigable report.
2. Upload a familiar excerpt and inspect the instrument-family overview.
3. Play two contrasting sections and compare their instrumentation and dynamics.
4. Inspect the key candidates, meter and recurring chord cycle.
5. Export a PDF and reopen the page to demonstrate browser restoration.
6. Ask which observation saved the viewer time and which estimate they needed to correct.

## 4. Running the project

### Local computer

The project's documented environment is Python 3.12. Run commands from the
repository root and follow the [README setup instructions](../README.md#setup)
for the dependency installation and BEATs checkpoint download, including its
checksum verification. The essential sequence is:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Download the checkpoint from the README into
`beats/BEATs_iter3_plus_AS2M_finetuned_on_AS2M_cpt2.pt` before starting an analysis.
Then run:

```bash
python server.py
```

Open `http://127.0.0.1:5017`. Leave the server process running while using the app.
Stop it with Ctrl-C when finished. The local server binds to the loopback interface.

EfficientAT and CLAP download weights on first use. Initial setup needs internet
access and disk space for multiple model checkpoints. With weights, model files
and metadata cached, the intended inference workflow is local. The device selector
uses Apple's MPS accelerator when available and CPU otherwise; it does not
automatically select an NVIDIA CUDA device.

The README records roughly 10–30 seconds for initial model loading on Apple
Silicon after downloads, and about 80 seconds for a three-minute clip with a warm
text cache. These are existing project observations, not a service commitment or a
benchmark reproduced for this guide. Measure on the intended deployment hardware.

### Hosted access

| Option | Supplied behavior | Operational implication |
|---|---|---|
| Local Flask server | Runs on the user's computer at port 5017 | Processing stays on that computer; it must remain running |
| Docker Compose | CPU image; host port 8000 bound to loopback; one Gunicorn worker with two threads | Provides a server packaging path; public HTTPS and access control require hosting infrastructure |
| Modal | HTTPS app, login wrapper, two CPUs, 12,288 MiB memory, at most one container, scales to zero | Supports a remotely accessible pilot; cold starts and compute charges depend on actual operation |

Use the [hosting guide](hosting.md) for deployment and secret setup. To run the
supplied container configuration locally:

```bash
docker compose up --build
```

Then open `http://127.0.0.1:8000`. The build installs system audio tools and downloads
the models into the image. Serving `index.html` alone cannot perform analysis.

The Modal wrapper protects the page and analysis endpoint with configured
credentials and a signed login cookie lasting 30 days. It is a shared login
mechanism, not a customer account system. Docker's direct `server:app` entry point
does not include that wrapper. This guide does not verify current hosting prices,
free-credit allowances or account-specific billing settings.

## 5. What each report section means

### 01 — Instruments in the mix

This is a whole-recording ranking grouped under practical musical families such
as Keyboards, Percussion, Plucked strings, Bowed strings, Woodwinds, Brass and
Electronic instruments. It answers “what might be present somewhere?” rather than
“what plays continuously?”

Bars use an absolute display scale: a score of `0.63` fills 63% of the bar. They
are not shares of the mix and do not add up to 100%. A family score is the maximum
score among its displayed members, not the sum or an independent family detector.
Displayed instruments must reach the inclusive `0.20` report threshold.

Although the interface calls these percentages probabilities, the pipeline applies
power transforms, relative similarity scoring and fusion heuristics. The repository
does not demonstrate that a displayed 80% means an instrument is correct in 80%
of comparable cases. Treat the values as detection scores for inspection, not
validated statistical confidence or measurements of instrument loudness.

The taxonomy is deliberately practical. Piano belongs to Keyboards despite using
struck strings; electric guitar remains a string instrument; synthesizers belong
to Electronic instruments. Families with fewer than three distinct supported
instruments in the active vocabulary appear as individual instrument headings.
This rule concerns supported vocabulary, not how many instruments were detected
in the current song. See [classification conventions](classification_conventions.md#family-audit).

Musical voice detections now merge into Vocal, with its own Vocal heading.
Choir retains a separate heading. This owner update and its presence/role
validation limits are recorded in [the Vocal follow-up](../research/docs/vocal_lead_validation.md).
General sound-event categories, genres and technique names
are not intended to appear as instrument rows.

The traditional-instrument expansion currently contains 21 entries, including
Shakuhachi, Koto, Erhu, Guzheng, Sitar, Tabla, Bansuri, Oud, Qanun, Ney, Darbuka,
Kalimba, Kora, Balafon, Djembe, Dhol, Guiro, Maracas, Conga, Tin whistle and Celtic
harp. This is a curated shortlist, not unrestricted recognition of every instrument.

### 02 — Sections & instrumentation

Sections are detected from changes in smoothed RMS energy. They are numbered
time intervals, not semantic labels such as verse, chorus or bridge. A change of
instrument at constant energy can be missed; a loudness change within one musical
phrase can create a boundary.

Each section has its own model analysis. Its final instrument list is restricted
to instruments already in report section **01**, with a section score of at least
`0.20`. Here “section 01” means the whole-recording overview, not the first audio
passage. This consistency rule also means a missed global detection can be absent
from all displayed section lists.

Technique descriptions come from two sources: model tags such as strumming or
drum roll, and rules that interpret section-wide onset, sustain and
harmonic/percussive measurements in the context of likely instruments. The latter
do not isolate a particular player. Drums and sustained strings in the same mix,
for example, both affect the section's measurements.

The summary's **Lead instrument** uses separate CLAP melody/solo prompts over
the whole recording. Each section shows its own role estimate. Up to three
instruments qualify: each must have raw cosine similarity at least **0.35** and
be strictly less than **0.02 absolute score points** below the highest candidate.
Empty selections show **-**; older reports without role fields show **Reanalyze**.
Presence scores and coverage do not raise or normalize the role scores. These
are similarity estimates, not probabilities or verified musical roles. See
[integration checks and accuracy limits](../research/docs/lead_role_integration.md).

### 03 — Key & scale

The app converts audio into chroma: energy grouped into the twelve pitch classes,
without retaining octave. It averages that representation across the recording,
then compares it with all 24 major/minor Krumhansl key profiles. The five highest
correlations are displayed.

A correlation measures profile similarity, not probability. Close candidates
deserve listening attention. A whole-track average can obscure key changes, and
the vocabulary does not describe arbitrary modes or non-Western tuning systems.

### 04 — Time signature

The estimator detects beats, samples accent strength on a beat/subdivision grid,
and compares repeating patterns at different offsets. Its current candidates are
2/4, 3/4, 4/4, 5/4, 6/8, 7/8, 9/8 and 12/8. It can return **Unclear** when it cannot
form an estimate, including insufficient beat evidence.

This is a common-meter pattern estimate. It does not transcribe bar lines,
represent changing meter, or supply an uncertainty score. Syncopation, sparse
percussion and ambiguous beat tracking can affect the result. The separate BPM
value is also an estimate and can reflect a half-time or double-time interpretation.

### 05 — Main chord progression

The pretrained Consonance-ACE model estimates roots and chord tones, reduced to
major/minor labels before adjacent identical frames become timed chord runs.
`C:maj` and `A:min` mean C major and A minor; `N` denotes the model's no-chord
prediction, while `X` is displayed as **Unclear** when the major/minor reading
is unsupported. These are distinct states.

It searches those runs for repeated ordered phrases with non-overlapping matches.
The phrase covering the most detected song time wins; equal coverage favors the
shorter phrase. The interface displays one cycle, with each chord's width based
on its average duration over the selected repetitions. Coverage is the fraction
of recording time occupied by those matches, not an accuracy score.

For example, if the detected sequence `Cmaj → Gmaj → Amin → Fmaj` repeats, the
recurring view shows one cycle and its repetition count alongside the full-song timeline.
This example is illustrative, not a result from a supplied recording.

The report can instead show sustained harmony or no recurring progression.
Sevenths, suspended and other extended voicings and inversions are omitted after
weak historical quality-specific results, documented in the
[research report](../research/docs/chord_model_research_report.md#preliminary-limitation-seventh-and-extended-chords).
Simplification loses some correct detail and does not establish better accuracy.
JSON retains the full detected chord-run timeline. Selecting a timed interval updates the
single Harmony looping player; no-chord intervals use an empty muted rectangle.

### 06 — Dynamics envelope

The chart measures RMS amplitude over time and converts it to dB relative to the
recording's maximum RMS value. Zero therefore means the loudest measured RMS
frame in this recording. Values below zero describe quieter frames relative to
that reference.

These are relative energy measurements, not calibrated sound-pressure levels,
LUFS, or a mastering certification. The displayed dynamic range is the difference
between maximum and minimum RMS dB, so quiet tails and silence can affect it.
Absolute recording levels cannot be compared from these normalized curves alone.

Section markings map mean relative dB to fixed bands:

| Mean relative RMS dB | Marking | Musical term |
|---|---|---|
| Below −30 | pp | Pianissimo |
| −30 to below −22 | p | Piano |
| −22 to below −17 | mp | Mezzo-piano |
| −17 to below −12 | mf | Mezzo-forte |
| −12 to below −8 | f | Forte |
| −8 and above | ff | Fortissimo |

These markings are descriptive rules, not recovered score instructions.

## 6. How the technology works

The core design combines **learned sound recognition** with **explicit signal
processing**. Models propose instrument identities; signal processing extracts
energy, pitch-class and rhythm patterns. Handwritten rules turn those outputs
into one report. There is no generative language model in this pipeline.

```mermaid
flowchart TD
    A[User selects an audio file] --> B[Browser uploads to Flask]
    B --> C[Decode and convert to mono at four sample rates]
    C --> D[librosa: energy, chroma, onsets and beats]
    D --> E[Section boundaries and musical estimates]
    C --> F[BEATs, EfficientAT and CLAP]
    E --> G[Repeat instrument analysis for each section]
    F --> G
    G --> H[Merge scores, apply vocabulary and display rules]
    H --> I[Return JSON report]
    E --> I
    I --> J[Interactive report, local audio playback and PDF]
    J --> K[Save last report and audio in browser IndexedDB]
```

### Audio preparation

The analyzer loads mono versions at 16 kHz for BEATs, 32 kHz for EfficientAT,
48 kHz for CLAP and 22.05 kHz for signal processing. Mono conversion means the
analysis does not estimate stereo positions or spatial placement. Browser
playback still uses the user's original audio file.

### Three complementary instrument models

| Component | Principle | Role in this app |
|---|---|---|
| BEATs iter3+ AS2M cpt2 | Transformer-based audio classification | Scores a fixed AudioSet vocabulary of 527 sound-event tags |
| EfficientAT `mn40_as_ext` | MobileNet-based convolutional audio classification | Adds another AudioSet classifier with a different architecture |
| LAION `clap-htsat-unfused` | Compares audio and text in a shared embedding space | Scores core instrument descriptions and the curated traditional-instrument prompts |

The 527 AudioSet tags cover general sound events; they are not 527 supported
instrument types. The app selects instrument-related outputs from that vocabulary.

Audio is analyzed in overlapping windows of up to ten seconds, stepped every
2.5 seconds. Peak pooling helps detect instruments that appear briefly. BEATs and
EfficientAT peak scores are raised to the power `0.55`, which boosts lower values;
the stronger mapped score from the two is retained rather than averaged away.

CLAP is “zero-shot” because the app can compare a recording with text descriptions
without training a new classifier for those descriptions. Its active prompt list
is still fixed by the code and metadata; users cannot type an arbitrary search
query in the interface. CLAP similarities are transformed and reconciled through
rank, coverage and family-support heuristics. This is a custom scoring pipeline,
not a trained probability-calibration layer.

The report merges model findings, canonicalizes supported aliases, suppresses
redundant generic categories, groups instruments into families and applies the
display threshold. Similar timbres, effects and sampled or synthesized sounds
remain concrete sources of confusion. There is no source-separation stage that
could reveal the isolated ground truth of each track.

### Signal-processing estimates

| Measurement | Method |
|---|---|
| Energy and section boundaries | RMS, smoothing and peaks in energy-change magnitude |
| Key | Average constant-Q chroma correlated with major/minor key profiles |
| Chords | Smoothed constant-Q chroma matched to major/minor triad templates |
| Recurring progression | Repeated ordered chord-run sequences ranked by covered duration |
| Tempo | librosa tempo estimation |
| Meter | Beat-accent matching against the supported repeating patterns |
| Articulation | Harmonic/percussive separation, onset statistics, sustain and family-dependent rules |

Harmonic/percussive separation distinguishes sustained spectral content from
transient content. Here it supports texture measurements; it does not produce
downloadable instrument stems.

### Caches and execution

Models are loaded lazily and retained in process memory. CLAP text embeddings are
saved to `clap_text_cache.pt`; their cache key is based on the prompt list, so a
changed list causes re-encoding. The report and audio are separately persisted
in the browser. These caches serve different purposes and neither is a shared
customer report database.

The Flask lock protects model initialization and use within its process. The
supplied Docker command intentionally uses one worker, and Modal allows at most
one container. Increasing worker or container counts changes concurrency and model
memory behavior; the existing lock is not a distributed job coordinator.

## 7. Privacy, retention and deployment boundaries

| Data or artifact | Where it goes in the implemented workflow |
|---|---|
| Selected audio | Uploaded from the browser to the app server; analyzed from a temporary file |
| Temporary server upload | Removed when request processing finishes, including the handled failure path |
| Returned report | Sent as JSON to the browser |
| Last successful report and audio | Stored together in that browser profile's IndexedDB, if storage succeeds |
| PDF export | Written wherever the user saves it through the print dialog |
| CLI JSON export | Written to the path explicitly supplied by the user |
| Public model downloads | Retrieved from model hosts for setup; uploaded user audio is not sent to them for inference |

“Runs locally” depends on the chosen deployment. With `server.py` on a laptop,
the app server is that laptop. With Modal or another hosted server, audio leaves
the user's device and is processed by that hosting provider. Temporary-file
cleanup does not establish a provider's independent logging or retention policy.

Browser restoration is convenient for a single user but also means someone using
the same browser profile can access its saved audio and report after accessing
the app. There is no in-app history-management or per-customer storage isolation
system. Application errors are logged through Flask; the endpoint also returns
the exception message to the client.

## 8. Codebase map and integration paths

Most application behavior lives in three files. The larger model directories
contain the upstream inference code used by the app. Research tools and experiment
reports are grouped separately under `research/`.

| File or directory | Responsibility |
|---|---|
| [index.html](../index.html) | Entire frontend: layout, uploads, report rendering, playback, browser storage and print/PDF styling; no frontend build step |
| [server.py](../server.py) | Flask routes, temporary uploads, one-analysis lock and error handling |
| [analyzer.py](../analyzer.py) | Shared inference and DSP pipeline; `analyze(path)` returns a report dictionary |
| [generate_analysis.py](../generate_analysis.py) | Command-line entry point using the same analysis pipeline |
| [world_instruments.json](../world_instruments.json) | Curated traditional-instrument vocabulary, descriptions, family metadata and selection sources |
| [audioset_ontology.json](../audioset_ontology.json) | Local taxonomy used for label mapping and instrument vocabulary |
| [beats/](../beats) | BEATs implementation and labels; separately downloaded checkpoint |
| [efficientat_repo/](../efficientat_repo) | Retained EfficientAT MobileNet inference code, preprocessing, metadata and license |
| [research/](../research/README.md) | Benchmark tools, manifests, source evidence, experiment reports and optional private chord experiments |
| [modal_app.py](../modal_app.py) | Modal image, resource settings and login wrapper |
| [Dockerfile](../Dockerfile), [compose.yaml](../compose.yaml) | CPU deployment image, model preparation and local container service |
| [requirements.txt](../requirements.txt), [requirements-deploy.txt](../requirements-deploy.txt) | Pinned application and Modal-client dependencies |
| [tests/](../tests) | Workflow, deployment-wrapper and frontend regression checks |

### Command-line JSON export

Run from the project root after completing model setup:

```bash
.venv/bin/python generate_analysis.py /absolute/path/clip.wav output/report.json
```

The script creates the output directory if needed, uses the same `analyze()`
function as the web app, and writes a complete JSON file before replacing the
destination. It rejects an input/output path collision. This supports individual
file analysis without the browser; it is not a supplied batch scheduler.

### HTTP interface

The current application has two routes:

| Request | Result |
|---|---|
| `GET /` | Serves the interface |
| `POST /analyze` with multipart field `audio` | Runs analysis synchronously and returns the report as JSON |

For example, against the local server:

```bash
curl --fail --form 'audio=@/absolute/path/clip.wav' http://127.0.0.1:5017/analyze
```

Missing audio returns HTTP 400; a busy analyzer returns 409; a handled analysis
failure returns 500 with an `error` field. Successful requests return 200. Modal
also requires authentication. There are no job IDs, polling endpoints, cancellation
API, API keys or versioned public API contract.

### Main JSON fields

| Field | Meaning |
|---|---|
| `file`, `duration_s` | Filename and analyzed duration |
| `global_instruments`, `family_groups` | Whole-recording instrument scores and display groups |
| `sections` | Start/end times, instruments, dynamics, articulation and additional section diagnostics |
| `key`, `key_candidates` | Best key and five ranked correlation results |
| `tempo_bpm`, `time_signature` | Tempo estimate and meter, which can be null |
| `chords` | Full sequence of detected chord runs with start times and durations |
| `main_chord_progression` | Selected cycle, average durations, repetition count, coverage and status |
| `chord_summary` | Counts of chord runs by label, rather than total time in each chord |
| `dynamics_curve`, `global_dynamics` | Relative energy curve, mean dB and RMS-derived range |
| `techniques`, `models_used` | Global onset/texture measurements and model/method descriptions |

The JSON is more detailed than the printed report. It does not contain the
original audio. There is no browser control to import a CLI-generated JSON file.

## 9. Deployment and evaluation limits

### Evidence needed to assess accuracy

The existing tests check software behavior, including vocabulary, family mapping,
display thresholds, progression logic, upload cleanup, locking, JSON writing,
frontend behavior and the deployment login wrapper. They do not establish
instrument-recognition accuracy across a labeled music collection.

Evaluate recordings representative of the intended users:
solo and dense mixes, acoustic and electronic production, common and traditional
instruments, and both clear and ambiguous rhythm/harmony. Record instrument false
positives and misses, key/chord/meter agreement, runtime, and the corrections a
musician makes. Measure instrument-family accuracy separately from exact identity.
Task completion time and usefulness matter alongside model accuracy.

### Cost and capacity

The current compute path has no per-analysis external inference-API fee, but
hosted operation still consumes CPU time, memory, image/model storage and network
resources. Cold starts, model loading, repeated section inference and the number
of requests affect economics.

A useful measurement framework is:

```text
Compute cost per completed analysis
  = allocated CPU and memory charges during execution
    + allocated startup and idle charges
    + applicable storage and transfer charges
    + compute spent on failed requests and retries
```

At one active analysis at a time, a rough warm upper bound is `3600 / average
analysis_seconds` completed requests per hour before overhead and idle time. This
is a planning relationship, not a measured capacity figure. Use deployment
measurements and the provider's actual billing model before promising turnaround
times.

### Ownership and third-party inventory

The repository includes an [EfficientAT MIT license](../efficientat_repo/LICENSE).
BEATs source headers identify MIT licensing and refer to a license file, but the
tracked application tree does not include a separate `beats/LICENSE`. No top-level
application license is present in the reviewed tracked files.

This is an inventory observation, not a rights clearance. Model checkpoint terms,
CLAP's terms, dependency notices, ontology metadata and the rights associated with
user-uploaded audio are separate review items. This walkthrough does not verify upstream terms or determine legal rights.

## 10. Troubleshooting and maintenance reference

| Symptom | Explanation or next action |
|---|---|
| Page will not open locally | Start `server.py` from the project environment and use port 5017; a static HTML preview cannot run the backend |
| First analysis is unusually slow | Model downloads/loading or a hosted cold start may be occurring; inspect the server logs |
| BEATs checkpoint is missing | Complete the README checkpoint download and checksum check |
| Cloud-drive file cannot be read | Download it locally in Finder or the provider's client, then select it again |
| Busy response | Another analysis holds the lock; retry after it finishes |
| Decode or analysis failure | Read the visible error and server traceback; try a known-readable MP3/WAV and confirm model setup |
| Report works but audio does not play | The browser may not support that format; use a browser-playable recording |
| Last report disappears | Confirm the same URL/browser profile and check whether site storage was cleared, evicted or unavailable |
| Vocabulary edits do not appear | Restart the server; in-memory vocabulary is cached, and changed prompt lists refresh the CLAP text cache on use |
| Confident-looking but questionable label | Compare the passage by ear and inspect related families; percentages have not been validated as calibrated probabilities |

For developers, the existing checks are run from the repository root:

```bash
.venv/bin/python -m unittest discover -s tests -v
node tests/test_frontend.cjs
```

The Node check uses a simulated browser environment; it is not a real-browser
test. Modal checks require the deployment dependency. Passing these checks does
not establish perceptual accuracy, fresh-install compatibility, production load
capacity, or commercial readiness.

Use the [README](../README.md) for canonical setup commands, the
[hosting guide](hosting.md) for deployment, and
[classification conventions](classification_conventions.md) for instrument-policy
details. The descriptions here are grounded in the current source, rather than
fresh deployment, cost, market or accuracy testing.
