# AWMC 谱面预览

NoneBot2 第三方扩展。按 AWMC 当前游戏视图分派同一条指令，舞萌输出动态视频，中二优先动态视频，失败时尝试静态图。

## 安装

需要 Python 3.10 以上、[AWMC Helper](https://github.com/shinyashen/nonebot-plugin-awmc-helper) 的拆仓版
（最低已验证提交 `e7b2f08`）。旧版同为 0.1.0，不能仅按版本号判断。先同步升级两个仓库。

- 目录加载时，将本仓整仓检出到 Bot 工作目录的 `awmc_plugins/nonebot-plugin-awmc-chart-preview/`，保留 `src/` 和 `worker/`，并在宿主解释器安装依赖。
- 用 wheel 时，先安装对应 helper，安装本仓 wheel 后将 `nonebot_plugin_awmc_chart_preview` 加入 NoneBot 加载列表。不要同时使用两种加载方式。
- 宿主使用 Pydantic v2 时，FileHost 固定到 `nonebot/plugin-filehost@e8d5bd823a4b82acad34497e5e60012599d26ba3`，与本仓 uv.lock 一致。协议端必须能访问 NoneBot 临时 URL。
- 配置 helper 的 `AWMC_STATIC_PATH`。安装含 libx264、AAC、amix、loudnorm 的 FFmpeg。Debian 12 中二无头渲染需要 `libegl1 libegl-mesa0 libgles2 libgl1-mesa-dri`，可通过 llvmpipe 在 CPU 运行。
- 使用目录加载时，将模块名或旧名称 `chart_preview` 加入 `AWMC_DISABLED_PLUGINS` 可以停用。卸载扩展不影响曲库和绑定。

## 指令

```text
谱面预览 紫199
谱面预览 紫199 7.5 0:35-1:20
谱面预览 宴+<六位谱面ID>
谱面预览 WE+<中二曲目ID>
```

舞萌支持绿、黄、红、紫、白和宴，中二支持绿、黄、红、紫、黑和 WE。普通查询省略难度时默认紫谱。流速与时间段仅适用于舞萌。

## 部署配置

原有环境变量继续生效。新增的 `AWMC_CHART_PREVIEW_SPEED_PROFILE` 默认使用 Majdata 标定（7.0），设为 `lxns` 则采用落雪标定（6.0，范围 3–9）。两种标定分别生成缓存。

| 变量 | 默认值 | 用途 |
|---|---|---|
| `AWMC_CHART_PREVIEW_SPEED_PROFILE` | `"majdata"` | 舞萌流速标定 |
| `AWMC_CHART_PREVIEW_ENABLED` | `True` | 启用预览 |
| `AWMC_CHART_PREVIEW_LIMIT_SECONDS` | `0` | 单视频时长上限（秒，0为整曲） |
| `AWMC_CHART_PREVIEW_CACHE_MB` | `800` | 缓存上限（MB） |
| `AWMC_CHART_PREVIEW_FFMPEG` | `None` | FFmpeg路径（默认搜索PATH） |
| `AWMC_CHART_PREVIEW_WORKERS` | `0` | 舞萌渲染线程数（0为自动） |
| `AWMC_CHART_PREVIEW_SUPERSAMPLE` | `1.5` | 舞萌超采样倍率 |
| `AWMC_CHART_PREVIEW_FPS` | `30` | 舞萌帧率 |
| `AWMC_CHUNITHM_CHART_PREVIEW_FPS` | `60` | 中二帧率 |
| `AWMC_CHUNITHM_CHART_PREVIEW_TIMEOUT_SECONDS` | `900` | 中二任务超时（秒） |
| `AWMC_CHART_PREVIEW_HIT_SOUNDS` | `True` | 打击音效 |
| `AWMC_CHART_PREVIEW_SOUND_OFFSET_MS` | `-50.0` | 打击音效偏移（毫秒） |
| `AWMC_CHART_PREVIEW_PREROLL_MEASURES` | `2` | 片段前置小节数 |
| `AWMC_CHART_PREVIEW_LOUDNESS_LUFS` | `-16.0` | 音频目标响度（LUFS） |
| `AWMC_CHART_PREVIEW_MOANT_FALLBACK` | `True` | Moant备用源 |
| `AWMC_CHART_PREVIEW_SIMAIHUB_FALLBACK` | `True` | SimaiHub备用源 |

缓存位于 localstore 的扩展目录。首次访问尝试用硬链接复用旧引擎及静态资源，仍执行版本或 HTTP 校验。旧视频的源码指纹已改变，按需重新渲染。原目录留作回滚，确认无需回滚后再清理。

## 开发与验收

两个仓库放在同一父目录，helper 文件夹名称为 `nonebot-plugin-awmc-helper`。在本仓运行 `uv sync --locked`、`uv run poe test`、`uv run ruff check .`、`uv run ruff format --check .` 和 `uvx basedpyright`。黄金帧测试需要将 `AWMC_STATIC_PATH` 指向已有素材包。

[落雪测试映射及差异记录](docs/upstream-tests.md)列出原始测试、上游提交和 Python 用例。上游 MIT 授权见 [LICENSE.lxns](LICENSE.lxns)。
