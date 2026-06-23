import numpy as np

def build_user_template(vectors):

    vectors = np.array(vectors)

    template = np.mean(
        vectors,
        axis=0
    )

    return template.tolist()