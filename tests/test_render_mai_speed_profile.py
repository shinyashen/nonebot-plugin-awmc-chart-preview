"""流速标定的指令、缓存及渲染隔离。"""

from concurrent.futures import ThreadPoolExecutor

import pytest


def test_profile_defaults_and_cache(monkeypatch):
    from nonebot_plugin_awmc_chart_preview import preview, matchers
    from nonebot_plugin_awmc_chart_preview.config import Config, plugin_config

    assert Config().awmc_chart_preview_speed_profile == "majdata"
    with pytest.raises(ValueError, match="speed_profile"):
        Config.model_validate({"awmc_chart_preview_speed_profile": "other"})
    monkeypatch.setattr(plugin_config, "awmc_chart_preview_speed_profile", "majdata")
    assert matchers._parse_args("紫199")[3] == 7
    old = preview._render_fingerprint(7)
    monkeypatch.setattr(plugin_config, "awmc_chart_preview_speed_profile", "lxns")
    assert matchers._parse_args("紫199")[3] == 6
    assert matchers._parse_args("紫199 9.75")[3] == 9
    assert preview._render_fingerprint(7) != old


def test_profiles_concurrent():
    from nonebot_plugin_awmc_chart_preview.maimai.render import RenderConfig

    with ThreadPoolExecutor(2) as pool:
        configs = list(
            pool.map(
                lambda p: RenderConfig.create(speed_profile=p), ["majdata", "lxns"] * 4
            )
        )
    for maj, lx in zip(configs[::2], configs[1::2], strict=True):
        assert maj == RenderConfig.create(hi_speed=7)
        assert lx.approach_ms == pytest.approx(625)
        assert lx.touch_approach_ms == pytest.approx(562.5)
        assert lx.hi_speed == pytest.approx(3.6)
        assert lx != maj
