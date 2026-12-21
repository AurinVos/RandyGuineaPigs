"""Charts. The only part of the evening that went to plan."""

import altair as alt
import numpy as np
import pandas as pd

INK, MUTED, GRID = "#2b1420", "#6d4a59", "#eadde1"
PINK, BLUE = "#e0447c", "#2a78d6"
FONT = "Figtree, sans-serif"


def _finish(chart):
    return (chart.properties(padding={"left": 20, "right": 24, "top": 20, "bottom": 16})
            .configure(background="#ffffff", font=FONT)
            .configure_view(stroke=None)
            .configure_axis(labelColor=MUTED, titleColor=MUTED, labelFontSize=13, titleFontSize=13,
                            titleFontWeight="normal", gridColor=GRID, domainColor=GRID, tickColor=GRID)
            .configure_legend(labelFontSize=14, labelColor=INK, orient="top", title=None, symbolType="square", columns=1))


def _average(value):
    return f"{value:,.0f}" if value >= 10 else f"{value:.1f}"


def _histogram(values_by_pop, x_title, noun, unit, bins=48):
    """One chart per herd size, all on the same x axis. Bars are the share of `unit`."""
    top = max(v.max() for v in values_by_pop.values())
    step = max(1, int(np.ceil((top + 1) / bins)))
    edges = np.arange(0, top + step + 1, step)
    result = []
    for pop, values in values_by_pop.items():
        counts, _ = np.histogram(values, edges)
        data = pd.DataFrame({
            "from": edges[:-1], "to": edges[1:], "zero": 0.0, "share": counts / counts.sum(),
            "label": [f"{a:,}" if step == 1 else f"{a:,} to {b - 1:,}" for a, b in zip(edges[:-1], edges[1:])]})
        mean = pd.DataFrame({"mean": [values.mean()], "text": [f"average {_average(values.mean())}"]})
        x = alt.X("from:Q", title=x_title, axis=alt.Axis(grid=False, format=",d", tickMinStep=1),
                  scale=alt.Scale(domain=[0, int(edges[-1])], nice=False))
        bars = alt.Chart(data[data["share"] > 0]).mark_rect(color=PINK, stroke="#fff", strokeWidth=1).encode(
            x=x, x2="to:Q", y2="zero:Q",
            y=alt.Y("share:Q", title=f"share of {unit}", axis=alt.Axis(format="%", tickCount=3)),
            tooltip=[alt.Tooltip("label:N", title=noun),
                     alt.Tooltip("share:Q", title=f"Share of {unit}", format=".1%")])
        rule = alt.Chart(mean).mark_rule(color=MUTED, strokeDash=[6, 4], strokeWidth=1.5).encode(x="mean:Q")
        right_half = values.mean() > edges[-1] * 0.7
        text = alt.Chart(mean).mark_text(
            align="right" if right_half else "left", dx=-7 if right_half else 7, dy=-12, baseline="top",
            fontSize=14, fontWeight="bold", color=INK).encode(x="mean:Q", y=alt.value(0), text="text:N")
        title = alt.TitleParams(f"{pop} females", anchor="start", fontSize=16, color=INK, offset=14)
        result.append(_finish((bars + rule + text).properties(width="container", height=230, title=title)))
    return result


def total_visits(df):
    totals = df.groupby(["Population", "Simulation"])["Mating Count"].sum()
    return _histogram({p: totals[p].to_numpy() for p in sorted(df["Population"].unique())},
                      "visits Randy had to make in one night", "Visits", "nights")


def visits_per_female(df):
    return _histogram({p: g["Mating Count"].to_numpy() for p, g in df.groupby("Population")},
                      "visits received by one female", "Visits", "females")


def effort(each):
    """Expected visits for the 1st, 2nd, ... pregnancy."""
    data = pd.DataFrame({"nth": np.arange(1, len(each) + 1), "visits": each})
    ends = data.iloc[[0, -1]].drop_duplicates()
    ends = ends.assign(text=[f"No. {n}: {v:,.0f}" for n, v in zip(ends["nth"], ends["visits"])])
    base = alt.Chart(data).encode(
        x=alt.X("nth:Q", title="which pregnancy he is working on",
                axis=alt.Axis(grid=False, format="d", tickMinStep=1),
                scale=alt.Scale(domain=[1, max(2, len(each))], nice=False)),
        y=alt.Y("visits:Q", title="average visits it takes", axis=alt.Axis(format=",d", tickCount=4)))
    near = alt.selection_point(nearest=True, on="pointermove", fields=["nth"], empty=False, clear="pointerout")
    hover = base.mark_point(size=90, filled=True, color=PINK, stroke="#fff", strokeWidth=2).encode(
        opacity=alt.condition(near, alt.value(1), alt.value(0)),
        tooltip=[alt.Tooltip("nth:Q", title="Pregnancy no."),
                 alt.Tooltip("visits:Q", title="Average visits", format=",.0f")]).add_params(near)
    dots = alt.Chart(ends).mark_point(size=90, filled=True, opacity=1, color=PINK, stroke="#fff", strokeWidth=2
                                      ).encode(x="nth:Q", y="visits:Q")
    label = dict(fontSize=15, fontWeight="bold", color=INK)
    first = alt.Chart(ends.iloc[:1]).mark_text(align="left", dx=4, dy=-16, **label).encode(
        x="nth:Q", y="visits:Q", text="text:N")
    last = alt.Chart(ends.iloc[1:]).mark_text(align="right", dx=-12, dy=2, **label).encode(
        x="nth:Q", y="visits:Q", text="text:N")
    return _finish(alt.layer(base.mark_area(color=PINK, opacity=.1), base.mark_line(color=PINK, strokeWidth=2),
                             dots, first, last, hover).properties(width="container", height=330))


def before_and_after(df):
    """Average visits per female, split by whether there was still any point."""
    means = df.groupby("Population")[["Shagged while not Pregnant", "Shagged while Pregnant"]].mean()
    names = {"Shagged while not Pregnant": "not pregnant yet", "Shagged while Pregnant": "already pregnant"}
    data = means.rename(columns=names).reset_index().melt("Population", var_name="state", value_name="visits")
    data["herd"] = data["Population"].astype(str) + " females"
    data["order"] = (data["state"] == "already pregnant").astype(int)
    totals = data.groupby(["Population", "herd"], as_index=False)["visits"].sum()
    totals["text"] = totals["visits"].map(_average)
    y = alt.Y("herd:N", title=None, sort=list(totals.sort_values("Population")["herd"]),
              axis=alt.Axis(labelFontSize=15, labelColor=INK, ticks=False, domain=False))
    bars = alt.Chart(data).mark_bar(size=24, stroke="#fff", strokeWidth=2, cornerRadiusEnd=4).encode(
        y=y, x=alt.X("visits:Q", title="average visits per female", axis=alt.Axis(tickCount=5)),
        color=alt.Color("state:N", scale=alt.Scale(domain=list(names.values()), range=[BLUE, PINK])),
        order="order:Q",
        tooltip=[alt.Tooltip("herd:N", title="Herd"), alt.Tooltip("state:N", title="At the time she was"),
                 alt.Tooltip("visits:Q", title="Average visits", format=".1f")])
    text = alt.Chart(totals).mark_text(align="left", dx=8, fontSize=15, fontWeight="bold", color=INK).encode(
        y=y, x="visits:Q", text="text:N")
    return _finish((bars + text).properties(width="container", height=46 * len(totals) + 155))


def proposals(data):
    """data: DataFrame with columns proposal, visits (in display order)."""
    y = alt.Y("proposal:N", sort=None, title=None,
              axis=alt.Axis(labelFontSize=15, labelColor=INK, labelLimit=230, ticks=False, domain=False))
    bars = alt.Chart(data).mark_bar(size=24, cornerRadiusEnd=4, color=PINK).encode(
        y=y, x=alt.X("visits:Q", title="average visits needed",
                     scale=alt.Scale(domain=[0, data["visits"].max() * 1.12], nice=False),
                     axis=alt.Axis(format=",d", tickCount=5)),
        tooltip=[alt.Tooltip("proposal:N", title="Proposal"),
                 alt.Tooltip("visits:Q", title="Average visits", format=",.0f")])
    text = bars.mark_text(align="left", dx=8, fontSize=15, fontWeight="bold", color=INK).encode(
        text=alt.Text("visits:Q", format=",.0f"))
    return _finish((bars + text).properties(width="container", height=46 * len(data) + 90))


# --- Act two ---
GREEN, FAINT = "#1f7a4d", "#c9b5bd"


def heat_calendar(stay, bio):
    """Every heat of the stay. One row per female, in the order they became pregnant."""
    who, start, stop = stay["heats"]
    mated = {}
    for when, female, took, _ in stay["matings"]:
        heat = np.flatnonzero((who == female) & (start <= when) & (stop > when))[0]
        mated[heat] = "mated, pregnant" if took else "mated, didn't take"
    pregnant_at = {female: when for when, female, took, _ in stay["matings"] if took}
    names = ["mated, pregnant", "mated, didn't take", "missed"]
    order = sorted(range(bio.n_females), key=lambda f: (pregnant_at.get(f, 1e9), f))
    row = {female: i for i, female in enumerate(order)}
    data = pd.DataFrame([{
        "row": row[w], "row2": row[w] + 0.86, "from": max(a, 0) / 24 + 1, "to": min(b, bio.days * 24) / 24 + 1,
        "what": mated.get(i, "missed"), "hours": b - a}
        for i, (w, a, b) in enumerate(zip(who, start, stop)) if pregnant_at.get(w, 1e9) >= a])
    x = alt.X("from:Q", title="day", scale=alt.Scale(domain=[1, bio.days + 1], nice=False),
              axis=alt.Axis(grid=False, tickMinStep=1, format="d"))
    chart = alt.Chart(data).mark_rect(cornerRadius=1).encode(
        x=x, x2="to:Q", y2="row2:Q",
        y=alt.Y("row:Q", title=f"{bio.n_females} females", axis=alt.Axis(labels=False, ticks=False, grid=False),
                scale=alt.Scale(domain=[bio.n_females, 0], nice=False)),
        color=alt.Color("what:N", scale=alt.Scale(domain=names, range=[PINK, BLUE, FAINT])),
        tooltip=[alt.Tooltip("what:N", title="This heat was"), alt.Tooltip("from:Q", title="Began on day", format=".1f"),
                 alt.Tooltip("hours:Q", title="Lasted (hours)", format=".1f")])
    return _finish(chart.properties(width="container", height=560))


def litters_over_time(curves, reported):
    """curves: {stamina: average litters by the end of each day}; reported: (low, high) litters in the press."""
    names, colours = list(curves), [BLUE, PINK, GREEN]
    days = len(next(iter(curves.values())))
    data = pd.concat([pd.DataFrame({"day": np.arange(days + 1), "litters": np.r_[0, y], "stamina": name})
                      for name, y in curves.items()])
    top = max(data["litters"].max(), reported[1]) * 1.08
    x = alt.X("day:Q", title="days before anybody noticed", axis=alt.Axis(grid=False, format="d", tickMinStep=1),
              scale=alt.Scale(domain=[0, days], nice=False))
    y = alt.Y("litters:Q", title="average litters started", axis=alt.Axis(tickCount=5),
              scale=alt.Scale(domain=[0, top], nice=False))
    colour = alt.Color("stamina:N", scale=alt.Scale(domain=names, range=colours))
    band = pd.DataFrame({"low": [reported[0]], "high": [reported[1]], "end": [days],
                         "text": [f"reported: {reported[0]:.0f} to {reported[1]:.0f}"]})
    area = alt.Chart(band).mark_rect(color=FAINT, opacity=.4).encode(y=alt.Y("low:Q"), y2="high:Q")
    label = alt.Chart(band).mark_text(align="right", dx=-4, dy=-5, baseline="bottom", fontSize=14, fontWeight="bold",
                                      color=INK).encode(x="end:Q", y="high:Q", text="text:N")
    lines = alt.Chart(data).mark_line(strokeWidth=2).encode(x=x, y=y, color=colour)
    near = alt.selection_point(nearest=True, on="pointermove", fields=["day"], empty=False, clear="pointerout")
    dots = alt.Chart(data).mark_point(size=80, filled=True, stroke="#fff", strokeWidth=2).encode(
        x=x, y=y, color=colour, opacity=alt.condition(near, alt.value(1), alt.value(0)),
        tooltip=[alt.Tooltip("stamina:N", title="Randy"), alt.Tooltip("day:Q", title="After day"),
                 alt.Tooltip("litters:Q", title="Average litters", format=".1f")]).add_params(near)
    return _finish(alt.layer(area, lines, label, dots).properties(width="container", height=400))


def what_if(data):
    """data: DataFrame with columns change, litters (in display order)."""
    y = alt.Y("change:N", sort=None, title=None,
              axis=alt.Axis(labelFontSize=15, labelColor=INK, labelLimit=230, ticks=False, domain=False))
    bars = alt.Chart(data).mark_bar(size=24, cornerRadiusEnd=4, color=PINK).encode(
        y=y, x=alt.X("litters:Q", title="average litters", axis=alt.Axis(tickCount=5),
                     scale=alt.Scale(domain=[0, max(1, data["litters"].max() * 1.12)], nice=False)),
        tooltip=[alt.Tooltip("change:N", title="If"), alt.Tooltip("litters:Q", title="Average litters", format=".1f")])
    text = bars.mark_text(align="left", dx=8, fontSize=15, fontWeight="bold", color=INK).encode(
        text=alt.Text("litters:Q", format=".0f"))
    return _finish((bars + text).properties(width="container", height=46 * len(data) + 90))
