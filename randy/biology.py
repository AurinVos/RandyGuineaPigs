"""Act two's maths: the same evening, with actual guinea pig biology.

Act one lets any female conceive at any minute. Real ones are receptive for about
eight hours every sixteen days. Time here is in hours since Randy got in, starting
at midnight. Sources for every number are in `randy/sources.py`, along with a list
of which ones are measured and which are assumed.
"""

from dataclasses import dataclass

import numpy as np

DAY = 24.0
RECOVERY_HOURS = 5 * DAY  # fully rested after about five days
STAMINA = {"Tires quickly": 3.0, "Middling": 2.0, "Never tires": 1.0}


@dataclass(frozen=True)
class Biology:
    n_females: int = 100
    days: int = 28
    conception: float = 0.8         # chance that one mating in heat leads to a pregnancy
    cycle_days: float = 16.0
    cycle_sd: float = 1.0
    heat_hours: float = 8.2
    heat_sd: float = 2.5
    night_share: float = 0.65       # share of heats that start between 18:00 and 06:00
    scent_days: float = 1.0         # how much male scent shortens a cycle
    nose: float = 10.0              # how much likelier he is to call on a female in heat
    greeting_minutes: float = 5.0
    memory_hours: float = 3.0       # how long he knows her scent, and so doesn't call again
    first_rest_hours: float = 1.0
    fatigue: float = 2.0            # each mating in quick succession multiplies the rest by this
    litter_mean: float = 3.3
    litter_sd: float = 1.1


def heats(bio, rng):
    """Every heat that overlaps the stay, as arrays (female, start, end), sorted by start."""
    end = bio.days * DAY
    count = int(end / (DAY * 10)) + 4
    shape = (bio.n_females, count)
    cycles = np.clip(rng.normal(bio.cycle_days, bio.cycle_sd, shape), 13, 21) * DAY
    # Nobody is in step with anybody else, so each female starts at a random point in her cycle.
    starts = np.cumsum(cycles, axis=1) - cycles[:, :1] * (1 + rng.random((bio.n_females, 1)))
    # From the moment he arrives, his scent makes the clock run slightly fast.
    speed = bio.cycle_days / (bio.cycle_days - bio.scent_days)
    starts = np.where(starts > 0, starts / speed, starts)
    night = rng.random(shape) < bio.night_share
    hour = np.where(night, 18 + 12 * rng.random(shape), 6 + 12 * rng.random(shape))
    starts = np.floor(starts / DAY) * DAY + hour
    lengths = np.clip(rng.normal(bio.heat_hours, bio.heat_sd, shape), 1, 18)
    female = np.broadcast_to(np.arange(bio.n_females)[:, None], shape)
    keep = (starts + lengths > 0) & (starts < end)
    order = np.argsort(starts[keep])
    return female[keep][order], starts[keep][order], (starts + lengths)[keep][order]


def stay(bio=Biology(), rng=None):
    """Simulate Randy's whole stay.

    He calls on one female after another. Only one in heat, not yet mated in that heat and
    not pregnant will have him. Then he rests, for longer each time in quick succession.
    One mating per heat: if it doesn't take, her next chance is a full cycle away.
    """
    rng = rng or np.random.default_rng()
    who, start, stop = heats(bio, rng)
    end = bio.days * DAY
    open_heat = np.ones(len(who), dtype=bool)
    edges = np.unique(np.concatenate([start, stop, [end]]))
    greeting = bio.greeting_minutes / 60
    pregnant = np.zeros(bio.n_females, dtype=bool)
    remembered = bio.memory_hours / greeting

    matings, now, tired, last = [], 0.0, 0.0, 0.0
    while now < end:
        ready = np.flatnonzero(open_heat & (start <= now) & (stop > now))
        change = edges[min(np.searchsorted(edges, now, side="right"), len(edges) - 1)]
        if not len(ready):
            if change <= now:
                break
            now = change
            continue
        # He skips anyone he has met in the last few hours. The rest are all new to him. Again.
        strangers = max(bio.n_females - len(ready) - remembered, 0)
        hit = bio.nose * len(ready) / (bio.nose * len(ready) + strangers)
        found = now + rng.exponential(greeting / hit)
        if found >= change:
            if change <= now:
                break
            now = change
            continue
        heat = rng.choice(ready)
        took = bool(rng.random() < bio.conception)
        open_heat[heat] = False
        if took:
            pregnant[who[heat]] = True
            open_heat[who == who[heat]] = False
        tired = tired * np.exp(-3 * (found - last) / RECOVERY_HOURS) + 1
        rest = bio.first_rest_hours * bio.fatigue ** (tired - 1)
        matings.append((found, int(who[heat]), took, found + rest))
        last, now = found, found + rest

    litters = np.array([m[0] for m in matings if m[2]])
    pups = np.clip(np.rint(rng.normal(bio.litter_mean, bio.litter_sd, len(litters))), 1, 8).astype(int)
    return {"heats": (who, start, stop), "matings": matings, "conceptions": litters,
            "pups": pups, "calls": int(end / greeting)}


def many_stays(bio=Biology(), runs=100, seed=None):
    rng = np.random.default_rng(seed)
    return [stay(bio, rng) for _ in range(runs)]


def litters_by_day(bio, runs=100, seed=None):
    """Average litters conceived by the end of each day. One long stay contains every shorter one."""
    stays = many_stays(bio, runs, seed)
    counts = [np.searchsorted(np.sort(s["conceptions"]), np.arange(1, bio.days + 1) * DAY) for s in stays]
    return np.mean(counts, axis=0)


def one_night_ceiling(bio):
    """Average litters if Randy were tireless, instant and never missed anyone for one 24-hour day."""
    in_reach = bio.n_females * (DAY + bio.heat_hours) / (bio.cycle_days * DAY)
    return in_reach * bio.conception

