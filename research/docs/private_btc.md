# Private BTC local launcher

`research/run_private_btc.py` is an opt-in local launcher for the private BTC chord backend. It does not change `server.py` or the regular launch path. Do not use the private checkpoint commercially: its rights are not cleared for commercial use. The vendored code license does not grant rights to the weights.

## Configure and validate

Use the existing application virtual environment. Keep `.env.private-btc` machine-private and out of Git; its JSON shape is:

```json
{"ack":"research-only-noncommercial","checkpoint":"/absolute/path/to/the/pinned/checkpoint"}
```

The launcher requires the exact acknowledgement, an existing absolute checkpoint path, and SHA-256 `e0a12ca6d881f81e01dfb459b4836ec7dac8d8f87b0170a412b5807256b3a1fc`. It never downloads or copies weights. Validate without importing the server or numerical dependencies:

```sh
.venv/bin/python research/run_private_btc.py --check
```

An explicit checkpoint override is supported only with the same explicit acknowledgement:

```sh
.venv/bin/python research/run_private_btc.py --checkpoint /absolute/path/to/checkpoint \
  --ack research-only-noncommercial --check
```

## Start locally

After validation, launch with the default loopback port 5017, or choose a port from 1 through 65535:

```sh
.venv/bin/python research/run_private_btc.py
.venv/bin/python research/run_private_btc.py --port 5018
```

The process binds only to `127.0.0.1`, runs Flask with debug disabled, selects `MUSIC_CHORD_BACKEND=btc`, sets the verified checkpoint and acknowledgement, and disables `MUSIC_PRIVATE_CHORD_HYBRID` on this path. Configuration and checkpoint verification happen before importing `server`.

The private launcher sets `OMP_NUM_THREADS=1` and `MKL_NUM_THREADS=1` before each
fresh analysis subprocess imports PyTorch. The BTC library itself does not change
a caller's process-global thread pool. The existing server serializes analyses;
Flask request threads do not share a live inference model between uploads.

## Limits and rollback

Earlier research covered six matched application pairs, with triad failures
3/6 → 1/6. The separate twelve-output candidate-only union had 4/12 failures
(33.33%); it was not twelve paired application comparisons.

The integrated seven-recording comparison, confirmed by the final-code repeat,
reduced root duration error 25.04% → 19.84%, strict-triad error 31.57% → 27.50%,
and expanded-quality error 47.40% → 39.18%. Strict-triad failures fell
4/7 → 3/7 (42.86%), while severe triad failures stayed 1/7. This does not meet
the below-30% recording-failure goal. The three guitar excerpts, two classical
voice/piano excerpts, and two Japanese J-pop mixes remain exposed development
evidence with unresolved training overlap—not broad independent confirmation.
After the thread-policy correction, all fourteen repeated off/on arms produced
identical chord predictions to the first run. These are seven unique recordings,
not fourteen. Independent interval scoring agreed on 126 numerical values;
all seven pairs had complete, valid outputs and identical received audio PCM.
The final application regression suite passed 259 tests (nine skipped), and
private HTTP startup/upload and frontend checks passed. Source-bound evidence
is retained in the private research project. Implementation is complete for
private opt-in use; default/hosted adoption and commercial clearance are not.

BTC failures preserve the existing chord path and mark `models_used.chords` as
a fallback, rather than reporting BTC inference. `--check` proves configuration
and file integrity only. A real HTTP silence upload exercises the full server
path but correctly skips chord models; musical accuracy comes from the matched
full-analyzer music comparisons, not the silence smoke or unit tests.

To roll back, stop the private process and start the ordinary app using `server.py` (or its existing launcher). No default backend setting is changed by this launcher.
