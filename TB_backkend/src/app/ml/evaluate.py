import torch
import torch.nn.functional as F

from src.app.ml.siamese import SiameseNetwork
from src.app.ml.train import create_pairs, load_samples

device = torch.device(
    "cuda" if torch.cuda.is_available()
    else "cpu"
)

model = SiameseNetwork().to(device)

model.load_state_dict(
    torch.load(
        "siamese_model.pth",
        map_location=device
    )
)

model.eval()

data = load_samples()

pairs = create_pairs(data)

correct = 0
total = 0

threshold = 0.5

with torch.no_grad():

    for x1, x2, label in pairs:

        x1 = x1.unsqueeze(0).to(device)
        x2 = x2.unsqueeze(0).to(device)

        emb1, emb2 = model(x1, x2)

        distance = F.pairwise_distance(
            emb1,
            emb2
        )

        prediction = (
            1 if distance.item() < threshold
            else 0
        )

        if prediction == label:
            correct += 1

        total += 1

accuracy = correct / total

print(f"Accuracy: {accuracy*100:.2f}%")