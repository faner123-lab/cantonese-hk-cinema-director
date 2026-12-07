# INSTALL_FOR_AI · 三端通用自动安装说明

当你（Antigravity / Codex / Claude Code / Claude Desktop）收到本仓库或压缩包，且用户要求安装 **`cantonese-hk-cinema-director`（粤语港片级剧情科普短视频导演技能）** 时，请按以下规则自动完成安装：

## 1. 识别当前平台并安装到对应目录
- **Antigravity（反重力）**：将本目录完整复制/克隆至 `~/.gemini/config/skills/cantonese-hk-cinema-director/`（Windows 为 `C:\Users\<用户名>\.gemini\config\skills\cantonese-hk-cinema-director\`）。
- **Codex**：复制/克隆至 `~/.codex/skills/cantonese-hk-cinema-director/`（若同时存在 `~/.agents/skills/` 也可软链或同步）。
- **Claude Code**：复制/克隆至 `~/.claude/skills/cantonese-hk-cinema-director/`。
- **Claude 桌面版（Desktop）**：可直接把包含 `SKILL.md` + `references/` + `scripts/` + `templates/` 的压缩包在 `Settings → Skills → Upload Skill` 导入。

## 2. 安装后自检清单
1. 确认目标目录下直接存在 `SKILL.md`、`references/01_multi-director-council.md`、`references/02_cantonese-script-and-prompts.md`、`references/03_hk-cinema-postprod-and-seams.md`、`scripts/`。
2. 如需执行本地精剪脚本，检查 `python --version`、`ffmpeg -version` 及 `python -c "import PIL, numpy"`。
3. 安装完毕后向用户简短汇报已就绪，并直接引导进入 **Stage 0（收文案/主题 → 故事化破题 → 四席导演分段会诊）**！
