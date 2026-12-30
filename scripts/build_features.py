from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.data_loader import load_data
from core.feature_store import build_feature_store

ARTIFACTS = ROOT / "artifacts"
ARTIFACTS.mkdir(exist_ok=True)

events, items = load_data()

users, item_features, pairs = build_feature_store(
    events,
    items
)

users.to_parquet(
    ARTIFACTS / "fs_users.parquet",
    index=False
)

item_features.to_parquet(
    ARTIFACTS / "fs_items.parquet",
    index=False
)

pairs.to_parquet(
    ARTIFACTS / "fs_user_item.parquet",
    index=False
)

print("Feature store created successfully.")

print("Users:", len(users))
print("Items:", len(item_features))
print("User-item pairs:", len(pairs))
