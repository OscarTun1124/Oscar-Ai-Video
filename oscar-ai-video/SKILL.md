---
name: oscar-ai-video
description: Make vertical (9:16) AI-tips / tutorial short videos for Douyin, Xiaohongshu, Reels, TikTok or Shorts, hosted by "Oscar", a 3D voxel (pixel-block) cartoon character, with a single consistent male Chinese voiceover, synced subtitles, lip-flap and a pixel-game "level up" look. Use this whenever the user wants a short explainer/分享 video, 口播/配音 video, AI 教程短视频, "像这样的视频", a Oscar video, or wants to turn a script or list of steps into an animated vertical video, even if they don't mention Oscar or voxels.
---

# Oscar AI short video

Turns a short script into a 1080×1920 MP4: Oscar (voxel character) reacts and talks on a dark
pixel-game stage, each step is a "LEVEL", subtitles follow the voice, and the voice is one male
speaker from start to finish.

Everything runs from `scripts/`. Paths below are relative to this skill's folder (`SKILL_DIR`).

## 0. One-time setup
```bash
bash SKILL_DIR/scripts/setup.sh
```
Installs ffmpeg (if missing), Python libs (numpy, pillow, requests), and into the skill folder:
three.js, the Noto Sans SC + Press Start 2P fonts, Playwright + Chromium.
Voice uses fish.audio: set `FISH_API_KEY` in the environment (not needed where a proxy injects it).

## 1. Write the script
Make a project folder (e.g. `~/videos/claude-tips/`) and a `script.json` there:
```json
[
  {"id": "hook", "lines": ["剪一条视频要两个小时？", "我现在动动嘴就搞定"]},
  {"id": "hi",   "lines": ["我是 Oscar", "教你把 Claude 变成你的剪辑师"]},
  {"id": "lv1",  "lines": ["关卡一，打开 Claude 桌面版", "切到 Code 模式"]}
]
```
`assets/example_script.json` is a complete 8-scene example (hook → hi → lv1–lv4 → tip → cta).

Writing guidance — the reason these matter is that the user publishes under their own name:
- Keep lines short (≤ 15 characters is ideal); each line becomes one subtitle.
- ~30–45 s total. Hook in the first 2 s, CTA at the end.
- If the user shows a reference video from another creator, keep only the topic. Write a new
  angle, new structure, new wording, new CTA. Do not copy their hook, phrases, layout or
  catch-phrase CTAs — users explicitly care about not plagiarising.
- Only promise things in the CTA the user will really deliver.

## 2. Voiceover (one male voice, verified)
```bash
cd PROJECT && python3 SKILL_DIR/scripts/voiceover.py script.json
```
What it does and why:
- Sends the **whole script in one TTS call**. Line-by-line generation made the voice change
  between lines (sometimes sounding female) — the user complained about "男生又有女生、三四个版本".
- Default voice is a stable professional male (`--voice` to change). Every take is checked:
  pitch must stay < 200 Hz in every 3-second window (male range) and the ASR transcript is
  compared to the script; it keeps the best take (up to `--takes 4`).
- Fixes known mispronunciations only in what is spoken (subtitles keep the original):
  Claude→克劳德, Code 模式→扣的模式, ffmpeg→FFmpeg. Add more with `--pron extra.json`
  (`{"Cursor": "科瑟"}`) when the transcript shows a word read wrong.
- Writes `voice.wav`, `timeline.js` (subtitle timings from ASR timestamps + mouth track) and
  `voice_report.json`. Read the printed transcript: if a word is still wrong, add a
  pronunciation and re-run.

You cannot listen to audio yourself, so treat the ASR transcript + pitch numbers as your ears
and tell the user they were verified that way (and ask them to listen).

## 3. Build the page
Copy the template and edit the scenes to match the script:
```bash
cp SKILL_DIR/assets/template.html PROJECT/video.html
```
Read `references/template.md` for the timing syntax (`data-in="L2+0.3"`), animations,
widgets, poses, and the few scene-specific JS lines to keep in sync. Scene `data-scene` ids
must equal the `id`s in `script.json`. Update the `KW` list (subtitle keywords to colour).

## 4. Preview, then render
```bash
node SKILL_DIR/scripts/render_video.js PROJECT --preview 1.5,6,12,20,28
# look at PROJECT/preview_*.png (overlaps, cut-off text, empty scenes), fix, then:
node SKILL_DIR/scripts/render_video.js PROJECT video.html voice.wav oscar_video.mp4
```
The final video has **only the voiceover** — no background music or sound effects unless the
user asks for them.

After rendering, sanity-check: `ffmpeg -i oscar_video.mp4 -vf "fps=1/2,scale=180:-1,tile=8x2" -frames:v 1 sheet.jpg`
and look at the sheet.

## Changing Oscar
Pre-rendered poses live in `assets/character/` (with `_talk` open-mouth variants). To restyle
him (hoodie colour, hair, glasses, new pose), edit `C` colours or `POSES` in
`assets/character_builder.html`, then from the skill folder:
```bash
node scripts/render_character.js /tmp/oscar_raw && python3 scripts/sticker.py /tmp/oscar_raw PROJECT/character
```
A `character/` folder inside the project overrides the bundled one.
