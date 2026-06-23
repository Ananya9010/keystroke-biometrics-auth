import torch.nn as nn
from .encoder import Encoder

class SiameseNetwork(nn.Module):
    def __init__(self):
        super().__init__()
        self.encoder = Encoder()

    def forward(self, x1, x2):
        return self.encoder(x1), self.encoder(x2)