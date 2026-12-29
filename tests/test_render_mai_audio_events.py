"""落雪 chart-audio-events.test.ts，031dc81，MIT 见 LICENSE.lxns。"""

from math import inf
from types import SimpleNamespace

import pytest


def note(kind, time=0, **attrs):
    from nonebot_plugin_awmc_helper.core.render.chart_notes import ChartNote

    return ChartNote(
        kind,
        "C1" if kind.startswith("touch") else 1,
        0,
        time,
        measure=1,
        bpm=120,
        **attrs,
    )


def slide(time=0, paths=((0, 500, False),), **attrs):
    from nonebot_plugin_awmc_helper.core.render.chart_notes import SlidePart

    return note(
        "slide",
        time,
        parts=[SlidePart([], d, t, b) for d, t, b in paths],
        is_split_slide=len(paths) > 1,
        duration_ms=500,
        **attrs,
    )


def events(*notes):
    from nonebot_plugin_awmc_chart_preview.maimai.audio import (
        _fill_gaps,
        _collect_events,
    )

    rows = _collect_events(SimpleNamespace(notes=notes))
    _fill_gaps(rows)
    return {e["time_ms"]: e for e in rows}


def check(row, **expected):
    assert {k: row[k] for k in expected} == expected


def test_break_layer():
    e = events(note("break"), note("tap", 1000))
    check(e[0], base=True, break_judge=True, tap_judge=False)
    check(e[1000], break_judge=False, tap_judge=True)


@pytest.mark.parametrize(
    ("kind", "br"), [("hold", True), ("hold", False), ("slide", True), ("slide", False)]
)
def test_heads(kind, br):
    n = (
        slide(is_start_break=br)
        if kind == "slide"
        else note("hold-start", is_break_hold=br)
    )
    check(events(n)[0], base=True, break_judge=br, tap_judge=not br)


def test_launch():
    e = events(slide(paths=[(250, 500, False)]))
    check(e[0], slide=False)
    check(e[250], slide=True, base=False)


def test_one_beat_fallback():
    check(events(slide(paths=[]))[500], slide=True)


def test_headless():
    e = events(slide(paths=[(250, 500, False)], is_headless=True))
    check(e[0], base=False)
    check(e[250], slide=True)


def test_split():
    e = events(slide(paths=[(d, 500, False) for d in (250, 250, 400)]))
    assert [t for t, r in e.items() if r["slide"]] == [250, 400]


def test_ex():
    e = events(
        note("tap", is_ex=True),
        note("break", 1000, is_ex=True),
        note("hold-start", 2000, is_ex=True),
    )
    check(e[0], ex_judge=True, tap_judge=False)
    check(e[1000], break_judge=True, ex_judge=False)
    check(e[2000], ex_judge=True, tap_judge=False)


def test_firework():
    e = events(note("touch", has_firework=True), note("touch", 500))
    check(e[0], firework=True, touch=False)
    check(e[500], firework=False, touch=True)


def test_touch_bed():
    e = events(
        note("touch-hold-start", duration_ms=800),
        note("touch-hold-start", duration_ms=1200),
        note("touch-hold-end", 1200, has_firework=True),
    )
    check(e[0], touch=True, touch_hold=True, touch_hold_ms=1200)
    check(e[1200], touch_hold_end_firework=True, touch_hold_end=False)


def test_release():
    check(events(note("hold-end", 500))[500], hold_end=True, tap_judge=False)


def test_cheer():
    e = events(slide(paths=[(250, 600, False), (250, 900, True)]))
    check(e[250], slide=True, break_slide=True)
    check(e[1150], break_slide_cheer=True)
    assert not any(r["break_slide_cheer"] and t == 850 for t, r in e.items())


def test_gaps():
    paths = [(100, 500, False)]
    e = events(note("break"), slide(paths=paths), note("break", 300), slide(500, paths))
    assert [e[t]["break_gap"] for t in (0, 300)] == [300, inf]
    assert [e[t]["slide_gap"] for t in (100, 600)] == [500, inf]


def test_ex_gaps():
    e = events(
        note("tap", is_ex=True),
        note("touch-hold-start", 100, duration_ms=2000),
        note("tap", 400, is_ex=True),
        note("touch-hold-start", 900, duration_ms=500),
    )
    assert [e[t]["ex_gap"] for t in (0, 400)] == [400, inf]
    assert [e[t]["touch_hold_gap"] for t in (100, 900)] == [800, inf]
