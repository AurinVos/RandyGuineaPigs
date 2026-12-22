import numpy as np
import pytest

from randy import biology
from randy.biology import Biology


def test_heats_match_the_literature():
    bio = Biology(n_females=400, days=160, scent_days=0)
    who, start, stop = biology.heats(bio, np.random.default_rng(1))
    gaps = np.concatenate([np.diff(start[who == f]) for f in range(400)]) / 24
    assert gaps.mean() == pytest.approx(16, abs=0.15)
    assert (stop - start).mean() == pytest.approx(8.2, abs=0.15)
    assert ((stop - start) >= 1).all() and ((stop - start) <= 18).all()
    hour = start % 24
    assert ((hour >= 18) | (hour < 6)).mean() == pytest.approx(0.65, abs=0.02)
    # Nobody is in step: about 400 x 8.2 / 384 females are in heat at any time, including at the start.
    at = [((start <= t) & (stop > t)).sum() for t in np.linspace(48, 3800, 500)]
    assert np.mean(at) == pytest.approx(400 * 8.2 / 384, rel=0.06)


def test_male_scent_speeds_things_up():
    def per_day(scent):
        return len(biology.heats(Biology(n_females=400, days=160, scent_days=scent), np.random.default_rng(2))[0])
    assert per_day(2) / per_day(0) == pytest.approx(16 / 14, rel=0.03)


@pytest.mark.parametrize("bio", [Biology(), Biology(fatigue=1.0, nose=1.0), Biology(n_females=300, days=56),
                                 Biology(n_females=50, days=1), Biology(fatigue=3.0, conception=0.1)])
def test_nobody_breaks_the_rules(bio):
    for s in biology.many_stays(bio, 15, seed=3):
        who, start, stop = s["heats"]
        pregnant, used, free = set(), set(), 0.0
        for when, female, took, until in s["matings"]:
            assert 0 <= when < bio.days * 24
            assert when >= free and until - when >= bio.first_rest_hours - 1e-9  # he has had his rest
            assert female not in pregnant
            heat = [i for i in np.flatnonzero(who == female) if start[i] <= when < stop[i]]
            assert heat and heat[0] not in used  # she was in heat, and it's the first time in this heat
            used.add(heat[0])
            free = until
            if took:
                pregnant.add(female)
        assert len(s["conceptions"]) == len(s["pups"]) == len(pregnant)


def test_one_night_is_not_enough():
    tireless = Biology(fatigue=1.0, days=1)
    average = biology.litters_by_day(tireless, 400, seed=4)[-1]
    assert average < biology.one_night_ceiling(tireless) < 8


def test_stamina_is_the_bottleneck():
    def litters(**kw):
        return biology.litters_by_day(Biology(**kw), 60, seed=5)[-1]
    assert litters(fatigue=3.0) < litters() < litters(fatigue=1.0)
    assert litters(fatigue=1.0) - litters() > litters(conception=1.0) - litters()


def test_the_stay_is_stationary():
    """With nothing to run out of, week one should look like week four."""
    curve = biology.litters_by_day(Biology(n_females=1000, fatigue=1.0), 60, seed=6)
    assert curve[13] - curve[6] == pytest.approx(curve[27] - curve[20], rel=0.1)
