# Guinea Pig Shagging Simulator

One male guinea pig. A great many females. A 9.1% chance per visit, and no memory for faces.

Inspired by Caroline Jagtenberg's [Maths for matings: guinea pig gone viral](https://blog.vvsor.nl/2025/05/maths-for-matings-guinea-pig-gone-viral/).
She told Randy's side. This is the females' side.

```
pip install -r requirements.txt
streamlit run RandyGuineaPigs.py
```

## What's in the enclosure

| File | What it does |
| --- | --- |
| `RandyGuineaPigs.py` | The page: the live enclosure, the inquiry, the witnesses, your certificate |
| `randy/pen.html` | The live enclosure. Also works on its own in a browser |
| `randy/sim.py` | The maths. Takes itself very seriously |
| `randy/charts.py` | The charts |
| `randy/words.py` | Witness statements and certificate verdicts |
| `randy/certificate.py` | The certificate, which borrows its guinea pigs from `pen.html` |

## Tests

```
pip install pytest
python -m pytest
```

They check the simulation against Caroline's published figures (about 5,700 visits for a herd of 100, about 1,330
for a herd of 300) and against a slow version nobody could get wrong. Randy has not been tested.
