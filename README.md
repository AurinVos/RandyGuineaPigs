# Guinea Pig Shagging Simulator

One male guinea pig. A great many females. A 9.1% chance per visit, and no memory for faces.

Inspired by Caroline Jagtenberg's [Maths for matings: guinea pig gone viral](https://blog.vvsor.nl/2025/05/maths-for-matings-guinea-pig-gone-viral/).
She told Randy's side. This is the females' side.

It comes in two acts:

1. **The arithmetic.** Randy visits at random and remembers nobody. Played for laughs.
2. **The biology.** The same enclosure, rebuilt on published research about cycles, scent and stamina. Mostly serious.

```
pip install -r requirements.txt
streamlit run RandyGuineaPigs.py
```

## What's in the enclosure

| File | What it does |
| --- | --- |
| `RandyGuineaPigs.py` | Starts the app: the look, and the menu for the two acts |
| `acts/one.py` | Act one: the live enclosure, the inquiry, the witnesses, your certificate |
| `acts/two.py` | Act two: the enclosure with biology, the calendar, and whether it was one night or four weeks |
| `randy/pen.html` | Act one's enclosure. Also works on its own in a browser |
| `randy/field.html` | Act two's enclosure. It replays stays simulated by `biology.py` |
| `randy/pages.py` | Puts both enclosures together from one set of guinea pigs |
| `randy/sim.py` | Act one's maths. Takes itself very seriously |
| `randy/biology.py` | Act two's model: heats, scent, rest, litters |
| `randy/sources.py` | Where every number in act two comes from, and which ones are guesses |
| `randy/charts.py` | The charts |
| `randy/words.py` | Witness statements and certificate verdicts |
| `randy/certificate.py` | The certificate |

## Tests

```
pip install pytest
python -m pytest
```

They check the simulation against Caroline's published figures (about 5,700 visits for a herd of 100, about 1,330
for a herd of 300) and against a slow version nobody could get wrong. For act two, they check that the simulated
herd has the cycle length, heat length and night-time share from the literature, and that nobody breaks the rules. Randy has not been tested.
