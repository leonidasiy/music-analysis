# EfficientAT inference subset

Retained from Florian Schmid’s [EfficientAT](https://github.com/fschmid56/EfficientAT)
for Sonic Microscopy’s `mn40_as_ext` inference. Upstream publishes the code and
pretrained model releases; training, profiling, examples and unused architectures
are omitted here. See the [MIT license](LICENSE), copyright © 2022 Florian Schmid,
and the project’s [model provenance and license review](../docs/commercial_licenses.md).

Retained files:

- [`models/mn/`](models/mn): MobileNet model, blocks, attention pooling and utilities.
- [`models/preprocess.py`](models/preprocess.py): audio preprocessing.
- [`helpers/utils.py`](helpers/utils.py): inference utilities.
- [`metadata/class_labels_indices.csv`](metadata/class_labels_indices.csv): AudioSet labels.

Paper: [Efficient Large-Scale Audio Tagging Via Transformer-To-CNN Knowledge
Distillation](https://arxiv.org/pdf/2211.04772.pdf), ICASSP 2023.
Upstream also describes [Dynamic Convolutional Neural Networks as Efficient
Pre-trained Audio Models](https://arxiv.org/pdf/2310.15648.pdf); that architecture
is not included in this subset.

Upstream credits [PaSST](https://github.com/kkoutini/PaSST),
[PANNs](https://github.com/qiuqiangkong/audioset_tagging_cnn) and
[torchvision MobileNetV3](https://pytorch.org/vision/stable/models/mobilenetv3.html)
as implementation inspirations. Preserve the supplied license with redistributed code.
