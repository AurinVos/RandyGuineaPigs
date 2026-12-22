"""Where act two's numbers come from, and which ones we had to make up.

`MEASURED` numbers were reported by somebody who looked at guinea pigs.
`ASSUMED` numbers are ours. We read most sources as abstracts, and the ones in EXCERPT_ONLY only as
quotations in search results.
"""

HEAT = ("Young, Dempsey & Myers 1935", "https://scilit.net/publications/7e3012f4b3fbbd9fcbbc8a28a9387e86")
COLONY = ("Strain 13/N colony study, 2023", "https://doi.org/10.3390/ani13050895")
MEMBRANE = ("Time mating guinea pigs, 2021", "https://doi.org/10.3390/mps4030058")
SYNCHRONY = ("Harned & Casida 1972", "https://pubmed.ncbi.nlm.nih.gov/5062825/")
SCENT_CLOCK = ("Jesel & Aron 1976", "https://doi.org/10.1159/000122474")
CONTACT = ("Wysocki, Wellington & Beauchamp 1980", "https://doi.org/10.1126/science.7352288")
VOMERONASAL = ("Beauchamp et al. 1982", "https://doi.org/10.1016/0031-9384(82)90022-1")
IDENTITY = ("Wellington et al. 1983", "https://doi.org/10.1007/BF00988041")
NOVELTY = ("Cohn, Tokumaru & Ades 2004", "https://doi.org/10.1590/s0100-879x2004000600010")
PLUG = ("Martan & Shepherd 1976", "https://doi.org/10.1002/jez.1401960108")
REST = ("Young & Grunt 1951", "https://doi.org/10.1037/h0055063")
SECOND_FEMALE = ("Grunt & Young 1952", "https://doi.org/10.1037/h0063596")
COVENTRY = ("Coventry Telegraph, August 2014",
            "https://www.coventrytelegraph.net/news/coventry-news/randy-rodent-becomes-dad---7633588")
FOUR_WEEKS = ("MyJoyOnline, 2014", "https://www.myjoyonline.com/guinea-pig-called-randy-fathers-100-newborns-"
              "after-breaking-into-female-pen-for-four-weeks/")

EXCERPT_ONLY = (HEAT, SYNCHRONY, PLUG, REST, SECOND_FEMALE)

MEASURED, ASSUMED = "Measured", "Assumed"


def link(source):
    name, url = source
    return f"[{name}]({url})"


def ledger(bio):
    """(what, value used, status, where it comes from) for every number in the model."""
    return [
        ("Length of a cycle", f"{bio.cycle_days:.0f} days, from 13 to 21", MEASURED, link(COLONY)),
        ("Length of a heat", f"{bio.heat_hours} hours, from 1 to 18", MEASURED, link(HEAT)),
        ("Heats that start at night", f"{bio.night_share:.0%}", MEASURED, f"{link(HEAT)} found 62 to 68%"),
        ("Herd in step?", "No, everyone starts at random", MEASURED,
         f"{link(SYNCHRONY)}, “Failure to obtain group synchrony”. We only have the title, but it's a clear one"),
        ("Pups per litter", f"{bio.litter_mean}", MEASURED, f"{link(COLONY)}, an inbred strain. Others average a bit more"),
        ("How long he knows her scent", f"{bio.memory_hours:.0f} hours", MEASURED,
         f"{link(IDENTITY)}. Not recognised at 3 hours old, so this is the upper end"),
        ("One mating per heat", "Yes", MEASURED,
         f"{link(PLUG)} on the mating plug, though a {link(MEMBRANE)} paper says plugs are debated"),
        ("Rest after a mating", f"{bio.first_rest_hours:.0f} hour at first", MEASURED,
         f"{link(REST)}. A new female can shorten it ({link(SECOND_FEMALE)})"),
        ("Rest after several", f"×{bio.fatigue:g} each time, gone in about 5 days", ASSUMED,
         "That it grows is reported. How fast it grows is our guess"),
        ("A mating takes", f"{bio.conception:.0%} of the time", ASSUMED,
         f"The {link(MEMBRANE)} study got 5 out of 5 pregnant, which is too few to lean on"),
        ("Cycles shortened by male scent", f"{bio.scent_days:g} day{'' if bio.scent_days == 1 else 's'}", ASSUMED,
         f"{link(SCENT_CLOCK)} found the effect. The abstract doesn't give its size"),
        ("Calls on females in heat", f"{bio.nose:g} times likelier", ASSUMED, "He follows his nose. We guessed how well"),
        ("Time per introduction", f"{bio.greeting_minutes:g} minutes", ASSUMED, "He's thorough"),
    ]
