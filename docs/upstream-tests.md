# 舞萌上游用例对照

基准为 [Lxns-Network/maimai-prober-frontend 031dc81](https://github.com/Lxns-Network/maimai-prober-frontend/tree/031dc81a662cd56c77a199fa84e220b5d54f76c3)。
在仓库根目录执行 `vitest run packages/maimai-chart-engine/tests tests/maimai-buddy-preview.test.ts`，5 个文件共 66 项通过。
除根目录的 BUDDY 用例外，源文件均在 `packages/maimai-chart-engine/tests/`。
排序数据使用同版本的 `fixtures/touch-sorting-native.json`。授权见 LICENSE.lxns。

首次直跑 17 项通过，49 项失败。其中 40 项缺少独立排序、缓存、几何或链接选择接口（含 MA2 索引），6 项缺少可注入的播放器配置，3 项是无头事件、一拍回退和未注册序号语义差异。
补齐接口后，分组用例暴露 layer 5 的占位键遗漏源序号偏移，修复后全部通过。
保留现有 Majdata 默认流速与黄金帧。测试覆盖 DDR 模式下长押花瓣绘制次数及方向，不代表完整 DDR 皮肤或全部 MA2 格式已支持。

| 上游文件 | 展开后的用例 | 仓库 | pytest 节点 |
|---|---|---|---|
| `maimai-buddy-preview.test.ts` | opens each BUDDY link on its own track and keeps the side in a shared link | helper | `test_core_mai_buddy_preview.py::test_buddy_link_tracks` |
| `maimai-buddy-preview.test.ts` | still resolves an ordinary difficulty index and defaults to the highest available | helper | `test_core_mai_buddy_preview.py::test_ordinary_index_and_default` |
| `chart-draw-group-sort.test.ts` | matches the captured permutation: equal-0 | preview | `test_render_mai_draw_group_sort.py::test_permutation[equal-0]` |
| `chart-draw-group-sort.test.ts` | matches the captured permutation: equal-1 | preview | `test_render_mai_draw_group_sort.py::test_permutation[equal-1]` |
| `chart-draw-group-sort.test.ts` | matches the captured permutation: random-31 | preview | `test_render_mai_draw_group_sort.py::test_permutation[random-31]` |
| `chart-draw-group-sort.test.ts` | matches the captured permutation: equal-32 | preview | `test_render_mai_draw_group_sort.py::test_permutation[equal-32]` |
| `chart-draw-group-sort.test.ts` | matches the captured permutation: random-32 | preview | `test_render_mai_draw_group_sort.py::test_permutation[random-32]` |
| `chart-draw-group-sort.test.ts` | matches the captured permutation: random-65 | preview | `test_render_mai_draw_group_sort.py::test_permutation[random-65]` |
| `chart-draw-group-sort.test.ts` | matches the captured permutation: equal-66 | preview | `test_render_mai_draw_group_sort.py::test_permutation[equal-66]` |
| `chart-draw-group-sort.test.ts` | matches the captured permutation: random-66 | preview | `test_render_mai_draw_group_sort.py::test_permutation[random-66]` |
| `chart-draw-group-sort.test.ts` | matches the captured permutation: organ-pipe-100 | preview | `test_render_mai_draw_group_sort.py::test_permutation[organ-pipe-100]` |
| `chart-draw-group-sort.test.ts` | matches the captured permutation: TouchBLayer | preview | `test_render_mai_draw_group_sort.py::test_permutation[TouchBLayer]` |
| `chart-draw-group-sort.test.ts` | matches the captured permutation: TouchELayer | preview | `test_render_mai_draw_group_sort.py::test_permutation[TouchELayer]` |
| `chart-draw-group-sort.test.ts` | matches the captured permutation: mixed-TouchBLayer | preview | `test_render_mai_draw_group_sort.py::test_permutation[mixed-TouchBLayer]` |
| `chart-draw-group-sort.test.ts` | matches the captured permutation: mixed-TouchELayer | preview | `test_render_mai_draw_group_sort.py::test_permutation[mixed-TouchELayer]` |
| `chart-draw-group-sort.test.ts` | matches the captured permutation: mixed-TouchCLayer | preview | `test_render_mai_draw_group_sort.py::test_permutation[mixed-TouchCLayer]` |
| `chart-draw-group-sort.test.ts` | encodes signed 16-bit layer orders as unsigned keys | preview | `test_render_mai_draw_group_sort.py::test_signed_order` |
| `chart-touch-position.test.ts` | places every sensor at its measured offset with none mirroring | preview | `test_render_mai_touch_position.py::test_sensors[none]` |
| `chart-touch-position.test.ts` | places every sensor at its measured offset with horizontal mirroring | preview | `test_render_mai_touch_position.py::test_sensors[horizontal]` |
| `chart-touch-position.test.ts` | places every sensor at its measured offset with vertical mirroring | preview | `test_render_mai_touch_position.py::test_sensors[vertical]` |
| `chart-touch-position.test.ts` | places every sensor at its measured offset with rotate180 mirroring | preview | `test_render_mai_touch_position.py::test_sensors[rotate180]` |
| `chart-touch-position.test.ts` | feeds the renderer context into the shared geometry | preview | `test_render_mai_touch_position.py::test_renderer_context` |
| `chart-touch-order.test.ts` | paints each DDR petal once with queued rendering false | preview | `test_render_mai_touch_order.py::test_ddr_petals[False]` |
| `chart-touch-order.test.ts` | paints each DDR petal once with queued rendering true | preview | `test_render_mai_touch_order.py::test_ddr_petals[True]` |
| `chart-touch-order.test.ts` | retains distinct source indices through main renderer preparation | preview | `test_render_mai_touch_order.py::test_renderer_meta` |
| `chart-touch-order.test.ts` | matches captured group ranks: user-row | preview | `test_render_mai_touch_order.py::test_ranks[user-row]` |
| `chart-touch-order.test.ts` | matches captured group ranks: runtime-mixed-touch | preview | `test_render_mai_touch_order.py::test_ranks[runtime-mixed-touch]` |
| `chart-touch-order.test.ts` | matches captured group ranks: same-launcher | preview | `test_render_mai_touch_order.py::test_ranks[same-launcher]` |
| `chart-touch-order.test.ts` | matches captured group ranks: registration-order | preview | `test_render_mai_touch_order.py::test_ranks[registration-order]` |
| `chart-touch-order.test.ts` | matches captured group ranks: center-aliases | preview | `test_render_mai_touch_order.py::test_ranks[center-aliases]` |
| `chart-touch-order.test.ts` | matches captured group ranks: signed-order-wrap | preview | `test_render_mai_touch_order.py::test_ranks[signed-order-wrap]` |
| `chart-touch-order.test.ts` | matches captured group ranks: A-single-False | preview | `test_render_mai_touch_order.py::test_ranks[A-single-False]` |
| `chart-touch-order.test.ts` | matches captured group ranks: A-single-True | preview | `test_render_mai_touch_order.py::test_ranks[A-single-True]` |
| `chart-touch-order.test.ts` | matches captured group ranks: B-single-False | preview | `test_render_mai_touch_order.py::test_ranks[B-single-False]` |
| `chart-touch-order.test.ts` | matches captured group ranks: B-single-True | preview | `test_render_mai_touch_order.py::test_ranks[B-single-True]` |
| `chart-touch-order.test.ts` | matches captured group ranks: C-single-False | preview | `test_render_mai_touch_order.py::test_ranks[C-single-False]` |
| `chart-touch-order.test.ts` | matches captured group ranks: C-single-True | preview | `test_render_mai_touch_order.py::test_ranks[C-single-True]` |
| `chart-touch-order.test.ts` | matches captured group ranks: D-single-False | preview | `test_render_mai_touch_order.py::test_ranks[D-single-False]` |
| `chart-touch-order.test.ts` | matches captured group ranks: D-single-True | preview | `test_render_mai_touch_order.py::test_ranks[D-single-True]` |
| `chart-touch-order.test.ts` | matches captured group ranks: E-single-False | preview | `test_render_mai_touch_order.py::test_ranks[E-single-False]` |
| `chart-touch-order.test.ts` | matches captured group ranks: E-single-True | preview | `test_render_mai_touch_order.py::test_ranks[E-single-True]` |
| `chart-touch-order.test.ts` | reuses ranks with fresh drawing callbacks and restores them after a seek | preview | `test_render_mai_touch_order.py::test_cache_seek` |
| `chart-touch-order.test.ts` | invalidates cached ranks when same-sensor registration order changes | preview | `test_render_mai_touch_order.py::test_registration_order` |
| `chart-touch-order.test.ts` | enqueues the mirrored sensor with none | preview | `test_render_mai_touch_order.py::test_enqueue[none-B2]` |
| `chart-touch-order.test.ts` | enqueues the mirrored sensor with horizontal | preview | `test_render_mai_touch_order.py::test_enqueue[horizontal-B7]` |
| `chart-touch-order.test.ts` | enqueues the mirrored sensor with vertical | preview | `test_render_mai_touch_order.py::test_enqueue[vertical-B3]` |
| `chart-touch-order.test.ts` | enqueues the mirrored sensor with rotate180 | preview | `test_render_mai_touch_order.py::test_enqueue[rotate180-B6]` |
| `chart-touch-order.test.ts` | uses the complete chart for Simai indices, including non-Touch notes | preview | `test_render_mai_touch_order.py::test_complete_chart` |
| `chart-touch-order.test.ts` | preserves simultaneous Simai Touch Hold token order | preview | `test_render_mai_touch_order.py::test_token_order` |
| `chart-touch-order.test.ts` | preserves records across synthetic tails and merged slide paths | helper | `test_core_mai_touch_source.py::test_ma2_source_indices` |
| `chart-audio-events.test.ts` | routes break notes to the break layer instead of the tap layer | preview | `test_render_mai_audio_events.py::test_break_layer` |
| `chart-audio-events.test.ts` | assigns the head layer for break hold | preview | `test_render_mai_audio_events.py::test_heads[hold-True]` |
| `chart-audio-events.test.ts` | assigns the head layer for normal hold | preview | `test_render_mai_audio_events.py::test_heads[hold-False]` |
| `chart-audio-events.test.ts` | assigns the head layer for break star slide | preview | `test_render_mai_audio_events.py::test_heads[slide-True]` |
| `chart-audio-events.test.ts` | assigns the head layer for normal slide | preview | `test_render_mai_audio_events.py::test_heads[slide-False]` |
| `chart-audio-events.test.ts` | emits the slide sound at the launch time rather than the head time | preview | `test_render_mai_audio_events.py::test_launch` |
| `chart-audio-events.test.ts` | falls back to one beat when the slide carries no delay | preview | `test_render_mai_audio_events.py::test_one_beat_fallback` |
| `chart-audio-events.test.ts` | keeps the slide sound for headless slides but drops the head sound | preview | `test_render_mai_audio_events.py::test_headless` |
| `chart-audio-events.test.ts` | emits one launch per split slide path | preview | `test_render_mai_audio_events.py::test_split` |
| `chart-audio-events.test.ts` | routes EX heads to the EX layer unless the note is a break | preview | `test_render_mai_audio_events.py::test_ex` |
| `chart-audio-events.test.ts` | swaps the touch judge sound for the firework sound on firework touches | preview | `test_render_mai_audio_events.py::test_firework` |
| `chart-audio-events.test.ts` | marks the touch hold bed with its duration and firework-aware end | preview | `test_render_mai_audio_events.py::test_touch_bed` |
| `chart-audio-events.test.ts` | keeps the hold end flag so the release replays the tap judge sound | preview | `test_render_mai_audio_events.py::test_release` |
| `chart-audio-events.test.ts` | layers break slide sounds at launch and cheers at arrival | preview | `test_render_mai_audio_events.py::test_cheer` |
| `chart-audio-events.test.ts` | limits each monophonic layer to the gap before its next sound | preview | `test_render_mai_audio_events.py::test_gaps` |
| `chart-audio-events.test.ts` | tracks gaps for the EX and touch hold layers | preview | `test_render_mai_audio_events.py::test_ex_gaps` |
