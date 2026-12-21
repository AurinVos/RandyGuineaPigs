import inspect
import random
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from randy import certificate, charts, sim, words

BLOG = "https://blog.vvsor.nl/2025/05/maths-for-matings-guinea-pig-gone-viral/"
NEWS = "https://itv.com/news/2014-06-06/guinea-pig-to-become-father-to-400-after-breaking-into-female-enclosure/"

st.set_page_config(page_title="Guinea Pig Shagging Simulator", page_icon="🐹", layout="wide",
                   initial_sidebar_state="collapsed")
st.html("""<style>
.stMainBlockContainer{max-width:1180px;padding-top:3.2rem}
h1{font-size:clamp(2rem,5vw,3.3rem)!important;line-height:1.05!important;text-wrap:balance;padding-bottom:.4rem!important}
h2{font-size:clamp(1.5rem,3.4vw,2.2rem)!important;line-height:1.1!important;text-wrap:balance;padding-top:2.6rem!important}
.stMarkdown p,.stMarkdown li{font-size:1.06rem;line-height:1.55;max-width:70ch}
.stMarkdown a{text-decoration:underline}
[data-testid=stVegaLiteChart]{background:#fff;border-radius:14px;overflow:hidden}
[data-testid=stCaptionContainer]{opacity:1!important;color:#5e3a4a!important}[data-testid=stCaptionContainer] p{color:inherit!important;opacity:1!important}
.says{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:16px}
.says figure{margin:0;background:#fff;border-radius:18px;padding:20px 22px;display:flex;flex-direction:column;gap:14px;justify-content:space-between}
.says blockquote{margin:0;font-size:1.14rem;line-height:1.45}.says figcaption b{font-weight:800}
.big{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));background:#2b1420;color:#fff;border-radius:14px}
.big div{padding:18px 22px;font-size:1.02rem;line-height:1.35}
.big b{display:block;font:400 clamp(2rem,4.5vw,3rem)/1.1 "Dela Gothic One",Impact,sans-serif}
</style>""")


@st.cache_data(show_spinner=False)
def nights(population, target, simulations, chance):
    return sim.run_simulations(population, target, simulations, chance, seed=population)


@st.cache_data(show_spinner=False)
def queue(population, target, chance):
    return sim.simulate_queue(population, target, chance, seed=1)


@st.cache_data
def pen():
    page = Path(__file__).with_name("randy").joinpath("pen.html").read_text(encoding="utf-8")
    return page.replace("<script>", "<script>window.RANDY_EMBED=true</script><script>", 1)


def one_night(population, target, chance, seed):
    night = sim.simulate_matings(population, target, chance, np.random.default_rng(seed))
    return night, [sim.file_on(i, night) for i in range(population)]


# --- The evening itself ---
st.title("Guinea Pig Shagging Simulator")
st.markdown(f"""
One male guinea pig. A great many females. Each visit has a 9.1% chance of a pregnancy, and Randy cannot remember
a single face. The maths is from [Caroline Jagtenberg's gloriously randy blog post]({BLOG}). She told Randy's side.
**This is the females' side.** They have notes.
""")
st.iframe(pen(), height="content")

# --- The inquiry ---
st.header("The official inquiry")
st.markdown("""
One night proves nothing except that somebody should have shut the gate. So we released Randy again. And again.
Every night below is a full simulation, and you can change the conditions, which is more than the females could.
""")

with st.form("conditions", border=False):
    a, b, c, d = st.columns(4)
    populations = a.multiselect("Herd sizes to compare", [50, 100, 200, 300, 400], default=[100, 300])
    target = b.number_input("Pregnancies before Randy stops", 1, 400, 100)
    chance = c.slider("Chance per visit (%)", 1.0, 50.0, 9.1, 0.1) / 100
    simulations = d.slider("Nights to simulate", 10, 500, 200, step=10)
    if st.form_submit_button("Release Randy again", type="primary"):
        st.session_state.night = random.randrange(10**9)

if not populations:
    st.info("No females, no inquiry. Pick at least one herd size. Randy is waiting by the gate.")
    st.stop()

populations = sorted(populations)
with st.spinner(random.choice(words.PUNS)):
    df = pd.concat([nights(p, target, simulations, chance) for p in populations], ignore_index=True)

small, large = populations[0], populations[-1]
goal = min(target, small)
short = [p for p in populations if p < target]
if short:
    st.info(f"You asked for {target} pregnancies from a herd of {', '.join(map(str, short))}. "
            "Randy is keen, but he can't do that. In that herd he stops when everybody is pregnant.")

totals = df.groupby(["Population", "Simulation"])["Mating Count"].sum()
mean_total = totals.groupby("Population").mean()
wasted = (df.groupby("Population")["Shagged while Pregnant"].sum()
          / df.groupby("Population")["Mating Count"].sum())
per_female = df.groupby("Population")["Mating Count"].mean()

st.html(f"""<div class="big">
<div><b>{mean_total[small]:,.0f}</b>visits on an average night with {small} females</div>
<div><b>{wasted[small]:.0%}</b>of those were to someone already pregnant. By him</div>
<div><b>{mean_total[small] / 60 / 24:,.1f} days</b>at one visit a minute. No lunch. No reflection</div>
</div>""")

st.header("First, can we reproduce Caroline?")
st.markdown("*(Her results. Can we reproduce her results.)*")
if (chance, target) == (0.091, 100) and {100, 300} <= set(populations):
    st.markdown(f"""
She found that 100 pregnancies take about **5,700** visits in a herd of 100, and about **1,330** in a herd of 300.
We get **{mean_total[100]:,.0f}** and **{mean_total[300]:,.0f}**. Science works. Randy also works, and will not stop.
""")
else:
    st.markdown("""
She used a 9.1% chance per visit and 100 pregnancies, and got about **5,700** visits for a herd of 100 and **1,330**
for a herd of 300. You have changed the settings, so you're on your own now. Like Randy. Unlike the females.
""")
st.markdown("But look at the spread. The average night is bad. The unlucky nights are a lifestyle.")
for chart in charts.total_visits(df):
    st.altair_chart(chart)

worst = totals[small].max()
each = sim.expected_visits_per_pregnancy(small, target, chance)
if len(each) > 1:
    st.header("It's always the last one")
    share = each[-1] / each.sum()
    st.markdown(f"""
The first pregnancy takes about {each[0]:,.0f} visits. The last takes about **{each[-1]:,.0f}**{
    f", which is {share:.0%} of the whole night spent on one female" if small <= target else ""}. She isn't hiding.
He just keeps walking past her to introduce himself to somebody he has already met.

Mathematicians call this the *coupon collector's problem*. Try not to picture the coupons.
""")
    st.caption(f"Herd of {small}. Exact averages, no simulation needed. Our unluckiest simulated night took {worst:,} visits.")
    st.altair_chart(charts.effort(each))

st.header("What the females went through")
if wasted[small] > 0.5:
    st.markdown(f"""
In a herd of {small}, the average female got **{per_female[small]:.0f} visits**, and most of them came when she was
already [pregante](https://www.youtube.com/watch?v=EShUeudtaFg). There was nothing left to achieve. He came anyway.
""")
else:
    st.markdown(f"""
In a herd of {small}, the average female got **{per_female[small]:.0f} visits**, and {wasted[small]:.0%} of all visits
were to somebody already [pregante](https://www.youtube.com/watch?v=EShUeudtaFg). By Randy's standards, that's focus.
""")
st.altair_chart(charts.before_and_after(df))
if len(populations) > 1:
    st.markdown(f"""
With {large} females the average drops to **{per_female[large]:.1f}**. The lesson is an old one:
bring friends. Bring loads of friends. Stand behind them.
""")
for chart in charts.visits_per_female(df):
    st.altair_chart(chart)

# --- Witnesses ---
st.header("The witnesses")
seed = st.session_state.setdefault("night", 1)
witness_herd = small
night, files = one_night(witness_herd, target, chance, seed)
st.markdown(f"One simulated night, {witness_herd} females, {night['total']:,} visits. The numbers are real. "
            "The guinea pigs have asked us to say that the names are too.")
cards = "".join(
    f"<figure><blockquote>“{escape(text)}”</blockquote><figcaption><b>{escape(name)}</b><br>{role}</figcaption></figure>"
    for name, role, text in words.witnesses(files, chance, np.random.default_rng(seed)))
st.html(f'<div class="says">{cards}</div>')
if st.button("Call the witnesses from another night"):
    st.session_state.night = random.randrange(10**9)
    st.rerun()

# --- You ---
st.header("Which guinea pig would you have been?")
st.markdown("Type your name and we'll put you in the enclosure for one night. There's a certificate. "
            "Do a friend. Do your boss.")
left, right = st.columns([2, 1], vertical_alignment="bottom")
name = left.text_input("Your name", placeholder="e.g. Caroline", max_chars=40).strip()
herd = right.selectbox("Your enclosure", populations, format_func=lambda p: f"{p} females")
if name:
    # Seeded by name, so the same person always has the same terrible evening.
    you = np.random.default_rng([herd, target, round(chance * 1000), *name.casefold().encode()])
    mine = sim.file_on(0, sim.simulate_matings(herd, target, chance, you))
    title, small_print = words.verdict(mine, chance, min(target, herd))
    st.iframe(certificate.page(name, title, small_print, mine, min(target, herd), int(you.integers(8)),
                               str(you.choice(["glasses", "pearls", "bow", "curlers", "tea", "disguise"]))),
              height="content")
    st.caption("The same name always gets the same night. You can't re-roll this. Nor could they.")

# --- Proposals ---
st.header("What could have been done")
options = pd.DataFrame({
    "proposal": ["Do nothing", "Form an orderly queue", "“Do not disturb” signs", "Give him a clipboard"],
    "visits": [sim.expected_visits(small, target, chance), queue(small, target, chance),
               sim.expected_visits(small, target, chance, sim.SIGNS),
               sim.expected_visits(small, target, chance, sim.CLIPBOARD)],
})
nothing, queued, _, clipboard = options["visits"]
saved = 1 - queued / nothing
st.markdown(f"""
The inquiry tested four proposals on a herd of {small}, each with {goal} pregnancies to get through.

- **An orderly queue** {f"saves {saved:.0%}" if saved >= 0.005 else "saves nothing at all"}. It was a lovely queue, though.
  Everybody said so.
- **“Do not disturb” signs** help, even assuming Randy ignores half of them because he thinks “Disturb” is a name.
- **A clipboard** with a list of who is already pregnant brings it down to {clipboard:,.0f}. That's
  **{nothing - clipboard:,.0f} fewer introductions**, for the price of a clipboard.
""")
st.altair_chart(charts.proposals(options))

# --- Closing ---
st.header("Closing the simulation")
st.markdown(f"""
Randy was real. In 2014 the [papers reported]({NEWS}) that a guinea pig of that name had got in with 100 females and
was about to become a father of 400. That's 400 Father's Day cards, from children whose names he will
ask for every single time.

I built this because Streamlit had been on my "to explore" list for over a year, and Caroline's post was the push I
needed. In a truly randy situation it isn't only the male driving the data. The females have their own statistical
journey, and now you can stimulate it. (Ah, crap, a typo.)

I hope you had fun, because I know I did. Randy did too. Randy has asked who you are.
""")

with st.expander("The numbers, for people who don't trust pictures"):
    table = pd.DataFrame({
        "Average visits": mean_total, "Exact expected visits": {p: sim.expected_visits(p, target, chance) for p in populations},
        "Quietest night": totals.groupby("Population").min(), "Busiest night": totals.groupby("Population").max(),
        "Visits per female": per_female, "Already pregnant (%)": wasted * 100,
    }).rename_axis("Herd")
    st.dataframe(table.style.format({"Average visits": "{:,.0f}", "Exact expected visits": "{:,.0f}", "Quietest night": "{:,}",
                                     "Busiest night": "{:,}", "Visits per female": "{:.1f}", "Already pregnant (%)": "{:.0f}"}))
    st.dataframe(options.set_index("proposal").style.format("{:,.0f}"))

with st.expander("How these shenanigans are coded"):
    st.markdown("Randy picks a female at random, rolls the dice, forgets everything, and repeats. "
                "This is one whole night, and it's the actual code that ran above:")
    st.code(inspect.getsource(sim.simulate_matings), language="python")
