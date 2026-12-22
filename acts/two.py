import random
from dataclasses import replace

import numpy as np
import pandas as pd
import streamlit as st

from randy import biology, charts, pages, sources
from randy.biology import Biology
from randy.sources import link

BORN, EXPECTED = 100, 80  # Coventry Telegraph, August 2014
RUNS = 80


@st.cache_data(show_spinner=False)
def average(bio):
    """Average litters by the end of each day."""
    return biology.litters_by_day(bio, RUNS, seed=1)


@st.cache_data(show_spinner=False)
def scene(bio, seed):
    stays = biology.many_stays(bio, 3, seed)
    return stays, pages.field(stays, bio)


def shown(n):
    """Small averages need their decimal."""
    return f"{n:.0f}" if n >= 10 else f"{n:.1f}"


# --- Opening ---
st.title("Randy, with biology")
st.markdown("""
Act one assumed that any female could conceive at any minute, and that Randy could go on for four days without a
sit-down. Real guinea pigs disagree on both counts.

So this act starts again from the research on cycles, scent and stamina. It's the same enclosure and the same Randy, but
the clock now runs in days. **The joke about him not remembering faces also turns out to be about half true.**
""")

st.subheader("What act one got wrong")
st.markdown(f"""
| | In act one | In a real guinea pig |
|---|---|---|
| **When she can conceive** | Any minute of any day | About 8 hours, every 16 days ({link(sources.HEAT)}) |
| **When a visit doesn't work** | Try again in a minute | Try again next cycle |
| **Going back to the same female** | His entire strategy | Pointless. A plug blocks later sperm ({link(sources.PLUG)}) |
| **Randy's need for rest** | None | At least an hour after mating, then longer ({link(sources.REST)}) |
| **Randy's memory** | None | He can tell females apart ({link(sources.NOVELTY)}), until the scent is about 3 hours old ({link(sources.IDENTITY)}) |
""")

# --- Settings live in session state so the scene can sit above the form that controls it ---
bio = st.session_state.setdefault("biology", Biology())
seed = st.session_state.setdefault("stay", 7)
stamina = next(name for name, value in biology.STAMINA.items() if value == bio.fatigue)
long_stay = f"{bio.days} days" if bio.days > 1 else "one day"

st.header("The enclosure, again")
stays, page = scene(bio, seed)
st.iframe(page, height="content")

with st.expander("Change the conditions"):
    with st.form("biology_form", border=False):
        a, b, c = st.columns(3)
        n = a.select_slider("Females", [50, 100, 200, 300], bio.n_females)
        days = b.slider("Days before anybody noticed", 1, 56, bio.days)
        fatigue = c.selectbox("Randy", list(biology.STAMINA), list(biology.STAMINA).index(stamina),
                              help="After each mating in quick succession he rests three times as long, twice as long, "
                                   "or always just one hour.")
        d, e, f = st.columns(3)
        conception = d.slider("Matings that lead to a pregnancy (%)", 10, 100, round(bio.conception * 100), 5)
        scent = e.slider("Days his scent takes off a cycle", 0.0, 3.0, bio.scent_days, 0.5)
        nose = f.toggle("He follows his nose", bio.nose > 1)
        if st.form_submit_button("Let him in again", type="primary"):
            st.session_state.biology = Biology(
                n_females=n, days=days, fatigue=biology.STAMINA[fatigue], conception=conception / 100,
                scent_days=scent, nose=10.0 if nose else 1.0)
            st.session_state.stay = random.randrange(10**6)
            st.rerun()

# --- The calendar ---
st.header("Most of the time, nobody is available")
in_heat = bio.n_females * bio.heat_hours / (24 * bio.cycle_days)
st.markdown(f"""
Each row below is one female, and each mark is a heat. With {bio.n_females} females there are about
**{shown(in_heat)} in heat at any moment**, on no shared schedule. Researchers have tried to synchronise a guinea pig
herd. Their paper is called {link(("“Failure to obtain group synchrony of estrus in the guinea pig”", sources.SYNCHRONY[1]))},
and it has the best title in the field.
""")
st.altair_chart(charts.heat_calendar(stays[0], bio))
st.caption("This is the same stay as in the enclosure above. Once a female is pregnant, her row stops. She has earned that.")

# --- Scent ---
st.header("What his nose knows")
st.markdown(f"""
Guinea pig urine is a newspaper, and Randy is a subscriber. Four things in it matter here.

- **Who's female.** Males prefer female urine to male, and some of the signal hardly evaporates. He has to touch it, so
  that it reaches the vomeronasal organ, a second smelling organ inside the nose ({link(sources.CONTACT)}).
- **Whether it's worth reading.** Males without that organ slowly lost interest in urine altogether, yet their sex lives
  carried on as normal ({link(sources.VOMERONASAL)}). They'd just stopped taking the paper.
- **Who she is.** Four males each met the same female once a day. By the second day they were sniffing less, and a new
  female on day five perked them up again ({link(sources.NOVELTY)}). They kept up the rumba throughout, out of politeness. But when a scent was three hours old, males showed no sign of knowing it was the same animal's
  ({link(sources.IDENTITY)}). So Randy does know you, Margaret. He just has to be reminded every three hours.
- **When she'll be ready.** This one works in reverse. The smell of concentrated male urine makes a female's next heat
  come sooner ({link(sources.SCENT_CLOCK)}). So does urine from a female who is near her own heat.
""")
st.caption("In that experiment, the female was already pregnant. The males courted her anyway. "
           "Act one would like that noted.")

# --- One night or four weeks ---
st.header("One night, or four weeks?")
reported = (BORN + EXPECTED) / 4, (BORN + EXPECTED) / bio.litter_mean
ceiling = biology.one_night_ceiling(bio)
with st.spinner("Counting litters. Randy is resting."):
    curves = {name: average(replace(bio, fatigue=value)) for name, value in biology.STAMINA.items()}
st.markdown(f"""
The newspapers don't agree. The {link(sources.COVENTRY)} said the brood came from a single night, and reported {BORN} pups
born with about {EXPECTED} more expected. [Another report]({sources.FOUR_WEEKS[1]}) said he'd been in there undetected for
four weeks. The biology can help settle it.

**In a single day, a perfect Randy would average about {shown(ceiling)} litters.** That's if he never tired and never
missed anyone. Hardly any of the females would be in heat. At three or four pups each,
{BORN + EXPECTED} pups needs roughly {reported[0]:.0f} to {reported[1]:.0f} litters.
""")
st.altair_chart(charts.litters_over_time(curves, reported))
totals = {name: curve[-1] for name, curve in curves.items()}
if bio.n_females == 100 and bio.days == 28 and min(totals.values()) <= reported[0] <= reported[1] <= max(totals.values()):
    verdict = (f"Over four weeks, the model gives between {min(totals.values()):.0f} and {max(totals.values()):.0f} litters, "
               "depending on how fast he tires. The reported numbers sit inside that range. **So the four-week story is "
               "plausible, and the one-night story isn't**, unless the herd happened to be in step. This doesn't prove "
               "what happened at the park. It only makes the more flattering version hard to believe.")
else:
    verdict = (f"With your settings, {long_stay} gives between {shown(min(totals.values()))} and "
               f"{shown(max(totals.values()))} litters, depending on how fast he tires. The band is for the real case, "
               "which was 100 females.")
st.markdown(verdict)

# --- The bottleneck ---
base = totals[stamina]
rows = [("As simulated", base),
        ("He never tires", totals["Never tires"]),
        ("Every mating takes", average(replace(bio, conception=1.0))[-1]),
        ("Twice the females", average(replace(bio, n_females=bio.n_females * 2))[-1]),
        ("His scent does nothing", average(replace(bio, scent_days=0.0))[-1]),
        ("He ignores his nose", average(replace(bio, nose=1.0))[-1])]
gain = {name: value - base for name, value in rows[1:]}
biggest = max(gain, key=gain.get)
st.header("The bottleneck was Randy" if biggest == "He never tires" else "So what was holding him back?")
st.markdown("""
We changed one thing at a time and ran it all again. You might expect the females' short window to be the limit.
""")
st.altair_chart(charts.what_if(pd.DataFrame(rows, columns=["change", "litters"])))
if biggest == "He never tires":
    st.markdown("""
It's mostly him. Somebody is in heat most of the time, but he's often asleep in the straw recovering from the last one.
In act one, the last female was hard to find. In act two, she's awake, she's ready, and she's tapping her foot.
""")
else:
    st.markdown(f"With your settings, the biggest difference comes from this change: *{biggest.lower()}*. Under the "
                "original settings it was Randy's need for a lie-down.")

# --- What happens next ---
st.header("Then come the consequences")
st.markdown(f"""
Pregnancy lasts 59 to 72 days, so nothing visible happens for weeks, which is how a thing like this goes unnoticed. The
pups arrive with fur on and eyes open, ready to be introduced to people.

And then there's the detail that should worry the management. A female comes back into heat **2 to 10 hours after giving
birth** ({link(sources.COLONY)}). If Randy is still in the enclosure at that point, the whole thing starts again before
anyone has bought a card.
""")

# --- Honesty ---
st.header("What's measured and what's a guess")
st.markdown("""
A model is only as good as the numbers you put in. These are ours. The guess that matters most is how quickly Randy tires,
which is why the chart above shows three versions of him.
""")
for status, heading in ((sources.MEASURED, "Measured by somebody"), (sources.ASSUMED, "Assumed by us")):
    st.markdown(f"| {heading} | We used | Source or reason |\n|---|---|---|\n" + "\n".join(
        f"| {what} | {value} | {why} |" for what, value, kind, why in sources.ledger(bio) if kind == status))
excerpts = "; ".join(link(source) for source in sources.EXCERPT_ONLY)
st.markdown(f"""
Left out: food, daylight, the females' opinions of him as an individual, and the possibility that a rival male would have
had something to say. We found the studies through PubMed and web searches and read most of them only as abstracts. For
five we saw only a title or an excerpt: {excerpts}. Check the papers before you cite any of this.

If you have guinea pigs, keep the boys and girls apart, or have the boys neutered. A first pregnancy after about six or
seven months of age can be dangerous for the female, because her pelvis may no longer widen for the birth. That part
isn't a joke.
""")
st.page_link("acts/one.py", label="**Back to act one**, where none of this applies", icon=":material/arrow_back:")
