def get_cold_user_candidates(
    generator,
    category=None,
    k=20
):

    # Category-aware popularity fallback
    return generator.popularity_candidates(
        category=category,
        k=k
    )


def get_cold_item_candidates(
    generator,
    item_id,
    k=20
):

    # Content-based similarity does not require
    # interaction history for the seed product.
    return generator.content_candidates(
        item_id,
        k=k
    )
  
