"""Run the whole page headlessly under the settings most likely to embarrass it."""

from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from randy import certificate, pages, sim, words
from randy.biology import Biology, many_stays

APP = str(Path(__file__).parents[1] / "RandyGuineaPigs.py")


def run(herds=(100, 300), target=100, chance=9.1, name=""):
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.multiselect[0].set_value(list(herds))
    app.number_input[0].set_value(target)
    app.slider[0].set_value(chance)
    app.slider[1].set_value(20)
    app.button[0].click()
    app.run()
    if name:
        app.text_input[0].set_value(name).run()
    assert not app.exception
    return app


@pytest.mark.parametrize("settings", [
    {}, {"herds": (50,)}, {"herds": (50, 400), "target": 400}, {"target": 1}, {"target": 2, "chance": 50.0},
    {"herds": (400,), "target": 1, "chance": 1.0}, {"name": "</script><script>alert(1)</script>"}, {"name": "Zoë 🐹"},
])
def test_page_survives(settings):
    run(**settings)


def test_no_females():
    app = run(herds=())
    assert "No females" in app.info[0].value


@pytest.mark.parametrize("n, target", [(100, 100), (300, 100), (400, 1), (50, 2), (400, 5)])
def test_every_female_gets_a_statement_and_a_verdict(n, target):
    for seed in range(15):
        rng = np.random.default_rng(seed)
        night = sim.simulate_matings(n, target, 0.091, rng)
        files = [sim.file_on(i, night) for i in range(n)]
        cast = words.witnesses(files, 0.091, rng)
        assert 2 <= len(cast) <= 4 and len({c[0] for c in cast}) == len(cast)
        for f in files:
            title, small = words.verdict(f, 0.091, target)
            assert title and small


def test_a_name_cannot_break_out_of_the_certificate():
    night = sim.simulate_matings(100, 100, 0.091, np.random.default_rng(1))
    page = certificate.page("</script><b>", "t", "s", sim.file_on(0, night), 100, 1, "bow")
    assert page.count("</script>") == 1


def act_two():
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.switch_page("acts/two.py").run()
    assert not app.exception
    assert app.title[0].value == "Randy, with biology"
    return app


@pytest.mark.parametrize("females, days, randy, conception, scent, nose", [
    (100, 28, "Middling", 80, 1.0, True), (50, 1, "Tires quickly", 10, 0.0, False),
    (300, 56, "Never tires", 100, 3.0, True), (200, 3, "Middling", 50, 0.5, False)])
def test_act_two_survives(females, days, randy, conception, scent, nose):
    app = act_two()
    app.select_slider[0].set_value(females)
    app.slider[0].set_value(days)
    app.selectbox[0].set_value(randy)
    app.slider[1].set_value(conception)
    app.slider[2].set_value(scent)
    app.toggle[0].set_value(nose)
    app.button[0].click()
    app.run()
    assert not app.exception
    assert app.session_state["biology"].n_females == females and app.session_state["biology"].days == days


def test_scenes_are_fully_assembled():
    page = pages.field(many_stays(Biology(days=2), 2, seed=1), Biology(days=2))
    for text in (page, pages.pen()):
        assert not any(f"/*{slot}*/" in text for slot in ("STYLE", "ENGINE", "DATA", "PIGS"))
    assert "NaN" not in page.split("const DATA=")[1].split("\n")[0]
