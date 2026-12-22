"""Names, statements and verdicts. All numbers come from the simulation; none of the quotes do."""

NAMES = """Margaret Brenda Susan Pauline Maureen Doreen Sheila Barbara Janet Linda Carol Gillian
Beryl Mavis Glenda Hilary Deborah Yvonne Patricia Wendy Joan Marjorie Eileen Norma Lorraine
Bernadette Geraldine Philippa Rosemary Dolores Agnes Edith Winifred Gwendolyn Muriel Phyllis
Constance Mildred Ethel Olive""".split()

PUNS = [
    "Crunching numbers... grip your hay bales, it's mating math madness",
    "Simulating rodent romance... it's a statistical squeakquel!",
    "Processing reproductive probabilities... please squeak quietly",
    "Lettuce begin the simulations... this data's about to multiply",
    "Pregnancy projections in progress... squeak and ye shall receive",
    "Randy's on the prowl... brace yourself for some statistical seduction",
    "Simulating high-frequency snuggling... no cuddle left behind",
    "Booting up Randy's love engine... friction may occur",
    "Stand back: this simulation contains scenes of statistical intimacy",
    "Guinea pig nightlife detected... calculating reproductive fallout",
    "Randy's going full Monte Carlo... and full monte everything else too",
]


def times(n):
    return {0: "not once", 1: "once", 2: "twice"}.get(n, f"{n:,} times")


def _last(f, chance):
    return [
        f"I was the last one. He visited me {times(f['visits'])} before it took. Everybody was watching by "
        "then. Somebody had brought snacks.",
        f"I was number {f['place']}. I'd stopped hiding by then. I was waving. I had a flag. He introduced "
        "himself to the flag.",
    ]


def _most(f, chance):
    return [
        f"{f['visits']:,} visits. {f['after']:,} of them after I was already pregnant. I said, “Randy, look at me. "
        "I'm a sphere.” He said, “Hello, Sphere. I'm Randy.”",
        f"He told me his name {f['visits']:,} times. I have a tattoo now that says RANDY. It isn't romantic. "
        "I just wanted something to point at.",
    ]


def _first(f, chance):
    after = (f"He came back {times(f['after'])}." if f["after"] else "He never came back. I got off lightly.")
    return [f"I was the first. I thought it was special. I told my mother. {after}"]


def _untouched(f, chance):
    return ["I was behind the hay all night with a podcast on. Who's Randy?",
            "Not one visit. I'm not offended. I'm not. What did the others say about me?"]


def _escaped(f, chance):
    odds = (1 - chance) ** f["visits"]
    return [f"He visited me {times(f['visits'])} and nothing took. The odds of that are about {odds:.0%}. "
            "I have since bought a scratch card."]


def _typical(f, chance):
    if f["pregnant"]:
        return [f"It took {f['before']:,} of his visits to get me pregnant and he'd forgotten by the next one. "
                f"I'd say he came back {times(f['after'])}. I'd say it because I kept a chart.",
                f"I was visited {times(f['visits'])}. People ask what we talked about. We talked about how his "
                "name is Randy."]
    return _escaped(f, chance)


def witnesses(files, chance, rng):
    """Pick the females with the best stories from one night. Returns (name, role, statement)."""
    everyone = list(range(len(files)))
    last = next(i for i in everyone if files[i]["last"])
    first = next(i for i in everyone if files[i]["place"] == 1)
    cast = [(last, "The last one", _last)]
    seen = {last}

    def cast_as(role, script, pool):
        pool = [i for i in pool if i not in seen]
        if pool:
            cast.append((pool[0], role, script))
            seen.add(pool[0])

    cast_as("Most introduced", _most,
            [i for i in sorted(everyone, key=lambda i: -files[i]["visits"]) if files[i]["after"] > 2][:1])
    cast_as("The first one", _first, [first])
    shuffled = list(rng.permutation(everyone))
    cast_as("Never visited", _untouched, [i for i in shuffled if not files[i]["visits"]])
    cast_as("Got away with it", _escaped,
            sorted((i for i in everyone if not files[i]["pregnant"] and files[i]["visits"]),
                   key=lambda i: -files[i]["visits"]))
    cast_as("Also there", _typical, [i for i in shuffled if files[i]["visits"] > 2])

    names = rng.permutation(NAMES)
    return [(names[k], role, str(rng.choice(script(files[i], chance))))
            for k, (i, role, script) in enumerate(cast[:4])]


def verdict(f, chance, target):
    """(title, small print) for the certificate."""
    n = f["visits"]
    if n == 0:
        return "Never met Randy", "You are the only one here who can say that and mean it."
    if not f["pregnant"]:
        return "Got away with it", (f"Visited {times(n)}. Nothing took. The odds of that were "
                                    f"about {(1 - chance) ** n:.0%}.")
    if f["last"] and target > 1:
        return "The last one", "Everybody was waiting for you. Everybody. There was a chant."
    if f["place"] == 1:
        return "Patient zero", "You thought it was special. You told your mother."
    if f["after"] == 0:
        return "One and done", "Pregnant, and he never came back. Technically the best possible outcome."
    share = f["after"] / n
    if f["after"] >= 40:
        return "Had, in fact, met Randy", (f"He introduced himself {n:,} times. For {share:.0%} of them you were "
                                          "already pregnant. By him.")
    if f["before"] >= 25:
        return "Statistically stubborn", f"It took him {f['before']:,} goes. He has described this as “quick”."
    return "Already pregnant, thank you", (f"{share:.0%} of your visits happened when you were already pregnant. "
                                           "He seemed so pleased each time.")
