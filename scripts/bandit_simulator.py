import numpy as np


def simulate_bandit(
    epsilon=0.1,
    rounds=10000,
    seed=42
):

    rng = np.random.default_rng(seed)

    # Simulated true click probabilities.
    true_ctr = np.array([
        0.08,
        0.14,
        0.10,
        0.18
    ])

    product_count = len(true_ctr)

    impressions = np.zeros(product_count)
    clicks = np.zeros(product_count)

    total_clicks = 0

    for _ in range(rounds):

        if rng.random() < epsilon:

            # Exploration
            chosen = rng.integers(product_count)

        else:

            # Exploitation
            estimated_ctr = (
                clicks + 1
            ) / (
                impressions + 2
            )

            chosen = int(
                np.argmax(estimated_ctr)
            )

        reward = rng.binomial(
            1,
            true_ctr[chosen]
        )

        impressions[chosen] += 1
        clicks[chosen] += reward
        total_clicks += reward

    return {
        "epsilon": epsilon,
        "clicks": int(total_clicks),
        "impressions": rounds,
        "simulated_ctr": total_clicks / rounds,
        "product_impressions": impressions.tolist()
    }


if __name__ == "__main__":

    greedy = simulate_bandit(
        epsilon=0.0
    )

    epsilon_greedy = simulate_bandit(
        epsilon=0.1
    )

    print("Greedy:", greedy)
    print("Epsilon-greedy:", epsilon_greedy)
  
