# Consonance-ACE asset and runtime review

Reviewed 2026-10-21 against upstream commit
[`d17633aea4e68e616e735d09df97b97ae3428e71`](https://github.com/andreamust/consonance-ACE/tree/d17633aea4e68e616e735d09df97b97ae3428e71)
and the local trial copy. This is an engineering review for offline evaluation,
not legal certification.

**Recommendation:** proceed with local evaluation. The upstream repository is
MIT-licensed, and its README says the pretrained checkpoint is provided in the
repository; `pyproject.toml` also packages `checkpoints/*.ckpt`. That is
positive evidence the authors intended to distribute the weights with the
project. The root license describes the licensed “Software” but does not give
the checkpoint its own explicit weight license or model card. Record this as
weight-level uncertainty, not as a stated non-commercial restriction. For this
local evaluation, repository inclusion is positive licensing evidence;
the README's training/evaluation dataset list does not by itself establish
checkpoint terms or create a prohibition. Separate redistribution would need
its own rights review.

The [local checkpoint](../../output/consonance-ace-trial-2026-10-21/source/ACE/checkpoints/conformer_decomposed_smooth.ckpt)
is 55 MiB; its observed SHA-256 is
`6ab1a314366fefb3d09e351ae7cb7f826a9e0718e94e7ff164df844ba7bcd954`.
No publisher checksum or separate checkpoint license was found at the reviewed
commit. Preserve the upstream MIT notice and cite the
[ISMIR 2025 paper](https://arxiv.org/abs/2509.01588).

The upstream [`requirements.txt`](https://github.com/andreamust/consonance-ACE/blob/d17633aea4e68e616e735d09df97b97ae3428e71/requirements.txt)
pins these direct dependencies. PyPI release metadata reports:

| Package | Version | Declared license |
| --- | --- | --- |
| [wandb](https://pypi.org/project/wandb/0.24.0/) | 0.24.0 | MIT; this release is marked yanked |
| [tqdm](https://pypi.org/project/tqdm/4.67.1/) | 4.67.1 | MPL-2.0 AND MIT |
| [torchaudio](https://pypi.org/project/torchaudio/2.6.0/) | 2.6.0 | BSD |
| [torch](https://pypi.org/project/torch/2.6.0/) | 2.6.0 | BSD-3-Clause |
| [harte-library](https://pypi.org/project/harte-library/0.4.5/) | 0.4.5 | MIT |
| [mir-eval](https://pypi.org/project/mir-eval/0.8.2/) | 0.8.2 | MIT |
| [jams](https://pypi.org/project/jams/0.3.5/) | 0.3.5 | ISC |
| [librosa](https://pypi.org/project/librosa/0.11.0/) | 0.11.0 | ISC |
| [gin-config](https://pypi.org/project/gin-config/0.5.0/) | 0.5.0 | Apache-2.0 |
| [lightning](https://pypi.org/project/lightning/2.5.1/) | 2.5.1 | Apache-2.0 |
| [pumpp](https://pypi.org/project/pumpp/0.6.0/) | 0.6.0 | ISC |
| [scikit-learn](https://pypi.org/project/scikit-learn/1.6.1/) | 1.6.1 | BSD-3-Clause |
| [beat-this](https://pypi.org/project/beat-this/) | 0.1 | Current public releases declare MIT; PyPI currently lists 1.0 and 1.1, not 0.1 |

These are top-level metadata only, not a resolved transitive or native-library
bill of materials. The `wandb==0.24.0` pin is training-oriented and yanked;
the `beat-this==0.1` pin does not match a version currently listed on public
PyPI. Both are avoidable for default chord inference, but a literal install of
the full requirements file may need adjustment.

The trial's inference closure also resolved `music21==10.5.0` and
`lark==1.3.1` through `harte-library==0.4.5`, which lists both as dependencies.
PyPI declares music21 BSD-3-Clause and Lark MIT; preserve those notices if
redistributing the runtime. music21's code license is separate from the
encoded-score corpus it bundles, whose entries have their own rights terms.
This inference path uses Harte chord parsing, not the score corpus, so those
corpus terms do not establish a restriction on processing the pilot audio. If
shipping the full music21 package, review its corpus contents or use the
project's no-corpus distribution. [music21 10.5.0 metadata](https://pypi.org/project/music21/10.5.0/),
[music21 license and corpus note](https://github.com/cuthbertLab/music21/blob/v10.5.0/README.md),
[Lark 1.3.1 metadata](https://pypi.org/project/lark/1.3.1/),
[Lark license](https://github.com/lark-parser/lark/blob/1.3.1/LICENSE), and
[Harte Library 0.4.5 dependencies](https://pypi.org/project/harte-library/0.4.5/).

Inference reads a local audio path, processes 20-second chunks, and writes a
local `.lab` file. The reviewed inference module does not import W&B or send
audio over the network. The training script does create a W&B logger; do not
invoke it for this workflow. `--beat-sync` is off by default, but enabling it
uses Beat This!, whose official README says inference downloads its model
checkpoint automatically. Keep it off for offline inference.

There is one concrete checkpoint-loading risk. ACE calls
`ConformerDecomposedModel.load_from_checkpoint`; in Lightning 2.5.1 its loader
passes to Fabric's `_load`, whose default is `weights_only=False`. PyTorch
documents untrusted checkpoint loading as unsafe because deserialization uses
pickle. Only load the file from the pinned official repository, verify and
record its hash, and do not expose arbitrary checkpoint paths to users. The
reviewed local copy matches the upstream commit above; the hash is an observed
local digest, not an upstream-published checksum.

For this pilot, the [trial runner](../../output/consonance-ace-trial-2026-10-21/run_trial.py)
replaces the upstream loader with `torch.load(..., weights_only=True)`, checks
the pinned checkpoint hash, and requires zero missing or unexpected model
state keys before inference.

The inference code chooses CUDA when `torch.cuda.is_available()` and otherwise
uses CPU. It does not check for Apple MPS, so Apple Silicon runs on CPU unless
device selection is changed and validated. CPU is the out-of-box fallback;
CUDA requires matching PyTorch 2.6.0 and torchaudio 2.6.0 builds. The README
specifies Python 3.11. The full CPU trial succeeded with Python 3.12.10,
PyTorch 2.14.1, torchaudio 2.11.0, and librosa 1.0.0; those differ from the
upstream Python 3.11, PyTorch/torchaudio 2.6.0, and librosa 0.11.0 pins. It
therefore verifies CPU execution on the recorded trial stack, not the declared
upstream stack. Production adoption depends on overall benefit, runtime
suitability, and acceptable licensing evidence. The 60% threshold applies to
the no-training decision; a result below 60% is not an automatic rejection of
adoption. This review does not certify dataset ownership, training-data rights,
the full dependency tree, or redistribution terms for a commercial release.

## Primary sources

- Upstream [README](https://github.com/andreamust/consonance-ACE/blob/d17633aea4e68e616e735d09df97b97ae3428e71/README.md), [MIT license](https://github.com/andreamust/consonance-ACE/blob/d17633aea4e68e616e735d09df97b97ae3428e71/LICENSE), [package metadata](https://github.com/andreamust/consonance-ACE/blob/d17633aea4e68e616e735d09df97b97ae3428e71/pyproject.toml), and [inference source](https://github.com/andreamust/consonance-ACE/blob/d17633aea4e68e616e735d09df97b97ae3428e71/ACE/inference.py).
- Lightning 2.5.1 [`load_from_checkpoint` path](https://github.com/Lightning-AI/pytorch-lightning/blob/2.5.1/src/lightning/pytorch/core/saving.py) and [Fabric loader default](https://github.com/Lightning-AI/pytorch-lightning/blob/2.5.1/src/lightning/fabric/utilities/cloud_io.py); PyTorch [serialization security notes](https://docs.pytorch.org/docs/2.6/notes/serialization.html).
- Beat This! [official README](https://github.com/CPJKU/beat_this) and [MIT license](https://github.com/CPJKU/beat_this/blob/main/LICENSE).
