from core.candidate_generation import CandidateGenerator
from core.ranking import hybrid_rank
from core.cold_start import (
    get_cold_user_candidates,
    get_cold_item_candidates
)
from core.mmr import mmr_rerank


class RecommendationEngine:

    def __init__(self, events, items):

        self.events = events
        self.items = items

        self.generator = CandidateGenerator(
            events,
            items
        )

        self.user_seen = (
            events.groupby("user_id")["item_id"]
            .apply(set).to_dict()
        )

    def recommend(
        self,
        user_id,
        recent_item=None,
        category=None,
        k=10,
        explore=False
    ):

        seen = self.user_seen.get(
            user_id,
            set()
        )

        # Candidate generation
        collaborative = (
            self.generator.collaborative_candidates(
                user_id,
                seed_item=recent_item
            )
        )

        content = {}

        if recent_item:
            content = (
                self.generator.content_candidates(
                    recent_item
                )
            )

        popularity = (
            self.generator.popularity_candidates(
                category=category
            )
        )

        # Cold user fallback
        if user_id not in self.user_seen:

            popularity = get_cold_user_candidates(
                self.generator,
                category=category
            )

        # Cold item content fallback
        if recent_item and recent_item not in self.generator.id_to_index:

            content = {}

        # Hybrid ranking
        ranked = hybrid_rank(
            collaborative,
            content,
            popularity
        )

        # Remove already interacted products
        ranked = [
            (item_id, score)
            for item_id, score in ranked
            if item_id not in seen
        ]

        # Controlled exploration:
        # add a small random sample of unseen catalogue products.
        if explore:

            import random

            available = [
                item_id
                for item_id in self.generator.item_ids
                if item_id not in seen
                and item_id not in {
                    x[0] for x in ranked
                }
            ]

            random.shuffle(available)

            for item_id in available[:2]:
                ranked.append((item_id, 0.01))

        # MMR diversity
        recommendations = mmr_rerank(
            ranked,
            self.items,
            k=k,
            lambda_value=0.7
        )

        lookup = self.items.set_index("item_id")

        output = []

        for item_id in recommendations:

            product = lookup.loc[item_id]

            output.append({
                "item_id": item_id,
                "title": product["title"],
                "category": product["category"],
                "brand": product["brand"],
                "price": float(product["price"])
            })

        return output
        
