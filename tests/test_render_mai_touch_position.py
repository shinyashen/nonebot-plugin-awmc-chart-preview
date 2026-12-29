"""落雪 chart-touch-position.test.ts，031dc81，MIT 见 LICENSE.lxns。"""

import math
from types import SimpleNamespace

import pytest


@pytest.mark.parametrize("mode", ["none", "horizontal", "vertical", "rotate180"])
def test_sensors(mode):
    from nonebot_plugin_awmc_chart_preview.maimai.render.touch_renderer import (
        touch_sensor_point,
    )

    for zone, distance in {"A": 400, "B": 220, "D": 410, "E": 310}.items():
        for sensor in range(1, 9):
            angle = math.radians((sensor - 1) * 45 + (22.5 if zone in "AB" else 0))
            x = math.sin(angle) * distance * 300 / 480
            y = -math.cos(angle) * distance * 300 / 480
            if mode in {"horizontal", "rotate180"}:
                x = -x
            if mode in {"vertical", "rotate180"}:
                y = -y
            assert touch_sensor_point(
                f"{zone}{sensor}", 350, 320, 300, mode
            ) == pytest.approx((350 + x, 320 + y), abs=5e-9)
    for center in ("C", "C1", "C2"):
        assert touch_sensor_point(center, 350, 320, 300, mode) == (350, 320)


def test_renderer_context():
    from nonebot_plugin_awmc_chart_preview.maimai.render.notes import _Note
    from nonebot_plugin_awmc_chart_preview.maimai.render.touch_renderer import (
        _TouchRenderer,
        touch_sensor_point,
    )

    r = _TouchRenderer(
        SimpleNamespace(config=SimpleNamespace(mirror_mode="horizontal")),
        panel=(350, 320, 300),
    )
    assert r.position(
        _Note("touch", 0, 0, sensor="A", touch_num=1)
    ) == touch_sensor_point("A1", 350, 320, 300, "horizontal")
