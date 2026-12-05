# 10 · 外观层 S4/B2 FaceGen 可执行规格

> 日期：2026-12-05 ｜ 阶段：Phase 5 制作 · 系统层 PASS 后开工外观层
> 编写：主理人直接完成（三名暂停成员因 `Task agent ... is not available` 启动失败，用户拍板由主理人直接做）
> 用途：定义把 `Posy Preset.jslot` 变成独立随从「波西」外观的完整链路，含本地一手证据、待装依赖、生成器改动与 PASS 判据
> 上游：`docs/architecture/09-v0.1开发记录.md` §9（游戏内首验与差距表）

## 0. 结论摘要

1. 当前无外观是设计结果，不是 bug：v0.1 `drop` 移除了全部外观子记录，且无 FaceGen 文件，引擎按 `WoodElfRace` 默认 HDPT 程序化生成头部。
2. **不能用「把 `Posy Preset.nif/.dds` 改名丢进目录」硬做**。FaceGeom NIF 的节点名必须与 NPC_ 的 `PNAM` 所引 HDPT 的 **EditorID 逐字符一致**，否则黑脸；本机已用 `Aniya - Chooey's Choice` 与 `Posy Preset.nif` 双向验证该规则。作者导出的 RaceMenu 头模里还有 `W_PraedythHorn11`、`BDOr_H_PPW22_*` 这类**不等于任何 HDPT EditorID** 的节点名，需要工具改写。
3. 现代标准化路线是 **RaceMenu Atelier 1.2.1 + xEdit 4.1.5f**：不用 CK、不用 Ctrl+F4，直接从 RaceMenu 脸对指定 NPC 写出 FaceGeom/FaceTint + 携带全部记录数据的 JSON，再由 xEdit 脚本写回 `NPC_`。本机需求几乎全部满足，唯一缺件是 Atelier 本体 + 三个 `.pas` 脚本。
4. 与项目「依赖式交付」一致的选路是 **Route A（Apply）**：给 `PSY_Posy.esp` 新增 masters，让 Atelier 的 Apply 脚本写入外观字段。Route B（Build）会把付费 `BDOr` 头发等第三方资产复制进本 mod，与已定口径不符，仅作备选。
5. 生成器目前是唯一真源，需扩展字段支持，并把 Atelier JSON 转译进 `esp/src/plugin.json`，避免 xEdit 直接改写 ESP 后与 golden 回归体系脱节。

---

## 1. FaceGen 落盘规则（本机一手证据）

### 1.1 路径与命名

从本机已装 mod 采样（Windows 路径大小写不敏感，故大小写混用均可）：

```text
meshes\actors\character\FaceGenData\FaceGeom\<定义NPC的插件名>\<8位十六进制本地FormID>.nif
textures\actors\character\FaceGenData\FaceTint\<定义NPC的插件名>\<8位十六进制本地FormID>.dds
```

| 样例 | 说明 |
|---|---|
| `Serana Re-Imagined/.../FaceGeom/Dawnguard.esm/00002B6C.NIF` | 覆盖原版 NPC，文件夹归定义插件 |
| `Aniya - Chooey's Choice/.../FaceGeom/ChooeysChoiceAniya.esp/00000800.nif` | **ESL 插件用 12-bit 本地 ID 补零到 8 位** |
| `Aniya .../FaceTint/ChooeysChoiceAniya.esp/00000800.dds` | FaceTint 同名 |

本插件为 ESL-flagged，NPC_ 本地 ID `0x803` → **目标文件**：

```text
meshes\actors\character\FaceGenData\FaceGeom\PSY_Posy.esp\00000803.nif
textures\actors\character\FaceGenData\FaceTint\PSY_Posy.esp\00000803.dds
```

MO2 下应放进 `E:\games\mo2\mods\PSY_Posy_v01\`（与 ESP 同一 mod，避免 loose file 优先级与 load order 不一致）；Atelier 默认写 `Overwrite`，需手工移入。文件夹名唯一，无其他 mod 提供同路径。

### 1.2 节点名 ↔ EditorID 规则

EasyNPC 的 NPC Bugs wiki：FaceGen 不含 FormID 概念，游戏检查的是 **NIF 节点名与 NPC 记录里 HDPT 的 EditorID**；不匹配就尝试重新生成 → 黑脸/白脸。头部件有继承体系（NPC 未给某类型则取种族默认）、有 extra parts（必须也出现在 FaceGen）、部分 HDPT 无模型（不应出现在 FaceGen）。

本地验证 A（`Aniya`）：`ChooeysChoiceAniya.esp` NPC_ `0x3000800` 有 6 个 `PNAM`，全部指向 `ChooeysChoiceRequirements.esp`；其 EditorID `CCFemaleHeadNord / CCFemaleEyes / CCFemaleBrows / CCFemaleHair / CCFemaleHL / CCFemaleHairline` **逐字符存在于** `00000800.nif`。

本地验证 B（`Posy Preset.nif` 字符串表）：存在

| NIF 节点名 | 对应 HDPT | 本机插件与本地 FormID |
|---|---|---|
| `00KLH_FemaleHeadWoodElf` | HPH 木精灵女头 | `High Poly Head.esm` `0xA02` |
| `GoamElvenEarsWoodelfLarge` | 精灵耳 | `GoamElvenEars.esp` `0x82D` |
| `KALA_FEM_WE6` | 眼睛 | `Kala's Elven Eyes - Improved.esp` `0x895` |
| `FemaleBrowsHuman06` | 眉毛 | `Skyrim.esm` `0xE4DA0` |
| `FemaleMouthHumanoidDefault` | 嘴 | `Skyrim.esm` `0x5150F` |

同时存在 `W_PraedythHorn11`、`hdtSSEPhysics_AutoRename_Head_... BDOr_H_PPW22_01a/01b_*` 这类**无对应 HDPT EditorID** 的节点；以及 16 个 `_BDO_*` HDPT EditorID 字符串（多为碰撞/虚拟辅助件）。故必须靠工具写出正确 shape 名集合，不能只改名复制。

`MarksFemaleHumanoid00NoGash`（`Skyrim.esm` `0xEC1B2`，`DATA=0x15`）是无模型头部件，按 wiki 规则**不应出现在 FaceGen 节点里**，但应在记录中保留。

---

## 2. `.jslot` 头部部件解析与本机可解析性

`.jslot` 的 `formId` 为运行时 FormID：`0xFE000000 | (lightIndex<<12) | localID`（light 插件）或 `masterIndex<<24 | localID`（普通插件）；`formIdentifier` 的十六进制段是 `formId & 0x00FFFFFF`。作者机器的 load order 与本机完全不同，light index 不可直接复用；真正稳定的标识是插件名 + 最低 12 位本地 ID。

| type | formIdentifier | formId | 最低12位 | 本机解析结果 | 状态 |
|---|---|---|---|---|---|
| 0 | `Skyrim.esm\|05150F` | `0x0005150F` | `0x50F` | `FemaleMouthHumanoidDefault` | ✅ |
| 1 | `High Poly Head.esm\|000A02` | `0x18000A02` | `0xA02` | `00KLH_FemaleHeadWoodElf` | ✅ |
| 2 | `PraedysHornsRMIntegration.esp\|1ED9CD` | `0xFE1ED9CD` | `0x9CD` | 插件不存在；本机集成件是 `PraedysHorns_RaceMenu.esp`（`RmPHorns*`，`0x800–0x836`）。NIF 用 `textures\praedythxvi\horns\pack2\11.dds`，对应 `RmPHorns11`（`0x80F`，`MODL=PraedythXVI\Horns\Pack2\11.nif`，`FULL=Horns 11`） | ⚠️ 需游戏内核实 |
| 3 | `GoamElvenEars.esp\|22282D` | `0xFE22282D` | `0x82D` | `GoamElvenEarsWoodelfLarge` | ✅ |
| 4 | `Skyrim.esm\|0EC1B2` | `0x000EC1B2` | `0x1B2` | `MarksFemaleHumanoid00NoGash`（无模型） | ✅ |
| 5 | `[Dint999] BDOr_Hairstyles.esp\|3848A4` | `0xFE3848A4` | `0x8A4` | 本机该文件为普通 ESP（`[58]`），HDPT 本地 ID 范围 `0xD68–0x197CE`，无 `0x8A4`；`PPW22` 系列 HDPT 在 `0x4418–0x4426`，NIF 含 `BDOr_H_PPW22_01a/01b_*` 形状 | ⚠️ 需游戏内核实 |
| 21 | `Kala's Elven Eyes - Improved.esp\|1EF895` | `0xFE1EF895` | `0x895` | `KALA_FEM_WE6` | ✅ |
| 22 | `Skyrim.esm\|0E4DA0` | `0x000E4DA0` | `0xDA0` | `FemaleBrowsHuman06` | ✅ |

`actor`：`hairColor=3482658`（`0x352422`）、`headTexture=Skyrim.esm|03D2AC`（FTST 候选）、`weight=70`（已写入 `NAM7`）。另有 `tintInfo` 30 层、`morphs.custom`、`bodyMorphs`、`overrides`、`faceTextures` 5 项。

**处置原则**：不靠离线猜 FormID。Atelier 的预设浏览器能在加载前显示 `.jslot` 用到的 plugins/head parts/tint textures，加载后头部部件浏览器可按 name/FormID/plugin 搜索；以游戏内实际生效的 head parts 为准，再由 Atelier JSON 作为 `PNAM` 的权威来源。

**2026-12-05 14:13 游戏内实测确认**：截图 `20261205141333_1.jpg` 显示 Atelier 状态栏 `Loaded Posy Preset!`（预设确实加载），角色为 Female / 木精灵。与作者图对比：Goam 精灵耳与 Kala 橙金眼已生效；**角完全缺失、发型不是作者的 BDOr 短波波头**，正是上表两个 ⚠️ 项。肤色偏灰冷也与作者暖调不同，待 HPH/贴图核验。下一步在头部部件浏览器手工补 `RmPHorns11` 与 BDOr `PPW22` 发型后再导出，勿直接导出当前脸。

**14:21 追加**：截图 `20261205142108_1.jpg` 显示发型已换成与作者相近的短波波头（该项已解决），但角仍缺失，且左栏 `EXTRA` 未展开/未见 horns 条目。排查方向：`RmPHorns11` 的 HDPT `DATA=07`，可能归在 RaceMenu 原生「Head Parts → Horns/Misc」而不是 Atelier 的 `EXTRA`；需按 F4 回原版 RaceMenu 界面或用 Atelier 头部部件浏览器按 name/FormID/plugin 搜索。

**14:28 根因（面部不像）**：角已选 `Horns 11`（截图 `20261205142823_1.jpg`），但鼻子/嘴巴明显比作者图大。解析 `.jslot` 的 `morphs.custom` 共 96 项，按前缀统计：CME 39 / EFM 36 / NSK 11 / RANs 4 / ECE 3 / SPG 1 / EXPR 2。本机 `Expressive Facegen Morphs SE\...\sliders\human.ini` 只提供 166 个 `EFM_` 滑条，**其余 60 项（CME/RANs/NSK/ECE/SPG/EXPR）全部缺失**，来源是 ECE / Character Making Extender（ECE SE 2026 支持 1.6.1170），本机未安装（`skse64.log` 无 `characterMakingExtender` DLL、modlist 无 ECE）。RaceMenu 载入 `.jslot` 时静默丢弃这些滑条，鼻唇比例回到接近默认值 → 这是「脸不像」的根因，不是 Atelier 或 BnP 的问题。

**建议处置（两条路）**：
- **A（推荐，绕开 ECE）**：RaceMenu Sculpt 模式用 `Import Geometry` 导入作者导出的 `Posy Preset.nif`（`Data\SKSE\Plugins\CharGen\`，7,318,206 B），直接得到作者精确几何，再 F4 回 Atelier 导出；避免 ECE 与 Atelier 争夺 RaceMenu UI（Atelier 明确警告不要两个接管 UI 的 mod 并存）。导入前用 Mask 笔刷遮住颈部末端，weight 保持 70。
- **B（备选）**：安装 ECE SE 2026 恢复 60 项滑条，但 ECE 会接管 RaceMenu 界面，与 Atelier 存在冲突风险，需先确认 ECE 可只提供滑条而不接管 UI。

`.jslot` 的 `morphs.sculpt = null`、`sculptDivisor = 10000`，说明预设不含自定义顶点雕刻数据，脸型完全由这 96 项滑条决定。

---

## 3. 缺件与本机适配性

### 3.1 唯一缺件：RaceMenu Atelier 1.2.1

| 需求 | 本机状态 |
|---|---|
| Skyrim AE 1.6.1170 | ✅ `skse64_loader.log` 记录 1.6.1170 |
| SKSE64 2.2.6 | ✅ |
| Address Library | ✅ |
| RaceMenu（测试版 0.4.20） | ✅ `skee64.dll` 已加载（具体版本待核实） |
| SKSE Menu Framework 3.x | ✅ 日志 `030E0000`（3.x） |
| SSEEdit/xEdit ≥4.1.5 | ✅ `E:\games\tools\SSEEdit 4.1.5f-164-4-1-5f-1714283656\SSEEdit 4.1.5f\SSEEdit.exe`，`Edit Scripts` 目录在位 |
| MO2 便携实例 | ✅ |
| **RaceMenu Atelier ≥1.2.0（xEdit 脚本需 1.2.1+）** | ✅ 2026-12-05 已下载 v1.2.1 全包并解压到 MO2 `mods\RaceMenu Atelier 1.2.1`；三个 `.pas` 已复制到 xEdit `Edit Scripts`。**尚需在 MO2 GUI 中勾选启用**（MO2 进程在运行，未手改 `modlist.txt`） |

作者 RustyOldSword，GPL-3.0，源码 `github.com/rustyoldsword/RaceMenuAtelier`；托管于 dwemermods.com（非 N 网）。1.2.1 修复了 xEdit 脚本对话框乱码与 MO2 下 Overwrite 遮蔽 built head 两个问题。无 ESP、无 MCM，`F4` 在 Atelier 与原版 RaceMenu 界面间切换，可随时禁用。

安装动作（需用户下载/安装）：装 Atelier 1.2.1 到 MO2 并启用；把 `docs\RaceMenu Atelier - xEdit Scripts` 下三个文件复制到 xEdit 的 `Edit Scripts`：

```text
Atelier - Apply NPC Appearance.pas
Atelier - Build NPC Mod.pas
AtelierNPCFaceCore.pas
```

### 3.2 依赖插件启用状态

| 插件 | plugins.txt | 运行索引 | flags | masters |
|---|---|---|---|---|
| `High Poly Head.esm` | 15 | `[9]` | `0x1` full ESM | Skyrim.esm, Dawnguard.esm |
| `GoamElvenEars.esp` | 125 | `[FE:67]` | `0x200` light | Skyrim.esm, Update.esm |
| `GoamElvenEarsRMIntegration.esp` | 126 | `[FE:68]` | — | — |
| `Kala's Elven Eyes - Improved.esp` | 127 | `[FE:69]` | `0x200` light | Skyrim.esm |
| `PraedysHorns.esp` | 134 | light | `0x200` | Skyrim.esm, Update.esm |
| `PraedysHorns_RaceMenu.esp` | 135 | light | `0x200` | Skyrim.esm, PraedysHorns.esp |
| `[Dint999] BDOr_Hairstyles.esp` | 133 | `[58]` full | `0x0` | Skyrim.esm |
| `PSY_Posy.esp` | 148 | `[FE:84]` | `0x280` localized+light | Skyrim.esm, Update.esm |

`PraedysHornsRMIntegration.esp`（jslot 所指）本机不存在；`GoamElvenEarsRMIntegration.esp` 在 `Goam's Elven Ears - Proper RaceMenu Integration` 目录中。

---

## 4. 选路：Route A（依赖式）为主

| | Route A: `Atelier - Apply NPC Appearance` | Route B: `Atelier - Build NPC Mod` |
|---|---|---|
| 条件 | 每个 head part 都在 NPC 插件或其 masters 中 | 头部件来自其他 mod，或要自包含 |
| 动作 | 写 `NPC_` 外观字段；手工移动 FaceGen | 复制 HDPT/extra parts/TXST/COLO/meshes/TRI/textures/SMP xml/morphs 到新插件并按前缀改名节点 |
| 与本项目口径 | ✅ 符合依赖式、不上传第三方资产 | ❌ 会把付费 BDOr 等资产复制进本 mod，仅本机自用可行 |
| 生成器影响 | 需加 masters 与字段 | 新插件由脚本生成，绕开生成器 |

**建议 Route A**。需新增 masters（顺序固定，索引决定 FormID 顶部字节）：

```text
0 Skyrim.esm
1 Update.esm
2 High Poly Head.esm
3 GoamElvenEars.esp
4 Kala's Elven Eyes - Improved.esp
5 PraedysHorns_RaceMenu.esp
6 [Dint999] BDOr_Hairstyles.esp
（按 Atelier JSON 实际需要增删，可能还要 GoamElvenEarsRMIntegration.esp）
```

`tools/esp/build_esp.py` 的 `Spec.fid()` 用 `names.index(plugin) << 24`，`own_index = len(masters)`；加 masters 后自有记录仍按 ESL 规则写 `0x08000800` 一类，游戏内仍映射 `FE054803`。`HEDR` 与 `nextObject` 不变（仍 `0x804`），但 golden 必须重建。

---

## 5. 分步执行规格

**S4-0 前置（用户）**：安装 RaceMenu Atelier 1.2.1、复制三个 `.pas`、MO2 启用。PASS：`SKSE\Plugins\RaceMenuAtelier.ini` 与 `SKSEMenuFramework` 正常，`F4` 可切换界面。

**S4-1 游戏内加载预设**：`showracemenu` → Atelier 预设浏览器载入 `Posy Preset.jslot`，先用「查看 .jslot 实际用到的 plugins/head parts/tint textures」核对 §2 两处 ⚠️；用头部部件浏览器补齐缺失件。PASS：脸与 N 网 201704 作者截图一致， horns / 精灵耳 / BDOr 发型 / Kala 眼睛 / HPH 头型全在场，无紫脸（贴图路径缺失）。

**S4-2 导出 FaceGen**：Atelier `Tools > FaceGen for NPC` → `Choose the NPC…` 搜 `PSY_Posy.esp|803` 或 `FE054803` → `Write`。
输出（MO2 落 `Overwrite`）：

```text
meshes\actors\character\FaceGenData\FaceGeom\PSY_Posy.esp\00000803.nif
textures\actors\character\FaceGenData\FaceTint\PSY_Posy.esp\00000803.dds
SKSE\Plugins\RaceMenuAtelier\NPCFaces\PSY_Posy.esp\00000803.json
```

PASS：状态行 `FaceGen for ... written: N shapes, tint ...`；`RaceMenuAtelier.log` 列出所有写出的 shape；race/sex 与 NPC 一致（Bosmer 女）、无 template traits 警告。**RaceMenu overlays / tattoos / node scales / expressions 不会被带过去**，面部 30 层 tint 与妆容靠 FaceTint 烘焙结果，属于预期边界。

**S4-3 生成器扩展（主理人）**：解析 S4-2 的 JSON，把 head parts 列表写进 `esp/src/plugin.json`；`tools/esp/npc_records.py` 的 `build_npc()` 新增 `headParts→PNAM`、`hairColor/HCLF`、`FTST`、`NAM9`、`NAMA`、tint 层子记录；`build_esp.py` 若 `HCLF` 指向新建 `RMA_HairColor_<id>` COLO 记录则需 COLO builder。把 `PNAM/HCLF/QNAM/NAM9/NAMA/TINI*` 从 `drop` 移除。PASS：逐字段 compare 与新建 golden 一致，`HEDR recordCount` 按实际表单数更新，`nextObject` 复核。

**S4-4 Route A 写回**：从 MO2 启动 xEdit（带完整 load order 或至少全部 head part 来源插件），选中 `PSY_Posy.esp` 的 `NPC_ 00000803` → `Apply Script…` → `Atelier - Apply NPC Appearance`。成功消息形如 `applied: 14 head parts, 33 tint layers, height 1`。若 `REFUSED ... head part ... is not a master`，把来源插件加为 master 或改用 Route B。退出时保存插件，随后**用 S4-3 的生成器重新生成等价 ESP 并比对**，确保唯一真源一致。

写入字段清单：`PNAM` head parts、`HCLF` hair colour（不可达时新建 `RMA_HairColor_<id>` COLO）、`FTST` head texture、`QNAM` texture lighting、`NAM9` face morphs、`NAMA` face parts、tint layers、`NAM6` height、`NAM7` weight。

**S4-5 文件落位**：把 `.nif/.dds` 从 Overwrite 移入 `E:\games\mo2\mods\PSY_Posy_v01\`，保持目录结构；JSON 可留在 Overwrite（脚本用，且 hash 决定 Atelier 能否再次覆盖自己写的文件）。PASS：MO2 Data 视图中两个文件路径正确、无同名冲突、优先级未被其他 mod 覆盖。

**S4-6 验证**：MO2 F5、保持 `PSY_Posy.esp` 启用、新存档或 `coc` 测试 cell → `player.placeatme FE054803 1` → 近距离检查脸/发色/眼/耳/角/妆容 → 三光照目视（见 `design/art/02`）→ `sqv DialogueFollower` 与既有招募链路回归。

---

## 6. 风险与排障（映射表）

| 现象 | 原因 | 处置 |
|---|---|---|
| 黑脸 / 灰脸 | NIF 节点名与 `PNAM` HDPT EditorID 不符；FaceGen 不在 `<plugin>\<id>`；Overwrite 旧副本遮蔽 | 重导出、重跑脚本、确认 MO2 中哪个文件胜出 |
| 白脸 / 白发 | 1.2.0 之前 Build 未 bake hair colour；或装了 Face Discoloration Fix 后记录被重生成 | 用 1.2.1+，重新导出 |
| 紫脸 | `BSShaderTextureSet` 指向的贴图路径不存在 | 核对 NIF 内贴图路径与本机 loose/bsa 文件 |
| 脖子缝 | `NAM7` 与捏脸时 weight 不一致；FaceTint 与 BnP 底图不耦合 | `NAM7=70` 已对齐 `.jslot`；核对 `QNAM` 与 DDS 颈部 RGB |
| HPH UV / face normal 异常 | HPH 头型与 BnP Bosmer 专属 `femalehead_msn.dds` 不匹配 | NIF 内已含 `actors\character\woodelffemale\femalehead_msn.dds`，核对是否被覆盖 |
| `REFUSED ... is not a master` | 来源插件未加为 master | 加 master 或走 Route B |
| `head part ... not found` | 来源插件未在 xEdit 会话加载，或运行时创建的 head part | 加载完整列表 |
| `already exists and was not written by this tool` | 某 mod 自带该 NPC 的 FaceGen | 移走或 MO2 hide |
| `no exported face` | JSON 不在 xEdit 可见的 Overwrite | 从 MO2 启动 xEdit |
| 对话框乱码 / build 被 Overwrite 遮蔽 | 1.2.0 脚本 | 换 1.2.1+ 三个 `.pas` |

**不做的动作**：主插件永不被 CK 打开/保存；不手工改 NIF 节点名（交给 Atelier）；不把第三方 NIF/DDS 复制进仓库；不发布含第三方资产的 Release。

---

## 7. 参考来源

- `https://github.com/focustense/easymod/wiki/npc-bugs`（黑脸/白脸机制、继承与 extra parts、修复原则）
- `https://dwemermods.com/guides/facegen-for-npcs-without-the-creation-kit-racemenu-atelier-xedit-from-a-racemenu-face-to-a-standalone-follower-mod`（Atelier + xEdit 完整工作流、字段清单、路径规则、Route A/B、排障表）
- `https://dwemermods.com/mods/4840`（Atelier 1.2.1 需求、安装、版本边界、GPL-3.0）
- `https://www.nexusmods.com/skyrimspecialedition/mods/201704`（Posy 预设 Requirements 原文与 credits）
- 本机一手证据：`Posy Preset.nif` 字符串表、6 个依赖插件的 HDPT 记录、`Aniya - Chooey's Choice` 的 PNAM/FaceGeom 对照、MO2 `plugins.txt` / `loadorder.txt`、`SKSE/skse64.log`、`SSEEdit 4.1.5f`
