import torch
import json
import torch.nn as nn
import torch.optim as optim
import random

from sqlalchemy.orm import Session

from src.app.models import TypingSample, User
from src.app.database import SessionLocal

from src.app.ml.siamese import SiameseNetwork
from src.app.ml.loss import ContrastiveLoss
from src.app.feature_extraction import extract_features


# -----------------------------
# CONFIG
# -----------------------------
INPUT_DIM = 15
BATCH_SIZE = 32
EPOCHS = 20
MARGIN = 1.0
LR = 0.001

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


# -----------------------------
# LOAD DATA FROM DB
# -----------------------------
def load_samples():
    db: Session = SessionLocal()

    samples = db.query(TypingSample).all()

    data = []

    for s in samples:

        try:
            events = json.loads(s.sample_json)

            # Case 1:
            # [
            #   {"key":"a","type":"down","time":...},
            #   {"key":"a","type":"up","time":...}
            # ]
            if (
                isinstance(events, list)
                and len(events) > 0
                and isinstance(events[0], dict)
            ):

                features = extract_features(events)

                data.append({
                    "user_id": s.user_id,
                    "features": torch.tensor(
                        features,
                        dtype=torch.float32
                    )
                })

            # Case 2:
            # [
            #   [ {...}, {...} ],
            #   [ {...}, {...} ],
            #   ...
            # ]
            elif (
                isinstance(events, list)
                and len(events) > 0
                and isinstance(events[0], list)
            ):

                for sample_events in events:

                    features = extract_features(
                        sample_events
                    )

                    data.append({
                        "user_id": s.user_id,
                        "features": torch.tensor(
                            features,
                            dtype=torch.float32
                        )
                    })

            else:
                print(
                    f"Skipping sample {s.id}: "
                    f"Unknown format"
                )

        except Exception as e:
            print(
                f"Skipping sample {s.id}: {e}"
            )

    print(f"Total samples: {len(data)}")

    users = {}

    for item in data:
        users.setdefault(
            item["user_id"],
            0
        )
        users[item["user_id"]] += 1

    print(
        "Samples per user:",
        users
    )

    db.close()

    return data


# -----------------------------
# BUILD SIAMESE PAIRS
# -----------------------------
def create_pairs(data):
    pairs = []

    user_map = {}

    for d in data:
        user_map.setdefault(d["user_id"], []).append(d["features"])

    users = list(user_map.keys())

    for user in users:
        same_user_samples = user_map[user]

        # POSITIVE PAIRS
        for i in range(len(same_user_samples) - 1):
            x1 = same_user_samples[i]
            x2 = same_user_samples[i + 1]
            pairs.append((x1, x2, 1))

        # NEGATIVE PAIRS
        other_users = [u for u in users if u != user]

        for i in range(len(same_user_samples)):
            neg_user = random.choice(other_users)
            neg_sample = random.choice(user_map[neg_user])

            pairs.append((same_user_samples[i], neg_sample, 0))

    random.shuffle(pairs)
    return pairs


# -----------------------------
# TRAIN LOOP
# -----------------------------
def train():
    print("Loading data...")
    data = load_samples()
    pairs = create_pairs(data)

    print(f"Total pairs: {len(pairs)}")

    model = SiameseNetwork().to(device)
    criterion = ContrastiveLoss(margin=MARGIN)
    optimizer = optim.Adam(model.parameters(), lr=LR)

    model.train()

    for epoch in range(EPOCHS):
        total_loss = 0

        for x1, x2, label in pairs:
            x1 = x1.to(device).unsqueeze(0)
            x2 = x2.to(device).unsqueeze(0)
            label = torch.tensor([label], dtype=torch.float32).to(device)

            optimizer.zero_grad()

            z1, z2 = model(x1, x2)

            loss = criterion(z1, z2, label)
            loss.backward()
            optimizer.step()

            total_loss += loss.item()

        print(f"Epoch [{epoch+1}/{EPOCHS}] Loss: {total_loss:.4f}")

    # SAVE MODEL
    torch.save(model.state_dict(), "siamese_model.pth")
    print("Model saved as siamese_model.pth")


# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    train()