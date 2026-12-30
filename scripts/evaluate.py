from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.data_loader import load_data
from core.recommender import RecommendationEngine

events, items = load_data()

events = events.sort_values("ts")

# Use a chronological split.
# Final 20% of unique timestamps form the test period.
timestamps = np.sort(events["ts"].unique())

if len(timestamps) < 3:
    raise ValueError("Not enough timestamps for evaluation")

split_index = max(
    1,
    int(len(timestamps) * 0.8)
)

split_index = min(
    split_index,
    len(timestamps) - 1
)

cutoff = timestamps[split_index]

train = events[
    events["ts"] < cutoff
].copy()

test = events[
    events["ts"] >= cutoff
].copy()

if train.empty or test.empty:
    raise ValueError("Training or test period is empty")

# Build engine using training data only.
engine = RecommendationEngine(
    train,
    items
)

ground_truth = (
    test[
        test["event"].isin(["cart", "purchase"])
    ]
    .groupby("user_id")["item_id"]
    .apply(set)
    .to_dict()
)


def recall_at_k(predictions, truth, k):

    if not truth:
        return 0.0

    hits = len(
        set(predictions[:k]) & truth
    )

    return hits / len(truth)


def ndcg_at_k(predictions, truth, k):

    if not truth:
        return 0.0

    dcg = sum(
        1 / np.log2(rank + 2)
        for rank, item_id in enumerate(predictions[:k])
        if item_id in truth
    )

    ideal_hits = min(len(truth), k)

    idcg = sum(
        1 / np.log2(rank + 2)
        for rank in range(ideal_hits)
    )

    return dcg / idcg if idcg else 0.0


recall_values = []
ndcg_values = []
covered_users = 0
eligible_users = 0

for user_id, truth in ground_truth.items():

    if not truth:
        continue

    eligible_users += 1

    recommendations = engine.recommend(
        user_id=user_id,
        k=10
    )

    prediction_ids = [
        x["item_id"]
        for x in recommendations
    ]

    if prediction_ids:
        covered_users += 1

    recall_values.append(
        recall_at_k(
            prediction_ids,
            truth,
            10
        )
    )

    ndcg_values.append(
        ndcg_at_k(
            prediction_ids,
            truth,
            10
        )
    )


print("Evaluation results")
print("------------------")

print(
    "Recall@10:",
    round(np.mean(recall_values), 4)
    if recall_values else 0
)

print(
    "NDCG@10:",
    round(np.mean(ndcg_values), 4)
    if ndcg_values else 0
)

print(
    "Candidate coverage:",
    round(
        covered_users / eligible_users,
        4
    ) if eligible_users else 0
)

print("Eligible test users:", eligible_users)
