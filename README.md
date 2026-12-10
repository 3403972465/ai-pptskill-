<p align="center">
  <img src="assets/logo.svg" alt="Oil Slide for Antigravity" width="88" height="88" />
</p>

<h1 align="center">Oil Slide for Antigravity</h1>

<p align="center">
  <strong>面向 Google Antigravity 深度重构的高审美演示文稿与图文卡片插件</strong><br/>
  品牌实测 · 多流派视觉设计稿 · 零配额本地去字净板 · 瑞士编辑风预览台 · 原生可编辑 PPTX 双端终审
</p>

<p align="center">
  基于开源项目 <a href="https://github.com/oil-oil/oil-slide">oil-oil/oil-slide</a>（MIT）二次适配与跨平台工程增强
</p>

---

## 视觉效果实拍

### 1. 五页完整演示总览（16:9 现代编辑颗粒平涂风）
统一视觉世界（晴空冷雾纸纹 + 深石板灰 + 单一航空信号橙强调色）× 五页完全不重样的构图与镜头切换（全景封面 → 巨数垂直剖面 → 细节特写 → 纯排版瑞士账本表 → 深底正上方俯视收尾）：

![5-Slide Studio Overview](assets/showcase-overview.png)

### 2. 参考设计稿 vs 原生可编辑 HTML 像素级还原对比
左侧为阶段一设计稿，右侧为阶段二 100% 原生可编辑 HTML（随后直编译为 325 KB 原生可编辑 `.pptx`，含 5 页演讲者备注）：

![Reference vs Editable HTML Visual Parity](assets/showcase-parity.png)

### 3. HTML vs Windows 原生 PPTX（LibreOffice + pypdfium2）双端终审实拍
全 5 页像素差异控制在 `2.98% – 6.18%`，中文轻字重、无框瑞士账本表格与暗底收尾在 PowerPoint / LibreOffice 下零错位、零意外折行：

![HTML vs Native PPTX Visual Parity](assets/showcase-html-vs-pptx.png)

### 4. WPS 演示 100% 通用动态 PPTX（*The Last Boring Slide* 瑞士编辑动态风）
内置无缝循环动画 GIF 底层防冻结（`<p:pic>`）+ 全套标准 ECMA-376 原生转场（`fade` / `zoom` / `pull` / `wipe` / `push` / `split` / `morph`）+ WebGL 2 光线步进分屏场景，全 7 页 HTML vs PPTX 视觉差异仅 `2.21% – 8.83%`：

![WPS Universal Dynamic PPTX](assets/showcase-wps-motion.png)

### 5. 本地 WebGL 2 动态 DIY 工坊（Oil Slide Studio）
内置 **11 大** `2π` 无缝循环引擎（含 v2.3.0 新增零噪点暗场引擎 `titanium-horizon` 钛金日蚀地平线与 `obsidian-bevel` 黑曜石钛金光学折角，默认 `960×540` / `240` 色 / `--dither none` 彻底杜绝暗场抖动雪花点）、6 种 3D 世界自由分屏混搭与实时可编辑 GLSL 着色器工坊，60fps 所见即所得预览并一键烘焙进 WPS 原生 `.pptx`：

![Live WebGL 2 DIY Motion Studio](assets/showcase-diy-studio.png)

### 6. 大创 / 互联网+ 国赛金奖级 10 页路演答辩实拍（v2.1.0）
紧扣最新国赛 4 维评分标准（项目创新 / 产业价值 / 学生个人成长 / 团队与社会价值），内置 3 组 WPS/PowerPoint 可双击改数原生 `<c:chart>` 图表、瑞士无框竞品对标矩阵与 2 组无缝循环动图，`story_gate.py --profile dachuang --strict` 得分 **98.7/100（6/6 维度全覆盖）**，双端 `verify_deck.py` 0 报错：

![Dachuang National-Gold 10-Slide Roadshow](assets/showcase-dachuang-gold.png)

---

## 相比原版做了哪些关键增强？

| 维度 | 原版 `oil-slide` | `agy-oil-slide`（Antigravity 插件版） |
| --- | --- | --- |
| **插件形态** | 松散 Skill 文件 | 标准 Antigravity 插件包（`plugin.json` + `skills/` + `rules/` + `agents/` + `assets/logo.svg`），一键启用/停用 |
| **交互与原生工具** | 纯文字反问、偏外部脚本 | 原生对接 `ask_question` 交互选择卡、`browser` 品牌实测、`image-generator` 自动落盘（`stage_artifact_image.py`）与专用子 Agent（`slide-researcher` / `slide-coder`） |
| **Windows 端 PPTX 终审** | 查 `soffice.exe` 且强依赖 `pdftoppm`，Windows 无法自动拼出对比图 | 优先调用阻塞同步的 `soffice.com`，内置纯 Python **`pypdfium2` / PyMuPDF 回退**，Windows 也能开箱输出 `compare-html-vs-pptx.png` |
| **Windows 轻字重映射** | CSS 字体栈易误选 macOS 专属 `Hiragino Sans GB` | `html_to_pptx.py` 自动跳过非 macOS 平台的苹果字体，优先映射 `Noto Sans SC` / `Microsoft YaHei Light`，保住纤细高级感 |
| **去字净板与配额保护** | 全部依赖 AI 重绘净板，耗配额且易漂移 | 新增 **`local_clean_plate.py`**：文字在安静区时 0.2s 本地无缝纹理平铺去字，零配额、0.0 ΔE、零几何漂移 |
| **风格复用 & 多源导入** | 每次手写 `style_dna`，仅支持 `.pptx` 拆解 | 内置 10 套高审美 **Style Packs**（含苹果风、大创国金与 `keynote-science-cinema` 苹果剧场×科研双极风，`style_pack.py` 支持自定义沉淀）+ **`import_source.py`**（直读 Markdown / DOCX / HTML / PDF） |
| **WPS / 跨平台动态与 3D 电影引擎** | 静态底图 + 基础淡入 | **v3.0.0 新增 `cinema_3d_deck.py`**（致敬 *The Last Boring Slide*：单文件零 CDN 离线 60fps WebGL2/3D 交互电影引擎，支持 9 大领域可定制 3D 物理世界、无聊页 3D 碎裂破框、**鼠标左右拖拽对比双世界**与 `B` 键 Q&A 备答抽屉）+ 2K 影棚底板规范 + `<a:effectRef idx="0">` 阴影清理 + 11 引擎无噪点 `diy_motion_studio.py` |
| **企业母版 DNA 提取** | 无 | 借鉴 `agent-slides` / `PPTAgent`：新增 **`template_dna.py`**，自动解析任意 `.pptx` 企业/高校母版的主题色、字体与占位区，一键沉淀为 Style Pack |
| **叙事、去盒化与 PPTEval 质检** | 仅像素核验 | 借鉴 Penn State Assertion-Evidence / McKinsey / PPTAgent：新增 **`story_gate.py`**（`general` / `dachuang` / **`srtp`** 三模式 + `backup` 备答页计时豁免 + **v2.4.0 卡片盒审美疲劳 & 连续同底板机械检测**）与 **`plate_safezone.py`**（自动实测 2K 底板安全区、主体碰撞与噪点分） |
| **双端原生可编辑图表** | 静态 SVG 截图 | 借鉴 Anthropic `pptx` skill & *Storytelling With Data*：新增 **`native_chart.py`**（`data-pptx-chart`），支持 **`highlight_index` / `bar_colors` 前注意单柱聚焦、自定义 `palette` 与暗场深灰网格线**，编译为 WPS/PowerPoint 可双击改数的原生 `<c:chart>` |
| **SRTP / 发布会去盒化组件** | 手写散乱 DIV | 新增 **`keynote_components.py`**（v2.4.0 去盒化极细线指标带、开放竖排栈、顶轨矢量路线图、无框瑞士甘特图、WWDC 钛金 macOS 软件窗框与非对称 Bento）+ **`dachuang_components.py`** + **`pii_audit.py`** 零隐私自检 |
| **演讲者模式（Presenter HUD）** | 仅翻页键 | 借鉴 `Slidev` / `frontend-slides`：网页版按 **`P`** 键呼出演讲者计时器与下一页预览；工作台支持一键切换 Style Pack 实时试妆 |
| **本地预览工作台** | 仅媒体槽位填图 | 新增零依赖瑞士暗调 **`studio_workbench.py`**：胶片导览、Ref vs HTML 实时对照、改文案/演讲备注/动效、一键导出 PPTX & PDF |
| **环境自检** | 手动排查依赖 | 新增 **`doctor.py`**：一键检查 Python、Playwright、Chromium、LibreOffice、`pypdfium2`、Node 与中文字体 |

---

## 快速安装

### Windows（PowerShell）

```powershell
# 1. 下载或 clone 本仓库后进入目录
.\scripts\install.ps1 -InstallDeps -RemoveLegacySkill
```

### macOS / Linux

```bash
chmod +x ./scripts/install.sh
./scripts/install.sh --install-deps --remove-legacy-skill
```

> 安装脚本会自动把插件复制到 `~/.gemini/config/plugins/agy-oil-slide/` 并执行 `doctor.py` 环境体检。打开 Antigravity 即可自动发现并启用插件（如需安装 LibreOffice 做 PPTX 视觉核验：Windows 运行 `winget install --id TheDocumentFoundation.LibreOffice`，macOS 运行 `brew install --cask libreoffice`）。

---

## 内置高审美 Style Packs

通过 `style_pack.py` 一键查看、套用或沉淀自己的品牌风格包：

| ID | 名称 | 极性 | 主色板（底 / 墨 / 强调） | 适用场景 |
| --- | --- | --- | --- | --- |
| `editorial-sky-mist` | 晴空冷雾编辑颗粒风 | Light | `#F1F5F8` / `#16212C` / `#E25328` | 科普、产品解读、设计感汇报 |
| `midnight-slate-amber` | 深石板暗场琥珀光 | Dark | `#111822` / `#ECF1F6` / `#F08A24` | 发布会、工程架构、严肃演讲 |
| `prussian-cyanotype` | 普鲁士蓝晒测绘风 | Dark | `#15315B` / `#F4F6FA` / `#F06430` | 科研答辩、机制拆解、自然科学 |
| `swiss-alabaster-ink` | 瑞士冷白精密报告风 | Light | `#F7F9FC` / `#111827` / `#1D4ED8` | 商业咨询、工作汇报、数据传阅 |
| `apple-keynote-dark` | 深钛黑苹果发布会风 | Dark | `#06080D` / `#F5F5F7` / `#2997FF` | 苹果风发布会、硬件亮眼发布、Bento 总览（自带 `titanium-sheen` 动态光场 + `cinematic` Morph） |
| `apple-ceramic-light` | 陶瓷白苹果产品风 | Light | `#F5F5F7` / `#1D1D1F` / `#0071E3` | 极简产品演示、设计评审（自带 `ceramic-prism` 天光微动） |
| `last-boring-editorial` | 终结无聊幻灯片 · 瑞士编辑动态风 | Hybrid | `#F7F7F5` / `#111318` / `#2B5CFF`（辅以 `#E5231B` 朱红焦点） | 电影感演讲、WPS 通用动态 PPT（自带钴蓝选中框视觉语言 + 无缝循环动图 + 物理转场） |
| `dachuang-gold-editorial` | 大创国金 · 精密瓷白科创蓝 | Light | `#F6F8FC` / `#0F1F38` / `#165DFF`（辅以 `#D9381E` 突破指标高亮） | 中国国际大学生创新大赛（互联网+）、挑战杯、国家级大创答辩（强光大屏高清晰首选） |
| `dachuang-obsidian-stage` | 互联网+国赛 · 深空硬核路演风 | Dark | `#091326` / `#F2F6FC` / `#3B82F6`（辅以 `#F59E0B` 金奖琥珀） | 硬核工科 / AI / 机器人 / 芯片国赛决赛大屏路演与投融资演示 |
| `keynote-science-cinema` | 苹果剧场 × 科研精工双极风 | Hybrid | `#000000` & `#F5F5F7` / `#2997FF` & `#FF6B2B`（辅以 `#30D158` 进度绿） | 高校 SRTP 立项答辩、硕博开题、硬核工程发布会（暗棚极光 + 珍珠白科研 Bento + 前注意图表聚焦 + Q&A 备答装甲） |

```bash
# 列出全部风格包
python skills/agy-oil-slide/scripts/style_pack.py list

# 一键套用到演示工程
python skills/agy-oil-slide/scripts/style_pack.py apply editorial-sky-mist --deck ./my-deck --title "我的汇报"

# 把调好的演示主题保存为个人自定义风格包
python skills/agy-oil-slide/scripts/style_pack.py save --deck ./my-deck --id my-brand-pack --name "我的品牌规范"
```

---

## 常用本地工具命令

```bash
# 1. 环境与字体一键体检
python skills/agy-oil-slide/scripts/doctor.py

# 2. 导入 Markdown / Word / HTML / PDF 提取大纲、表格与指标
python skills/agy-oil-slide/scripts/import_source.py ./notes.docx --out ./brief.json --json

# 3. 零配额本地去字净板提取（安静区文字）
python skills/agy-oil-slide/scripts/local_clean_plate.py --src assets/reference/s2.png --out assets/plates/s2-bg.png --coord-space 1920x1080 --wipe 0,0,1240,1080 --json

# 4. 启动本地瑞士编辑风预览与实时微调工作台（支持动态背景实时预览）
python skills/agy-oil-slide/scripts/studio_workbench.py ./my-deck

# 5. 生成无缝循环苹果流体光影 .mp4 动态背景（可选同步嵌入原生 PPTX 底层）
python skills/agy-oil-slide/scripts/generate_motion_bg.py --preset titanium-sheen --out ./my-deck/assets/plates/bg-titanium.mp4 --embed-pptx ./my-deck/dist/deck.pptx --json

# 6. 生成 WPS 演示 100% 通用无缝循环电影动态 GIF 背景包（含 WebGL 2 光线步进分屏）
python skills/agy-oil-slide/scripts/wps_motion_scenes.py --out-dir ./my-deck/assets/motion --json

# 7. 自由 DIY 任意动态背景并烘焙为 WPS 通用动图（9 大引擎 / 6 种 3D 双世界混搭 / 自定义 GLSL）
python skills/agy-oil-slide/scripts/diy_motion_studio.py --engine split-worlds --world-left desert-dunes --world-right deep-cosmos --split-x 0.50 --out ./my-deck/assets/motion/diy_split.gif --json
python skills/agy-oil-slide/scripts/diy_motion_studio.py --engine custom-glsl --preset black-hole --color-a "#FF7A1A" --color-b "#2B5CFF" --out ./my-deck/assets/motion/diy_blackhole.gif --json

# 8. 从任意企业/高校 .pptx 模板提取品牌 DNA 并保存为可复用 Style Pack
python skills/agy-oil-slide/scripts/template_dna.py ./company-template.pptx --save-pack ./my-brand-pack.json --json

# 9. 运行 Ghost Deck 结论标题检查 + 麦肯锡/学术严谨性门禁（E1/E2/E3/E5）+ PPTEval 三维评分
python skills/agy-oil-slide/scripts/story_gate.py ./my-deck --profile srtp --json

# 10. 编译零 CDN 离线 60fps 3D 交互电影版单文件 HTML（v3.1.0：14 场景、WebGL2→Canvas2D 自动降级、?lite=1、Q 键备答 / B 键黑屏）
python skills/agy-oil-slide/scripts/cinema_3d_deck.py --demo --out ./demo_3d_cinema.html

# 11. 科研论文图暗场适配与单面板裁剪（v3.1.0 E8：杜绝白底多图刺眼与投影字小）
python skills/agy-oil-slide/scripts/figure_restyle.py dark-adapt --in ./white_plot.png --out ./dark_plot.png
```

---

## 插件目录结构

```text
agy-oil-slide/
├── plugin.json                     # Antigravity 插件清单
├── assets/
│   ├── logo.svg                    # 插件矢量图标（深浅主题自适应）
│   ├── showcase-overview.png       # 实拍 5 页总览样例
│   └── showcase-parity.png         # 实拍 Ref vs HTML 还原对比
├── rules/AGENTS.md                 # 插件常驻规则（轻量路由与审美守则）
├── agents/
│   ├── slide-researcher.md         # 品牌与事实调研子 Agent
│   └── slide-coder.md              # 并行分页 HTML 还原子 Agent
├── skills/agy-oil-slide/
│   ├── SKILL.md                    # 核心工作流说明
│   ├── references/                 # 视觉流派、提示词编译、设计基线与 Style Packs
│   └── scripts/                    # 全部 Python/Node 工程脚本
├── scripts/
│   ├── install.ps1                 # Windows 一键安装脚本
│   └── install.sh                  # macOS / Linux 一键安装脚本
└── tests/test_agy_oil_slide.py     # 跨平台自动化单元测试
```

---

## 致谢与开源协议

本插件基于 [oil-oil/oil-slide](https://github.com/oil-oil/oil-slide)（MIT License）构建，保留原项目的核心视觉工作流、设计基线实验成果与脚本基础，并针对 Google Antigravity 生态与 Windows/跨平台体验进行了系统重构与功能扩展。

采用 [MIT License](LICENSE) 开源发布。
