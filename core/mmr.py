import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def mmr_rerank(
    ranked,
    items,
    k=10,
    lambda_value=0.7
):

    if not 0 <= lambda_value <= 1:
        raise ValueError("lambda_value must be between 0 and 1")

    if not ranked:
        return []

    item_lookup = (
        items.drop_duplicates("item_id")
        .set_index("item_id")
    )

    candidates = [
        (item_id, score)
        for item_id, score in ranked
        if item_id in item_lookup.index
    ]

    if not candidates:
        return []

    ids = [x[0] for x in candidates]
    scores = np.array([x[1] for x in candidates])

    if scores.max() > scores.min():

        relevance = (
            (scores - scores.min()) /
            (scores.max() - scores.min())
        )

    else:
        relevance = np.ones(len(scores))

    data = item_lookup.loc[ids].reset_index()

    text = (
        data["title"].fillna("") + " " +
        data["category"].fillna("") + " " +
        data["brand"].fillna("") + " " +
        data["desc_text"].fillna("") + " " +
        data["tags"].fillna("")
    )

    vectors = TfidfVectorizer(
        stop_words="english",
        min_df=1
    ).fit_transform(text)

    similarity = cosine_similarity(vectors)

    selected = []
    remaining = list(range(len(ids)))

    while remaining and len(selected) < k:

        best_index = None
        best_score = -float("inf")

        for index in remaining:

            redundancy = 0

            if selected:

                redundancy = max(
                    similarity[index][chosen]
                    for chosen in selected
                )

            mmr_score = (
                lambda_value * relevance[index] -
                (1 - lambda_value) * redundancy
            )

            if mmr_score > best_score:
                best_score = mmr_score
                best_index = index

        selected.append(best_index)
        remaining.remove(best_index)

    return [
        ids[index]
        for index in selected
    ]
  
