from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

EVENTS_PATH = DATA_DIR / "events.csv"
ITEMS_PATH = DATA_DIR / "items.csv"


def load_data():

    events = pd.read_csv(
        EVENTS_PATH,
        dtype={
            "user_id": str,
            "item_id": str
        }
    )

    items = pd.read_csv(
        ITEMS_PATH,
        dtype={"item_id": str}
    )

    required_events = {
        "user_id", "item_id", "event", "ts"
    }

    required_items = {
        "item_id", "title", "category",
        "brand", "price", "desc_text", "tags"
    }

    if not required_events.issubset(events.columns):
        raise ValueError("Missing columns in events.csv")

    if not required_items.issubset(items.columns):
        raise ValueError("Missing columns in items.csv")

    if items["item_id"].duplicated().any():
        raise ValueError("Duplicate item IDs found")

    events["ts"] = pd.to_datetime(
        events["ts"],
        errors="coerce"
    )

    if events["ts"].isna().any():
        raise ValueError("Invalid timestamps found")

    if not events["event"].isin(
        ["view", "cart", "purchase"]
    ).all():
        raise ValueError("Invalid event type found")

    if items["price"].isna().any() or (items["price"] < 0).any():
        raise ValueError("Invalid product prices found")

    unknown_ids = (
        set(events["item_id"]) -
        set(items["item_id"])
    )

    if unknown_ids:
        raise ValueError(
            f"Events contain unknown item IDs: {unknown_ids}"
        )

    return events, items
  
