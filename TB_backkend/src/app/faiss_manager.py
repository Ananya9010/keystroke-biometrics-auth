import faiss
import numpy as np

index = faiss.IndexFlatL2(64)

user_ids = []

def add_user_vector(
    user_id,
    vector
):

    vector = np.array(
        [vector],
        dtype="float32"
    )

    index.add(vector)

    user_ids.append(user_id)
    print("Added User:", user_id)
    print("Total Users:", len(user_ids))


def search_user(vector):

    vector = np.array(
        [vector],
        dtype="float32"
    )

    

    distances, indices = index.search(
        vector,
        1
    )

    print("User IDs:", user_ids)
    print("Index Total:", index.ntotal)
    print("Indices:", indices)
    print("Distances:", distances)

    matched_user = user_ids[
        indices[0][0]
    ]

    return {
        "user_id": matched_user,
        "distance": float(
            distances[0][0]
        )
    }


def load_existing_template(
    user_id,
    vector
):

    vector = np.array(
        [vector],
        dtype="float32"
    )

    index.add(vector)
    user_ids.append(user_id)


def search_user(vector):

    print("Incoming vector length:", len(vector))
    print("FAISS index size:", index.ntotal)
    print("Stored user IDs:", user_ids)

    # No vectors stored
    if index.ntotal == 0:
        print("No users in FAISS index!")
        return None

    vector = np.array(
        [vector],
        dtype="float32"
    )

    print("Search vector shape:", vector.shape)

    distances, indices = index.search(
        vector,
        1
    )

    print("Distances:", distances)
    print("Indices:", indices)

    # No match found
    if indices[0][0] == -1:
        print("No match found")
        return None

    matched_user = user_ids[
        indices[0][0]
    ]

    return {
        "user_id": matched_user,
        "distance": float(
            distances[0][0]
        )
    }