# oscar-ai-video · Claude Skill

用 Claude 一句话做「Oscar」AI 教程竖屏短视频（抖音 / 小红书 / Reels / Shorts）：

- 🧱 3D 体素（像素方块）人物 **Oscar**，会说话、换动作
- 🎙 **全程同一个男声**配音（整段一次生成，自动检查音高和发音）
- 🎮 像素游戏「闯关」风格：LEVEL 1–4、经验条、+100 XP
- 💬 字幕和口型自动对齐，输出 1080×1920 MP4

## 安装

**Claude Code**
```bash
git clone https://github.com/OscarTun1124/Oscar-Ai-Video.git
mkdir -p ~/.claude/skills
cp -r Oscar-Ai-Video/oscar-ai-video ~/.claude/skills/
bash ~/.claude/skills/oscar-ai-video/scripts/setup.sh
```

**Claude 桌面版 / claude.ai**：在 Releases 或仓库里下载 `oscar-ai-video.skill`，
到 设置 → Capabilities → Skills 上传。

配音用 [fish.audio](https://fish.audio)，需要设置环境变量 `FISH_API_KEY`。

## 用法

直接跟 Claude 说，例如：

> 帮我做一条 Oscar 的视频，教大家用 Claude 整理 Excel，分三个关卡

Claude 会：写文案 → 生成男声配音并检查 → 套模板做画面 → 预览 → 渲染成 MP4。

## 里面有什么

| 文件 | 作用 |
|---|---|
| `SKILL.md` | 给 Claude 看的完整流程 |
| `scripts/setup.sh` | 一键安装 ffmpeg、Node 依赖、字体、Playwright |
| `scripts/voiceover.py` | 整段男声配音 + 发音/音高检查 + 字幕时间轴 |
| `scripts/render_video.js` | 把页面逐帧渲染成 MP4（也可出预览图） |
| `scripts/render_character.js` + `sticker.py` | 修改 Oscar 造型后重新生成人物图 |
| `assets/template.html` | 像素闯关风视频模板 |
| `assets/character/` | Oscar 的 9 个动作（含张嘴版本） |
| `assets/example_script.json` | 示例文案 |
| `references/template.md` | 模板写法说明 |
