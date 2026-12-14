# Phase 0 — quality and cost foundations

Implemented locally on 2026-10-20. Phase 0's public-launch exit criterion remains
open: a representative human-labeled corpus and actual Modal billing measurements
are not available. A first twelve-recording acoustic tempo/key diagnostic is now
recorded in [the GuitarSet baseline](../research/docs/guitarset_baseline.md), with original dataset
license evidence, annotations and full predictions; it is not representative evaluation. No deployment, database, account, payment, or paid cloud work
was performed in this sprint.

The subsequent [quality sprint](../research/docs/quality_sprint.md) adds a 60-recording instrument
diagnostic, an additional 24 acoustic DSP recordings, corrected AudioSet ID labels,
key/tempo ambiguity and abstention, and a chord playback/correction workflow. It
does not close the representative-evaluation, release-licensing or hosted-cost gaps.

## Implemented behavior

- `/analyze` remains synchronous and accepts one analysis at a time. Busy requests
  return HTTP 409. This is a process-local lock, not a durable queue or quota ledger.
- The complete multipart request is limited to 50 MiB. HTTP 413 returns JSON.
  Multipart overhead means a file of exactly 50 MiB cannot fit in the request.
- Audio is decoded for at most 301 seconds to detect overflow before model
  inference. Longer, empty, undecodable, and nonfinite inputs return HTTP 422.
  Subsequent resampling reads are also bounded. Filenames are never used as paths.
- Each upload runs the existing CLI/engine in an isolated process, with a 600-second
  deadline covering decoding, loading models, inference, and report writing. A
  timeout kills its process group, waits for exit, cleans up, returns HTTP 504,
  and releases the busy lock. Model files/text embeddings are cached on disk;
  loaded models are not reused between browser uploads. This trades startup cost
  for a small implementation with a real computation timeout.
- Other failures return a generic HTTP 500 and a job ID. Provider/server logs carry
  structured accepted/running/completed/failed events, elapsed time, upload bytes,
  duration, and error codes. Worker stderr carries diagnostic tracebacks. The app
  does not log original upload names, audio, reports, or credentials.
- Instrument labels show decimal model scores. Bar width still maps 0..1 to the
  track. Scores are uncalibrated, with different model sources and fusion rules;
  they cannot be interpreted as detection probabilities. Key correlation is also
  labeled as similarity. No new confidence thresholds or accuracy claims were added.
- The public page remains static HTML without credentials. Existing server-side
  Modal login Secrets and protection of both page and uploads are retained.

The local CLI has no duration cap unless `--max-duration-seconds` is supplied;
local standalone analysis remains independent of hosted policy. Docker includes
the CLI used by the worker. Continue using one web process and one Modal container.
The Modal outer function timeout remains unchanged.

## Reproducible benchmark

Run the real Flask upload route, decoder, and all three models locally:

```sh
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmark.py --synthetic \
  --output output/phase0-synthetic-new.json
```

The output path must be new. Install/cache model assets first; offline mode never
fetches missing assets. The runner never invokes Modal or sends audio remotely.
Each case gets a fresh process, matching the browser route's model-loading cost.

Initial measured baseline, on this Apple Silicon Mac with cached model assets:

| Synthetic 16-second case | HTTP | Wall time | Tempo estimate / target | Key top 1 | Expected triad time |
| --- | --- | --- | --- | --- | --- |
| C-major triad + clicks | 200 | 8.486 s | 117.5 / 120 BPM | C major | approximately 100% |
| A-minor triad + clicks | 200 | 7.050 s | 89.1 / 90 BPM | A minor | approximately 100% |
| Clicks only | 200 | 6.551 s | 152 / 150 BPM | unscored | unscored |

These are three synthetic smoke checks, not representative accuracy or a reliable
completion-rate estimate. The click-only signal was assigned C# major despite
having no intended tonal key: the initial key estimator always chose a profile. The quality sprint now abstains on silence/flat profiles, but general unpitched-key handling remains unresolved.
Do not present its output as certainty. No instrument accuracy was scored on these
signals. Raw fractions can exceed 1 by floating-point rounding at machine precision.

Initial raw results are in `output/phase0-baseline-2026-10-20.json` (ignored by Git).
That original schema-1 output records hashes, package versions, platform, metrics,
failures and selected tempo/key predictions; it cannot recover complete reports.
The A1 runner now writes schema-2 archives with complete reports and reference
snapshots, as described below. Preserve artifacts when comparing revisions.
The initial baseline used the upstream default CLAP revision, cached as
`8fa0f1c6d0433df6e97c127f64b2a1d6c0dcda8a`. A2 now explicitly pins that same
revision and the existing BEATs/EfficientAT checkpoint bytes; see below.

### Pinned model preparation (A2)

`model_assets.json` is the shared asset inventory for setup, Docker and inference.
It records source URLs and SHA-256 for BEATs and EfficientAT, and the full CLAP
commit plus SHA-256 for its eight weights/config/processor/tokenizer files.
The hashes match the assets used in the original local baseline. The CLAP source
is [this exact publisher revision](https://huggingface.co/laion/clap-htsat-unfused/tree/8fa0f1c6d0433df6e97c127f64b2a1d6c0dcda8a);
the Hub's [revision documentation](https://huggingface.co/docs/huggingface_hub/guides/download#from-specific-version)
explains commit-addressed downloads. Source identity does not resolve the open
release-license questions in [the license review](commercial_licenses.md).

```bash
# Explicit setup only: downloads missing public model files, then verifies them.
.venv/bin/python model_assets.py --download
# Offline verification of already prepared assets; no model inference.
HF_HUB_OFFLINE=1 .venv/bin/python model_assets.py
```

Inference never fetches replacement weights. Each loader verifies its files
before deserialization; CLAP loads only the verified local snapshot and explicitly
selects the pinned PyTorch weights. EfficientAT builds the architecture without its
upstream downloader and loads the verified state dict strictly, with no non-strict
fallback. Missing or changed files fail visibly. Preparation checks downloaded
checkpoints before atomically installing them; a failed download leaves no partial
checkpoint. Changed existing files are not overwritten automatically: inspect and
remove the reported file before preparing it again. Do not edit shared Hub cache
files in place.

The CLAP text-cache identity includes the labels, pinned model/processor assets
and Transformers version. Legacy label-only caches and changed identities regenerate
embeddings. The cache remains a derived artifact, not a source checkpoint.

Benchmark admission verifies the complete asset set before starting requests.
Archives also record vendored model/helper source and label-map hashes, plus the
installed model-library versions. These checks establish asset identity, not
bit-identical output across CPU/MPS, operating systems or dependency changes.
Top-level requirements are pinned; transitive dependencies and OS packages are
not a fully locked release environment.

A2 verification: all 47 Python tests passed, including six asset/loader/cache
tests and benchmark rejection of changed assets before admission. Offline asset
verification checked all ten pinned files. The final real-model synthetic upload
run completed 3/3 requests in 7.973, 7.424 and 6.993 seconds respectively, saved as
`output/a2-synthetic-verified-2026-10-20.json` (ignored by Git, permissions 0600).
Source hashes match current runtime files, archive-only rescoring matches saved
scores, and every synthetic task metric matches A1 exactly. A fresh uncached
download and Docker build were not run; cached local inference is the evidence
here. No cloud work or real-music evaluation ran.

### Representative recordings

The initial target is popular-music arrangement study for a general audience,
with electronic production as an anchor. Include acoustic/pop/rock arrangements,
electronic/hip-hop production, vocal-led and instrumental tracks, live/performed
and sequenced timing, sparse and dense mixes, and tonal/weakly tonal material.
These are sampling dimensions, not product genre restrictions. Include both
familiar instruments and the traditional shortlist without letting the latter
dominate. Track subgroup results so aggregate performance does not hide a weak
workflow. Set the corpus size after rights-cleared material and annotation effort
are known; no representative corpus is claimed yet.

Copy `research/benchmarks/manifest.example.json` to an ignored directory such as `output/`.
Populate it with recordings you own or are licensed to evaluate. Paths are relative
to the manifest. Example case structure (illustrative, not a measured recording):

```json
{
  "cases": [{
    "id": "track-001",
    "audio": "audio/track-001.wav",
    "sha256": "REPLACE_WITH_AUDIO_SHA256",
    "license": "REPLACE_WITH_RIGHTS_AND_PROVENANCE",
    "provenance": {
      "audio": {
        "source": "REPLACE_WITH_VERSIONED_RECORDING_URL_AND_TRACK_ID",
        "license": "REPLACE_WITH_AUDIO_LICENSE_AND_EVIDENCE_URL",
        "attribution": "REPLACE_WITH_RECORDING_CREATOR_AND_TITLE"
      },
      "annotations": {
        "source": "REPLACE_WITH_VERSIONED_ANNOTATION_URL_OR_COMMIT",
        "license": "REPLACE_WITH_ANNOTATION_LICENSE_AND_EVIDENCE_URL",
        "attribution": "REPLACE_WITH_ANNOTATORS_AND_DATASET_CITATION",
        "method": "REPLACE_WITH_LABEL_EXTRACTION_AND_ADJUDICATION_NOTES"
      }
    },
    "annotation_files": [{
      "path": "annotations/track-001.jams",
      "sha256": "REPLACE_WITH_ORIGINAL_ANNOTATION_SHA256"
    }],
    "source_track": "REPLACE_WITH_ORIGINAL_TRACK_ID",
    "split": "held-out",
    "ambiguity": "REPLACE_WITH_AMBIGUITIES_OR_NONE_RECORDED",
    "expected": {
      "tempo_bpm": 120,
      "keys": ["C major"],
      "instruments": ["Piano", "Drum kit"]
    }
  }]
}
```

Use `shasum -a 256 path/to/file` for each checksum. The runner rejects changed
recordings/annotation files, empty manifests and missing audio/annotation provenance
before inference. Both provenance entries require nonempty `source`, `license` and
`attribution`. These fields record operator evidence; the runner cannot certify
legal rights or label correctness. Existing manifests need these provenance entries.
Keep audio, annotations, and reports out of Git in an ignored directory such as
`output/`; archives contain full reports and may contain private source metadata.

`annotation_files` is optional for labels authored directly in the manifest. For
imported labels, include their original UTF-8 JSON/JAMS/CSV/text files here, with
hashes. The archive embeds the exact text, including its original formatting.
It also retains every other case field, including split, original-track identity,
ambiguity and extraction notes; these descriptive fields are not automatically
adjudicated or used to enforce split isolation.

```sh
HF_HUB_OFFLINE=1 .venv/bin/python research/benchmark.py \
  --manifest output/benchmark-manifest.json --output output/benchmark-run-001.json
```

Schema-2 archives include the exact input manifest text and its SHA-256, the full
JSON report for each successful HTTP response, all expected labels/provenance,
annotation-file snapshots, source/model hashes, package/platform information,
UTC run times, configured upload/runtime limits, timings, scores and failures.
Audio is identified by SHA-256 and is never embedded. Synthetic references are
stored per case; those signals can be regenerated by the recorded generator code.
A2 adds `model_assets`, the full pinned asset manifest, and verifies all assets
before creating the archive. `model_assets_sha256` now includes CLAP weights,
processor, config and tokenizer files. `source_sha256` includes the preparation
code and manifest. Earlier schema-2 A1 archives recorded only the observed CLAP
cache revision and local BEATs/EfficientAT hashes; preserve that distinction.

The output must be new. It is created with owner-only permissions and atomically
checkpointed after each case. `state` is `running`, `finished` or `interrupted`;
`completed` counts HTTP-200 cases whose metrics were computed successfully. HTTP,
request and scoring failures remain in `cases` and cause a nonzero exit after the
run. A scoring failure retains the original report. A caught interruption saves
finished cases and exits unsuccessfully. An abrupt process kill can leave `running`
and the last checkpoint; this is an archive, not a resumable job queue.

Inspect/rescore an archive without source audio, annotation files or model calls:

```sh
.venv/bin/python - <<'PY'
import json
from pathlib import Path
from research.benchmark import score_report
run = json.loads(Path('output/benchmark-run-001.json').read_text())
for case in run['cases']:
    if case['status'] == 200 and 'error_code' not in case:
        scores = score_report(case['report'], case['reference']['expected'])
        assert scores == case['scores'], case['id']
        print(case['id'], scores)
PY
```

This uses the current scoring code; compare the archive’s `source_sha256` entry
for `benchmark.py` (`research/benchmark.py` in new runs), or restore that revision
before claiming identical scoring across code changes.
Full reports support later metric development without rerunning ML. Archive
format version 2 is separate from the future product report-schema version.

A1 verification: nine focused benchmark tests passed. The real offline synthetic
run saved `output/a1-synthetic-2026-10-20.json` (ignored by Git), with all three
HTTP-200 reports archived and rescored without ML. Wall times were 8.903, 7.255
and 6.502 seconds for C-major, A-minor and clicks respectively. These replace no
earlier measurements and do not establish real-music accuracy or cloud costs.

Each annotation is optional, but at least one is required. Instrument annotations
must be an exhaustive list of audible instruments using the report vocabulary;
otherwise false positives and precision are misleading. Leave instruments out
when only tempo/key were annotated. `keys` accepts multiple musically defensible
answers. `chord` scores one sustained triad's fraction of total duration; it is
not a time-aligned chord-sequence metric. Only major/minor chord labels supported
by the engine should be used.

Report exact tempo error separately from half/double-tempo error, key top-1 and
top-5 agreement separately, and instrument false positives/negatives as well as
precision/recall. Undefined precision/recall is null, never an invented success.
Review individual errors by ear before choosing workflow acceptance thresholds.
Add diverse arrangements, dense/sparse mixes, quiet passages, vocals, acoustic and
synthetic timbres, changing harmony, and different durations within the selected
target workflow. Separate source tracks between tuning and held-out evaluation;
clips from one track must not straddle that split. Human-review techniques,
section boundaries and ambiguous labels; this runner does not validate those yet.

See [corpus discovery](../research/docs/benchmark_corpus.md) for the public-source shortlist,
rights evidence and the next expansion steps. The first fixed real-music corpus
and reproduction commands are in [benchmarks](../research/benchmarks/README.md); results
remain specific to that acoustic tempo/key slice.

## Modal cost measurement

No actual Modal costs were measured during this local-only sprint. Local wall time
cannot predict CPU execution on Modal or establish that the monthly budget holds.

For a later authorized cloud measurement:

1. Record an isolated measurement interval, deployment revision, configuration,
   and provider usage before running tests. Exclude unrelated apps or identify
   their contribution. Use licensed, nonconfidential test audio.
2. Run both a cold container request and repeated requests, representative clip
   lengths and arrangements, an invalid upload and a timeout. Record completed
   counts and job IDs from logs. Do not infer costs solely from successful jobs.
3. After usage settles, record provider CPU core-seconds, memory GiB-seconds, and
   gross compute charges before credits for the same interval. Include startup,
   idle and failed work. Track builds separately and include them in monthly totals.
4. Put the evidence in an ignored JSON file with fields `evidence` (measurement
   interval and provider record reference), `completed_analyses`,
   `cpu_core_seconds`, `memory_gib_seconds`, and `gross_compute_charge_usd`.
   These are manually transcribed values, not a claimed provider export format.
5. Run `.venv/bin/python measure_modal_cost.py output/modal-usage.json --output
   output/modal-cost-001.json`. The utility validates numbers and compares actual
   gross charges with the standard compute-rate calculation. It makes no cloud
   requests. Use an existing directory and a new output filename.

As checked on 2026-10-20, standard Functions list $0.0000131/core-second and
$0.00000222/GiB-second. At the configured 2 cores and 12 GiB, the requested-resource
floor is $0.00005284 per active second ($0.031704 for 600 seconds), excluding
startup/idle/build/other charges. Actual resource usage can be higher than requests.
Regional premiums and other pricing differences require reconciliation. These are
calculations, not measured costs or an upper spending bound.
[Modal pricing and billing explanation](https://modal.com/pricing).

The $30 Starter credits are a credit allowance, not an application spending cap.
Retain provider budget controls; the protected pilot still lacks a durable monthly
usage cap, per-account quotas, and rate limiting. A real public launch needs those
controls and the planned durable worker/job design. Keep the current preview
password-protected. No cost or security exit criterion is claimed here.

## Verification and remaining release work

Run `.venv/bin/python -m unittest discover -s tests -v` and
`node tests/test_frontend.cjs`. Tests cover upload rejection, duration boundaries,
worker termination, cleanup/retry, generic errors, logs without original filenames,
benchmark metrics and reproducibility, billing arithmetic, and existing workflows.
All 35 Python tests and the frontend checks passed. The full synthetic run exercises
the actual upload route and real cached models. A real MP3 upload also completed
(HTTP 200); a 301-second WAV at 8 kHz was rejected before inference (HTTP 422).
The latter check exposed and fixed native-frame rounding in the duration guard;
regression coverage includes 8 kHz, 16 kHz and 44.1 kHz inputs.
Docker builds and hosted tests were not performed.

See the [commercial license review](commercial_licenses.md) for verified sources,
restored attribution, and unresolved checkpoint/packaging questions. No full
security audit was performed. Public deployment remains unverified.
