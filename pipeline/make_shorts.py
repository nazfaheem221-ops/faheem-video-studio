#!/usr/bin/env python3
# FVS-SHORTS
"""
Faheem Video Studio — har lambi video se Shorts / Reels / TikTok / Facebook clips (bilkul free, sirf ffmpeg).

  python pipeline/make_shorts.py latest          (Downloads ki sab se nayi cinematic project ki video)
  python pipeline/make_shorts.py project.json
  python pipeline/make_shorts.py all             (har bani hui video jis ke shorts abhi nahi bane)
  ya shorts.bat double-click

Kya banta hai (<naam>/shorts/ folder mein):
  01_hook.mp4        shuru ka cold open (55 s)
  02_ch1.mp4 ...     har chapter ka pehla hissa (55 s), zyada se zyada --max clips
  captions.txt       har clip ke liye YouTube Shorts title, TikTok, Instagram Reels aur Facebook caption + hashtags
Har clip: 1080x1920, peeche dhundla (blur) wala wahi manzar, beech mein asal video, upar bara title,
aakhri 3 second "Poori video channel par" — music nahi, wahi awaaz jo asal video mein hai.

Options: --max 6  --len 55  --channel "Channel ka naam"  --no-text
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

FONTS = ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/segoeuib.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        print("ffmpeg masla:", p.stderr[-800:])
        return False
    return True


def dur(f):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                    capture_output=True, text=True).stdout.strip())
    except Exception:
        return 0.0


def esc(t):
    return str(t).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\u2019").replace("%", "\\%").replace(",", "\\,")


def wrap(t, n=22):
    words, lines, cur = str(t).split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines[:3]


def is_cinematic(j):
    return isinstance(j, dict) and (j.get("type") == "fvs-cinematic" or (isinstance(j.get("scenes"), list) and ("parts" in j or "chapters" in j)))


def projects(mode):
    dl = Path.home() / "Downloads"
    out = []
    for p in sorted(dl.glob("*.json"), key=lambda p: p.stat().st_mtime):
        try:
            j = json.loads(p.read_text(encoding="utf-8", errors="ignore"))
        except Exception:
            continue
        root = p.resolve().with_suffix("")
        mp4 = root.with_name(root.name + ".mp4")
        if is_cinematic(j) and mp4.exists():
            out.append(p)
    if mode == "latest":
        return out[-1:]
    return [p for p in out if not (p.resolve().with_suffix("") / "shorts" / "captions.txt").exists()]


def chapter_times(root, P, total):
    """<naam>-chapters.txt (pipeline banati hai) se [(sec, naam)]."""
    f = root.with_name(root.name + "-chapters.txt")
    out = []
    if f.exists():
        for line in f.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = re.match(r"\s*(\d+):(\d{2})(?::(\d{2}))?\s+(.+)", line)
            if m:
                a, b, c, name = m.groups()
                sec = int(a) * 3600 + int(b) * 60 + int(c) if c else int(a) * 60 + int(b)
                if 20 < sec < total - 30:
                    out.append((sec, name.strip()))
    if not out:  # andaza: barabar hisse
        parts = P.get("chapters") or P.get("parts") or []
        n = len(parts)
        for i, p in enumerate(parts[1:], 1):
            out.append((int(total * i / n), str(p.get("name") or f"Hissa {i+1}")))
    return out


def make(pj, a, font):
    P = json.loads(pj.read_text(encoding="utf-8"))
    root = pj.resolve().with_suffix("")
    mp4 = root.with_name(root.name + ".mp4")
    total = dur(mp4)
    if total < 30:
        print("Video nahi mili ya bohat chhoti:", mp4); return
    sd = root / "shorts"; sd.mkdir(parents=True, exist_ok=True)
    title = str(P.get("title") or root.name)
    seo = P.get("seo") or {}
    L = min(a.len, 59)
    clips = [(0.0, "hook", (seo.get("thumbnail_text") or title))]
    for i, (sec, name) in enumerate(chapter_times(root, P, total)[: max(0, a.max - 1)], 1):
        clips.append((float(sec), f"ch{i}", name))
    tags = [t if str(t).startswith("#") else "#" + re.sub(r"\W+", "", str(t)) for t in (seo.get("hashtags") or [])][:6]
    tags = [t for t in tags if len(t) > 1] or ["#IslamicHistory", "#IslamicStories", "#Urdu"]
    cap = []
    for k, (start, key, label) in enumerate(clips, 1):
        out = sd / f"{k:02d}_{key}.mp4"
        ln = min(L, max(10.0, total - start - 1))
        if not out.exists():
            vf = ("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.12[bg];"
                  "[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,format=yuv420p")
            if font and not a.no_text:
                y = 230
                for li in wrap(label):
                    vf += f",drawtext=fontfile='{font}':text='{esc(li)}':fontcolor=white:fontsize=72:borderw=5:bordercolor=black@0.8:x=(w-text_w)/2:y={y}"
                    y += 90
                end = "Poori video channel par" + (f" - {a.channel}" if a.channel else "")
                vf += (f",drawtext=fontfile='{font}':text='{esc(end)}':fontcolor=yellow:fontsize=54:borderw=4:bordercolor=black@0.8:"
                       f"x=(w-text_w)/2:y=h-360:enable='gte(t,{ln-3:.2f})'")
            vf += f",fade=t=in:st=0:d=0.3,fade=t=out:st={ln-0.4:.2f}:d=0.4"
            print(f"[short] {out.name} ({start:.0f}s se {ln:.0f}s)")
            if not run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start:.2f}", "-t", f"{ln:.2f}", "-i", str(mp4),
                        "-filter_complex", vf, "-af", f"afade=t=in:d=0.3,afade=t=out:st={ln-0.5:.2f}:d=0.5",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
                        "-movflags", "+faststart", str(out)]):
                continue
        short_t = f"{label} | {title}"[:90]
        cap.append(f"===== {out.name} =====\n"
                   f"YOUTUBE SHORTS TITLE: {short_t[:95]} #shorts\n"
                   f"TIKTOK: {label}. Poori kahani channel par. {' '.join(tags[:5])} #fyp\n"
                   f"INSTAGRAM REELS: {label}\n\n{title}\nPoori video: link bio mein.\n{' '.join(tags)}\n"
                   f"FACEBOOK: {label} — {title}. Poori video hamare page/channel par dekhein.\n"
                   f"NOTE: AI visuals — YouTube par 'Altered or synthetic content' Yes; TikTok par 'AI-generated' label on.\n")
    (sd / "captions.txt").write_text("\n".join(cap), encoding="utf-8")
    print(f"Tayyar: {sd}  ({len(cap)} clips + captions.txt)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project", nargs="?", default="latest")
    ap.add_argument("--max", type=int, default=6)
    ap.add_argument("--len", type=float, default=55)
    ap.add_argument("--channel", default="")
    ap.add_argument("--no-text", action="store_true")
    a = ap.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg nahi mila (winget install ffmpeg)")
    font = next((f for f in FONTS if Path(f).exists()), None)
    if font and ":" in font:
        font = font.replace(":", "\\:")
    todo = projects(a.project.lower()) if a.project.lower() in ("latest", "all") else [Path(a.project)]
    if not todo:
        sys.exit("Koi bani hui cinematic video nahi mili (pehle cinematic.bat / autopilot.bat se video banayein).")
    for pj in todo:
        print("\n===", pj.name, "===")
        make(pj, a, font)


if __name__ == "__main__":
    main()
