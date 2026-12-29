"""AWMC 谱面预览：谱面预览子插件。

指令：
- `谱面预览 <难度色>+<歌名/别名/id>`——按当前游戏视图自动分派：
  舞萌与中二均输出动态谱面预览视频；中二动态渲染失败时尝试静态叠图降级。

内部结构：``matchers`` 定义指令入口；``preview`` 负责难度词解析、
曲目定位与「抓取 → 解析 → 渲染 → 缓存」编排；跨容器大媒体由官方
``nonebot-plugin-filehost`` 临时托管后发送 URL。
"""

import sys
from pathlib import Path

from nonebot import logger, require, get_driver
from nonebot.plugin import PluginMetadata

# 整仓 clone 时只扫描 src，worker 必须能由 spawn 单独导入。
_worker_root = Path(__file__).resolve().parents[2] / "worker"
if (_worker_root / "awmc_chu_worker").is_dir() and str(_worker_root) not in sys.path:
    sys.path.append(str(_worker_root))

require("nonebot_plugin_awmc_helper")
require("nonebot_plugin_localstore")
require("nonebot_plugin_filehost")

__plugin_meta__ = PluginMetadata(
    name="AWMC 谱面预览",
    description="按当前游戏输出舞萌或中二动态谱面预览视频",
    usage=(
        "谱面预览 <难度色>+<歌名/别名/id>\n"
        "按当前游戏视图自动切换：舞萌输出动态谱面视频；"
        "中二输出动态谱面视频（失败时尝试静态谱面图降级）\n"
        "舞萌可选：谱面流速、时间范围\n"
        "难度色：绿/黄/红/紫/白（宴谱用 宴+<6 位 diff_id>），"
        "缺省难度色按紫（MASTER）查询\n"
        "中二难度色：绿/黄/红/紫/黑/WE（缺省紫=MASTER）"
    ),
    type="application",
    homepage="https://github.com/shinyashen/nonebot-plugin-awmc-chart-preview",
)

from .matchers import chart_preview  # noqa: F401


@get_driver().on_startup
async def _check_ffmpeg() -> None:
    """启动时探测 ffmpeg 可用性/编码器/滤镜，缺失时写日志提示部署方。"""
    from nonebot_plugin_awmc_chart_preview.config import plugin_config
    from nonebot_plugin_awmc_chart_preview.maimai.render import (
        FFmpegUnavailableError,
        check_ffmpeg,
    )

    if not plugin_config.awmc_chart_preview_enabled:
        return
    try:
        status = check_ffmpeg(plugin_config.awmc_chart_preview_ffmpeg)
    except FFmpegUnavailableError as exc:
        logger.warning(f"谱面预览不可用：{exc}")
        return
    if status.missing:
        logger.warning(
            "谱面预览用的 ffmpeg 缺少 {}（{}）：渲染/混音会失败，请换完整构建"
            "或配置 awmc_chart_preview_ffmpeg".format(
                "、".join(status.missing), status.version
            )
        )
    else:
        logger.debug(f"谱面预览 ffmpeg 就绪：{status.version}（{status.path}）")
