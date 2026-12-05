# 本机资产台账与授权边界

> 范围：本机自用 ｜ 日期：2026-12-05 ｜ 口径：GitHub 只做代码管理，不上传第三方资产、不发布含第三方资产的 Release
> 归档根目录：`E:\downloads\skyrim\_PosyFollower_v01\`（15 包，`_归档清单.txt` 有逐文件字节数）
> 编写：主理人直接完成；配套 `docs/architecture/10-外观层S4-FaceGen可执行规格.md` 与 `design/art/02-外观层视觉差异与验收清单.md`

## 1. 口径与边界

用户已拍板：只做本机自用；采用**依赖式交付 / 完整 HPH 方案**；全局替换 4K BnP 皮肤；Posy 预设不走 MO2 而是解包到游戏 `Data\SKSE\Plugins\CharGen`；不建独立 MO2 profile。

因此本项目的交付物是 `esp/src/plugin.json` + 生成器 + 文档与 MO2 dev mod 中的**自有 ESP/STRINGS**；所有第三方贴图、网格、头部件、预设资产只作为运行时依赖存在。

## 2. 外观层依赖台账

| 插件 | 来源 / 授权类别 | plugins.txt | 运行索引 | 可否入包 | 可否作为 master | 备注 |
|---|---|---|---|---|---|---|
| `High Poly Head.esm` | 社区公开（HPH） | 15 | `[9]` full ESM | ❌ | ✅ | `00KLH_FemaleHeadWoodElf` (`0xA02`)，masters=Skyrim.esm/Dawnguard.esm |
| `GoamElvenEars.esp` | 社区公开 | 125 | `[FE:67]` light | ❌ | ✅ | `GoamElvenEarsWoodelfLarge` (`0x82D`) |
| `GoamElvenEarsRMIntegration.esp` | 社区公开（naChooey 的 RaceMenu 实现） | 126 | `[FE:68]` | ❌ | 可能 | 位于 `Goam's Elven Ears - Proper RaceMenu Integration`； ears HDPT 本体在 `GoamElvenEars.esp` |
| `Kala's Elven Eyes - Improved.esp` | 社区公开 | 127 | `[FE:69]` light | ❌ | ✅ | `KALA_FEM_WE6` (`0x895`) |
| `PraedysHorns.esp` | 社区公开（PraedythXVI，WHorns-2K） | 134 | light | ❌ | 可能 | horns 网格与贴图本体 |
| `PraedysHorns_RaceMenu.esp` | 社区公开（RaceMenu 集成） | 135 | light | ❌ | ✅ | `RmPHorns11` (`0x80F`)；jslot 指向的 `PraedysHornsRMIntegration.esp` 本机不存在，疑为同功能不同版本 |
| `[Dint999] BDOr_Hairstyles.esp` | **付费本地资产** | 133 | `[58]` full | ❌ 严禁入包/转发 | ✅（本机自用） | `[Dint]` 目录；PPW22 发型；jslot FormID 与本机版本不一致 |
| `BnP - Female Skins` / `BnP - Skinfix.esp` | 社区公开，BnP 65274 有 Nexus-only 托管条款与 Permissions 约束 | 124（Skinfix） | — | ❌ | 不涉及 | 4K 主文件全局替换，Fridam/Khisartin credits；`Esp fix` 已勾选生效 |
| `Skyrim.esm` / `Update.esm` | 原版 | — | — | ❌ | ✅ 现有 masters | 眉毛/嘴/无痕标记、`FTST` 候选 `0x03D2AC` |
| `Posy Preset.jslot/.nif/.dds` | N 网 201704 作者导出，作者明示「Feel free to use her face for your own characters」并列了 Requirements/Credits | — | — | ❌ 不进仓库 | 不涉及 | 三件套在 `Data\SKSE\Plugins\CharGen`；工作副本在归档 `_dev\Posy_Preset` |
| `RaceMenu Atelier 1.2.1` | GPL-3.0（RustyOldSword，GitHub release / dwemermods.com） | — | 无 ESP | ❌ 不进仓库 | 不涉及 | 已下载至 `E:\games\mo2\downloads\RaceMenu.Atelier.1.2.1.7z`（845,220 B，SHA256 `1b5335a24b05e47db1dff1c92e1999aae46dc5e6a557bd46d76e18f0613ca8d8`），解压到 MO2 mods，三个 `.pas` 已复制到 xEdit `Edit Scripts`；**待 MO2 GUI 勾选启用** |

## 3. 外观烘焙产物的归属标注

- Atelier 写出的 `00000803.nif` / `00000803.dds` 由 RaceMenu 当前脸烘焙而来，其内容源自上述 HDPT 网格、贴图与作者预设的化妆层；**不得作为「自有资产」标注**。
- 若走 Route B（Build NPC Mod），脚本会写出 `SKSE\Plugins\RaceMenuAtelier\Builds\<plugin>.json` manifest，其中 `files[].providers` 明确列出每个文件的来源 mod 与 MD5、`baseGameFiles`、`missing`、`notes`；发布时需要 `providers` 中每个 mod 的许可。本项目不发布，但 manifest 仍应保留作本机溯源。
- 作者导出的 `Posy Preset.dds` 已把 30 层 tintInfo 烘成单张 512×512 32bpp 未压缩 DDS；其妆容素材归属 Lovely Makeup / Lamenthia / SFO / FRECKLES 等作者，**条款未逐项核实**，仅按本机自用处理。
- `RB's Scout`、`Tribal Hunter` 等作者截图服装：付费/本地参考，不纳入 v0.2，不复制进 dev mod。

## 4. 红线（会破坏已定口径的操作）

1. 把任何 `.nif` / `.dds` / `.jslot` / 第三方贴图网格 `git add` 或提交到 GitHub 仓库。
2. 把 `[Dint999] BDOR Hairs`、`RB's Scout` 等付费资产复制进 dev mod 后随任何包外发，或转发其文件。
3. 发布含第三方资产的 Release / 上传非代码资产。
4. 用 CK 打开并保存主插件（会破坏生成器唯一真源与 golden 回归）。
5. 把 Atelier 写出的 Overwrite 文件散落在多个 mod 里导致 loose-file 优先级与 load order 不一致。
6. 走 Route B 后误以为「自包含即无授权问题」——manifest 的 `providers` 仍逐项列出来源与所需许可。

## 5. 待核实

- `PraedysHornsRMIntegration.esp` 与本机 `PraedysHorns_RaceMenu.esp` 是否为同一集成件的不同版本、作者是否重排过 FormID。
- `[Dint999] BDOr_Hairstyles.esp|3848A4` 对应的具体本机 HDPT；需在 Atelier 头部部件浏览器里确认。
- `skee64.dll` 的精确版本（Atelier 以 RaceMenu 0.4.20 测试）。
- 妆容/overlay 各作者的逐项授权条款（不影响本机自用，仅影响未来发布）。
