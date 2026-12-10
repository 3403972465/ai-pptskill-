---
name: agy-oil-slide
description: 面向 Antigravity 深度适配的高审美演示文稿与图文卡片引擎（16:9/3:4/9:16/1:1），集成交互式反问、内置浏览器品牌实测、多流派视觉设计稿、零配额本地去字净板、可复用 Style Packs、本地预览工作台、多源文档导入与全平台原生 PPTX 双端核验。当用户要求制作汇报、答辩、课件、发布会、小红书图文、文档转 PPT 或翻新旧 PPT 时使用；不用于官网、普通文档或就地修补原 PPTX 母版。
license: MIT
compatibility: 面向 Google Antigravity 原生工具链（ask_question / browser / image-generator / subagents）深度优化；本地脚本需 Python 3.10+（Pillow、python-pptx、Playwright/Chromium，PPTX 双端视觉比对推荐安装 pypdfium2 + LibreOffice）；Windows 原生支持 soffice.com 同步导出与 Noto Sans SC / Microsoft YaHei Light 轻字重映射；可选 Node.js 22+ 用于 Oil Slide CLI。
metadata:
  version: "3.0.0"
  upstream: "oil-oil/oil-slide@0.10.0"
---

# Oil Slide for Antigravity (`agy-oil-slide`)

先调研真实品牌与可核验事实，再按两段式节奏生成「**视觉世界统一、版式与镜头各异、配图克制有呼吸**」的独立设计工作室级视觉稿（支持 `16:9`、`3:4`、`9:16`、`1:1`），随后经「**像素骨架量测 → 本地零配额净板 / 透底素材 → 分页交互式 HTML 核验 → 原生可编辑 `.pptx` 与 LibreOffice 双端终审**」交付。

## 首次使用：一键环境体检

如怀疑本机缺少依赖或中文字体，先跑一次体检（`<skill>` 为本技能所在目录）：

```text
python <skill>/scripts/doctor.py
```

## 画幅比例与尺寸速查

社交图文帖子、手机竖屏阅读与小红书图文默认 `3:4`（导出 `dist/images/`，仅在用户要求可编辑时再转 HTML/PPTX）；常规演示与投影默认 `16:9`。

| 画幅比例 | 画布像素 | 生图尺寸 | PPTX 尺寸 |
| --- | --- | --- | --- |
| 16:9 | 1920×1080 | `1536x864`（或 16:9） | 13.33×7.5 英寸 |
| 3:4 | 1080×1440 | `1104x1472`（标准 3:4） | 7.5×10 英寸 |
| 9:16 | 1080×1920 | `864x1536` | 7.5×13.33 英寸 |
| 1:1 | 1440×1440 | `1024x1024` | 10×10 英寸 |

## 模式与开始前门禁（Antigravity 原生增强）

| 模式 | 执行路径 | 停止点 |
| --- | --- | --- |
| 默认两段式（推荐） | 步骤 1–3 → 确认交付方式 → 只要图片或步骤 4–6 | 交付组图与总览后确认交付方式 |
| 只要图片（`3:4`/`9:16`/`1:1` 推荐） | 步骤 1–3 → `export_images.py` | 导出 `dist/images/01..NN.png` 与 `dist/images.zip` |
| 一步到位全交付 | 步骤 1 → 6 | 交付组图、HTML、`.pptx`、PDF/双端对比与备注 |
| 仅网页演示 | 步骤 1–5（`--skip-pptx`） | 通过 HTML 核验即止，可按需启动 `studio_workbench.py` |
| 仅提示词 / 单页改稿 | 输出提示词包或重绘指定页 | 单页复验通过即止 |

### 门禁 1：用 `ask_question` 交互式反问（硬上限 3 题）
- 需求宽泛且缺失「**用在什么场合**（课堂汇报或答辩 / 教学课件 / 口播视频配图 / 工作汇报 / 发布会演讲）/ 受众与目的 / 页数或重点 / 视觉气质或必含图片」中 ≥2 项时，**严禁直接生图**。
- 在 Antigravity 中优先调用 **`ask_question`** 渲染 2–3 个简洁单选/多选卡片（推荐项放首位并加 `(Recommended)`）；主题涉及具体人、产品或公司时先 `search_web` 1–2 次再确认。
- 用户明确说「直接做 / 你来定 / 随便做个主题」时直接推进，整套最多反问 1 轮。

### 门禁 2：品牌先行（内置浏览器实测）与 Style Pack 复用
- 涉及真实产品、品牌、公司、开源仓库或人物时，出封面候选前必须完成：
  1. 委派 Antigravity **`browser` 子 Agent** 打开官网/仓库截取 `1440×900` 实屏（存为 `<deck>/assets/brand/homepage.png`），或读取用户提供的真实品牌图；
  2. 采集官方 Logo/吉祥物与真实品牌色；
  3. 运行 `scripts/brand_ref.py` 生成 `assets/brand/brand-ref.png` 与 `assets/brand/logo-4x.png`。
- **可复用 Style Packs（无品牌或系列汇报加速）**：运行 `python <skill>/scripts/style_pack.py list` 查看内置高审美风格包（`editorial-sky-mist`、`midnight-slate-amber`、`prussian-cyanotype`、`swiss-alabaster-ink`、`apple-keynote-dark`、`apple-ceramic-light`、`last-boring-editorial`）或用户保存的自定义风格包；用 `apply <id> --deck <dir>` 一键生成 `web/theme.json` 并读取锁定 `style_dna`，完稿后可用 `save` 沉淀成个人风格包。
- **苹果发布会风与 WPS 通用动态背景**：
  - 网页与 Keynote/PowerPoint：在 `web/theme.json`（或单页 `<!-- slide: {...} -->`）设置 `"bg_motion": "titanium-sheen" | "apple-aurora" | "obsidian-mesh" | "ceramic-prism"` 开启 GPU 60fps 呼吸光场；配合 `"motion": "cinematic"` 与 `data-morph-id` 实现苹果「神奇移动（Magic Move）」。真视频背景可运行 `python <skill>/scripts/generate_motion_bg.py --preset titanium-sheen --out assets/plates/bg-loop.mp4 [--embed-pptx dist/deck.pptx]`。
  - **WPS 演示 100% 通用动态 PPTX 与自由 DIY 工坊**：优先选用 `last-boring-editorial` 风格包配合 `scripts/wps_motion_scenes.py` 或自由参数化引擎 **`scripts/diy_motion_studio.py`**（支持 11 大零缝循环引擎：瑞士几何焦点、苹果流光极光、平流层云海、落日波光海面、嵌套画框递归、光影靶心扫描、6 种 3D 世界自由混搭的 WebGL 双世界分屏、精密脉冲网格、**钛金日蚀地平线 `titanium-horizon`**、**黑曜石钛金光学折角 `obsidian-bevel`**，以及支持黑洞/水墨/液态钛/等高线/雨夜模板与任意自定义代码的 **GLSL 着色器工坊**；默认 `960×540`、`240` 色、`--dither none` 零噪点烘焙，杜绝暗场雪花点）。用户亦可在 `studio_workbench.py` 的「**动态 DIY**」标签中实时 60fps 调色、混搭世界、编辑 GLSL，一键烘焙为 WPS 动图并应用到当前页与导出 `.pptx`。`html_to_pptx.py` 自动以全出血底层 `<p:pic>` 保留动图循环，同时清除 `<a:effectRef idx="2">` 防止 LibreOffice/WPS 给极简卡片强加脏阴影，并支持全套标准 ECMA-376 原生转场（`fade`/`push`/`zoom`/`split`/`wipe`/`pull`/`morph`）。
  - **旗舰答辩与发布会 2K 影棚级底板红线（Background Studio Red Lines）**：
    1. **严禁拉伸低清强抖动暗雾 GIF 当旗舰封面/内容底图**（`720p` + 256 色 Floyd-Steinberg 抖动拉满 1080p 会产生明显灰雾颗粒感）；旗舰封面、暗场内容页、亮场科研页与收尾页必须使用 **`image-generator` 生成 4 张统一材质语言的 2K 影棚级无损 16:9 PNG 底板**（如：左侧纯黑右侧硬核雕塑封面、中央纯黑边缘微钛折角暗底、苹果陶瓷白建筑光面亮底、上黑下弧日蚀地平线尾页），`python-pptx` 自动按内容哈希去重（全套 15 页仅 ~3 MB）。
    2. **自动化安全区测绘 + 严禁全屏灰黑蒙版（Zero Muddy Veil）**：每张 2K 底板生成后运行 `python <skill>/scripts/plate_safezone.py <plate.png> --json` 实测纯静区坐标、主体边界与噪点分（`< 1.0`），文字严格排布于原生安静区，绝不叠盖 `rgba(0,0,0,0.45–0.65)` 全屏灰罩。
    3. **彻底去盒化与零连续同底板疲劳**：亮色页交替使用 2 张差异化冷瓷白/建筑天光 2K 底板（`max_same_bg_streak <= 2`）；严禁全套页页堆满圆角卡片或双层套娃卡片，优先使用 `keynote_components.py` v2.4.0 开放排版原语（`render_editorial_kpi_ribbon`、`render_hairline_stack`、`render_open_roadmap`、`render_open_gantt`、`render_macos_window_frame`），配合 `story_gate.py` 机械检测卡片盒疲劳与连续同底板重复。
  - **单文件 60fps 3D 交互电影演示引擎（v3.0.0，致敬 *The Last Boring Slide*）**：
    - 当用户需要浏览器全屏 60fps 交互电影级答辩/发布会（支持“假无聊传统页 3D 碎裂破框”、实时物理粒子流场、**鼠标左右自由拖拽对比两个 3D 物理世界**、三维网格旋转、实时 WebGL2 视差地平线与 `N` 备注/`O` 总览/`B` 专家 Q&A 备答抽屉）时，直接编写领域贴切 JSON 规格并调用 `python <skill>/scripts/cinema_3d_deck.py --spec deck_spec.json --out deck_3d.html`（或 `--demo` 生成零依赖体验版）。自动将本地 2K 影棚原图与 300 DPI 科研实测图内联为 Base64 Data URI，**零外网 CDN、双击离线秒开**！

### 门禁 3：多源真实素材优先与旧稿翻新
- **旧 PPT 翻新与企业母版 DNA 提取**：
  - 拆解旧稿内容：先跑 `scripts/extract_pptx.py` 拆出文字、表格、演讲备注与嵌入原图到 `assets/media/` 复用。
  - **提取公司/学校专属 `.pptx` 母版 DNA（借鉴 `agent-slides` & `PPTAgent`）**：运行 `python <skill>/scripts/template_dna.py company-template.pptx --save-pack references/style-packs/my-brand.json --json`，自动解析 `clrScheme` 主题色、`fontScheme` 字体与母版占位符区域，一键沉淀为可复用 Style Pack！
- **文档直转 PPT（MD / TXT / HTML / DOCX / PDF）**：先跑 `scripts/import_source.py <file> --out brief.json --json`，自动提取标题层级、要点、表格与真实数据指标，不丢失任何原始数字。
- **原生双端可编辑数据图表（支持前注意聚焦 & 暗色自适应）**：在 `sNN.html` 中直接写 `<div class="oil-chart" data-pptx-chart='{"type":"column|bar|line|doughnut|pie","title":"...","categories":[...],"series":[...],"highlight_index":-1,"palette":[...]}'></div>`，`deck_shell.py` 自动渲染编辑风 SVG，`html_to_pptx.py` 自动编译为 **WPS/PowerPoint 可双击改数的原生 `<c:chart>` 图表**（内置 *Storytelling With Data* `highlight_index`/`bar_colors` 单柱前注意高亮与暗场深灰网格线自适应）。
- **叙事结构与 PPTEval 机械质检门禁（借鉴 McKinsey & PPTAgent）**：组装完单页后运行 `python <skill>/scripts/story_gate.py <deck_dir> --json`，自动跑 Ghost Deck 结论标题检查、单页字词密度预算、版式节奏多样性与 Content/Design/Coherence 三维 PPTEval 评分。
- **大创 / SRTP 立项答辩 × 苹果发布会双极工艺**：
  - 制作 **高校 SRTP 立项答辩 / 硕博开题 / 科技发布会** 时，优先套用 **`keynote-science-cinema`**（纯黑剧场 × 苹果珍珠白科研双极融合风），精读 [SRTP 科研立项与苹果发布会融合工艺指南](references/srtp-keynote-craft.md) 并调用 `scripts/keynote_components.py`（非对称 Bento 突破卡、原生可编辑矢量技术路线图、12 个月甘特里程碑图与 Q&A 备答装甲页）；完稿后跑 `python <skill>/scripts/story_gate.py <deck_dir> --profile srtp --strict --json`（校验 6 大立项评审支柱并自动将 `role: "backup"` 备答页排除出主口播计时）。
  - 制作 **互联网+ / 挑战杯 / 大创国赛路演** 时，可选用 `dachuang-gold-editorial` / `dachuang-obsidian-stage` 配合 [大创国金路演指南](references/dachuang-playbook.md) 与 `scripts/dachuang_components.py`，跑 `--profile dachuang --strict`。
- **零隐私开源自检（推送仓库前）**：运行 `python <skill>/scripts/pii_audit.py <dir> [--forbid <token>]` 拦截手机号、硬编码本机路径与敏感关键词泄露。
- **内置演讲者控制台（借鉴 Slidev）**：打开导出的 `web/index.html` 按 **`P`** 键即可呼出瑞士暗调 Presenter HUD（实时计时器、当前页与下一页标题预览，自动在核验截图与打印模式隐藏）。
- **真实产品截图智能留位**：有真实图直接入画；需展示自家软件界面但暂未提供截图时，阶段一留素净圆角画板（零假界面/假仪表盘），阶段二写标准 `data-media-slot`，交付后可用 `scripts/fill_media_slot.py` 或 `scripts/studio_workbench.py` 本地填图重编。

### 门禁 4：Antigravity 原生生图与落盘接管
- 优先使用 Antigravity 内置 **`image-generator` 子 Agent**（免外部登录、零额外积分）；如需使用 Oil Slide 官方生图通道，可先静默检查 `node <skill>/scripts/oiloil-image.mjs pref`。
- **自动落盘转存**：`image-generator` 产出在对话 artifact 目录的 `.jpg`/`.png`，每张生成后立即运行：
  ```text
  python <skill>/scripts/stage_artifact_image.py --src <artifact_image> --out <deck>/assets/reference/s1.png --ratio 16:9 --json
  ```
- **配额保护与大稿分批**：每批并行 ≤4 路；超过 15 页分批（每批 6–8 页）推进；遇生图配额限制（HTTP 429 / 退出码 4）立即停止盲打，阶段二净板优先走 **`local_clean_plate.py` 本地零配额提取**。

## 五条不可妥协的设计原则

1. **视觉世界 + 克制三角色配色 + 母图派生**：锁定唯一 `style_dna`（1 个主底色 + 1 套中性墨色阶 + 严格 1 个强调色 + 单一有名字的图像媒介与印刷/摄影质感）。严禁默认泡在偏黄旧纸底、严禁毛毡/陶瓷手作娃娃、严禁紫蓝赛博光球。定稿 `s1.png` 是母图，`s2..sN` 始终以 `s1.png` 为参考图派生并逐页切换镜头（全景 / 细节特写 / 正上方俯视 / 孤体留白 / 暗底极性转场，详见 [画风方向](references/art-directions.md)）。
2. **先是一页 PPT，再谈风格；配图克制与呼吸留白**：封面与核心锚点页保留高质感视觉主角；**表格页、结论页、路线图页明确允许纯排版留白**（无框 1px 水平细线瑞士账本表、四角微页眉页脚、克制三阶进度条），严禁硬塞边角碎图、严禁廉价彩色圆角胶囊徽章和圆形底盘序号（详见 [品牌实测与构图规则](references/brand-and-canvas.md)）。
3. **中文轻字重与统一字阶**：全套严守同一字体家族，中文默认优先 `300–500`（Light / Regular / Medium）修长克制字重，靠字号反差与留白拉开层级（强海报标题才用 `700–900`），禁用廉价毛笔书法体。
4. **大白话上屏文案与正向 6 段 Brief**：标题、正文、图注说人话，严禁写入内部工程黑话、实验代号、演讲者内部提示（演讲提示一律写入 `notes/speaker-notes.md`）与全角竖线 `｜`。每页提示词保存至 `prompts/sN.txt`，末尾逐字追加 [design-baseline.txt](references/design-baseline.txt)（英文用 [design-baseline-en.txt](references/design-baseline-en.txt)，详见 [提示词编译与生图纪律](references/prompt-compiler.md)）。
5. **忠实还原与双端零漂移**：阶段二绝不塞整页带字截图，先跑 `measure_slide_layout.py` 获取 `1920×1080` 精确骨架与色值，逐字锁定文案，保证 HTML 与原生 `.pptx` 视觉高度一致。

## 主流程

### 1. 并行调研 / 文档导入与品牌卡
- 委派 `slide-researcher` 子 Agent 并行核实产品参数、行业数据与案例；有真实品牌时用 `browser` 子 Agent 截官网实屏并跑 `brand_ref.py`；有源文档时跑 `import_source.py` 或 `extract_pptx.py`。

### 2–3. 定调 `style_dna`、母图派生与总览验收
- 选定或自研 `style_dna`（可直接调用 `style_pack.py`），生成 `s1.png` 并用 `stage_artifact_image.py` 落盘，亲自 `read_file` 验收定稿后再以 `s1.png` 为母图并行派生 `s2..sN.png`（每批 ≤4 路），最后用 `prepare_plate.py stitch` 拼总览图双轴复核。
- 若选「只要图片」，执行 `export_images.py --deck <deck> --ratio <ratio> --json` 即可交付。

### 4. 像素骨架量测与智能四路素材路由
先逐页 `read_file` 看清 `s1..sN.png` 原图，再运行：
```text
python <skill>/scripts/measure_slide_layout.py --ref-dir assets/reference --out verify/layout-skeleton.json --json
```
按元素形态路由：
- **路径 1A（优先、零配额）：本地确定性净板 `local_clean_plate.py`** — 文字落在安静纸纹/纯色区且不压复杂前景时，直接用 `local_clean_plate.py --src assets/reference/sN.png --out assets/plates/sN-bg.png --coord-space 1920x1080 --wipe ...` 或 `--uniform-bg` 零漂移提取净板，亲自看图确认 `ghost_free: true`。
- **路径 1B：AI 去字净板** — 仅当文字大面积压在复杂连续摄影/光影主体上时，调用 `image-generator` 去字重绘并通过 `stage_artifact_image.py` 落盘。
- **路径 2：独立前景物件** — `asset_sheet.py` 网格出透底图并切片。
- **路径 3：真实照片/截图** — `crop_asset.py` 精准裁切（纯色画布优先 `--remove-bg none --matte-bg "#HEX"` 防 PPTX 锯齿边，出血边贴死画布边防 `floating-bleed-cutout`）。
- **路径 4：文字、细线、瑞士表格与矢量图表** — 100% 原生 HTML / CSS / SVG。

### 5–6. 分片组装 HTML、双端核验与本地 Studio 工作台
1. 编写 `web/theme.json`（跨页样式放 `global_css`）和单页分片 `web/slides/s01.html..sNN.html`（4 页以上可并行委派 `slide-coder` 子 Agent 分页编写）；需要演讲稿时写 `notes/speaker-notes.md`。
2. 确定性组装与快速 HTML 核验（约 3 秒）：
```text
python <skill>/scripts/deck_shell.py --slides-dir web/slides --theme web/theme.json --ratio 16:9 --out web/index.html --json
python <skill>/scripts/verify_deck.py --html web/index.html --ref-dir assets/reference --out-dir verify --skip-pptx --json
```
3. 核验 `verification_ok: true` 并亲自看图确认 `verify/compare-ref-vs-html.png` 后，编译原生 `.pptx` 并做双端终审（Windows 自动优先调用 `soffice.com` + `pypdfium2` 生成 `compare-html-vs-pptx.png`）：
```text
python <skill>/scripts/html_to_pptx.py --html web/index.html --notes notes/speaker-notes.md --out dist/deck.pptx --audit --json
python <skill>/scripts/verify_deck.py --html web/index.html --pptx dist/deck.pptx --ref-dir assets/reference --out-dir verify --json
```
4. **可选交互式本地工作台**：用户希望在浏览器中实时微调单页文案、切换动效、改演讲备注并一键重编 PPTX/PDF 时，启动：
```text
python <skill>/scripts/studio_workbench.py <deck_dir>
```

## 随附脚本速查

| 脚本 | 用途 |
| --- | --- |
| `doctor.py` | 跨平台环境、字体与 LibreOffice/`pypdfium2` 体检 |
| `style_pack.py` | 浏览、应用与保存可复用高审美 Style Packs |
| `import_source.py` | 从 Markdown / TXT / HTML / DOCX / PDF 提取结构化大纲、表格与指标 |
| `stage_artifact_image.py` | 自动转存校验 Antigravity `image-generator` 产出图到工作区 |
| `local_clean_plate.py` | 零生图配额、零漂移本地安静区去字净板与纯纹理底板提取 |
| `studio_workbench.py` | 零依赖本地瑞士编辑风预览与实时微调/动态背景/导出工作台 |
| `generate_motion_bg.py` | 本地零配额生成无缝循环苹果流体光影 `.mp4` 动态背景并可选嵌入 `.pptx` 底层 |
| `wps_motion_scenes.py` | 本地零配额生成 WPS/PPT/Keynote 100% 通用无缝循环动态 GIF 电影底板（含 WebGL 2 GLSL 光线步进分屏） |
| `diy_motion_studio.py` | 9 引擎参数化 + 自定义 GLSL 着色器 WPS 无缝循环动图 DIY 烘焙器（支持 CLI/JSON 配方与工作台 60fps 实时预览） |
| `template_dna.py` | 解析任意企业/高校 `.pptx` 母版的主题色板、字体与占位符空间契约，一键沉淀为 Style Pack |
| `story_gate.py` | 麦肯锡 Ghost Deck 结论标题检查、字词密度预算、版式多样性与 PPTEval 三维质量评分门禁 |
| `native_chart.py` | 双端原生数据图表引擎：`data-pptx-chart` → HTML 瑞士 SVG + WPS/PowerPoint 可双击编辑 `<c:chart>` |
| `dachuang_components.py` | 大创/互联网+国赛金奖专属组件库（顶部 6 章节导航条、巨数 KPI、佐证上墙条、竞品无框表与图表卡） |
| `brand_ref.py` / `extract_pptx.py` / `prepare_plate.py` | 品牌参考卡、旧 PPT 拆解、参考图压缩与总览拼图 |
| `asset_sheet.py` / `crop_asset.py` / `measure_slide_layout.py` | 透底素材切片、坐标裁切与像素骨架量测 |
| `deck_shell.py` / `html_to_pptx.py` / `verify_deck.py` | 分片 HTML 壳组装、原生 `.pptx` 编译（Windows 字体映射增强）与双端视觉核验 |
| `fill_media_slot.py` / `export_images.py` / `oiloil-image.mjs` / `oiloil-connect.mjs` | 媒体槽位填图、纯图导出与可选 Oil Slide CLI/MCP 连接器 |
