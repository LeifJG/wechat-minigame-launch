# wechat-minigame-launch

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

一个面向 AI Agent 与独立开发者的 **微信小游戏上线可复用 Skill**：把「立项 → 资质/备案 → 隐私合规 → 提审文案与截图 → 图标/推广图/游戏圈/实机视频物料 → 加固上传备份 → 真机门禁 → 提交审核/发布正式版 → 上线后迭代」整理成可执行流程、检查清单、模板和本地校验脚本。

> 社区经验整理，**不是微信官方文档**，不构成合规或过审承诺。平台规则、资质要求、后台控件和审核口径会变化，落地前请以微信公众平台与官方通知为准。

---

## 作者的小游戏（欢迎扫码试玩）

如果这个 skill 对你有帮助，也欢迎微信扫码 / 长按识别，试试作者做的两款小游戏——都是单机、免登录、无内购，广告全部可选：

<table>
<tr>
<td align="center" width="50%">
<img src="assets/qr-jieyasuikuai.png" width="220" alt="《解压碎块》微信小游戏码" />
<br /><b>《解压碎块》</b>
<br />竖屏解压消除 · 8×8 棋盘拖方块，填满一行或一列就整行粉碎
<br />100 关闯关 + 每日 40 步 + 无限模式 · 几分钟爽一局
</td>
<td align="center" width="50%">
<img src="assets/qr-shuaigou-daluandou.png" width="220" alt="《甩钩大乱斗》微信小游戏码" />
<br /><b>《甩钩大乱斗》</b>
<br />横屏 1v1 钩索竞技 · 甩出藤钩，把会预判的 AI 对手拖进荆棘与陷阱
<br />20 关 20 个 AI + 各种地形/事件 + 多款皮肤 · 支持 PC 键鼠与鼠标瞄准
</td>
</tr>
</table>

- **《解压碎块》**：拖块填满整行/整列，看整行方块粉碎飞散；适合想放空几分钟的时候。
- **《甩钩大乱斗》**：钩中只是开始，拖进陷阱才算赢；对手不是木桩，会预判走位、侧闪、格挡和反打。

> 这两款游戏的名称、图标、二维码与游戏内容/素材版权归作者所有，**不在本仓库 MIT 授权范围内**；二维码仅用于扫码体验这两款游戏，请勿修改或另作他用。

---

## 为什么做这个

小游戏上线最容易踩的坑通常不在玩法代码，而在这些地方：

- **概念混了**：上传开发版 ≠ 提交审核 ≠ 发布正式版；提审必填项 ≠ 推广/投放素材。
- **文档过期**：提审信息停在很早的版本、自审模板还是旧关卡数、介绍写“广告位未配置”、检查清单还写“无排行榜/无某能力”，复制到后台就被退。
- **隐私合规后补**：首启独立同意、官方指引、官方授权、好友榜等敏感能力的前置提示、后台指引入口与提审隐私勾选不一致。
- **素材超限**：只压交付目录不压高清源目录；用四舍五入的 KB 判断 200KB；视频封面混入 PNG；静态截图推拉冒充实机视频。
- **截图不对**：用网页预览截图（没有微信胶囊、版本旧）去提审。
- **PC 端适配**：引擎只在特定平台启用键盘输入源，结果提示显示了但按键无反应；或只把空格当主操作，不引导鼠标瞄准。
- **构建/发布链路**：加固后忘拷回、忘 patch、上传错目录、审核通过忘点发布。

这个 skill 把这些经验固定成阶段门禁、清单和可执行校验，下个项目直接复用。

## 内容

```text
wechat-minigame-launch/
├── SKILL.md                       # 主入口：安装/使用、完整流程、阶段门禁、坑清单、资源导航
├── README.md                      # 本文件：安装使用指南、作者小游戏、FAQ
├── LICENSE                        # MIT（仅 skill 文本/脚本；游戏品牌与素材除外）
├── assets/                        # 作者小游戏二维码（仅 README 展示用）
├── references/
│   ├── launch-checklist.md        # 分阶段上架检查清单（状态表 / 合规 / 提审 / 真机 / 发布）
│   ├── material-specs.md          # 图片、视频、封面规格、字节口径、验收与生成规则
│   ├── agent-material-generation.md # 让 Agent 直接按用户要求生成图片/视频物料：提示词模板、流程与红线
│   └── pc-wechat-notes.md         # PC 微信 / Cocos 3.8.6 键盘输入源与鼠标瞄准引导案例
├── templates/
│   ├── launch-info.md             # 多字数简介、场景、玩法、商业化、上线填写清单
│   ├── review-copy.md             # 版本描述、审核备注、测试路径、玩家公告
│   └── self-review-report.md      # 游戏自审自查报告模板
└── scripts/
    ├── check_material_sizes.py    # 逐文件检查图片/封面的真实格式、尺寸、字节与视频编码
    └── check_stale_docs.py        # 扫描提审文档里的旧版本号 / 旧表述残留
```

## 安装

### 方式 A：DeepSeek Harness（DSH）用户级安装（推荐，所有项目可用）

把整个 `wechat-minigame-launch` 目录放到 `~/.dsh/skills/`：

```powershell
# Windows PowerShell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.dsh\skills" | Out-Null
Copy-Item -Recurse .\wechat-minigame-launch "$env:USERPROFILE\.dsh\skills\wechat-minigame-launch"
```

```bash
# macOS / Linux
mkdir -p ~/.dsh/skills
cp -R ./wechat-minigame-launch ~/.dsh/skills/
```

然后新开一个 DSH 会话，skill 目录会出现 `wechat-minigame-launch`。也可以把目录软链接过去，更新仓库后无需重复复制。

### 方式 B：项目级安装（只对某个项目生效）

```powershell
# 放到当前项目的 .dsh/skills/（或 .agents/skills/）
New-Item -ItemType Directory -Force .\.dsh\skills | Out-Null
Copy-Item -Recurse .\wechat-minigame-launch .\.dsh\skills\wechat-minigame-launch
```

项目级 skill 适合随项目一起提交，让团队/协作者 clone 后都能用。

### 方式 C：其它支持 `SKILL.md` 的 Agent

把目录放到它的 skills 根目录；若不支持自动发现，在对话里直接让 Agent 读取 `SKILL.md`，并说明按需读取其 `references/`、`templates/`、`scripts/` 即可。

## 怎么使用

### 1. 让 Agent 加载 skill

在支持 skill 的客户端里直接说：

- “**用 `wechat-minigame-launch` 帮我做这个新项目的上线准备。**”
- “**按 `wechat-minigame-launch` 核对物料规格并跑检查脚本。**”
- “**用 `wechat-minigame-launch` 审一遍提审文案和截图，列出缺什么。**”

Agent 会先读 `SKILL.md`，再按当前任务只加载需要的 reference/template/script（不会一次把全部内容塞进上下文）。

### 2. 典型工作流

1. **立项当天**：定稿主体（个人/企业）、变现（IAA/IAP）、游戏名称、类目、运营地区；立刻启动小游戏备案、ICP 备案（如需要）、软著、自审自查、隐私指引、适龄等长周期项。
2. **开发期就把合规内建**：首启独立隐私弹窗、官方指引与官方授权、大厅/设置常驻入口、好友榜等敏感能力前置提示、适龄提示与健康游戏忠告、广告降级、无未备案能力。
3. **提审资料包（单一事实源）**：复制 `templates/launch-info.md`、`templates/review-copy.md`、`templates/self-review-report.md` 到项目 `docs/launch/`；把 `{{...}}` 替换为当前版本真实事实；状态表和证据同步更新。
4. **做物料前先读规格**：按 `references/material-specs.md` 制作图片/视频；运行 `scripts/check_material_sizes.py` 全绿再交付；提审截图用当前版本在微信内重新截取。
5. **旧文档审计**：用 `scripts/check_stale_docs.py` 扫掉旧版本号/旧关卡数/旧功能声明（如“无排行榜”“广告位未配置”），再复制到后台。
6. **构建/加固/上传/发布**：按 `SKILL.md` 阶段 5–7 与 `references/launch-checklist.md` 过门禁；审核通过后记得点「发布正式版」，并保留回滚构建与备份。

### 3. 示例提示词

```text
用 wechat-minigame-launch 给这个新项目建立上线资料包：
先过阶段 0/1（主体/变现/类目/名称、资质备案时间表），
再输出当前阶段缺什么、下一步该做什么，不要一次生成所有文档。
```

```text
按 wechat-minigame-launch 做提审前资料审计：
1) 扫描 docs/ 提审文档的旧版本号与旧表述；
2) 用脚本检查所有对外图片/视频规格；
3) 对照 launch-checklist 列出提审门禁缺口（附文件路径与证据）。
```

```text
用 templates/review-copy.md 为当前版本生成：版本描述（≤200字）、审核备注、测试路径、玩家公告；
先核对当前包的功能/广告/榜单/隐私事实，再填写，不写未实现能力。
```

### 4. 手动使用（不使用 Agent 时）

```bash
# 1) 读主入口与清单
less SKILL.md references/launch-checklist.md

# 2) 复制模板到项目并填写
mkdir -p <project>/docs/launch
cp templates/launch-info.md templates/review-copy.md templates/self-review-report.md <project>/docs/launch/

# 3) 物料全量字节/尺寸/格式/编码审计（推荐目录布局，见 references/material-specs.md）
python scripts/check_material_sizes.py <project>
# 视频检查需要 ffmpeg 的 ffprobe：放到 PATH，或设置环境变量 FFPROBE=/path/to/ffprobe

# 4) 旧提审文档扫描
python scripts/check_stale_docs.py --version 2.3.0 --allow 2.1.0 --forbid "13 关" --forbid "无排行榜"
```

依赖：脚本需 Python 3.10+；`check_material_sizes.py` 需 Pillow 和 ffprobe/ffmpeg（图片可单独检查，视频缺 ffprobe 会报错提示，不会静默通过）。

## 让 Agent 直接生成图片 / 视频物料

**不用自己写脚本、不用学设计软件。** 把游戏事实和想要的东西告诉 Agent，它会按 `references/material-specs.md` 的规格直接生成、压缩、验收：

- 支持：图标（512/144 PNG）、分享图（500×400，5:4）、通用素材封面（650×250 JPEG）、详细推广图（横版 3 张 + 竖版 3 张，交付版 + 高清源）、游戏圈配图（1080×1080，可配套帖子文案与排期）、扫码海报、实机横版/竖版视频与封面、更新版物料替换。
- 你只要给：**游戏名、一句话卖点、核心特色、现有实机截图/本地可运行包、品牌风格/主色/Logo、想要哪些物料、输出目录**（不确定的写“按你建议”）。
- Agent 会先给：**规格清单 + 文案 + 版式草案/分镜**，确认后再批量生成；最终交付逐文件表格（格式/尺寸/实际字节/KiB/状态）并跑 `check_material_sizes.py` 到全绿。
- 完整操作手册、分场景可复制提示词、Agent 执行流程与红线：[references/agent-material-generation.md](references/agent-material-generation.md)。

### 直接复制这句给 Agent

```text
用 wechat-minigame-launch，根据以下要求直接帮我生成图片/视频物料：
- 游戏名：{{名称}}；一句话卖点：{{...}}
- 核心特色：{{关卡数/AI数/角色/玩法/皮肤等，3 条以内}}
- 风格/主色/Logo/字体：{{...}}
- 当前实机截图目录：{{路径}}；可运行构建/录屏条件：{{...}}
- 想要的物料：{{全套 / 封面+推广图 / 实机视频+封面 / 游戏圈配图 / 更新物料}}
- 输出目录：{{...}}
请先给规格清单、文案与版式/分镜草案，我确认后再生成；生成脚本保留可复跑，最后跑 check_material_sizes.py 并给我逐文件表格。
```

### 更具体的需求可以这样说

- **只做图**：“用 `wechat-minigame-launch` 生成 3 张横版 + 3 张竖版详细推广图、650×250 封面和 500×400 分享图；主视觉用我 `docs/screenshots/` 里的真实对局截图，配小 Logo + 大标题；中文由代码排版，不要图像模型乱写字；输出脚本可复跑并跑检查脚本。”
- **实机视频**：“用 `wechat-minigame-launch` 录 2 支 1920×1080 实机横版视频（20–30 秒、H.264+AAC、每支 <50MB、真实连续对局，不许用静态截图推拉）和 1 支 1080×1920/720×1280 竖版视频，配 JPG 封面（含 Logo + 游戏名 + 主视觉），先给我分镜确认。”
- **游戏圈**：“用 `wechat-minigame-launch` 按我这款游戏的当前版本生成 12 张 1080×1080 游戏圈配图和对应帖子文案，排成两周发布节奏，更新帖用本版新内容，不要和旧帖重复。”
- **只更新物料**：“用 `wechat-minigame-launch` 把物料更新到当前版本：保留原排版与生成脚本，替换新截图/关卡数/AI 数/新功能文案，重生成受影响的图/封面/更新帖，旧素材归档不覆盖。”

### 生成原则与红线（Agent 会遵守）

- **实机必须真**：截图/视频来自当前版本真实构建与真实对局；视频不能拿静态截图动效、冻结 AI、改血量或瞬移充数；缺截图/录屏条件时先问或先本地预览实拍，不凭空伪造“实机”。
- **中文必须稳**：标题、卖点、二维码说明都由代码/排版引擎确定性渲染；图像模型（如可用）只做无字背景/插画，避免乱码字；字体用开源/已授权。
- **可复跑**：每张图/每支视频都有生成或录制脚本，不手改成品图；旧版素材归档不覆盖。
- **不违规**：不写“最强/第一/保证过审/赚钱/提现/稳赚”等；不虚构数据/评价；不暴露测试水印、AppID、手机号；不盗用素材。
- **能力边界**：能否自动出图/出视频取决于当前 Agent 的工具环境（Python/Pillow、Node/无头浏览器、ffmpeg、图像/视频生成能力等）；缺少某些工具时，Agent 会用代码绘制/本地预览/ffmpeg 替代，或明确告诉你缺什么、给替代方案，不拿假素材补齐。物料属于推广/投放素材，不能替代提审必需的微信内截图。

## 物料检查脚本的目录约定

`check_material_sizes.py` 默认按推荐布局扫描；若新项目目录/命名不同，改脚本开头常量和对应扫描段即可：

```text
docs/promo/cover-650x250.jpg + docs/promo/mp/cover-650x250.jpg   # 通用素材封面 JPEG 650×250 ≤80KB
docs/promo/mp-horizontal-1280x720/*                              # 详细推广图·横版交付 3 张 1280×720
docs/promo/mp-vertical-720x1280/*                                # 详细推广图·竖版交付 3 张 720×1280
docs/promo/mp/horizontal-*  /  vertical-*                        # 高清源图 3+3（1920×1080 / 1080×1920，同样 ≤200KB）
docs/promo/qr/horizontal-* / vertical-* / *qr*.png               # 扫码海报 3+3 与只读小程序码
docs/game-circle/images/*                                        # 游戏圈配图 1080×1080 JPEG（默认 12 张）
docs/share/share_card.png (+ share_card_2x.png)                  # 分享图 5:4
docs/icon/icon_final*.png (+ icon_*.png 备选)                    # 512×512 与 144×144 图标
docs/promo/video/events/*.mp4 + cover-*.jpg                      # 实机横版 2 支 + JPG 封面 2 张
docs/promo/video/vertical/*.mp4 + cover-*.jpg                    # 实机竖版 1 支两分辨率 + JPG 封面
docs/promo/video/promo-vertical-9x16.mp4 + promo-vertical-cover.jpg   # 可选竖版宣传片 + 封面
```

- 字节上限按更严口径：200KB→≤199,500 字节；80KB→≤80,000；500KB→≤499,000；用实际字节不用四舍五入 KB。
- 只做上架审核、暂不做推广素材时，可以等推广素材齐再跑全量，或按 `references/material-specs.md` 的“提审必填 ≠ 推广素材”拆分检查项。
- `check_stale_docs.py` 顶部 `DEFAULT_DOCS` 是默认扫描的提审文档列表，按新项目文件名修改。

## 重要说明与边界

- **非官方**：所有平台规则、材料规格、审核口径均为社区实践总结（2026-12 版），不是微信官方承诺，不保证过审、备案或任何平台结果。
- **规格变化**：字节上限、视频时长、截图、隐私声明、备案/版号路径可能调整，提交前以官方页面/后台提示为准。
- **资质因人/因主体而异**：个人 vs 企业/个体、IAA vs IAP、是否需软著/版号/游戏备案，请按自身主体与属地要求核对。
- **模板**：`templates/` 中 `{{...}}` 为占位符，必须替换为当前版本真实事实；不要把示例或旧版本内容直接复制到后台。
- **不包含**：任何真实 AppID、密钥、广告位 ID、手机号、个人身份信息、第三方素材或具体项目品牌；`pc-wechat-notes.md` 以通用钩索玩法为案例说明可复用模式。
- **第三方权利**：平台名称、API 名称归其权利人所有；本仓库仅做技术/流程说明与自有文本整理。

## 贡献

欢迎通过 Issue / PR 补充：新的踩坑、平台规格变化、更多引擎/平台的适配笔记、脚本对不同布局的泛化。提交前请：

1. 不要包含真实 AppID、密钥、广告位 ID、个人信息、客户/运营资料或品牌素材；
2. 平台规则请附官方来源或验证上下文，并注明日期；
3. 保持模板 `{{...}}` 占位符化；
4. 更新 `SKILL.md` 的版本元数据与相关参考文档。

## License

[MIT](LICENSE) © 2026 wechat-minigame-launch contributors

> 例外：`assets/` 中作者小游戏的二维码，以及《解压碎块》《甩钩大乱斗》的名称、图标与相关游戏素材版权归作者所有，不属于 MIT 授权内容；请仅用于扫码体验，不得修改、再分发或商用。
