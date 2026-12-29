"""在干净进程验证 helper 独立加载、整仓发现、停用与 wheel 安装。"""

import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import nonebot

PLUGIN = "nonebot_plugin_awmc_chart_preview"
HELPER = "nonebot_plugin_awmc_helper"


def verify(mode: str) -> None:
    repo = Path(__file__).resolve().parents[1]
    with TemporaryDirectory() as temp:
        os.chdir(temp)
        disabled = {"chart_preview"} if mode == "disabled" else set()
        if mode in ("clone", "disabled"):
            Path("awmc_plugins").mkdir()
            Path("awmc_plugins/preview").symlink_to(repo, target_is_directory=True)
        nonebot.init(
            awmc_disabled_plugins=disabled,
            awmc_startup_tasks=False,
            awmc_static_path=Path(temp),
            localstore_use_cwd=True,
        )
        assert nonebot.load_plugin(HELPER)
        if mode == "wheel":
            assert nonebot.load_plugin(PLUGIN)
        from nonebot_plugin_awmc_helper.core.help import help_registry
        from nonebot_plugin_awmc_helper.plugin_loader import discover_extra_plugins

        enabled = mode in ("clone", "wheel")
        assert bool(nonebot.get_plugin(PLUGIN)) == enabled
        assert bool(help_registry.lookup_command("谱面预览")) == enabled
        assert nonebot.get_plugin("awmc_chu_worker") is None
        if mode in ("clone", "disabled"):
            assert [m for _, m, _ in discover_extra_plugins(Path("awmc_plugins"))] == [
                PLUGIN
            ]
        if enabled:
            import awmc_chu_worker

            module = Path(sys.modules[PLUGIN].__file__ or "").resolve()
            assert module.is_relative_to(repo / "src") == (mode == "clone")
            assert awmc_chu_worker.RenderJob
        print("OK", mode)  # noqa: T201


if __name__ == "__main__":
    verify(sys.argv[1])
