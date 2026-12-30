import pandas as pd

EVENT_WEIGHTS = {
    "view": 1,
    "cart": 3,
    "purchase": 5
}


def build_feature_store(events, items):

    events = events.copy()
    items = items.copy()

    events["score"] = events["event"].map(
        EVENT_WEIGHTS
    )

    reference_time = events["ts"].max()

    # User features
    users = events.groupby("user_id").agg(
        u_events=("event", "count"),
        u_score=("score", "sum"),
        u_last_ts=("ts", "max")
    ).reset_index()

    users["u_recency_days"] = (
        reference_time - users["u_last_ts"]
    ).dt.total_seconds() / 86400

    users["u_recency_days"] = (
        users["u_recency_days"].clip(lower=0)
    )

    # Item features
    item_features = events.groupby("item_id").agg(
        i_events=("event", "count"),
        i_score=("score", "sum"),
        view_count=("event", lambda x: (x == "view").sum()),
        cart_count=("event", lambda x: (x == "cart").sum()),
        purchase_count=(
            "event",
            lambda x: (x == "purchase").sum()
        )
    ).reset_index()

    item_features["conversion_rate"] = (
        item_features["purchase_count"] /
        item_features["view_count"].clip(lower=1)
    )

    item_features = items.merge(
        item_features,
        on="item_id",
        how="left"
    )

    numeric_columns = [
        "i_events", "i_score", "view_count",
        "cart_count", "purchase_count",
        "conversion_rate"
    ]

    item_features[numeric_columns] = (
        item_features[numeric_columns].fillna(0)
    )

    # User-item features
    pairs = events.groupby(
        ["user_id", "item_id"]
    ).agg(
        interaction_count=("event", "count"),
        interaction_score=("score", "sum")
    ).reset_index()

    return users, item_features, pairs
  
