"""Puts the animated pages together. Both scenes and the certificate share one set of guinea pigs."""

import json
from functools import cache
from pathlib import Path

from randy.biology import one_night_ceiling

_HERE = Path(__file__).parent


@cache
def _read(name):
    return (_HERE / name).read_text(encoding="utf-8")


def part(name):
    """The code in pen.html between the `name: start` and `name: end` markers."""
    source = _read("pen.html")
    return source.split(f"/* ---------- {name}: start ---------- */")[1].split(
        f"/* ---------- {name}: end ---------- */")[0]


def as_js(data):
    """JSON that can sit inside a <script>. Names are typed by visitors, so `<` must not get through."""
    return json.dumps(data).replace("<", "\\u003c")


def _embedded(page):
    return page.replace("<script>", "<script>window.RANDY_EMBED=true</script><script>", 1)


def pen():
    return _embedded(_read("pen.html"))


def field(stays, bio, embed=True):
    """Act two's scene. It replays stays simulated by biology.py rather than having a model of its own."""
    data = {"n": bio.n_females, "days": bio.days, "ceiling": round(one_night_ceiling(bio)), "stays": [{
        "heats": [[int(w), round(float(a), 2), round(float(b), 2)] for w, a, b in zip(*s["heats"])],
        "matings": [[round(float(t), 3), who, took, round(float(until), 3)] for t, who, took, until in s["matings"]],
        "pups": int(s["pups"].sum()),
    } for s in stays]}
    style = _read("pen.html").split("<style>")[1].split("</style>")[0]
    page = (_read("field.html").replace("/*STYLE*/", style).replace("/*ENGINE*/", part("engine"))
            .replace("/*DATA*/", as_js(data)))
    return _embedded(page) if embed else page
