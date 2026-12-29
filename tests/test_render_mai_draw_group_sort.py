"""落雪 chart-draw-group-sort.test.ts，031dc81，MIT 见 LICENSE.lxns。"""

import json
from pathlib import Path

import pytest

CASES = json.loads(
    (Path(__file__).parent / "data/touch-sorting-native.json").read_text()
)["sortCases"]


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["name"])
def test_permutation(case):
    from nonebot_plugin_awmc_chart_preview.maimai.render.touch_order import (
        sort_draw_group,
    )

    rows = [(k, i) for i, k in enumerate(case["keys"])]
    sort_draw_group(rows)
    assert [i for _, i in rows] == case["expected"]


def test_signed_order():
    from nonebot_plugin_awmc_chart_preview.maimai.render.touch_order import (
        _sort_key as key,
    )

    assert key(-32768, -32768) == 0
    assert key(32767, 32767) == 0xFFFFFFFF
    assert key(4, 32768) == key(4, -32768)
    assert key(4, -32769) == key(4, 32767)
    assert key(5, -32768) > key(4, 32767)
