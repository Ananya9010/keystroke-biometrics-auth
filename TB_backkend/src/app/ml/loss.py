import torch
import torch.nn as nn
import torch.nn.functional as F

class ContrastiveLoss(nn.Module):
    def __init__(self, margin=1.0):
        super().__init__()
        self.margin = margin

    def forward(self, z1, z2, label):
        dist = F.pairwise_distance(z1, z2)

        positive = label * dist.pow(2)
        negative = (1 - label) * torch.clamp(self.margin - dist, min=0).pow(2)

        return (positive + negative).mean()