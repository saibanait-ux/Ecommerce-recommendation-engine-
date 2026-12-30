from collections import defaultdict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd


class CandidateGenerator:

    def __init__(self, events, items):

        self.events = events.copy()
        self.items = items.copy()

        self.item_ids = self.items["item_id"].tolist()

        self.content = (
            self.items["title"].fillna("") + " " +
            self.items["category"].fillna("") + " " +
            self.items["brand"].fillna("") + " " +
            self.items["desc_text"].fillna("") + " " +
            self.items["tags"].fillna("")
        )

        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            min_df=1
        )

        self.vectors = self.vectorizer.fit_transform(
            self.content
        )

        self.similarity = cosine_similarity(
            self.vectors
        )

        self.id_to_index = {
            item_id: i
            for i, item_id in enumerate(self.item_ids)
        }

        self.user_items = (
            self.events.groupby("user_id")["item_id"]
            .apply(set).to_dict()
        )

        self.cooccurrence = defaultdict(
            lambda: defaultdict(int)
        )

        for user_items in self.user_items.values():

            for item_a in user_items:
                for item_b in user_items:

                    if item_a != item_b:
                        self.cooccurrence[item_a][item_b] += 1

        self.popularity = (
            self.events.groupby("item_id")
            .size().to_dict()
        )

    def content_candidates(self, seed_item, k=30):

        if seed_item not in self.id_to_index:
            return {}

        index = self.id_to_index[seed_item]

        scores = self.similarity[index]

        results = {}

        for i in scores.argsort()[::-1]:

            item_id = self.item_ids[i]

            if item_id == seed_item:
                continue

            results[item_id] = float(scores[i])

            if len(results) >= k:
                break

        return results

    def collaborative_candidates(self, user_id, seed_item=None, k=30):

        results = defaultdict(float)

        if seed_item and seed_item in self.cooccurrence:

            for item_id, score in (
                self.cooccurrence[seed_item].items()
            ):
                results[item_id] += score

        for item_id in self.user_items.get(user_id, set()):

            for candidate, score in (
                self.cooccurrence[item_id].items()
            ):
                results[candidate] += score

        return dict(
            sorted(
                results.items(),
                key=lambda x: x[1],
                reverse=True
            )[:k]
        )

    def popularity_candidates(self, category=None, k=30):

        data = self.items.copy()

        data["popularity"] = (
            data["item_id"]
            .map(self.popularity)
            .fillna(0)
        )

        if category:

            filtered = data[
                data["category"] == category
            ]

            if not filtered.empty:
                data = filtered

        data = data.sort_values(
            "popularity",
            ascending=False
        )

        return dict(
            zip(
                data["item_id"].head(k),
                data["popularity"].head(k)
            )
        )
      
