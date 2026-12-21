import numpy as np
import pytest

from randy import sim


@pytest.mark.parametrize("n, published", [(100, 5700), (300, 1330)])
def test_matches_caroline(n, published):
    """Her blog post: ~5,700 visits for a herd of 100, ~1,330 for a herd of 300."""
    assert sim.expected_visits(n, 100, 0.091) == pytest.approx(published, rel=0.01)
    df = sim.run_simulations(n, 100, 500, 0.091, seed=1)
    assert df.groupby("Simulation")["Mating Count"].sum().mean() == pytest.approx(published, rel=0.03)


@pytest.mark.parametrize("n, target", [(50, 100), (100, 100), (300, 100), (1, 1), (400, 1)])
def test_the_books_balance(n, target):
    rng = np.random.default_rng(2)
    for _ in range(20):
        night = sim.simulate_matings(n, target, 0.091, rng)
        pregnant = night["conceived_at"] > 0
        assert pregnant.sum() == min(n, target)
        assert (night["before"] + night["after"]).sum() == night["total"]
        assert night["conceived_at"].max() == night["total"]  # he stops the moment he's done
        assert not night["after"][~pregnant].any()
        assert (night["before"][pregnant] >= 1).all()


def test_matches_the_obvious_slow_version():
    """Against a plain loop that nobody could get wrong."""
    rng = np.random.default_rng(3)

    def slow(n, target, p):
        pregnant, after, total = set(), 0, 0
        while len(pregnant) < target:
            sow = int(rng.integers(n))
            total += 1
            if sow in pregnant:
                after += 1
            elif rng.random() < p:
                pregnant.add(sow)
        return total, after

    a = np.array([slow(20, 15, 0.2) for _ in range(4000)])
    nights = [sim.simulate_matings(20, 15, 0.2, rng) for _ in range(4000)]
    b = np.array([(x["total"], x["after"].sum()) for x in nights])
    assert b.mean(axis=0) == pytest.approx(a.mean(axis=0), rel=0.04)
    assert b.std(axis=0) == pytest.approx(a.std(axis=0), rel=0.08)


def test_policies():
    assert sim.expected_visits(100, 100, 0.091, sim.CLIPBOARD) == pytest.approx(100 / 0.091)
    signs = sim.expected_visits(100, 100, 0.091, sim.SIGNS)
    assert 100 / 0.091 < signs < sim.expected_visits(100, 100, 0.091)
    # The queue is lovely. The queue barely helps.
    queue = sim.simulate_queue(100, 100, 0.091, 2000, seed=4)
    assert 0.9 < queue / sim.expected_visits(100, 100, 0.091) < 1


def test_effort_per_pregnancy_adds_up():
    each = sim.expected_visits_per_pregnancy(100, 100, 0.091)
    assert each.sum() == pytest.approx(sim.expected_visits(100, 100, 0.091))
    assert each[-1] == pytest.approx(100 / 0.091)


def test_file_on_the_last_female():
    night = sim.simulate_matings(100, 100, 0.091, np.random.default_rng(5))
    last = int(night["conceived_at"].argmax())
    record = sim.file_on(last, night)
    assert record["last"] and record["place"] == 100 and record["after"] == 0
