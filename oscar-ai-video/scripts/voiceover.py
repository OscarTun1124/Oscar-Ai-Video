#!/usr/bin/env python3
"""Generate ONE consistent male voiceover for a whole script, verify it, and align subtitles.

Usage:
  python3 voiceover.py script.json [--out DIR] [--voice ID] [--takes 4] [--lead 0.3]

script.json: [{"id": "hook", "lines": ["第一句", "第二句"]}, ...]
  - optional "say" map at top level is not supported; use PRONOUNCE below or --pron file.

Writes into --out (default: current dir):
  voice.wav      the whole voiceover (single take, one speaker)
  timeline.js    window.TL = {lines:[{scene,text,start,dur}], total, fps, frames, mouth[]}
  voice_report.json  per-take scores, pitch, transcript

Why single take: generating line-by-line makes the TTS voice drift (different
timbre, sometimes a female-sounding pitch) between lines. One take = one speaker.

Auth: fish.audio. If FISH_API_KEY is set it is sent as a Bearer token; inside
environments where a proxy injects the credential, leave it unset.
"""
import argparse, difflib, json, os, re, subprocess, sys, wave
import numpy as np
import requests

API = "https://api.fish.audio"
DEFAULT_VOICE = "39ea63baf6c0480cb8148dc7955db78e"  # fish.audio "影视解说" professional middle-aged male

# Words the TTS mispronounces -> what to send instead. Subtitles keep the original.
PRONOUNCE = {
    "Claude": "克劳德",
    "Code 模式": "扣的模式",
    "ffmpeg": "FFmpeg",
}
# How the ASR transcribes the replacements back (used only for scoring/alignment).
ASR_BACK = {"克劳德": "claude", "扣的模式": "code模式"}

MALE_MAX_HZ = 200  # median pitch of every 3 s window must stay below this


def headers():
    h = {"model": "s1"}
    if os.environ.get("FISH_API_KEY"):
        h["Authorization"] = "Bearer " + os.environ["FISH_API_KEY"]
    return h


def norm(s):
    s = s.lower()
    for k, v in ASR_BACK.items():
        s = s.replace(k, v)
    return re.sub(r"[^\w]", "", s)


def say(text, pron):
    for k, v in pron.items():
        text = text.replace(k, v)
    return text


def tts(text, voice, path):
    r = requests.post(f"{API}/v1/tts", headers=headers(), timeout=600,
                      json={"text": text, "reference_id": voice, "format": "wav",
                            "temperature": 0.6, "top_p": 0.6})
    r.raise_for_status()
    open(path, "wb").write(r.content)


def asr(path):
    h = {k: v for k, v in headers().items() if k != "model"}
    r = requests.post(f"{API}/v1/asr", headers=h, timeout=600,
                      files={"audio": open(path, "rb")},
                      data={"language": "zh", "ignore_timestamps": "false"})
    r.raise_for_status()
    return r.json()


def read_wav(path):
    w = wave.open(path)
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
    if w.getnchannels() > 1:
        x = x.reshape(-1, w.getnchannels()).mean(1)
    return x, sr


def pitch_windows(x, sr, win=3):
    n, hop = int(0.04 * sr), int(0.01 * sr)
    pts = []
    for i in range(0, len(x) - n, hop):
        f = x[i:i + n]
        if np.sqrt(np.mean(f ** 2)) < 0.03:
            continue
        f = f - f.mean()
        ac = np.correlate(f, f, "full")[n - 1:]
        lo, hi = int(sr / 400), int(sr / 70)
        k = lo + np.argmax(ac[lo:hi])
        if ac[k] > 0.4 * ac[0]:
            pts.append((i / sr, sr / k))
    pts = np.array(pts) if pts else np.zeros((0, 2))
    out = []
    for t in range(0, int(len(x) / sr) + 1, win):
        m = pts[(pts[:, 0] >= t) & (pts[:, 0] < t + win), 1]
        if len(m):
            out.append(int(np.median(m)))
    return out


def align(segments, lines):
    """Map each script line onto ASR character timestamps, tolerating ASR typos."""
    chars = []
    for s in segments:
        t = norm(s["text"])
        if not t:
            continue
        d = (s["end"] - s["start"]) / len(t)
        for j, c in enumerate(t):
            chars.append((c, s["start"] + d * j, s["start"] + d * (j + 1)))
    stream = "".join(c for c, _, _ in chars)
    exp, bounds = "", []
    for _, text in lines:
        t = norm(text)
        bounds.append((len(exp), len(exp) + len(t)))
        exp += t
    # expected index -> stream index (interpolate across mismatches)
    m = [None] * (len(exp) + 1)
    for a, b, n in difflib.SequenceMatcher(None, exp, stream, autojunk=False).get_matching_blocks():
        for k in range(n + 1):
            if a + k <= len(exp):
                m[a + k] = min(b + k, len(stream))
    m[0] = 0 if m[0] is None else m[0]
    m[-1] = len(stream)
    known = [i for i, v in enumerate(m) if v is not None]
    for i in range(len(m)):
        if m[i] is None:
            lo = max(k for k in known if k < i); hi = min(k for k in known if k > i)
            m[i] = round(m[lo] + (m[hi] - m[lo]) * (i - lo) / (hi - lo))
    out = []
    for (scene, text), (a, b) in zip(lines, bounds):
        i, j = min(m[a], len(chars) - 1), max(m[b], m[a] + 1)
        j = min(j, len(chars))
        out.append({"scene": scene, "text": text,
                    "start": round(chars[i][1], 3), "dur": round(chars[j - 1][2] - chars[i][1], 3)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--out", default=".")
    ap.add_argument("--voice", default=DEFAULT_VOICE)
    ap.add_argument("--takes", type=int, default=4)
    ap.add_argument("--lead", type=float, default=0.3)
    ap.add_argument("--pron", help="JSON file with extra {word: spoken_form} replacements")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    pron = dict(PRONOUNCE)
    if a.pron:
        pron.update(json.load(open(a.pron)))

    script = json.load(open(a.script))
    lines = [(s["id"], l) for s in script for l in s["lines"]]
    full = "\n".join("，".join(s["lines"]) + "。" for s in script)
    spoken = say(full, pron)
    expect = norm(full)

    takes = []
    for i in range(a.takes):
        p = os.path.join(a.out, f"take{i}.wav")
        tts(spoken, a.voice, p)
        r = asr(p)
        x, sr = read_wav(p)
        pw = pitch_windows(x, sr)
        score = difflib.SequenceMatcher(None, expect, norm(r["text"])).ratio()
        male = bool(pw) and max(pw) < MALE_MAX_HZ
        takes.append({"path": p, "score": round(score, 4), "pitch": pw, "male": male, "asr": r})
        print(f"take{i}: accuracy={score:.3f} pitch={pw} male={male}\n  {r['text']}")
        if score > 0.995 and male:
            break
    ok = [t for t in takes if t["male"]] or takes
    best = max(ok, key=lambda t: t["score"])
    if not best["male"]:
        print("WARNING: no take stayed in male pitch range; try another --voice", file=sys.stderr)
    print("chosen:", best["path"], best["score"])

    voice = os.path.join(a.out, "voice.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", best["path"], "-af",
                    f"adelay={int(a.lead * 1000)},apad=pad_dur=1", "-ar", "44100", "-ac", "1", voice], check=True)
    tl_lines = align(best["asr"]["segments"], lines)
    for l in tl_lines:
        l["start"] = round(l["start"] + a.lead, 3)

    x, sr = read_wav(voice)
    total = len(x) / sr
    fps = 30
    N = int(total * fps) + 1
    hop = sr // fps
    rs = np.array([np.sqrt(np.mean(x[k * hop:(k + 1) * hop] ** 2)) if k * hop < len(x) else 0 for k in range(N)])
    th = np.percentile(rs[rs > 0.02], 50) if (rs > 0.02).any() else 0.05
    mouth = [1 if rs[k] > th and (k == 0 or rs[k] >= rs[k - 1] * 0.9) else 0 for k in range(N)]
    for i in range(2, N):  # break long opens so the mouth flaps per syllable
        if mouth[i] and mouth[i - 1] and mouth[i - 2]:
            mouth[i] = 0
    tl = {"lines": tl_lines, "total": round(total, 3), "fps": fps, "frames": N, "mouth": mouth}
    open(os.path.join(a.out, "timeline.js"), "w").write("window.TL=" + json.dumps(tl, ensure_ascii=False))
    json.dump([{k: v for k, v in t.items() if k != "asr"} | {"text": t["asr"]["text"]} for t in takes],
              open(os.path.join(a.out, "voice_report.json"), "w"), ensure_ascii=False, indent=1)
    for l in tl_lines:
        print(f"{l['start']:7.2f} {l['dur']:5.2f}  {l['text']}")
    print(f"total {total:.2f}s -> voice.wav, timeline.js")


if __name__ == "__main__":
    main()
