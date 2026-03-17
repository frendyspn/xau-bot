import random


def monte_carlo(trades, runs=500):

    results = []

    for _ in range(runs):

        shuffled = trades.copy()
        random.shuffle(shuffled)

        equity = 0

        for t in shuffled:
            equity += t["profit"]

        results.append(equity)

    return results