"""ResNet-18 and MobileNetV2 in two forms: CIFAR-style (32x32, from scratch) and ImageNet-style (224x224)."""
from __future__ import annotations

import torch.nn as nn
import torchvision

MODELS = ("resnet18", "mobilenetv2")


def build(name: str, num_classes: int, small_input: bool, pretrained: bool = False) -> nn.Module:
    """small_input=True adapts the stem for 32x32 images (CIFAR); otherwise the standard 224x224 net."""
    if name == "resnet18":
        w = torchvision.models.ResNet18_Weights.IMAGENET1K_V1 if pretrained else None
        m = torchvision.models.resnet18(weights=w)
        if small_input:  # 3x3 stride-1 stem, no max-pool (He et al., CIFAR variant of the stem)
            m.conv1 = nn.Conv2d(3, 64, 3, 1, 1, bias=False)
            m.maxpool = nn.Identity()
        m.fc = nn.Linear(m.fc.in_features, num_classes)
    elif name == "mobilenetv2":
        w = torchvision.models.MobileNet_V2_Weights.IMAGENET1K_V1 if pretrained else None
        m = torchvision.models.mobilenet_v2(weights=w)
        if small_input:  # total stride 32 -> 8 so the final feature map is 4x4 for 32x32 inputs
            m.features[0][0].stride = (1, 1)
            m.features[2].conv[1][0].stride = (1, 1)
        m.classifier[1] = nn.Linear(m.classifier[1].in_features, num_classes)
    else:
        raise ValueError(f"unknown model {name!r}")
    return m


def classifier_layer(model: nn.Module) -> nn.Module:
    """The final Linear layer (never pruned: its outputs are the classes)."""
    return model.fc if hasattr(model, "fc") else model.classifier[1]
