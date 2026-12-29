"""谱面预览部署配置。"""

from typing import Literal

from nonebot import get_plugin_config
from pydantic import BaseModel


class Config(BaseModel):
    awmc_chart_preview_speed_profile: Literal["majdata", "lxns"] = "majdata"
    awmc_chart_preview_enabled: bool = True
    # 谱面预览单视频渲染时长上限（秒，0=整曲；QQ 对长视频有压缩/限制风险，
    # 可设 60 只渲染前 60 秒）
    awmc_chart_preview_limit_seconds: int = 0
    # 谱面预览渲染缓存总量上限（MB，超限按最旧清理）
    awmc_chart_preview_cache_mb: int = 800
    # 谱面预览 ffmpeg 可执行文件（命令名或绝对路径；空=从 PATH 自动查找）
    awmc_chart_preview_ffmpeg: str | None = None
    # 谱面预览分帧渲染线程数（0=自动：上限 4；1=串行）
    awmc_chart_preview_workers: int = 0
    # 谱面预览超采样倍率（画质档）：2.0=最清、1.5=肉眼几乎无感但整曲快约
    # 1.7 倍（默认）、1.0=最快（边缘锯齿可见）。有效范围 1.0-2.0
    awmc_chart_preview_supersample: float = 1.5
    # 谱面预览输出帧率（30=站内一致；24/20 更省渲染时间，静态画质不变）
    awmc_chart_preview_fps: int = 30
    # 中二动态谱面输出帧率；页面实时语义为 60，性能档可设 30
    awmc_chunithm_chart_preview_fps: int = 60
    # 中二动态谱面单任务总超时（秒，含等待排队；0=不设应用层超时）
    awmc_chunithm_chart_preview_timeout_seconds: int = 900
    # 谱面预览打击音效（站内 AnswerSound 采样混音，接近实机打击感）
    awmc_chart_preview_hit_sounds: bool = True
    # 谱面预览打击音效偏移（ms）：负值提前触发，站内默认 -50（音效偏移滑块 0）
    awmc_chart_preview_sound_offset_ms: float = -50.0
    # 谱面预览片段的前置空小节数（音乐先放、画面不渲染音效，0=关闭）
    awmc_chart_preview_preroll_measures: int = 2
    # 谱面预览音频响度目标（LUFS，两遍 loudnorm 线性增益，TP ≤ -1.5 dBTP）
    awmc_chart_preview_loudness_lufs: float = -16.0
    # 谱面预览落雪 404 时回退第三方谱面镜像（dw.moant.cn 个人服务，仅补
    # 谱面文本、不换音频/音效；.env 名 AWMC_CHART_PREVIEW_MOANT_FALLBACK）
    awmc_chart_preview_moant_fallback: bool = True
    # 谱面预览最后一级兜底：assets2/moant 双缺时回退 SimaiHub（simaihub.dev，
    # 落雪系之外的独立基建灾难恢复源；zip 包较大仅兜底路径使用。
    # .env 名 AWMC_CHART_PREVIEW_SIMAIHUB_FALLBACK）
    awmc_chart_preview_simaihub_fallback: bool = True


plugin_config: Config = get_plugin_config(Config)
