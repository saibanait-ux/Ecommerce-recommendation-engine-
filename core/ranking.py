import numpy as np


def normalize_scores(scores):

    if not scores:
        return {}

    values = np.array(
        list(scores.values()),
        dtype=float
    )

    low = values.min()
    high = values.max()

    if high == low:
        return {
            key: 1.0
            for key in scores
        }

    return {
        key: float((value - low) / (high - low))
        for key, value in scores.items()
    }


def hybrid_rank(
    collaborative,
    content,
    popularity,
    alpha=0.40,
    beta=0.40,
    gamma=0.20
):

    collaborative = normalize_scores(collaborative)
    content = normalize_scores(content)
    popularity = normalize_scores(popularity)

    all_items = (
        set(collaborative) |
        set(content) |
        set(popularity)
    )

    ranked = []

    for item_id in all_items:

        score = (
            alpha * collaborative.get(item_id, 0) +
            beta * content.get(item_id, 0) +
            gamma * popularity.get(item_id, 0)
        )

        ranked.append((item_id, score))

    return sorted(
        ranked,
        key=lambda x: x[1],
        reverse=True
    )
  
