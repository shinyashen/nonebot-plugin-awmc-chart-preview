"""落雪 chart-touch-order.test.ts，031dc81。MA2 记录用例归 helper。"""

import json
from pathlib import Path
from dataclasses import replace
from unittest.mock import Mock

import pytest

CASES = json.loads(
    (Path(__file__).parent / "data/touch-sorting-native.json").read_text()
)["groupCases"]
BODY = "Cf/B2h[4:1]/B3h[4:1]/E3h[4:1]/B6h[4:1]/B7h[4:1]/E7h[4:1]"


def prepared(body):
    from nonebot_plugin_awmc_helper.core.render.chart_notes import parse_site_chart

    from nonebot_plugin_awmc_chart_preview.maimai.render.notes import _map_notes

    chart = parse_site_chart("&bpm=120\n&inote_2=" + body)[2]
    return chart, _map_notes(chart)


def indices(body):
    from nonebot_plugin_awmc_chart_preview.maimai.render.notes import (
        _touch_position_name,
    )

    return [
        (_touch_position_name(n), n.src_index)
        for n in prepared(body)[1]
        if n.kind.startswith("touch")
    ]


def test_renderer_meta():
    rows = indices(BODY)
    assert sorted(rows, key=lambda r: r[1]) == list(
        zip(["C", "B2", "B3", "E3", "B6", "B7", "E7"], range(7), strict=True)
    )
    from nonebot_plugin_awmc_chart_preview.maimai.render.notes import _Note

    assert _Note("touch", 0, 0).src_index is None


def test_complete_chart():
    assert indices("1h[4:1]/Cf/B2h[4:1]/2/B3h[4:1]/E3h[4:1]")[1:] == [
        ("B2", 2),
        ("B3", 4),
        ("E3", 5),
    ]


def test_token_order():
    assert [p for p, _ in sorted(indices(BODY)[1:4], key=lambda r: r[1])] == [
        "B2",
        "B3",
        "E3",
    ]


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["name"])
def test_ranks(case):
    from nonebot_plugin_awmc_chart_preview.maimai.render.touch_order import (
        TouchDrawOrder,
    )

    order = TouchDrawOrder()
    for notes in (case["notes"], case["notes"][::-1]):
        assert order.resolve(notes) == case["expected"]


def test_cache_seek():
    from nonebot_plugin_awmc_chart_preview.maimai.render.touch_order import (
        TouchDrawOrder,
    )

    notes = CASES[0]["notes"]
    order = TouchDrawOrder()
    first = order.resolve(notes)
    assert (
        order.resolve(
            [dict(n, registeredAtMs=n["registeredAtMs"] + 500) for n in notes]
        )
        is first
    )
    before, after = Mock(), Mock()
    for draw in (before, after):
        order.flush([dict(n, draw=draw) for n in notes])
    assert before.call_count == len(first)
    assert after.call_args_list == before.call_args_list
    assert order.resolve(notes[1:]) is not first
    assert order.resolve([]) == []
    assert order.resolve(notes) == first


def test_registration_order():
    from nonebot_plugin_awmc_chart_preview.maimai.render.touch_order import (
        TouchDrawOrder,
    )

    order = TouchDrawOrder()
    groups = {c["name"]: c for c in CASES}
    first = order.resolve(groups["same-launcher"]["notes"])
    updated = groups["registration-order"]
    assert order.resolve(updated["notes"]) is not first
    assert order.resolve(updated["notes"]) == updated["expected"]


def renderer(body, **kwargs):
    from nonebot_plugin_awmc_chart_preview.maimai.render.canvas import _Canvas
    from nonebot_plugin_awmc_chart_preview.maimai.render.note_renderer import _Renderer
    from nonebot_plugin_awmc_chart_preview.maimai.render.render_config import (
        DEFAULT_CONFIG,
    )
    from nonebot_plugin_awmc_chart_preview.maimai.render.touch_renderer import (
        _TouchRenderer,
    )

    site, notes = prepared(body)
    config = replace(
        DEFAULT_CONFIG, hi_speed=6, approach_ms=1000, touch_approach_ms=900, **kwargs
    )
    return _TouchRenderer(_Renderer(notes, site, [], config)), _Canvas(config), notes[0]


@pytest.mark.parametrize(
    ("mode", "position"),
    [("none", "B2"), ("horizontal", "B7"), ("vertical", "B3"), ("rotate180", "B6")],
)
def test_enqueue(mode, position):
    r, c, n = renderer(
        "B2h[4:1]", mirror_mode=mode, playback_speed=2, always_keep_hi_speed=True
    )
    n.src_index = 7
    n.hi_speed = 0.5
    entry = n.timing - r.approach(n)
    assert r.collect(c, n, entry - 1) is None
    cmd = r.collect(c, n, entry)
    assert (cmd["position"], cmd["sourceIndex"], cmd["registeredAtMs"]) == (
        position,
        7,
        entry,
    )
    assert entry == n.timing - 3600


@pytest.mark.parametrize("queued", [False, True])
def test_ddr_petals(queued, monkeypatch):
    from nonebot_plugin_awmc_chart_preview.maimai.render import sprites

    r, c, n = renderer("Ch[4:1]", ddr_color_mode=True)
    gradient = Mock(wraps=sprites._multi_stop_gradient)
    monkeypatch.setattr(sprites, "_multi_stop_gradient", gradient)
    cmd = r.collect(c, n, n.timing)
    if queued:
        r.order.flush([cmd])
    else:
        r.draw(c, n, n.timing)
    assert gradient.call_count == 4
    assert sorted(
        (1 if x1 > x0 else -1, 1 if y1 > y0 else -1)
        for (_, x0, y0, x1, y1, _), _kw in gradient.call_args_list
    ) == [(-1, -1), (-1, 1), (1, -1), (1, 1)]
