## Private BTC integration amendment — 2 November 2026

The local opt-in BTC-CL implementation vendors ChordMini model
code with its MIT notice in `research/btc_vendor/LICENSE`. Its pinned checkpoint remains
outside the application repository; no weights are redistributed or added to the
hosted/Docker build. `research/run_private_btc.py` requires explicit private noncommercial
acknowledgement and verifies the exact local checkpoint digest. The standard
server/hosted path is unchanged. This code license is not a grant covering the
checkpoint, training recordings, commercial operation, or redistribution; renew
artifact-specific rights review before any such use. See [private BTC](../research/docs/private_btc.md).

## Local tempo-adoption amendment — 27 October 2026

The local implementation now adds pinned beat-this1.1.0, einops0.8.2 and rotary-embedding-torch0.9.1 (MIT notices retained under licenses/), plus existing soxr1.1.0 pinned explicitly. Beat This! code/weight MIT declaration and byte provenance are documented in [tempo adoption](../research/docs/tempo_adoption.md); they do not prove rights to all training audio. Docker source/preparation paths include the new adapter, exact checkpoint manifest and notices. No new Linux image build, hosted release, authenticated hosted analysis, or commercial clearance is established by this local adoption. Historical no-production-dependency statements below describe earlier increments.

# Commercial license and checkpoint review

Historical 2026-10-23 source-readiness review identified existing notice COPY
paths and missing explicit CLAP model-notice packaging in the pinned download
list/cache. Local Python distributions retain their own notices; this does not
establish Linux image contents. Image/package/FFmpeg review and prior checkpoint
questions remain open. The v12 build/load success is separate evidence and does
not establish commercial clearance.

Reviewed 2026-10-20 against local source headers, installed distribution metadata,
and upstream primary sources. This records evidence and open questions; it does
not certify the entire dependency graph or ownership of training audio.

The follow-up [music rights and accuracy review](music_rights_and_accuracy.md)
checks dataset grants separately from code/weights and identifies remaining
hosted-service and publication obligations. It confirms original CC BY 4.0 grants for OpenMIC
and GuitarSet. Local diagnostics now include 36 GuitarSet recordings and 100 individually
CC BY 4.0 OpenMIC recordings; see the [quality sprint](../research/docs/quality_sprint.md) and
[40-recording follow-up](../research/docs/quality_followup.md). The later isolated
[rhythm diagnostic](../research/docs/rhythm_model_comparison.md) adds 22 GuitarSet recordings
under the same original grant and evaluates an experimental Beat This! checkpoint;
it adds no production dependency or release clearance. Broader audio
rights and model release clearance remain separate. This does not close the
artifact-specific questions below or authorize commercial release.

The isolated [music-focused CLAP experiment](../research/docs/clap_music_comparison.md) checks
LAION's converted `larger_clap_music` artifact at revision
`a0b4534a14f58e20944452dff00a22a06ce629d1`. Its
[publisher card](https://huggingface.co/laion/larger_clap_music) declares Apache-2.0;
the downloaded weight matches the publisher's LFS SHA-256. No new dependency was
needed. This is an experimental local asset, rejected for production on the
instrument diagnostic. The declared grant does not establish training-recording
rights or absence of evaluation overlap, and no commercial release clearance or
redistribution-notice review is inferred from this experiment.

The [meter diagnostic](../research/docs/meter_refinement.md) admits the original 25-example
[ARTBeaT dataset](https://audiolabs-erlangen.de/resources/MIR/2024-ARTBeaT).
The creator's archived README and included LICENSE grant CC BY 4.0 to Rico
Rosenbusch's dataset. Original recording/annotation bytes and notices are retained;
the frozen manifest identifies all source/member hashes. The archive's SHA-256 is
observed locally; no independent publisher checksum was located. No new model,
training or application dependency is introduced. As with the other datasets,
this evidenced grant is not a warranty of every third-party right or clearance
of the application's separate commercial release artifacts.

| Component | Evidence | Conclusion and remaining work |
| --- | --- | --- |
| Vendored BEATs code | Headers identify Microsoft MIT licensing; [upstream README](https://github.com/microsoft/unilm/tree/master/beats#license) points to the [root MIT license](https://github.com/microsoft/unilm/blob/master/LICENSE) | MIT permits commercial use subject to its notice conditions. The missing `beats/LICENSE` is restored and included in the image. Preserve notices in derived files as well. |
| BEATs iter3+ AS2M cpt2 checkpoint | The [official model listing](https://github.com/microsoft/unilm/tree/master/beats) identifies the model; deployment downloads [Ola mirror revision bf5c344](https://huggingface.co/THUdyh/Ola_speech_encoders/tree/bf5c344) with SHA-256 `e5815275a04b6885e7b8af63d120b29bffae2cd2225cf4915e1ec6d819d3022c` | The [mirror's current card](https://huggingface.co/THUdyh/Ola_speech_encoders) declares Apache-2.0 for its repository, while BEATs upstream identifies MIT for its project. Do not treat repository metadata from a mirror as proof of new rights to every mirrored asset. Exact mirrored-checkpoint provenance and applicable notices remain to confirm before commercial release. |
| EfficientAT code and mn40_as_ext checkpoint | [Project README](https://github.com/fschmid56/EfficientAT) publishes code and release weights; [repository license](https://github.com/fschmid56/EfficientAT/blob/main/LICENSE) is MIT, present locally | Preserve `efficientat_repo/LICENSE`. No separate checkpoint-specific restriction was located in the reviewed README/license; confirm release coverage and retain asset provenance. Local checkpoint SHA-256: `ef631a07d8de8c706e66a9425925af50e0e00d634ff39c08f82d5bc1b6fe431a`. |
| LAION CLAP htsat-unfused | [Publisher model card](https://huggingface.co/laion/clap-htsat-unfused) declares Apache-2.0 | Commercial use is supported by the declared license with its conditions. Preserve applicable license/notice files when redistributing weights. A2 pins revision `8fa0f1c6d0433df6e97c127f64b2a1d6c0dcda8a` and verifies weights, config and tokenizer/processor files against `model_assets.json`. Pinning does not close notice packaging or release review. |
| Consonance-ACE inference code and checkpoint | [Pinned official repository](https://github.com/andreamust/consonance-ACE/tree/d17633aea4e68e616e735d09df97b97ae3428e71) is MIT and includes the checkpoint | Local pretrained inference uses the pinned SHA-256 in `model_assets.json`; the inference-only derivative retains `licenses/consonance-ACE-LICENSE`. No separate weight-specific grant was found. See the [asset review](../research/docs/consonance_ace_assets.md) for evidence, safe loading and remaining redistribution uncertainty. This is not commercial release clearance. |
| Training and evaluation audio | [CLAP upstream](https://github.com/LAION-AI/CLAP) distinguishes model artifacts from datasets and notes copyright restrictions on much of its dataset | Model/code licensing does not grant redistribution rights to underlying audio or a user's recording. Use owned/licensed benchmark audio; do not add private recordings to the source tree or external prompts. |
| FFmpeg/system libraries in Docker | Docker installs Debian's `ffmpeg`, `libsndfile1`, `libgomp1`; [FFmpeg legal page](https://ffmpeg.org/legal.html) explains build-dependent LGPL/GPL terms | Inspect the actual built package licences/configuration and preserve required notices before distributing an image or desktop bundle. No Docker image was built or audited here. |

The pinned top-level Python dependencies' installed metadata reports:

| Distribution | Version | Local metadata / review note |
| --- | --- | --- |
| Flask | 3.1.3 | BSD-3-Clause |
| librosa | 1.0.0 | ISC |
| NumPy | 2.5.4 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| SciPy | 1.18.1 | Metadata contains the license text and bundled notices; inspect the installed `dist-info/licenses` directory for the full set. |
| PyTorch | 2.14.1 | Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND MIT |
| torchaudio | 2.11.0 | Metadata license field absent; installed `dist-info/licenses/LICENSE` identifies BSD-2-Clause. |
| torchvision | 0.29.1 | Metadata says BSD; retain its installed full license and bundled notices. |
| Transformers | 4.57.6 | Apache 2.0 |
| harte-library | 0.4.5 | MIT; used only for native chord-label formatting. |
| music21 | 10.5.0 | BSD-3-Clause code; bundled corpus score rights are separate. Harte parsing does not use the corpus; review full-package redistribution separately. |
| lark | 1.3.1 | MIT. |
| Modal client | 1.6.1 | Apache-2.0 |

These are a top-level inventory, not a transitive-dependency clearance. Wheel
contents, native libraries, container packages, hosted inference and redistribution
can carry different notice obligations. Gunicorn is installed only during the
Docker build and was not present in this local environment's review. Recheck the
actual release artifacts and resolved dependency versions before publishing them.
No new application dependency or commercial license was introduced by Phase 0.
