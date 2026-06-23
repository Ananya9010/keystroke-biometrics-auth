import torch

from src.app.ml.siamese import SiameseNetwork
from src.app.feature_extraction import extract_features


MODEL_PATH = "siamese_model.pth"

device = torch.device(
    "cuda" if torch.cuda.is_available()
    else "cpu"
)

model = SiameseNetwork()

model.load_state_dict(
    torch.load(
        MODEL_PATH,
        map_location=device
    )
)

model.to(device)
model.eval()


def get_embedding(events):

    features = extract_features(events)

    x = torch.tensor(
        features,
        dtype=torch.float32
    ).unsqueeze(0)

    x = x.to(device)

    with torch.no_grad():
        embedding = model.encoder(x)

    return embedding.cpu()


def compare_samples(
    enrolled_events,
    test_events
):

    emb1 = get_embedding(
        enrolled_events
    )

    emb2 = get_embedding(
        test_events
    )

    distance = torch.norm(
        emb1 - emb2,
        p=2
    )

    return distance.item()

if __name__ == "__main__":

    sample = [
        {"key": "a", "type": "down", "time": 1000},
        {"key": "a", "type": "up", "time": 1080}
    ]

    print(
        get_embedding(sample)
    )