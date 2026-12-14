# Research and evaluation

Run these tools from the repository root after the [app setup](../README.md#setup).

- [`benchmark.py`](benchmark.py) and [`benchmark_instruments.py`](benchmark_instruments.py): local analysis and scoring.
- [`benchmarks/`](benchmarks/README.md): reproduction commands, manifests, preparation/evaluation tools and captured public source/license evidence.
- [`docs/`](docs): experiment reports, decisions and diagnostic limits.
- [`run_private_btc.py`](docs/private_btc.md) and [`run_private_chords.py`](docs/private_chord_hybrid.md): optional private chord launchers and their adapters; BTC source and license are in [`btc_vendor/`](btc_vendor).

```sh
.venv/bin/python research/benchmark.py --help
.venv/bin/python research/benchmark_instruments.py --help
.venv/bin/python research/benchmarks/evaluate_chords.py --help
```

Module entry points also work, for example `.venv/bin/python -m research.benchmark --help`.
Private launchers still read `.env.private-btc` and `.env.private-chords` from the
repository root. Keep those configurations and checkpoints private.

Audio, model weights, raw annotations and result archives remain in their existing
ignored local locations, including root `output/`; this directory does not publish
them. Manifest filesystem paths were rebased to `../../output/` where needed;
captured source evidence and original annotation labels were preserved. Dependent
manifest checksums now pin the relocated versions, with their original checksums
retained as `original_sha256`. Historical
SHA-256 values in reports refer to the original captured versions, before this
layout change, and do not claim byte identity with the relocated tools/manifests.
