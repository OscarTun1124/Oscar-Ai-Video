#!/usr/bin/env bash
# One-time install of everything the skill needs. Safe to re-run.
set -e
cd "$(dirname "$0")/.."
need(){ command -v "$1" >/dev/null 2>&1; }
if ! need ffmpeg; then
  if need brew; then brew install ffmpeg; elif need apt-get; then sudo apt-get install -y ffmpeg; else echo "Please install ffmpeg"; exit 1; fi
fi
need node || { echo "Please install Node.js 18+ (https://nodejs.org)"; exit 1; }
python3 -m pip install --quiet numpy pillow requests
[ -f package.json ] || npm init -y >/dev/null
npm install --silent three @fontsource/noto-sans-sc@5 @fontsource/press-start-2p playwright
node -e "require('playwright').chromium.launch().then(b=>b.close())" 2>/dev/null || npx playwright install chromium
echo "oscar-ai-video: setup OK"
