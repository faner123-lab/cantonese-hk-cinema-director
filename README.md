# 🎬 Cantonese HK Cinema Director

**粤语港片级剧情科普短视频导演与工业化出片技能（Open-Source AI Agent Skill）**

> 将**「外星人科普强视觉奇观方法论」**与**「经典港片叙事美学」**深度融合，以 **「文案分段 · 四席导演会诊引擎（Multi-Director Segment Council）」** 为核心，把枯燥的知识点、教育考点与干货文案，端到端拍成 **100% 纯正口语粤语、高完播、笑中带泪的院线级 720p60 短片**。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Compatible](https://img.shields.io/badge/Agents-Antigravity%20%7C%20Codex%20%7C%20Claude-blue.svg)](#快速安装三端通用)
[![Video Engine](https://img.shields.io/badge/Engines-Seedance%202.5%20Flash%20%7C%20Wan%203.0-orange.svg)](#技术栈与流水线)

---

## ✨ 为什么做这个开源技能？

市面上绝大多数 AI 知识/科普视频都死在三个通病里：
1. **结构死板**：写成“第一题 / 下一题”的伪相声或站桩念 PPT，3 秒就划走；
2. **风格扁平且抽卡极不稳定**：一整条 2 分钟视频从头到尾用同一种笼统提示词（“电影感、搞笑”），导致中后段彻底疲软、频繁废片烧积分；
3. **剪辑粗糙、观感掉档**：生硬跳切、段尾吞字、强行慢放拉长画面、或因 1 个粤语读音偏差就重抽整段 17 秒视频。

本项目源于实战标杆短片 **《五十九分与一碗热汤》**（9 段、2 分 28 秒纯粤语六年级语文期末复习微电影，**9 段中 7 段一次抽片过审、全片 8 处定制无缝衔接**）的完整复盘沉淀，提供一套开箱即用的 **AI Agent Skill + 本地 FFmpeg/Pillow 港片精剪脚本库**。

---

## 🧠 核心引擎：文案分段「四席导演会诊法」

与传统“一条文案一个提示词套到底”截然不同，本技能在**故事化定稿之后、写提示词之前**，强制插入一个**多导演分段会诊阶段**：

```mermaid
flowchart LR
    A["枯燥知识点/原始文案"] --> B["Stage 0: 故事化主线重构<br/>(生活冲突 + 情感伏笔闭环)"]
    B --> C["Stage 1: 按 15-17s 切片<br/>进入四席导演会诊"]
    C --> D1["周星驰席<br/>10倍物理喜剧打脸"]
    C --> D2["杜琪峰席<br/>空间压迫与凌厉快切"]
    C --> D3["实拍大片席<br/>穿画入实景视觉震撼"]
    C --> D4["王家卫席<br/>暖灯静帧与留白催泪"]
    D1 & D2 & D3 & D4 --> E["Stage 2: 纯正粤语编剧<br/>+ 0.1s 机械门禁体检"]
    E --> F["Stage 3: 生成 + 词级审片<br/>+ 粤语读音总台账(省85%积分)"]
    F --> G["Stage 4-5: 100%原速精剪<br/>港片黑底金句卡 + 720p60双语字幕"]
```

### 为什么「分段多导演会诊」能同时提升文案上限与出片稳定性？
- **节奏大开大合，零审美疲劳**：前段用杜琪峰审卷高台 + 周星驰三连横甩炸笑点，中段穿古画进逆光实拍真斗牛拉质感，中场用港片黑底金句卡转调呼吸，尾声切王家卫暖黄钨丝灯门缝微光催泪收官。
- **把抽象形容词变成模型听得懂的物理指令**：每席导演都绑定具体的**景别变化、光影色温、道具交互与尾帧稳态约束**，彻底消灭模糊提示词带来的抽卡漂移。
- **严守“同宇宙、不同调度”红线**：全片人物穿搭、写实镜头基底 100% 锁定，绝不画风精分。

---

## 🛠️ 仓库目录结构

```text
cantonese-hk-cinema-director/
├── SKILL.md                                   # AI Agent 主大脑（分层渐进加载）
├── INSTALL_FOR_AI.md                          # 反重力 / Codex / Claude 一键安装指引
├── README.md                                  # 项目总览与方法论说明
├── LICENSE                                    # MIT 开源协议
├── references/
│   ├── 01_multi-director-council.md           # ★ 文案分段「四席导演会诊引擎」完整手册
│   ├── 02_cantonese-script-and-prompts.md     # 纯正粤语编剧、港式英粤点缀与防坑提示词规范
│   └── 03_hk-cinema-postprod-and-seams.md     # 8套港片转场、0慢放金句转调卡、0积分修音与双语字幕SOP
├── scripts/
│   ├── lint_cantonese_prompts.py              # 0.1s 粤语提示词机械门禁（语速/禁双引号/参考图/尾帧预警）
│   ├── make_hk_intertitle.py                  # 60fps 亚像素微推港片黑底金句转场卡生成器（Pillow+FFmpeg）
│   └── build_hk_cinema_master.py              # 独立音轨防吞字 720p60 港片精剪与双语字幕合成引擎
├── templates/
│   └── cantonese-project-blueprint-template.md # 立项总纲 + 多导演调度表 + 粤语读音台账模板
└── examples/
    └── case-study-59-points-and-hot-soup.md   # 实战全案复盘：《五十九分与一碗热汤》（9段2m28s）
```

---

## 🚀 快速安装（三端通用）

### 方式一：直接发链接给你的 AI Agent（最简单）
把本 GitHub 仓库链接发给 **Antigravity（反重力）/ Codex / Claude Code**，附上一句：
> 帮我克隆并安装这个仓库里的 `cantonese-hk-cinema-director` 技能（先看 `INSTALL_FOR_AI.md`），装好后带我策划一条粤语港片风短视频！

### 方式二：手动安装到本地 Skills 目录
```bash
# Antigravity / 通用 .gemini 配置
git clone https://github.com/faner123-lab/cantonese-hk-cinema-director.git ~/.gemini/config/skills/cantonese-hk-cinema-director

# 或 Codex / Claude Code 全局 skills 目录
git clone https://github.com/faner123-lab/cantonese-hk-cinema-director.git ~/.codex/skills/cantonese-hk-cinema-director
```

### 本地后期脚本依赖（仅精剪与生成转场卡需要）
- Python 3.10+、`ffmpeg`（含 `libass` / `libx264`）、`pillow`、`numpy`
- 推荐中文字体：思源宋体（`NotoSerifSC`）、楷体（`KaiTi` / `simkai.ttf`）、`Georgia`

---

## 🎞️ 内置影视级本地工具亮点

1. **`scripts/make_hk_intertitle.py` — 0 慢放港片黑底金句转调卡**：
   - 彻底告别“原片提前甩糊就慢放画面发飘掉档”的低级补救！
   - 用 1.25× 超采样 + 亚像素 `BICUBIC` 仿射微推 + 实时 35mm 胶片微粒 + 光学对称香槟细线，2 秒生成 60fps 院线级中场转调卡（如 **`留分寸 · 才严谨`**）。
2. **`scripts/build_hk_cinema_master.py` — 音画解耦防吞字精剪引擎**：
   - 采用 `xfade` 独立视觉转场 + `afade/adelay/amix=normalize=0` 独立音轨编排，实测可完美保留下段 `0.10s` 轻敲门声与上段尾音，**0 吞字、0 爆音**，一键输出 `1280×720 60fps` + 楷体/Georgia 港片双语字幕 + `-14.0 LUFS` 广电响度成片。
3. **`scripts/lint_cantonese_prompts.py` — 0.1s 提示词门禁**：
   - 提交生成前自动扫描：台词语速（`4.3–5.6 字/秒`）、正文意外双引号（防屏幕乱飙白字）、具象负向词（粉红大象）、参考素材数 `≤ 7`、以及段尾抢拍糊屏风险。

---

## 📖 实战案例复盘

查看 [examples/case-study-59-points-and-hot-soup.md](examples/case-study-59-points-and-hot-soup.md)，了解如何把 6 个枯燥的小学六年级语文考点，重构成 2 分 28 秒、9 段一气呵成的粤语微电影《五十九分与一碗热汤》，以及 8 处跨段衔接与 0 积分修音的完整拆解。

## 📄 License

[MIT License](LICENSE) — 欢迎自由使用、二次改编与分享给你的创作团队。
