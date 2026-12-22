"""The maths. Deadly serious, unlike everything else in this repository.

One night: Randy picks a female uniformly at random, visits her, and with
probability `pregnancy_chance` she becomes pregnant if she wasn't already.
Repeat until `target_pregnancies` females are pregnant. Randy keeps no records.
"""

import numpy as np
import pandas as pd

# How Randy would choose the next female under each proposal. `weight` is how
# likely a pregnant female is to be picked, relative to one who is not.
CLIPBOARD, SIGNS, STATUS_QUO = 0.0, 0.5, 1.0


def expected_visits(n_females, target, chance, weight=STATUS_QUO):
    """Exact expected number of visits. With weight=1 this is the coupon collector."""
    pregnant = np.arange(min(target, n_females))
    available = n_females - pregnant
    return float(((available + weight * pregnant) / (chance * available)).sum())


def expected_visits_per_pregnancy(n_females, target, chance):
    """Expected visits needed for the 1st, 2nd, ... pregnancy."""
    pregnant = np.arange(min(target, n_females))
    return n_females / (chance * (n_females - pregnant))


def simulate_matings(n_females=100, target_pregnancies=100, pregnancy_chance=0.091, rng=None):
    """Simulate one night.

    Returns a dict:
    - total:    number of visits Randy made
    - before:   visits per female up to and including the one that took
    - after:    visits per female once she was already pregnant
    - conceived_at: visit number (from 1) at which each female conceived, 0 if never
    """
    rng = rng or np.random.default_rng()
    target = min(target_pregnancies, n_females)
    block = int(expected_visits(n_females, target, pregnancy_chance) * 1.3) + 200

    order = np.empty(0, dtype=np.int32)
    success = np.empty(0, dtype=bool)
    while True:
        order = np.concatenate([order, rng.integers(0, n_females, block, dtype=np.int32)])
        success = np.concatenate([success, rng.random(block) < pregnancy_chance])
        hits = np.flatnonzero(success)
        sows, first = np.unique(order[hits], return_index=True)
        if len(sows) >= target:
            break

    first_hit = hits[first]
    total = int(np.partition(first_hit, target - 1)[target - 1]) + 1
    in_time = first_hit < total
    conceived_at = np.zeros(n_females, dtype=np.int64)
    conceived_at[sows[in_time]] = first_hit[in_time] + 1

    order = order[:total]
    visit_number = np.arange(1, total + 1)
    already = (conceived_at[order] > 0) & (visit_number > conceived_at[order])
    return {
        "total": total,
        "before": np.bincount(order[~already], minlength=n_females),
        "after": np.bincount(order[already], minlength=n_females),
        "conceived_at": conceived_at,
    }


def run_simulations(n_females=100, target_pregnancies=100, simulations=100,
                    pregnancy_chance=0.091, seed=None):
    """Repeat the night many times. One row per female per simulation."""
    rng = np.random.default_rng(seed)
    nights = [simulate_matings(n_females, target_pregnancies, pregnancy_chance, rng)
              for _ in range(simulations)]
    before = np.concatenate([n["before"] for n in nights])
    after = np.concatenate([n["after"] for n in nights])
    return pd.DataFrame({
        "Population": n_females,
        "Simulation": np.repeat(np.arange(simulations), n_females),
        "Female": np.tile(np.arange(n_females), simulations),
        "Mating Count": before + after,
        "Shagged while Pregnant": after,
        "Shagged while not Pregnant": before,
    })


def simulate_queue(n_females=100, target_pregnancies=100, pregnancy_chance=0.091,
                   simulations=400, seed=None):
    """Mean visits if the females formed an orderly queue and Randy went along it, on repeat."""
    rng = np.random.default_rng(seed)
    target = min(target_pregnancies, n_females)
    rounds = rng.geometric(pregnancy_chance, (simulations, n_females))
    finish = (rounds - 1) * n_females + np.arange(1, n_females + 1)
    return float(np.partition(finish, target - 1, axis=1)[:, target - 1].mean())


def file_on(sow, night):
    """Everything the inquiry knows about one female's evening."""
    visits = night["before"] + night["after"]
    conceived = int(night["conceived_at"][sow])
    everyone = night["conceived_at"][night["conceived_at"] > 0]
    return {
        "visits": int(visits[sow]),
        "before": int(night["before"][sow]),
        "after": int(night["after"][sow]),
        "pregnant": conceived > 0,
        "place": int((everyone <= conceived).sum()) if conceived else None,
        "last": conceived == night["total"],
        "more_than": float((visits < visits[sow]).mean()),
    }
