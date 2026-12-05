# 03 · BnP 依赖下载清单（完整复现路线）

> **Task ID**：T-BNP-DEP-01（调研草案） / T-BNP-DEP-01-FINAL（本文件落盘）
> **角色**：路远行 / release-ops-lead（发布管理、依赖与构建清单、授权台账）
> **适用项目**：`D:\github\skyrim-followers` —— N 网 201704「Posy Wood Elf Racemenu Preset」（Bosmer 木精灵女性）→ 独立女性随从 v0.1
> **文档状态**：草案全文照录 + 2026-12-05 用户决策落地（§8）+ 待下载列表（§9）
> **落盘授权**：用户 2026-12-05 明确允许；本轮仅写本文件，未提交 git，未修改任何已定稿文档

## 目录

- §1 Files 页文件清单（官方原文照录）
- §2 Requirements / 前置 + ESP / 安装器
- §3 三档下载判定（草案核心）
- §4 安装顺序与冲突（MO2）
- §5 授权与 credits
- §6 与 P0 待核实的收口
- §7 未核实清单（证据等级）
- §8 决策落地（2026-12-05 用户拍板）〔本轮新增〕
- §9 待下载列表（可勾选）〔本轮新增，用户本轮明确要求〕

> **照录说明**：以下 §1–§7 及其前置「结论速览」、末尾「下一步建议」均逐字照录自 T-BNP-DEP-01 草案回传文本，文件名 / 版本 / 大小 / 日期 / Permissions 原文要点 / 三档判定 / 未核实清单未改写、未删减；仅将原分隔标题行保留原样并补入本目录作为导航锚点。§8 的"状态重列"与"下一步建议状态更新"是对 §6/§7 的增量注记，**不改写原文**。

---

## 草案投递存证（原样保留，含历史说明）

> Task ID: T-BNP-DEP-01｜路远行 / release-ops-lead｜只回传草案文本，未写任何文件
>
> 【抓取路径（按要求注明）】
> 静态层三路全失败：① curl 原始 HTML → Cloudflare「Just a moment...」挑战页（5307B，无文件表）；② WebFetch 直连 → 「Please log in」+「Adult content disabled」框架页；③ Jina（r.jina.ai）→ curl 返回空 / WebFetch 本地回退禁用。**确认静态层拿不到正文后升级 CDP**：加载 web-access skill，check-deps 首次 exit 2（未设浏览器偏好），按指引用 `--browser chrome` 本次临时覆盖重跑（未写 config.env），proxy ready、无授权弹窗；利用用户日常 Chrome 登录态（qiujia14567，成人内容偏好已开启）在**自建后台 tab**取得 65274 的 Files / Description / Requirements / Permissions / Changelogs 全文，并额外核实 Posy 201704 页。收尾已 /close 自建 tab，用户原有 12 个 tab 未动。
> 写入失败项无关：本轮本就不写（硬约束禁止 Write/Edit），Output Path 拟 `D:\github\skyrim-followers\docs\architecture\03-BnP依赖下载清单.md`，待用户授权后落盘。〔本行系草案投递时说明，2026-12-05 用户允许落盘后已失效，保留存证〕
> ⚠️ 请转达用户温馨提示：部分站点对浏览器自动化操作检测严格，存在账号封禁风险。已内置防护措施但无法完全避免，Agent 继续操作即视为接受。

---

═══ 结论速览 / 发布门控 ═══
1. **Go/No-Go = No-Go（授权未清）**：65274 本体「Author's instructions (Permissions)」一手原文明确：把其资产用于 follower/NPC 前须取得 **TheNorthSisters + Khisartin 双方书面许可**，且许可仅限申请时描述的项目与分发方式。好消息是用户拍板的「依赖式交付、不内嵌第三方贴图」正命中作者允许的形态（原文 "provided the patch requires BnP as a dependency"），且 "Permission is granted only for NPC/follower replacers, makeovers" 正覆盖本项目。但**许可必须先拿到**，否则不得发布。
2. **P0 版本疑点已定论（一手证据，非推断）**：Posy 201704 的 Requirements 表格里「BnP - Female Skin」href = `/skyrimspecialedition/mods/65274`，正文「BnP - Female Skins (would look off on other skins)」链接同样指向 65274 → **用 65274 主版「BnP - Female Skin」v2.0，不是 115352 COTR 版**。65274 的 All BnP mods 列表里另有「BnP - COtR faces」「BnP - COTR Teeth Overhaul」，说明 COTR 是独立产品线，与 Posy 无关。
3. **HPH 兼容变体不存在官方版本**：65274 的 Files+Description+Changelogs 全文 0 次出现 High Poly / HPH，Requirements 也无 HPH；且作者「Can I modify your files? No.」禁止改其贴图再分发。**可验证的规避路径**：Posy 原文 "High Poly Head (still would work on vanilla heads tho)" → v0.1 用 vanilla head，BnP face 贴图（含 Bosmer 专属 face normal）直接生效，无需 HPH 变体。
4. Posy 预设作者**单独授权充分**：原文 "Feel free to use her face for your own characters ... simply do whatever you want" + "p.s. if you could turn her into a standalone follower or a replacer for auri... i will love you forever" → 做成独立随从是作者明确欢迎的；但**此授权不覆盖 BnP 皮肤资产**，两条授权链要分开办。

> ⚠️ **状态提示（2026-12-05 增量，不改写上文）**：用户已拍板「只做本机自用、不发布」，上述 **No-Go 判定已改为「不发布，N/A」**，详见 §8.1。上文第 3 点的"vanilla head 规避路径"在本轮改为**完整 HPH 方案**，详见 §8.2。

═══ 1. Files 页文件清单（全部为本轮官方原文，文件名/版本/大小/日期逐项照录） ═══
页面元数据：标题「BnP - Female Skin」（单数）｜Version 2.0｜FILES 30｜Download 219 items｜Last updated 03 June 2024, 7:02PM｜Original upload 21 March 2022, 12:31AM｜Created/Uploaded by **TheNorthSisters**｜Tags: Sexualised / Replacer / Body / Face 等。作者署名与任务背景「Fridam」的差异已解释：授权 Credits 条款要求 "Credit **Fridam and Khisartin**"，Fridam 是核心作者、TheNorthSisters 是发布账号。
校验：Main 4 + Update 2 + Optional 16 + Misc 8 = 30，与页面「FILES 30」一致；Old files 31 个单独不计入；页面另注明 **"This mod also contains 200 archived file(s) which are unavailable to browse."**

■ Main files（4 个，均 Version 2.0，均 10 Jul 2023）
- BnP female skin 2k (UNP Player and Replacer)｜2.0｜453.7MB｜10 Jul 2023, 4:21AM｜"UNP replacer version in 2k... If you use RSV, this will be your player skin."
- BnP female skin 4k (UNP Player and Replacer)｜2.0｜1.4GB｜10 Jul 2023, 4:08AM｜同上 4k
- BnP female skin 2k (CBBE Player and Replacer)｜2.0｜477.3MB｜10 Jul 2023, 3:44AM｜Unique DLs 483.4k（全站最热）
- BnP female skin 4k (CBBE Player and Replacer)｜2.0｜1.5GB｜10 Jul 2023, 3:35AM｜Unique DLs 432.2k｜**页面标注「Downloaded 05 Dec 2026」**（见 §7 未核实清单）
四者皆 "Player and Replacer"（替换全部女性原版贴图，玩家+NPC）；**没有独立的 RSV 版主文件**，描述明说 RSV 下此文件即 player skin。

■ Update files（2 个）
- BnP female small update｜2.1｜34.4MB｜08 Feb 2024, 5:05AM｜"Updates the complexions, toned down elder face normal, the blankdetailmap and fixed a texture bug on CBBE no frostnip leg."
- BnP female extra options fixes｜2.0｜59.0MB｜08 Feb 2024, 4:50AM｜"Fixes some texture bugs on fantasy Orc and Dremora skin. **Only select if you use the Dremora skin or fantasy Orc skin!** Install after the extra options from the optional files."

■ Optional files（16 个）
- Younger looking hands｜2.1｜13.1MB｜03 Jun 2024, 7:02PM｜去手背青筋
- BnP female CBBE pube option 4k (extra opt)｜2.0｜329.5MB｜21 Nov 2023, 3:12AM
- BnP female UNP pube option 2k / 4k (extra opt)｜2.0｜131.5MB / 329.0MB｜21 Nov 2023, 2:45 / 2:41AM
- BnP female pubes 2k/4k UNP (Replacer and player)｜2.0｜72.8MB / 200.0MB｜21 Nov 2023, 12:34 / 12:31AM
- BnP female pubes 2k/4k CBBE (Replacer and player)｜2.0｜72.8MB / 200.5MB｜21 Nov 2023, 12:01AM / 20 Nov 2023, 11:51PM
- Extra options female Snow elf｜2.0｜183.3MB｜10 Oct 2023, 12:32AM｜Frosty snow elf / no frost
- Extra matte UNP / CBBE｜2.0｜3.2MB / 3.1MB｜11 Jul 2023, 1:20 / 1:19AM
- BnP Sk fix｜2.0｜0KB｜10 Jul 2023, 6:27PM｜纯黑 subsurface，修 "weird lightning lines"
- Extra Options 2k UNP｜896.4MB｜Extra Options 2k CBBE｜523.6MB｜Extra Options 4k UNP｜1.4GB｜Extra Options 4k CBBE｜1.4GB｜均 2.0｜均 10 Jul 2023, 7:02 / 6:46 / 6:37 / 4:50AM｜可选皮肤：Dremora / Human vampire / Monster vampire / Elder / Inverted nipples / Akaviri / Fantasy elves / Clean / Bijin（"will also affect NPCs if not using RSV"）

■ Miscellaneous files（8 个，均 2.0）
- BnP female pubes resource 2｜42.5MB｜21 Nov 2023, 2:29AM；BnP female pubes resource 1｜61.4MB｜10 Oct 2023, 1:18AM；BnP female DVA patch｜106.0MB｜09 Oct 2023, 11:54PM（需 DVA）；BnP UNP 2k/4k Wetfunction patch｜15.1MB/48.8MB｜10 Jul 2023, 6:35/6:32PM；BnP CBBE 2k/4k Wetfunction patch｜13.0MB/50.6MB｜10 Jul 2023, 6:31/6:30PM；BnP female presets｜15.8MB｜10 Jul 2023, 7:08AM（需 BnP makeup / HG+KS hairdos / BnP eyes / Even More Brows / Expressive facegen morphs）

■ Old files（31 个，历史版本，全部不下）——v2.0 RBT 变体 4 个（2k/4k × UNP/CBBE，10 Jul 2023）；v1.8（10 Mar 2023）：Inverted nipples 350MB、Bijin style 482.4MB、8k UNP 825.2MB / 8k CBBE 847.8MB、2k/4k RBT 与 replacer 系列；v1.7（2022-11~09）：Smaller boob normals 426.7MB、Inverted nipples 134.9MB、RBT 4k 2.3GB、4k UNP/CBBE 1.4GB、Wet and sweaty / Matte / Glossy specular 各 727.1MB（均分 UNP/CBBE）。

■ **Asian WIP / COCO 专项结论**：Files 页（含 Old files）**无独立 Asian WIP 文件**（团队背景中的 2023-05 v1.9 疑在 200 个不可浏览归档里）；Changelog v2.0 只有 "Optional Akaviri texture that fits asian based characters"（含 epicanthic folds、2 种 body diffuse），是 Extra Options 内的一个皮肤选项而非独立文件。**无独立 COCO 主文件**——Description 只说兼容 COCO body，2.0 主文件只有 CBBE / UNP 两种身形。

═══ 2. Requirements / 前置 + ESP / 安装器 ═══
65274 页「Nexus requirements」表格（含 N 网 ID / 备注原文）：
- BHUNP (UUNP Next Generation) SSE｜**31126**｜"Install only one body replacer"
- CBBE 3BA (3BBB)｜**30174**｜"Install only one body replacer" ← 本机已有
- COCO Body (3BBB) SE｜**62052**｜"Install only one body replacer"
- DVA - Dynamic Vampire Appearance｜**96817**｜"If using the DVA patch"
- Race-Based Textures (RBT)｜**29725**｜"(Optional) We keep this for those who use RBT"
- Racial Skin Variance - SPID｜**81668**｜"(Optional) Recommended for racial diversity, cannot be used with RBT"
- Wet Function Redux SE｜**78804**｜"If using the wet function patch"
（无站外/外部 requirements 区块）
**ESP**：有，但不是独立文件——主文件安装器内可选 "Esp fix"。安装说明原文 "Make sure to activate the esp with your mod manager if selected."；FAQ 原文 "The esp is esl flagged and will not take a spot in your LO. It fixes a vanilla bug wich have male afflicted hands for the female afflicted. **It also gives the Bosmer a unique face normal instead of using the Altmers.**" → 对 Bosmer 女性随从**建议启用**。
**安装器**：页面全文 0 次 "FOMOD" 字样；但主文件 "During the installation you can select from: 15 different body/face skins / 16 different muscle types / 4 different shine on body / Young or older face types (2.0 and 1.7 versions) / Small or big chest (CBBE only) / 6 vampire face options / Makeup tintmasks / Esp fix" → 属安装器式多选（是否即 FOMOD 为专业判断，未获官方字样确认）。

═══ 3. 三档下载判定（本任务核心） ═══
【必下】
① **「BnP female skin 4k (CBBE Player and Replacer)」1.5GB / 或 2k CBBE 477.3MB，二选一且只装一个**。理由：本机 CBBE 3BA → 只能选 CBBE 身形；官方 "You cannot use more that one skin mod"；face/body/hands/feet/complexions 必须**同套、同版本、同分辨率**（Description "All parts of the female texture are covered, even Astrid, afflicted and the complexions" + 混用必出 neck seam）。4K vs 2K 需用户拍板（见第 6 节）；追求 Posy 截图级对标建议 4K，注意账号记录显示 2026-12-05 已下载过 4k CBBE 主文件。
② **「BnP female small update」v2.1 34.4MB**。官方安装顺序第 3 步 "Update files for BnP female skin"，修 complexions / elder face normal / blankdetailmap / CBBE frostnip leg 贴图 bug；不装则带已知贴图瑕疵。
③ 安装主文件时**勾选 "Esp fix"**（非额外下载，但为 Bosmer 专属 face normal 必选）。
④ **合规前置（非下载）：取得 TheNorthSisters（N 网私信）+ Khisartin（Discord / DDS Workshop）双重书面许可 before 使用/发布**。未取得 = No-Go。

【可选 / 按需】
⑤ Extra Options 4k/2k CBBE（1.4GB / 523.6MB）：仅当要走 RSV 给 Bosmer NPC 分发专属皮肤（Description 的 Bosmer 设定 "lots of pretty freckles, petite body" 很契合）或要用 Fantasy elves / Dremora / Akaviri / Clean / Bijin 玩家皮肤。**v0.1 建议不下**——它是给玩家/全局 NPC 的，随从作为新增 NPC 若走 RSV 需额外装「BnP - RSV patch」(另一个 mod 页，不在 65274 Files) + RSV core 81668 + SPID 分发规则，复杂度与「v0.1 只做设定层陷阱」冲突。
⑥ Younger looking hands 13.1MB：纯审美去手背青筋，可选。
⑦ BnP Sk fix 0KB / Extra matte CBBE 3.1MB：仅当出现 "weird lightning lines" 或嫌太油亮时条件性安装。
⑧ BnP female presets 15.8MB：作者截图预设包，Posy 是独立预设，本项目不需要。
⑨ Wetfunction patch CBBE 4k/2k、DVA patch 106MB：仅当装 Wet Function Redux 78804 / DVA 96817 时，v0.1 不下。

【不需要】
⑩ 全部 UNP / UNP RBT / BHUNP / COCO / 8k 主文件与旧版（身形不符，本机 CBBE 3BA）。
⑪ 全部 pubes / pube option 系列（2D pubes，与设定/合规无关，成人向可选）。
⑫ BnP female extra options fixes 59MB（官方注明仅 Dremora / fantasy Orc 用户）；Extra options female Snow elf 183.3MB（Snow elf 专用）；Extra matte UNP / 所有 UNP 变体。
⑬ RBT 系列 Old files（Requirements 明写 RBT 与 RSV "cannot be used with RBT"，本机无 RBT）。
⑭ 全部 Old files（v1.8/v1.7，已被 v2.0 取代）。
⑮ **RSV 版**：Files 页不存在独立 RSV 主文件；Main 的 "Player and Replacer" 即 RSV 下的 player skin，RSV patch 是另一个 mod，不是此页文件 → 无需在 65274 里"下 RSV 版"。
⑯ **Asian WIP / Akaviri**：无独立文件（疑归档）；Akaviri 只是 Extra Options 内一个 "fits asian based characters" 选项，Posy 是 Bosmer 木精灵，不需要。
⑰ COCO：Description 称兼容，但 2.0 无独立 COCO 文件，CBBE 版即覆盖。

> ⚠️ **状态提示（2026-12-05 增量，不改写上文）**：① 的 4K/2K 已由用户拍板 **4K**，主文件锁定 `BnP female skin 4k (CBBE Player and Replacer)` 1.5GB（§8.3）；④ 因「本机自用、不发布」转为「不发布，N/A」+ 告知私信自定（§8.1）。**本节其余判定继续有效。**

═══ 4. 安装顺序与冲突（MO2） ═══
官方原文 Installation：「make sure our mod win all conflicts by placing it as low as possible in your load order, i.e. after the conflicting mod」→ **MO2 左面板把 BnP 主文件排在尽量靠后（最底部 / 最高优先级数字），压过所有冲突贴图**；顺序：① 身体 MOD（CBBE 3BA）② BnP 主文件（勾 Esp fix 则激活 ESP）③ Update files ④ Optional files ⑤ Misc files。
兼容性原文：「Not compatible with vanilla body. You will get a neck seam if mixing this skin with other skin mods. **You cannot use more that one skin mod.**」→ **禁用清单：本机 4 个 Diamond MOD 全部禁用/取消勾选**（Diamond Textures CBBE v2 based on FSC、Diamond CBBE 3BA Bodyslide、Diamond 3BA puffy pussy normal maps、Diamond Skin Unofficial Addon - Veiny Breasts）——均为皮肤贴图类，与 BnP 互斥，混用必出 neck seam。Koralina 局部妆容/眉毛属叠加层而非皮肤基底（官方 Recommendations 还列了 "Koralina's mods such as makeups and brows"），**可保留但需人工在 MO2 里核对是否与 BnP 自带 Makeup tintmasks 争用同一路径**。
BodySlide：BnP 是纯贴图替换、无 mesh，**不必因 BnP 重跑 BodySlide**；CBBE 3BA 身体 mesh 沿用既有生成结果即可（专业判断）。
独立 profile（用户决策 C 待定）：**建议启用独立 MO2 profile**（如 "Posy-BnP"）——BnP 是全局 replacer，会替换所有女性 NPC 贴图，与现有 Default profile 193 MOD 冲突面大；独立 profile 便于 go/no-go 与回滚。最终由用户拍板。
回滚预案：BnP 以独立 MO2 mod 安装（无独立 ESP，或仅 ESL-flagged esp）→ 回滚 = 左面板取消勾选主文件 + update/optional 覆盖，无需动 Data 目录；若用独立 profile，回滚 = 切回 Default。零残留，符合热修/回滚审计要求。

═══ 5. 授权与 credits（65274 本体原文，本轮已取到，无需从 115352 外推） ═══
「Author's instructions (Permissions)」原文要点：
- "If you are ever unsure whether your planned use falls within these permissions, please ask us first."
- "Can I use assets from this mod in my own mod? Yes, but only under the following conditions: * You must obtain our permission **Before** using any of our assets. * If the assets originate from BnP, you must also obtain permission from **Khisartin** (Discord / DDS Workshop). * Permission is granted only for **NPC/follower replacers, makeovers**, and certain compatibility patches. Skin mods or similar that alter the player's appearance are not permitted. * Permission applies only to the **specific project and distribution method** described when requesting permission... you must ask us again. * Regarding patches, we allow compatibility patches that modify only small portions of the neck to make BnP work with another skin, **provided the patch requires BnP as a dependency**."
- "Where can mods containing our assets be uploaded? Unless we have given you explicit written permission for a specific platform, mods containing our assets **must remain exclusively hosted on Nexus Mods**" —— 禁止 Patreon / Boosty / Discord / Google Drive / 博客 / 个人网站镜像；分享 N 网页面链接可以，但 mod 文件本体只能留在 N 网。
- 禁止任何 paywall / 付费会员 / 订阅 / 商业安排；Nexus Donation Points 允许。"Can I upload this mod as-is to another website? No." "**Can I modify your files? No.**" "Can I make personal edits? Yes... for your own private use only. Please do not redistribute your personal edits." "Can I convert this mod to another game? No."（Xbox / Bethesda.net 另有条件清单）
- FAQ 补充："Can I use your skin on followers/NPCs? **Yes, but you first have to contact us via message about it so we can discuss terms of use.**"；"Am I allowed to make translations? Yes without permission, however the translation have to depend on the BnP mod."；"LE? Does not work on LE, we use **BC7** compression... port them with **CAO**."（本机 1.6.1170 SE/AE 直接用，无需 CAO）
- "Credits — If permission is granted, you must: **Credit Fridam and Khisartin**; Link to the original Nexus Mods page; **Link to Khisartin's website**; Credit any additional authors listed in our credits whose assets are included."

需写入 `assets/credits.md` 的条目：
① BnP - Female Skin｜N 网 65274｜https://www.nexusmods.com/skyrimspecialedition/mods/65274｜署名 TheNorthSisters；按条款 credit **Fridam + Khisartin** + Khisartin 网站（DDS Workshop，具体 URL 页面未给可点击链接，需人工核对）
② 文件级 credits 全列表：Khisartin, Vobla, Maevan2, HHaleyy, Novelyst, S4rMs, Rxkx22/Zonzai/Seren4XX/Shiva182, TheMilkDrinker, Ousnius and Caliente, Koralina, Donnerwetter, Ellise, Betterbecause, Tigersan-wolverinehowlett, TheFriedturkey, M4mk203 aka Trixter, Halofarm, Nuska, Pema123, Sumner, Tetrodoxin, Bakafactory and Haeun, COCO - Daymarr, Nikoli grimm, Kartoffels, Fuse00, Xs2reality, Anini n Regenbot03, OniNigma, Fair, Zzjay, Brusheezy, Riddler, RenVR, Hello Santa, ShinglesCat, Veracruze, Femshepping, PB01, R1Goodwin, DomainWolf, Acro, Lamenthia, Gearhog, Cridow, Miketruck69（+ Khisartin's Alt1 credits 子列表 + 截图/测试 credits + 工具 Gimp/PS/Blender/xNormal/CAO 等）
③ Posy Wood Elf Racemenu Preset｜N 网 201704｜作者本人署名本轮未取（正文 Credits 只列依赖作者，发布前补齐）＋ Posy 依赖逐项：RaceMenu 19080 (expired6978)、Goam's Elven Ears 99528 (goampuja)、Goam's Elven Ears - Proper RaceMenu Integration 122236、Kala's Elven Eyes Improved 94484 (naChooey/Kala)、Wearable Horns - SE 54531 (PraedythXVI)、Praedyth's Wearable Horns for RaceMenu 119549、Lovely Makeup 1/2 (scarlettdays2)、Lamenthia's Marks of Beauty、FRECKLES (TREBoy)、Skin Features Overlay (DomainWolf)、BB Nipple Blush (brys0nbb)、High Poly Head（**Google Drive 站外分发**：Posy Requirements 第二张表给出 drive.google.com/drive/folders/1V_jcYzwTiKnSv8Dbv-7Z0hh9SWbkn6Bi）
④ 截图服装：Tribal Hunter (cursist & Custom22)、RB's Scout (RussianBear)、Sera was Never (karurawasabi) —— 仅作 credits 提及，不入包
⑤ **付费资产不得入包并重申**：**[Dint999] BDOR Hairs（Patreon 付费）**、**RB's Scout（付费）** 一律不得内嵌/转发；且作者条款本身禁止含 BnP 资产的项目走 Patreon/Ko-fi/Boosty/付费墙/商业分发，两条红线叠加。

═══ 6. 与 P0 待核实的收口 ═══
【已定论】65274 主版 vs 115352：**用 65274**。可验证依据（官方原文/一手）：Posy 201704 Requirements 表格「BnP - Female Skin」href = /mods/65274；Description 正文「BnP - Female Skins (would look off on other skins)」链接同样 = /mods/65274；65274 页标题「BnP - Female Skin」v2.0、作者 TheNorthSisters，且其 All BnP mods 列表把「BnP - COtR faces」列为**另一个独立 mod** → COTR 是独立产品线。115352 的 "You are not allowed..." 声明属团队此前核实的**另一文件**，与本轮结论无关、不外推。
【已定论】HPH 兼容变体：**65274 内不存在**（全文 0 命中 High Poly/HPH；Files 无 HPH 专用 head 贴图、无 face normal HPH 变体、无 UV 转换包）；作者还禁止修改其文件。可验证规避路径：Posy 原文 "still would work on vanilla heads tho" → v0.1 用 vanilla head 即可让 BnP face 贴图（含 Esp fix 的 Bosmer 专属 face normal）生效。
【下载前必须向用户确认的具体问题】
① **4K 还是 2K？** 另：65274 页面显示「Downloaded 05 Dec 2026」+「You last downloaded a file from this mod on 05 Dec 2026」，与团队背景「本机 BnP 未下载/未安装」存在矛盾 —— 请确认该 4k CBBE 主文件是否仍在本机（E:\games\mo2 downloads / E:\downloads\skyrim / 浏览器下载目录），还是账号历史下载已删除，避免重复下载或误判。
② **是否启用 RSV（81668）+ 额外 BnP - RSV patch？** 若启用，随从作为新增 NPC 需 SPID 分发规则且与 RBT 互斥，工程量大幅上升；v0.1 建议不启用（与「只做设定层陷阱」一致）。
③ **头部方案**：v0.1 用 vanilla head（规避 HPH UV）还是坚持 HPH 完整复现？若坚持 HPH，需人工验证 UV 转换；且注意「Personal edits are allowed for your own private use only. Please do not redistribute」——本机改贴图若进交付包即违规。
④ **授权与交付平台**：是否已/何时向 TheNorthSisters + Khisartin 发私信？以及本项目是 GitHub 仓库交付，而条款要求「含 BnP 资产 mod 仅限 Nexus Mods 托管」——若交付包纯依赖式、不含任何 BnP 贴图，需在申请许可时**明确写明 GitHub 分发方式**（"Permission applies only to the specific project and distribution method described"），否则后续换平台要重新申请。

> ⚠️ **状态提示（2026-12-05 增量，不改写上文）**：本节 4 个问题已由用户拍板，状态重列见 **§8.4**。

═══ 7. 未核实清单（标证据等级） ═══
- 【官方原文 / 一手 · 已核实】本轮全部 Files 文件名/版本/大小/日期/描述、Requirements 表格、Permissions 全文、Changelogs、Installation、FAQ、Posy 201704 Requirements 与正文 —— 均 CDP 取得。
- 【需人工确认 · 官方原文矛盾】65274 页显示 2026-12-05 已下载过 4k CBBE 主文件，与「本机未下载/未安装」背景冲突；可能已删/换机/其他 profile。
- 【专业判断 · 未取到官方字样】主文件安装器是否为 FOMOD（页面 0 次 "FOMOD"）；依据 "During the installation you can select from..." 推定。
- 【未取到】各文件 "Preview file contents" 压缩包内部结构（face/body/hands/feet 具体路径）本轮未展开；「同套同版本同分辨率」结论基于官方原文（All parts covered / cannot use more than one skin mod / neck seam）+ 文件命名的专业判断。
- 【未取到 / 归档不可浏览】Asian WIP v1.9（团队背景 2023-05）：Files 页含 Old files 均无；页面注明 200 个 archived files 不可浏览，疑在其中。仅 Changelog v2.0 有 "Optional Akaviri texture..."，属 Extra Options 内选项（官方原文）。
- 【未取到 / 需工程验证】HPH 与 BnP face UV 兼容性：无任何官方说明；HPH 为 Google Drive 站外分发（Posy Requirements 给出链接，官方原文）。
- 【二手背景 · 本轮未访问】115352 COTR 版本轮未打开；其 "You are not allowed..." 声明为团队此前核实，已确认与本项目无关、不外推。
- 【需人工补齐】Posy 预设 (201704) 页面署名作者本轮未取；Khisartin 网站（DDS Workshop）具体 URL 页面未给可点击链接。
- 【团队背景 · 未复核】本机 MO2 状态（SkyrimSE 1.6.1170 / SKSE 2.2.6 / MO2 2.5.2 / 193 MOD / 4 个 Diamond 无 ESP / CBBE 3BA、HPH SE、RaceMenu AE、XPMSE 已装）本轮未读本地，采用主理人已核实背景；安装顺序/禁用清单据此推导属专业判断。
- 【待用户决策】独立 profile（决策 C）、4K/2K、RSV 启用、HPH 头部方案、授权申请与交付平台。
- 【P0 Blocker · 未取到】TheNorthSisters + Khisartin 书面许可尚未取得 → 发布门控 **No-Go**。

> ⚠️ **状态提示（2026-12-05 增量，不改写上文）**：本机 MO2 状态已由主理人本轮实测补充（§8.3）；「待用户决策」中的 4K/2K、HPH 头部方案、授权与交付平台已决，独立 profile 与 RSV 仍待决；「P0 Blocker」因不发布转为 N/A，详见 §8.1 / §8.4。

【下一步建议】① 先请用户回答第 6 节 4 个问题；② 并行启动授权私信（TheNorthSisters + Khisartin）；③ 用户授权落盘后我把本草案写入 `docs/architecture/03-BnP依赖下载清单.md` 并出可勾选发布清单 + `assets/credits.md` 初稿；④ 授权到手前不发布、不内嵌任何 BnP 贴图。付费资产（Dint999 BDOR Hairs / RB's Scout）红线不变。

---

## §8 决策落地（2026-12-05 用户拍板）

### 8.0 四项决策一览（用户原样转达）

| # | 决策 | 用户原话 | 对本文档的影响 |
|---|------|----------|----------------|
| 1 | **B：只做本机自用** | GitHub 只做代码管理，不上传第三方资产，不发布含第三方资产的 Release | §8.1；发布门控由 No-Go 改为「不发布，N/A」 |
| 2 | **B：完整 HPH 方案** | 坚持 High Poly Head 完整复现 | §8.2；需现场验证 HPH UV / face normal 匹配 |
| 3 | **使用 4K BnP** | 并问「我的 CBBE 3BA 是 2k 吗？如果是的话切换到 4K」 | §8.3；锁定 4k CBBE 主文件 1.5GB，并直接回答该疑问 |
| 4 | **允许落盘** | 并要求「你再给我一个待下载列表」 | 本文件落盘；新增 §9 |

### 8.1 决策一：本机自用 / 不发布

- **发布门控**：草案「结论速览」中的 **No-Go（授权未清）** 因用户选择「不发布」而改为 **「不发布，N/A」** —— 不进入发布流程，故不触发 go/no-go 判定。⚠️ **这不等于授权已取得，也不等于风险归零**；本判定仅在本机自用前提下成立。
- **条款残留提示（如实保留，不得写成「完全无风险 / 无需许可」）**：65274 本体授权原文 "You must obtain our permission **Before** using any of our assets."；FAQ 原文 "Can I use your skin on followers/NPCs? **Yes, but you first have to contact us via message** about it so we can discuss terms of use."。**即便纯本机私用，作者字面仍要求先联系**；只是因不分发、不上传，实际风险面极低。建议用户**自行决定是否发一封告知私信**给 TheNorthSisters（若涉及改贴图，条款还要求一并知会 Khisartin / DDS Workshop）。
- **GitHub 仓库边界**：`D:\github\skyrim-followers` 仅作代码管理 —— 只提交代码与文本；**不提交任何第三方贴图/资产二进制**；**不建含第三方资产的 Release**；不镜像 65274 文件本体（条款 "mods containing our assets must remain exclusively hosted on Nexus Mods"）。本文件及 `assets/credits.md` 均为文本，符合该边界。
- `assets/credits.md` **仍建议保留作本机台账**（§5 的 ①–⑤ 条目清单原样有效），便于日后若改变分发形态时补齐授权链；本轮硬约束仅写本文件，**未创建** `assets/credits.md`。
- **若未来改为任何分发形态**（含 Release、网盘、他人设备、其他平台），必须重新走 §5 授权链与 go/no-go 门控；条款 "Permission applies only to the specific project and distribution method described when requesting permission... you must ask us again."

### 8.2 决策二：完整 HPH 方案

- 沿用本轮已定论事实：**65274 内不存在官方 HPH 兼容变体**（Files + Description + Changelogs 全文 0 次出现 High Poly / HPH；Requirements 也无 HPH；无 HPH 专用 head 贴图、无 face normal HPH 变体、无 UV 转换包），且作者 "**Can I modify your files? No.**" 禁止修改其文件。
- 用户坚持完整 HPH → 在**本机私用**前提下，作者条款 "Can I make personal edits? **Yes. Personal edits are allowed for your own private use only. Please do not redistribute your personal edits.**" 使本地改贴图落在允许范围；但**本地改出的任何贴图不得进入任何分发物 / 不得提交 GitHub / 不得进 Release**。
- **需现场验证项**（专业判断，未取到官方说明）：HPH 头部 UV 与 BnP face diffuse / normal 的匹配；Esp fix 提供的 **Bosmer 专属 face normal** 在 HPH 网格上的表现；颈缝（neck seam）；耳朵与 headpart 对齐；4K 放大后的可视差异。建议用独立 MO2 profile 隔离排查（决策 C 仍待用户拍板）。
- **回退方案保留**：Posy 原文 "High Poly Head (still would work on vanilla heads tho)" 仍有效 —— 若 HPH 匹配验证成本过高，可退回 vanilla head，BnP face 贴图直接生效。这不改变用户本轮「完整 HPH」的拍板，仅作工程兜底记录。

### 8.3 决策三：4K BnP，并直接回答「我的 CBBE 3BA 是 2k 吗？如果是的话切换到 4K」

> **用户疑问**：「我的 CBBE 3BA 是 2k 吗？如果是的话切换到 4K」

**答：是 2K，但不需要「切换 CBBE 3BA」。** 2K/4K 是**贴图包**的属性；CBBE 3BA 是 **mesh / 骨架 / 身形**模组，两者不是同一层，不存在「把 3BA 切成 4K」这回事。只需下载 **4K 版 BnP 主文件**，并在 MO2 左面板把 BnP 排在现有 2K 贴图之后（压过它们）即可。

主理人 2026-12-05 本机实测（可直接引用）：

| 项目 | 实测 |
|------|------|
| `CBBE 3BA`（meta.ini：modid=**30174**、version=**2.48.0.0**） | 8 个 DDS **全为 2048×2048** |
| `Diamond Textures CBBE v2 based on FSC` | 44 个 DDS 抽查**全为 2048×2048** |
| 基础 CBBE | 1024 / 512 |
| `Diamond CBBE 3BA Bodyslide` | **无 DDS**（纯 CalienteTools 几何预设） |

→ **结论口径**：本机皮肤贴图是 **2K**；但 2K/4K 是贴图包属性，CBBE 3BA 是 mesh/骨架，**不需要「切换 CBBE 3BA」**，只需下载 4K 版 BnP 主文件并在 MO2 左面板压过现有 2K 贴图。

- **必下主文件锁定**：`BnP female skin 4k (CBBE Player and Replacer)`｜v2.0｜**1.5GB**｜10 Jul 2023, 3:35AM（2K 版 477.3MB **不选**，二选一且只装一个）。
- **显存成本**：4K BC7 贴图的显存/内存占用约为 2K 的 4 倍量级（专业判断，未实测）；完整 HPH + 4K + 多个 overlay 叠加，对显存与加载时间压力上升，建议先在独立 profile 里跑通再并入。
- **排查期变量增多**：4K 放大了贴图路径/颈缝/UV 不匹配的可视差异；叠加「完整 HPH 方案」后，face UV 验证、Bosmer face normal、耳朵/headpart 对齐都需要现场确认。建议按 §4 安装顺序**逐层加、每层截图比对**，避免一次性全装后难以定位问题。
- **`Diamond CBBE 3BA Bodyslide` 特别说明**：无 DDS、纯几何预设，与 BnP 贴图不争用贴图路径；但它属 4 个 Diamond MOD 之一，按 §4 官方 "cannot use more than one skin mod" 口径仍在**安装 BnP 时禁用清单**内（可由用户在 MO2 现场决定是否单独保留 Bodyslide 预设）。

### 8.4 §6「下载前必须向用户确认的问题」状态重列（不改写 §6 原文）

| §6 原问题 | 状态 | 结论 |
|-----------|------|------|
| ① 4K 还是 2K？ | **已决** | 用户拍板 **4K**；锁定 `BnP female skin 4k (CBBE Player and Replacer)` 1.5GB（见 §8.3） |
| ① 附：页面「Downloaded 05 Dec 2026」与「本机未下载」矛盾 | **已澄清（主理人 00:16 实测）** | 账号侧下载记录 ≠ 本机文件。本机 `C:\Users\27045\Downloads` 中 **BnP 正式压缩包与 N 网 201704 预设主文件仍未见**；两个 `.crdownload` 进行中且文件名为「未确认」。需人工核对档位（见 §9.5） |
| ② 是否启用 RSV（81668）+ 额外 BnP - RSV patch？ | **待决**（建议不启用） | v0.1 建议不启用：随从作为新增 NPC 需 SPID 分发规则、与 RBT 互斥、工程量与「只做设定层陷阱」冲突。用户本轮未表态，保留 |
| ③ 头部方案：vanilla head vs 完整 HPH | **已决** | 用户拍板 **完整 HPH 方案**（§8.2），需现场验证 HPH UV / face normal 匹配 |
| ④ 授权与交付平台 | **已决** | 本机自用 + GitHub 仅代码管理、不上传第三方资产、不发布含第三方资产的 Release（§8.1）；**仅剩「是否发一封告知私信」由用户自定** |

### 8.5 草案「下一步建议」状态更新（原文保留，此处仅注记）

- ①「先请用户回答第 6 节 4 个问题」→ 已答 3 项，剩 **RSV 待决** + **告知私信自定**。
- ②「并行启动授权私信（TheNorthSisters + Khisartin）」→ 转为「用户自定是否发告知私信」，不再是发布前置 Blocker。
- ③「用户授权落盘后写入本文件并出可勾选发布清单 + `assets/credits.md` 初稿」→ **本文件已落盘**；`assets/credits.md` 仍建议保留作本机台账（本轮硬约束仅写本文件，未创建）。
- ④「授权到手前不发布、不内嵌任何 BnP 贴图」→ 改为「**不发布**（用户决策）、不内嵌任何第三方资产二进制、不建含第三方资产的 Release」。

---

## §9 待下载列表（可勾选）

> **使用说明**：本组「必下」= 完整复现链路中**必须存在**的项目；状态标「本机已有 / 已下载」的项**无需重复下载，仅作核对**。真正需要从网络获取的是标「需下载」的项。
> **证据边界**：BnP 65274 的文件名/版本/大小/日期来自本轮官方原文；Posy 201704 预设主文件 2.3MB、本机下载实况与 CBBE 3BA 实测来自主理人本轮提供（本轮未联网复核）；其余依赖的 N 网 ID 来自 Posy 201704 Requirements 表格（本轮官方原文），**未标注大小的均为未取到**。
> **ESP master 总说明**：本轮未联网打开各依赖页。除 BnP 65274 的 "Esp fix" 为官方原文确认的 **ESL-flagged esp** 外，**所有依赖是否含 ESP、是否需列为随从 ESP 的 master 均未核实，一律标「待核验」**。依赖式交付打包前须在 CK / xEdit 中核对随从 ESP 的 master 列表 —— 漏列会导致用户缺件报错，误列（把纯贴图/预设包设成 master）会造成不必要的硬依赖。此项为后续 go/no-go 门控项；本轮「不发布」不触发，但改变分发形态时必须补齐。

### 9.1 合规前置（非下载）

- [x] **用户已拍板四项决策**（本机自用 / 完整 HPH / 4K / 允许落盘）—— 已决，见 §8.0。
- [ ] **告知私信（用户自定）**：65274 原文 "You must obtain our permission **Before** using any of our assets"；FAQ "Can I use your skin on followers/NPCs? Yes, but you first have to contact us via message about it so we can discuss terms of use"。即便私用，作者字面仍要求先联系；**风险面因不分发而极低，但不得写成「完全无风险 / 无需许可」**。收件方：TheNorthSisters（N 网私信）；若涉及改贴图，条款还要求 Khisartin（Discord / DDS Workshop）。
- [ ] **GitHub 仓库边界**：只提交代码与文本；不提交任何第三方贴图/资产二进制；不建含第三方资产的 Release；不镜像 65274 文件本体。
- [ ] **`assets/credits.md` 本机台账**（建议保留）：按 §5 的 ①–⑤ 登记 BnP 65274 / Fridam + Khisartin / 原页链接 / Khisartin 网站 / 文件级 credits 全列表 / Posy 201704 及其依赖 credits。本轮未创建。
- [ ] **发布门控登记**：「不发布，N/A」（原 No-Go 因不发布不再触发）；若未来改分发形态，须重走授权链与 go/no-go。

### 9.2 必下（含本机已满足项，逐项核对）

- [ ] **① BnP female skin 4k (CBBE Player and Replacer)**
  - 状态：**需下载**（本机 `C:\Users\27045\Downloads` 中 BnP 正式压缩包仍未见）
  - N 网 ID：**65274**（Files → Main files）｜版本 **2.0**｜大小 **1.5GB**｜10 Jul 2023, 3:35AM
  - ESP master：**已知（官方原文）** —— BnP 无独立 ESP 文件；主文件安装器内 "Esp fix" 为 **ESL-flagged**、不占 LO。随从 ESP 是否需将其列为 master **待核验**（v0.1 建议不列）
  - 只装这一个主文件；face/body/hands/feet/complexions 同套、同版本、同分辨率；账号记录「Downloaded 05 Dec 2026」待核对（见 9.5）

- [ ] **② BnP female small update**
  - 状态：**需下载**｜N 网 ID：**65274**（Update files）｜版本 **2.1**｜大小 **34.4MB**｜08 Feb 2024, 5:05AM
  - ESP master：纯贴图覆盖，无 ESP（已知）；不影响 master

- [x] **③ 安装时勾选 "Esp fix"（安装选项，非下载项）**
  - 状态：**安装动作**，无需下载｜N 网 ID：**65274**｜大小：不适用
  - 说明：ESL-flagged esp，不占 LO；修女性 afflicted 手贴图 bug，并**给 Bosmer 独立 face normal**（官方 FAQ 原文）
  - ESP master：随从 ESP 是否需列 master **待核验**（v0.1 建议不列）

- [ ] **④ Posy Wood Elf Racemenu Preset 主文件**
  - 状态：**需下载**（本机未见）｜N 网 ID：**201704**｜大小 **2.3MB**（主理人本轮提供，本轮未联网复核）｜版本/日期：未取到
  - ESP master：预设文件（通常 .jslot，无 ESP），**待核验**包内容

- [ ] **⑤ High Poly Head**
  - 状态：**本机已有 High Poly Head SE**（团队背景），**版本待核对是否即 Posy 所用 Google Drive 版**；用户已决「完整 HPH 方案」
  - 链接：**Google Drive 站外分发** `drive.google.com/drive/folders/1V_jcYzwTiKnSv8Dbv-7Z0hh9SWbkn6Bi`（Posy 201704 Requirements 第二张表，官方原文）｜N 网 ID：不适用｜大小：未取到
  - ESP master：**待核验**｜需现场验证 HPH UV / face normal 匹配（§8.2）

- [ ] **⑥ RaceMenu**
  - 状态：**本机已有 RaceMenu AE**（团队背景）｜N 网 ID：**19080**（expired6978）｜大小：未取到
  - ESP master：**待核验**（SKSE 插件，是否含 .esp 未核实）

- [ ] **⑦ Kala's Elven Eyes - Improved**
  - 状态：**已下载完成（待安装）**｜N 网 ID：**94484**｜文件名 `Kala's Elven Eyes - Improved 2k-94484-2-0-0-1778056007.7z`｜大小 **346,201,802 字节**（主理人 00:16 复核，00:13 完成）
  - ESP master：**待核验**

- [ ] **⑧ Goam's Elven Ears (Old Version)**
  - 状态：**需下载**｜N 网 ID：**99528**（goampuja）｜大小：未取到｜ESP master：**待核验**
  - Posy 正文注：耳朵可选（"if you want the ears. Otherwise you can easily fix the missing ears by fiddling with the ear sliders"）→ 不要耳朵时可移入 9.3

- [ ] **⑨ Goam's Elven Ears - Proper RaceMenu Integration**
  - 状态：**需下载**｜N 网 ID：**122236**（naChooey）｜大小：未取到｜ESP master：**待核验**
  - 与 ⑧ 配套；同样属 Posy 正文标注的「可选耳朵」链路

- [ ] **⑩ Wearable Horns - SE**
  - 状态：**需下载**｜N 网 ID：**54531**（PraedythXVI）｜大小：未取到｜ESP master：**待核验**
  - Posy 正文注：犄角可选（"if you want the horns"）→ 不要犄角时可移入 9.3

- [ ] **⑪ Praedyth's Wearable Horns for RaceMenu**（Wearable Horns 的 RM Integration）
  - 状态：**需下载**｜N 网 ID：**119549**｜大小：未取到｜ESP master：**待核验**
  - 与 ⑩ 配套；对应团队清单中的「Wearable Horns 54531 + 其 RM Integration」

- [ ] **⑫ Lovely Makeup 1 和 2**
  - 状态：**需下载**｜N 网 ID：**未取到**（Posy 正文只给名称）｜大小：未取到｜ESP master：**待核验**（overlay/tintmask 类通常无 ESP，但未核实）

- [ ] **⑬ Lamenthia's Marks of Beauty** — 状态：**需下载**｜N 网 ID：**未取到**｜大小：未取到｜ESP master：**待核验**
- [ ] **⑭ FRECKLES** — 状态：**需下载**｜N 网 ID：**未取到**｜大小：未取到｜ESP master：**待核验**
- [ ] **⑮ Skin Features Overlay** — 状态：**需下载**｜N 网 ID：**未取到**｜大小：未取到｜ESP master：**待核验**
- [ ] **⑯ BB Nipple Blush** — 状态：**需下载**｜N 网 ID：**未取到**｜大小：未取到｜ESP master：**待核验**
  - ⑫–⑯ 均为 Posy 正文「Overlays for the details」组的妆容/细节叠加层，credits 作者依次为 scarlettdays2 / Lamenthia / TREBoy / DomainWolf / brys0nbb（见 §5 ③）

- [ ] **⑰ [Dint999] BDOR Hairs**
  - 状态：**付费需自行取得（Patreon 付费）**｜N 网 ID：不适用（站外付费）｜大小：未取到｜ESP master：**待核验**
  - Posy 正文原注 "unfortunately a paywalled patreon mod"；**不得入包、不得转发**（见 9.6）

- [ ] **⑱ CBBE 3BA (3BBB)**
  - 状态：**本机已有**（meta.ini modid=30174、version=2.48.0.0；8 个 DDS 全 2048×2048）｜N 网 ID：**30174**｜大小：未取到｜ESP master：**待核验**
  - **不需「切换到 4K」**（§8.3）；BnP 4K 贴图在 MO2 左面板压过现有 2K 贴图即可

- [ ] **⑲ XPMSE / BodySlide / SKSE 2.2.6 / MO2 2.5.2**
  - 状态：**本机已有**（团队背景：SkyrimSE 1.6.1170 / SKSE 2.2.6 / MO2 2.5.2 便携实例 `E:\games\mo2`，profile Default，193 MOD）｜大小：未取到｜ESP master：**待核验 / 不适用**
  - BodySlide 不需因 BnP 重跑（§4）

### 9.3 可选 / 按需

- [ ] **Goam's Elven Ears 99528 + RM Integration 122236** —— 若不要耳朵可省（Posy 原文允许用 ear sliders 修）
- [ ] **Wearable Horns 54531 + RM Integration 119549** —— 若不要犄角可省
- [ ] **BnP Younger looking hands**｜65274｜v2.1｜13.1MB —— 去手背青筋，纯审美
- [ ] **BnP Sk fix**｜65274｜0KB —— 仅当出现 "weird lightning lines on the skin"
- [ ] **Extra matte CBBE**｜65274｜3.1MB —— 仅当嫌皮肤太油亮
- [ ] **BnP female presets**｜65274｜15.8MB —— 作者截图预设包；Posy 为独立预设，本项目不需要
- [ ] **BnP Extra Options 4k CBBE 1.4GB / 2k CBBE 523.6MB** —— 仅当走 RSV（**建议 v0.1 不启用**，待决）
- [ ] **RSV 链路**：Racial Skin Variance - SPID **81668** + 「BnP - RSV patch」（另一个 mod 页，不在 65274 Files）+ SPID 分发规则 —— **待决**，v0.1 建议不启用；与 RBT **29725** 互斥（官方 Requirements 原文 "cannot be used with RBT"）
- [ ] **BnP CBBE 4k/2k Wetfunction patch**｜65274｜50.6MB / 13.0MB —— 仅当装 Wet Function Redux SE **78804**
- [ ] **BnP female DVA patch**｜65274｜106.0MB —— 仅当装 DVA - Dynamic Vampire Appearance **96817**
- [ ] **截图服装 Tribal Hunter / Sera was Never** —— 仅截图用，不入随从包（付费 RB's Scout 见 9.6）
- [ ] **Koralina 局部妆容/眉毛** —— 本机已有（团队背景）；需核对是否与 BnP 自带 Makeup tintmasks 争用路径（§4）
- [ ] **独立 MO2 profile（决策 C）** —— 建议启用，用户待拍板（§4）

### 9.4 不需要

- [x] **BnP female skin 2k (CBBE Player and Replacer)** 477.3MB —— 已锁定 4K，二选一
- [x] **全部 UNP / UNP RBT / BHUNP 31126 / COCO Body 62052 / 8k 主文件与旧版** —— 身形不符，本机 CBBE 3BA
- [x] **全部 pubes / pube option 系列** —— 2D pubes，与设定/合规无关
- [x] **BnP female extra options fixes** 59.0MB —— 官方注明仅 Dremora / fantasy Orc 用户
- [x] **Extra options female Snow elf** 183.3MB —— Snow elf 专用
- [x] **全部 BnP Old files（31 个，v1.8 / v1.7）** —— 已被 v2.0 取代；另有 **200 个 archived files 不可浏览**
- [x] **Race-Based Textures (RBT) 29725 及 RBT 旧文件** —— 与 RSV 互斥，本机无 RBT
- [x] **独立的「RSV 版」BnP 主文件 / 独立 Asian WIP / Akaviri / COCO 主文件** —— 65274 Files 页不存在（§1、§3）
- [x] **本机 4 个 Diamond MOD —— 安装 BnP 时必须禁用**（非「不下载」，而是「禁用」）：
  - `Diamond Textures CBBE v2 based on FSC`（44 个 DDS 抽查全 2048×2048）
  - `Diamond CBBE 3BA Bodyslide`（**无 DDS**，纯 CalienteTools 几何预设）
  - `Diamond 3BA puffy pussy normal maps`
  - `Diamond Skin Unofficial Addon - Veiny Breasts`
  - 依据官方 "You cannot use more that one skin mod"，混用必出 neck seam（§4）

### 9.5 本机下载实况（主理人 00:16 复核）与 4K / 2K 体积对照

| 文件 | 字节数 | 状态 | 备注 |
|------|--------|------|------|
| `C:\Users\27045\Downloads\Kala's Elven Eyes - Improved 2k-94484-2-0-0-1778056007.7z` | **346,201,802** | **已完成（00:13）** | N 网 94484，2k，待安装 |
| `未确认 755135.crdownload` | **423,346,158** | 进行中、仍在增长（00:16） | 文件名「未确认」，**无法判定归属** |
| `未确认 772291.crdownload` | **81,510,382** | 进行中、仍在增长（00:16） | 同上 |
| BnP 正式压缩包 | — | **未见** | 需下载（9.2 ①） |
| N 网 201704 预设主文件 | — | **未见** | 需下载（9.2 ④） |

4K / 2K 主文件体积对照（65274 Files 页官方原文）：

| 档位 | 主文件 | 大小 |
|------|--------|------|
| **4K（已选）** | `BnP female skin 4k (CBBE Player and Replacer)` | **1.5GB** |
| 2K（不选） | `BnP female skin 2k (CBBE Player and Replacer)` | 477.3MB |

⚠️ **核对提醒（务必转达用户）**：两个 `.crdownload` 均无明确文件名；423,346,158 字节 ≈ 423.3 MB（接近但未达 2K 的 477.3MB），81,510,382 字节 ≈ 81.5 MB；**4K CBBE 主文件为 1.5GB，远超二者当前体积**。请在浏览器「下载内容」页核对这两个任务各自对应的 N 网文件名与档位，避免：① 误把 2K 当成 4K；② 与已完成的 Kala's Eyes 重复下载；③ 等两个任务结束后再确认是否仍需手动下载 4K CBBE 主文件。**不要凭体积反推文件名** —— 本轮无法判定这两个未完成任务的归属（文件名「未确认」），不臆断。

### 9.6 付费资产红线（不变）

- **[Dint999] BDOR Hairs（Patreon 付费）**、**RB's Scout（RussianBear，付费）**：**不得入包、不得转发、不得内嵌任何二进制**；仅可由用户自行合法取得并在本机安装。
- 65274 授权条款另禁止含其资产的项目走 Patreon / Ko-fi / Boosty / 付费墙 / 商业分发（§5）；两条红线叠加。
- 截图服装 **Tribal Hunter**（cursist & Custom22）、**Sera was Never**（karurawasabi）仅作 credits 提及，不入随从包；**RB's Scout** 同上且为付费。

### 9.7 安装后核对（承接 §4，非下载项）

- [ ] MO2 左面板：BnP 主文件排在**尽量靠后**，压过所有冲突贴图；顺序 ① CBBE 3BA → ② BnP 4K 主文件（勾 Esp fix）→ ③ BnP small update v2.1 → ④ Optional → ⑤ Misc
- [ ] 禁用 4 个 Diamond MOD；核对 Koralina 局部贴图路径冲突
- [ ] 现场验证 HPH UV / face normal / 颈缝 / 耳朵与 headpart 对齐（§8.2）
- [ ] 逐层截图比对（4K + 完整 HPH 排查期变量增多，§8.3）
- [ ] 回滚预案就位：左面板取消勾选 BnP 主文件 + update/optional 覆盖；用独立 profile 则切回 Default
- [ ] CK / xEdit 核对随从 ESP 的 master 列表（见本节开头 ESP master 总说明）；本轮「不发布」不触发，改分发形态时必须补齐

---

> **文档维护**：本文件由 release-ops-lead（路远行）维护。§1–§7 为 T-BNP-DEP-01 调研定稿，如需修订须重新取证并标注；§8/§9 为决策落地与执行清单，随用户决策与本机实测增量更新。所有「未取到 / 待核验 / 专业判断」项不得静默改为已确认。
