# Posy v0.2 音色选择决策

| 项目 | 决定 |
|---|---|
| 状态 | POC 通过；音色已选择并锁定 |
| 音色 | `af_bella` |
| 模型 | `hexgrad/Kokoro-82M` |
| lang_code | `a`（American English） |
| seed | 0 |
| speed | 1.0 |
| sample_rate | 24000 Hz |
| 选择时间 | 2026-12-06T01:31:01+08:00 |
| 选择理由 | 用户试听后选择；官方标注 fire、整体评级 A-，贴合珀西明亮、狡黠、活泼且带一点锋芒的性格。 |
| 合规边界 | 固定合成音色；不克隆真人声音；每句仍生成 3–5 候选并由人工挑选 best take。 |

## 本轮试听范围

本轮短listed 6 个美音女声，按官方训练质量与角色适配度筛选：

- `af_heart`：官方 A，温暖清晰
- `af_bella`：官方 A-，fire，已选
- `af_nicole`：官方 B-，柔和偏成熟
- `af_aoede`：官方 C+，明亮
- `af_kore`：官方 C+，中性年轻感
- `af_sarah`：官方 C+，年轻女声参考

每个候选试听文件包含同样四句：`INTRO_04`、`TAVERN_01`、`COMBAT_01`、`SNEAK_01`，用于同时覆盖邀请、玩笑、战斗短句和潜行嘴硬四种表演。

## 官方完整女声范围（不是只有 6 个）

Kokoro-82M 官方列出：

- 美式英语女声 11 个：`af_heart / af_alloy / af_aoede / af_bella / af_jessica / af_kore / af_nicole / af_nova / af_river / af_sarah / af_sky`
- 英式英语女声 4 个：`bf_alice / bf_emma / bf_isabella / bf_lily`

未进入本轮短名单的美音女声主要是 `af_alloy / af_jessica / af_nova / af_river / af_sky`。其中 `af_jessica`、`af_river` 官方总体评级较低，`af_sky` 训练时长极短；`af_alloy`、`af_nova` 可用于扩展试听，但不改变本轮已锁定的 `af_bella`。

## 下一步

1. 按 `af_bella` 生成 52 句英文台词，每句 3–5 个候选。
2. 人工挑选 best take，记录到 manifest。
3. 完成音频规范化、LIP、XWM、FUZ 打包。
4. 游戏内验收：可听、字幕一致、口型对齐、同一音色稳定。

## 全量女声扩展试听（2026-12-06）

已按用户要求生成全量女声试听：`voice-poc/auditions-full/` 共 15 个 WAV，`manifest-full.json` 记录清单。

- 美音女声 11 个：`af_heart / af_alloy / af_aoede / af_bella / af_jessica / af_kore / af_nicole / af_nova / af_river / af_sarah / af_sky`
- 英音女声 4 个：`bf_alice / bf_emma / bf_isabella / bf_lily`

此扩展试听只用于比较；`af_bella` 仍是当前锁定音色。只有用户明确改选时才更新本决策与 manifest。

用户听完 15 个全量女声后确认：**保持 af_bella**。最终决定不更换音色；`manifest-full.json` 已标记 `final_voice = af_bella`、`final_decision = kept_current_voice`。

## P1 结论

用户确认：**AI 配音 POC 通过，进入 P2 技术方案设计**。

本 POC 已验证的范围：Kokoro-82M 本地生成、固定 synthetic voice 选型、15 个女声候选试听、`af_bella` 锁定、seed/speed/sample rate 固化。LIP、XWM、FUZ 打包与游戏内口型/字幕验收属于 P3/P5，不在本 POC 通过结论中重复声称。
