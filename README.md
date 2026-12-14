# Sonic Microscopy — Music Analyzer

Upload music to explore instruments, sections, playing techniques, key, tempo,
chords, and dynamics. Models run on your app server without external inference APIs.

## Setup

Requires **Python 3.12**, **FFmpeg**, and several GB for dependencies and models.
On macOS: `brew install python@3.12 ffmpeg`. On Debian/Ubuntu, also install
`libsndfile1` and `libgomp1`.

```bash
git clone https://github.com/leonidasiy/music-analysis.git
cd music-analysis
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python model_assets.py --download
python server.py
```

Open **http://127.0.0.1:5017** and drop an MP3 or WAV. Model downloads require
internet; inference runs locally afterward.

For your own online instance, follow the [hosting guide](docs/hosting.md).
There is no public demo URL.

## Showcases

### Playback with audio

Press play for a 23-second demonstration of synchronized chord highlighting.

https://github.com/user-attachments/assets/2bbc2fd3-01d2-418e-92b3-0931fb71fcd9

### 01 · Instruments in the mix

![Instrument families and scores](docs/showcase/01-instruments.png)

### 02 · Sections & instrumentation

![Section boundaries and lead instruments](docs/showcase/02-sections.png)

![Expanded instruments, playing techniques, and dynamics](docs/showcase/02-section-details.png)

### 03 · Key & tempo

![Key candidates and tempo method](docs/showcase/03-key-tempo.png)

### 04 · Harmony

![Chord timeline and recurring progression](docs/showcase/04-harmony.png)

### 05 · Dynamics envelope

![Loudness curve and section shading](docs/showcase/05-dynamics.png)

Demo: [GuitarSet v1.1.0](https://doi.org/10.5281/zenodo.3371780),
`00_BN1-129-Eb_comp.wav`, by Qingyang Xi, Rachel M. Bittner, Johan Pauwels,
Xuzhou Ye, and Juan P. Bello ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
The video is an encoded excerpt; screenshots show its analysis.

## Documentation

- [Product walkthrough and technical overview](docs/project_walkthrough.md)
- [Playback controls and report export](docs/pilot_workflow.md)
- [Benchmarks and reproduction](benchmarks/README.md)
- [Licenses and model usage](docs/commercial_licenses.md)
- [Optional private BTC backend](docs/private_btc.md)

<sub>Analysis results may not always be accurate. Listen to verify.</sub>
