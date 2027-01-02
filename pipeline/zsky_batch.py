#!/usr/bin/env python3
# FVS-ZSKY
"""
Faheem Video Studio — ZSky AI se scene clips (5 second, 720p, awaaz ke saath).

ZSky ke do raaste hain (zsky.ai, 2027-01-02 ko check kiya):
  1) FREE: zsky.ai/create website, ya ZSky MCP (Claude / Claude Code / ChatGPT mein, sirf ZSky account se sign in,
     koi API key nahi). Free clip ke aakhir mein chhota zsky.ai title card hota hai, watermark nahi.
  2) PAID API: https://zsky.ai/api/v1 , X-API-Key header. Key sirf prepaid balance ($10 se), Pro ($19) ya Max par milti hai.
     Fast 5 s 720p clip = $0.35. API clips par koi wordmark / title card nahi.

Chalana:
  python pipeline/zsky_batch.py prompts episode.json --out my-episode
      FREE raasta: har scene ka prompt (zsky/001.txt ...), prompts_all.txt aur agent_task.md
      (Claude + ZSky MCP ko de dein, woh ek ek clip bana kar clips/001.mp4 ... mein rakhega).
  python pipeline/zsky_batch.py api episode.json --out my-episode [--key zsky_live_...] [--yes]
      PAID API: har scene ka 5 s clip bana kar my-episode/clips/001.mp4 ... mein save.
      Agar my-episode/images/001.png (ya .jpg/.webp) mojood ho to usi tasveer se video (image-to-video).
      Key: --key, ya environment ZSKY_API_KEY / ZSKY_API_TOKEN. Pehle se bani clip dobara nahi banti.
  python pipeline/zsky_batch.py trim my-episode [--seconds 1.5] [--detect]
      clips/ ki har clip ka aakhri ZSky title card kaat deta hai (asal clips: clips_original/ mein).
      (make_episode.py --trim-end-card 1.5 bhi yahi kaam jorte waqt karta hai, asal files chhere baghair.)

Phir: python pipeline/make_episode.py my-episode
Zaroorat: Python 3.9+, trim ke liye ffmpeg.
"""
import argparse, base64, json, os, re, shutil, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

API = "https://zsky.ai/api"
UA = "faheem-video-studio/3.7 (+https://github.com/nazfaheem221-ops/faheem-video-studio)"
CREATE_URL = "https://zsky.ai/create"
MCP_URL = "https://zsky.ai/mcp"
KIDS_STYLE = ("3D animated kids cartoon style, bright soft colors, smooth natural motion, consistent characters, "
              "safe for Muslim kids: modest clothing, no music with lyrics, no text on screen")


def one_line(s):
    return re.sub(r"\s+", " ", (s or "")).strip()


def load_scenes(path):
    ep = json.loads(Path(path).read_text(encoding="utf-8"))
    scenes = ep.get("scenes") or []
    if not scenes:
        sys.exit("episode.json mein 'scenes' nahi mile.")
    return ep, scenes


def scene_prompt(s, with_style=True):
    p = one_line(s.get("video_prompt")) or one_line(s.get("action")) or one_line(s.get("image_prompt"))
    if with_style and "cartoon" not in p.lower():
        p = f"{p}. {KIDS_STYLE}"
    return p[:4900]


# ---------------------------------------------------------------- prompts (free)
def cmd_prompts(a):
    ep, scenes = load_scenes(a.episode)
    out = Path(a.out)
    for d in ("zsky", "clips", "voice", "images"):
        (out / d).mkdir(parents=True, exist_ok=True)
    lines = []
    for i, s in enumerate(scenes, 1):
        p = scene_prompt(s)
        lines.append(p)
        (out / "zsky" / f"{i:03d}.txt").write_text(p + "\n", encoding="utf-8")
    (out / "zsky" / "prompts_all.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    title = ep.get("title") or "episode"
    task = [
        f"# ZSky se clips banao: {title}",
        "",
        "Tum ZSky MCP (https://zsky.ai/mcp) se jure ho. Neeche har scene ke liye ek 5 second video banao:",
        "- tool `zsky_generate_video`, fast mode, `duration_seconds` 5, 16:9.",
        "- `zsky_check_status` se job khatam hone tak intezar karo (account par ek waqt mein ek hi job chalti hai).",
        f"- Tayyar video ko is folder mein naam se save karo: {out.resolve() / 'clips'}/NNN.mp4 (001.mp4, 002.mp4 ...).",
        "  Agar file save nahi kar sakte to har scene ka result link ek list mein likh do.",
        "- Jo clip pehle se mojood ho use dobara mat banao. Safety se ruk jaye to prompt thora naram kar ke ek dafa dobara.",
        "",
        "Free clip ke aakhir mein ZSky title card hota hai: baad mein `python pipeline/make_episode.py <folder> --trim-end-card 1.5` kaat deta hai.",
        "",
    ]
    for i, p in enumerate(lines, 1):
        task += [f"## Scene {i:03d}", p, ""]
    (out / "zsky" / "agent_task.md").write_text("\n".join(task), encoding="utf-8")
    print(f"{len(lines)} scenes tayyar: {out / 'zsky'} (prompts_all.txt, 001.txt ..., agent_task.md)")
    print(f"Free: {CREATE_URL} par har prompt paste karein, ya agent_task.md Claude (ZSky MCP ke saath) ko dein.")
    print(f"Bani clips ko {out / 'clips'}/001.mp4 ... naam dein, phir: python pipeline/make_episode.py {out} --trim-end-card 1.5")


# ---------------------------------------------------------------- api (paid key)
class ZSkyError(Exception):
    pass


def call(key, method, path, body=None, timeout=60):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method,
                                 headers={"X-API-Key": key, "User-Agent": UA, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            j = json.loads(raw)
        except Exception:
            j = {"error": raw[:300]}
        err = ZSkyError(f"HTTP {e.code}: {j.get('code', '')} {j.get('error', '')}".strip())
        err.status = e.code
        err.retry_after = float(e.headers.get("Retry-After") or 0)
        err.body = j
        raise err


def find_image(folder, n):
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        f = folder / "images" / f"{n:03d}{ext}"
        if f.exists() and f.stat().st_size <= 12 * 1024 * 1024:
            return f
    return None


def make_clip(key, prompt, image, a):
    body = {"prompt": prompt, "duration": a.duration, "mode": "fast", "width": a.width, "height": a.height}
    if image:
        body["init_image_base64"] = base64.b64encode(image.read_bytes()).decode("ascii")
    for attempt in range(8):
        try:
            job = call(key, "POST", "/v1/videos/generate", body, timeout=120)
            break
        except ZSkyError as e:
            if getattr(e, "status", 0) in (429, 503) and (e.body or {}).get("code") not in ("monthly_cap_reached", "quota_exhausted"):
                wait = e.retry_after or 15
                print(f"    intezar {wait:.0f}s ({e})")
                time.sleep(wait)
                continue
            raise
    else:
        raise ZSkyError("bar bar 429/503, baad mein dobara chalayein")
    jid = job["job_id"]
    t0 = time.time()
    while time.time() - t0 < a.timeout:
        time.sleep(4)
        st = call(key, "GET", f"/v1/jobs/{jid}")
        status = st.get("status")
        if status == "completed":
            return st["result_url"]
        if status in ("failed", "blocked"):
            raise ZSkyError(f"{status}: {st.get('error', '')}")
    raise ZSkyError(f"job {jid} {a.timeout}s mein khatam nahi hui")


def download(url, dest):
    tmp = dest.with_suffix(".part")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
        shutil.copyfileobj(r, f)
    tmp.replace(dest)


def cmd_api(a):
    key = a.key or os.environ.get("ZSKY_API_KEY") or os.environ.get("ZSKY_API_TOKEN")
    if not key:
        sys.exit("ZSky API key nahi mili (--key ya ZSKY_API_KEY). Key paid hai: https://zsky.ai/api-docs\n"
                 "Free raasta: python pipeline/zsky_batch.py prompts episode.json --out my-episode")
    ep, scenes = load_scenes(a.episode)
    out = Path(a.out)
    (out / "clips").mkdir(parents=True, exist_ok=True)
    (out / "voice").mkdir(exist_ok=True)
    todo = [(i, s) for i, s in enumerate(scenes, 1) if not (out / "clips" / f"{i:03d}.mp4").exists()]
    if a.only:
        keep = {int(x) for x in a.only.split(",") if x.strip().isdigit()}
        todo = [(i, s) for i, s in todo if i in keep]
    cost = len(todo) * a.duration * 0.07
    print(f"{len(todo)} clips baqi. Andaza: ${cost:.2f} (Fast HD $0.07/second, ZSky API docs ke mutabiq).")
    if not todo:
        return
    if a.dry_run:
        for i, s in todo:
            img = find_image(out, i) if not a.no_i2v else None
            print(f"  {i:03d} {'[tasveer: ' + img.name + '] ' if img else ''}{scene_prompt(s)[:90]}")
        return
    if not a.yes:
        ans = input("Yeh paise kharch karega. Chalayein? (haan/y): ").strip().lower()
        if ans not in ("y", "yes", "haan", "ha", "h"):
            sys.exit("Ruk gaya.")
    fails = []
    for i, s in todo:
        img = None if a.no_i2v else find_image(out, i)
        dest = out / "clips" / f"{i:03d}.mp4"
        print(f"[{i:03d}/{len(scenes):03d}] {'tasveer se ' if img else ''}bana raha hai...")
        try:
            url = make_clip(key, scene_prompt(s), img, a)
            download(url, dest)
            print(f"    saved {dest}")
        except ZSkyError as e:
            print(f"    masla: {e}")
            fails.append(i)
            if getattr(e, "status", 0) in (401, 402, 403):
                print("    Key / balance ka masla, baqi scenes rok diye.")
                break
    print(f"Mukammal. Masle wale scenes: {fails or 'koi nahi'}")
    print(f"Phir: python pipeline/make_episode.py {out}   (API clips par title card nahi hota)")


# ---------------------------------------------------------------- trim end card
def cmd_trim(a):
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg nahi mila. Install: winget install ffmpeg")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from make_episode import end_card_cut, duration  # wahi hisaab jo jorte waqt lagta hai
    root = Path(a.folder)
    clips = sorted(p for p in (root / "clips").glob("*") if p.suffix.lower() in (".mp4", ".mov", ".webm") and re.match(r"\d+", p.stem))
    if not clips:
        sys.exit("clips/ mein 001.mp4 jaisi files nahi.")
    backup = root / "clips_original"
    backup.mkdir(exist_ok=True)
    for c in clips:
        orig = backup / c.name
        if orig.exists():
            print(f"{c.name}: pehle hi kata hua (clips_original mein asal), chhor diya")
            continue
        L = duration(c)
        cut = end_card_cut(c, a.seconds, a.detect, L)
        if cut >= L - 0.01:
            continue
        shutil.copy2(c, orig)
        tmp = c.with_name(c.stem + ".trim.mp4")
        p = subprocess.run(["ffmpeg", "-y", "-i", str(orig), "-t", f"{cut:.3f}", "-c:v", "libx264", "-preset", "veryfast",
                            "-crf", "18", "-c:a", "aac", "-movflags", "+faststart", str(tmp)], capture_output=True, text=True)
        if p.returncode != 0:
            print(f"{c.name}: ffmpeg masla, asal hi rehne diya\n{p.stderr[-400:]}")
            orig.unlink(missing_ok=True)
            continue
        tmp.replace(c)
        print(f"{c.name}: {L:.2f}s -> {cut:.2f}s")


def main():
    ap = argparse.ArgumentParser(description="ZSky AI scene clips (free prompts / paid API / end-card trim)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prompts", help="free: prompts + agent_task.md (ZSky website / MCP ke liye)")
    p.add_argument("episode"); p.add_argument("--out", default="episode")
    p = sub.add_parser("api", help="paid API key se clips banao")
    p.add_argument("episode"); p.add_argument("--out", default="episode")
    p.add_argument("--key", default=None)
    p.add_argument("--duration", type=float, default=5)
    p.add_argument("--width", type=int, default=1280); p.add_argument("--height", type=int, default=720)
    p.add_argument("--timeout", type=int, default=900, help="ek job ka zyada se zyada intezar (second)")
    p.add_argument("--only", default="", help="sirf yeh scenes, masalan 3,7,12")
    p.add_argument("--no-i2v", action="store_true", help="images/ ki tasveerein istemal na karein")
    p.add_argument("--dry-run", action="store_true"); p.add_argument("--yes", action="store_true")
    p = sub.add_parser("trim", help="clips/ se ZSky ka aakhri title card kaato")
    p.add_argument("folder"); p.add_argument("--seconds", type=float, default=1.5)
    p.add_argument("--detect", action="store_true", help="card ki jagah ffmpeg se dhoondo")
    a = ap.parse_args()
    {"prompts": cmd_prompts, "api": cmd_api, "trim": cmd_trim}[a.cmd](a)


if __name__ == "__main__":
    main()
