#!/usr/bin/env python3
"""
Faheem Video Studio — Cinematic Islamic History episode (bilkul free).

Dashboard ke "Cinematic Islamic" page se project.json download karein, phir:

  pip install edge-tts
  winget install ffmpeg
  python pipeline/cinematic_episode.py project.json
  python pipeline/cinematic_episode.py latest      (Downloads ki sab se nayi project.json)
  ya Windows par cinematic.bat double-click

Yeh khud karta hai (har qadam resume hota hai, ruk jaye to dobara chalayein):
  1. images/001.jpg ...   Pollinations free engine se tasveerein (bina key 1 tasveer har ~47 s; free key se tez)
                          Apni behtar tasveerein (Leonardo / Flow) isi naam se rakh dein to woh istemal hongi.
  2. voice/001.mp3 ...    Microsoft Edge ki free Urdu awaaz (ur-PK-AsadNeural mard, ur-PK-UzmaNeural aurat)
                          Speechma ki MP3 isi naam se rakh dein to woh istemal hogi.
  3. har tasveer par dheema zoom/pan (Ken Burns), halki vignette, voice ki lambai jitna
  4. Har scene ke peeche halki qudrati awaaz (hawa, registan, barish, samundar, aag, ghaar, raat...),
     ffmpeg khud banata hai, koi music nahi. Band: --ambience none. Music sirf agar music.mp3 khud rakhein.
  5. <naam>.mp4  (1920x1080, 30 fps)

Options:
  --voice ur-PK-UzmaNeural   --rate -5%   --ambience auto|none|wind|desert|rain|sea|fire|cave|night
  --ambience-volume 0.10   --music music.mp3 (ikhtiyari)   --music-volume 0.10
  --size 1280x720 (tez render)   --only images|voice|video   --pol-key sk_... (tez tasveerein)

Zaroorat: Python 3.9+, ffmpeg, edge-tts (pip). Internet sirf tasveer/awaaz ke liye.
"""
import argparse, asyncio, re, json, os, random, shutil, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path

STYLE_SAFE = ("never show the face of any Prophet, Companion or holy figure, only distant silhouettes in light, "
              "no text, no letters, no logo, no watermark")


# Qudrati awaazein: ffmpeg ke noise generator se, koi download/licence nahi, koi music nahi
AMB = {
    "wind":   "anoisesrc=c=brown:r=44100:a=0.6,lowpass=f=600,highpass=f=60,tremolo=f=0.15:d=0.7",
    "desert": "anoisesrc=c=pink:r=44100:a=0.45,bandpass=f=900:width_type=h:w=900,tremolo=f=0.22:d=0.8",
    "storm":  "anoisesrc=c=brown:r=44100:a=0.9,lowpass=f=900,tremolo=f=0.35:d=0.9",
    "rain":   "anoisesrc=c=pink:r=44100:a=0.5,highpass=f=900,lowpass=f=9000",
    "sea":    "anoisesrc=c=brown:r=44100:a=0.8,lowpass=f=500,tremolo=f=0.1:d=0.95",
    "river":  "anoisesrc=c=pink:r=44100:a=0.35,bandpass=f=1500:width_type=h:w=1800,tremolo=f=1.5:d=0.25",
    "fire":   "anoisesrc=c=pink:r=44100:a=0.4,bandpass=f=1800:width_type=h:w=1500,tremolo=f=9:d=0.6,lowpass=f=5000",
    "cave":   "anoisesrc=c=brown:r=44100:a=0.5,lowpass=f=250,aecho=0.8:0.7:400|900:0.35|0.2",
    "night":  "anoisesrc=c=pink:r=44100:a=0.12,highpass=f=3500,tremolo=f=6:d=0.5",
    "city":   "anoisesrc=c=brown:r=44100:a=0.4,bandpass=f=400:width_type=h:w=500",
    "birds":  "anoisesrc=c=white:r=44100:a=0.06,highpass=f=4000,tremolo=f=11:d=0.9",
}
AMB_WORDS = [("storm", "storm toofan thunder lightning flood sailaab"), ("rain", "rain barish"),
             ("sea", "sea ocean samundar waves kashti ship boat whale machhli"), ("river", "river darya nile nehar stream"),
             ("fire", "fire aag flame torch furnace"), ("cave", "cave caves ghaar tunnel"), ("night", "night raat stars moon"),
             ("desert", "desert registan sand dunes"), ("city", "city market bazaar palace crowd shehar"),
             ("birds", "garden baagh birds parinde forest"), ("wind", "")]


def ambience_for(s, mode):
    if mode != "auto":
        return None if mode == "none" else mode
    k = str(s.get("ambience") or "").strip().lower()
    if k in AMB or k == "none":
        return None if k == "none" else k
    t = (str(s.get("image_prompt", "")) + " " + str(s.get("narration_roman", ""))).lower()
    for name, words in AMB_WORDS:
        if any(re.search(r"\b" + w + r"\b", t) for w in words.split()):
            return name
    return "wind"


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit("ffmpeg masla:\n" + " ".join(map(str, cmd))[:600] + "\n" + p.stderr[-1500:])
    return p.stdout


def dur(f):
    return float(json.loads(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(f)]))["format"]["duration"])


_LAST = [0.0]


def get_image(scene, style, out, w, h, key, model):
    """Pollinations: bina key 1 tasveer har 45 s (network par). Key ho to tez."""
    import urllib.error
    prompt = f"{scene.get('image_prompt','')}, {style}, {STYLE_SAFE}"[:1500]
    q = urllib.parse.urlencode({"width": w, "height": h, "seed": 1000 + scene["n"], "nologo": "true", "model": model})
    if key:
        url = f"https://gen.pollinations.ai/image/{urllib.parse.quote(prompt)}?{q}"
        headers = {"Authorization": "Bearer " + key}
    else:
        url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?{q}"
        headers = {}
    headers["User-Agent"] = "faheem-video-studio"
    for attempt in range(12):
        if not key:  # free hadd: pichli request se 47 s ka faasla
            gap = 47 - (time.time() - _LAST[0])
            if gap > 0:
                print(f"   free hadd: {int(gap)} s intezar...")
                time.sleep(gap)
        _LAST[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=180) as r:
                data = r.read()
            if len(data) > 5000:
                out.write_bytes(data)
                return True
            wait = 15
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", "ignore")
            except Exception:
                pass
            m = re.search(r"Retry after (\d+)", body)
            if e.code == 402 and m:
                wait = int(m.group(1)) + 3
                print(f"   tasveer {scene['n']}: free hadd, {wait} s baad dobara")
            elif e.code in (401, 403) and key:
                print("   Pollinations key ghalat/khatam. Bina key free mode par.")
                return get_image(scene, style, out, w, h, "", model)
            else:
                wait = min(30 * (attempt + 1), 180)
                print(f"   tasveer {scene['n']}: HTTP {e.code} (server masroof), {wait} s baad dobara")
        except Exception as e:
            wait = min(30 * (attempt + 1), 180)
            print(f"   tasveer {scene['n']}: {e}; {wait} s baad dobara")
        time.sleep(wait)
        _LAST[0] = 0 if wait >= 47 else _LAST[0]
    return False


async def tts(text, voice, rate, out):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=rate).save(str(out))


def kenburns(img, seconds, motion, out, w, h, fps):
    frames = max(int(seconds * fps), fps)
    z = "min(zoom+0.0009,1.25)" if motion != "zoom-out" else "if(eq(on,1),1.25,max(zoom-0.0009,1.0))"
    x, y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if motion == "pan-left":
        z, x = "1.18", f"(iw-iw/zoom)*(1-on/{frames})"
    elif motion == "pan-right":
        z, x = "1.18", f"(iw-iw/zoom)*on/{frames}"
    vf = (f"scale={int(w)*2}:{int(h)*2}:force_original_aspect_ratio=increase,crop={int(w)*2}:{int(h)*2},"
          f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={w}x{h}:fps={fps},"
          f"vignette=PI/5,fade=t=in:st=0:d=0.4,fade=t=out:st={max(seconds-0.4,0):.2f}:d=0.4,format=yuv420p")
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(img), "-vf", vf, "-t", f"{seconds:.2f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", str(out)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--out", default=None)
    ap.add_argument("--voice", default="ur-PK-AsadNeural")
    ap.add_argument("--rate", default="-5%")
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--ambience", default="auto", choices=["auto", "none"] + list(AMB))
    ap.add_argument("--ambience-volume", type=float, default=0.10)
    ap.add_argument("--music", default=None)
    ap.add_argument("--music-volume", type=float, default=0.10)
    ap.add_argument("--pol-key", default=os.environ.get("POLLINATIONS_KEY", ""))
    ap.add_argument("--model", default="flux")
    ap.add_argument("--only", choices=["images", "voice", "video"], default=None)
    a = ap.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg nahi mila. Install: winget install ffmpeg (phir naya CMD kholein)")
    if a.project.lower() == "latest":
        dl = Path.home() / "Downloads"
        cands = sorted(dl.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        pj = next((p for p in cands if '"scenes"' in p.read_text(encoding="utf-8", errors="ignore")[:200000]), None)
        if not pj:
            sys.exit("Downloads mein project.json nahi mili. Dashboard par 'Video banao' dabayein.")
        print("Project:", pj)
    else:
        pj = Path(a.project)
    P = json.loads(pj.read_text(encoding="utf-8"))
    scenes = P.get("scenes") or []
    if not scenes:
        sys.exit("project.json mein scenes nahi. Dashboard par pehle 'Script + scenes banao' chalayein.")
    root = pj.with_suffix("")
    root.mkdir(exist_ok=True)
    (root / "images").mkdir(exist_ok=True)
    (root / "voice").mkdir(exist_ok=True)
    (root / "parts").mkdir(exist_ok=True)
    w, h = a.size.split("x")
    style = P.get("style", "epic cinematic film still, 16:9")
    print(f"{P.get('title','Episode')}: {len(scenes)} scenes -> {root}")

    def find(folder, n, exts):
        for e in exts:
            f = root / folder / f"{n:03d}{e}"
            if f.exists() and f.stat().st_size > 1000:
                return f
        return None

    if a.only in (None, "images"):
        for s in scenes:
            if find("images", s["n"], (".jpg", ".png", ".webp")):
                continue
            print(f"[tasveer] {s['n']}/{len(scenes)}")
            if not get_image(s, style, root / "images" / f"{s['n']:03d}.jpg", w, h, a.pol_key, a.model):
                print(f"   {s['n']} nahi bani, baad mein dobara chalayein ya khud images/{s['n']:03d}.jpg rakhein.")

    if a.only in (None, "voice"):
        try:
            import edge_tts  # noqa
        except ImportError:
            sys.exit("Awaaz ke liye: pip install edge-tts")
        for s in scenes:
            if find("voice", s["n"], (".mp3", ".wav", ".m4a")):
                continue
            text = (s.get("narration_urdu") or s.get("narration_roman") or "").strip()
            if not text:
                continue
            print(f"[awaaz] {s['n']}/{len(scenes)}")
            for t in range(3):
                try:
                    asyncio.run(tts(text, a.voice, a.rate, root / "voice" / f"{s['n']:03d}.mp3"))
                    break
                except Exception as e:
                    print("   ", e); time.sleep(5)

    if a.only in (None, "video"):
        lst = []
        for s in scenes:
            n = s["n"]
            img = find("images", n, (".jpg", ".png", ".webp"))
            if not img:
                print(f"[video] scene {n}: tasveer nahi, chhor diya"); continue
            v = find("voice", n, (".mp3", ".wav", ".m4a"))
            secs = (dur(v) + 0.35) if v else 4.0
            part = root / "parts" / f"{n:03d}.mp4"
            if not part.exists():
                print(f"[video] {n}/{len(scenes)} ({secs:.1f}s)")
                motion = s.get("motion") or random.choice(["zoom-in", "zoom-out", "pan-left", "pan-right"])
                silent = root / "parts" / f"{n:03d}_v.mp4"
                kenburns(img, secs, motion, silent, w, h, a.fps)
                amb = ambience_for(s, a.ambience)
                voice_in = ["-i", str(v)] if v else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
                if amb:
                    fo = max(secs - 0.6, 0)
                    fc = (f"[1:a]aresample=44100,aformat=channel_layouts=stereo,apad[vo];"
                          f"{AMB[amb]},aformat=channel_layouts=stereo,volume={a.ambience_volume},"
                          f"afade=t=in:d=0.6,afade=t=out:st={fo:.2f}:d=0.6[am];"
                          f"[vo][am]amix=inputs=2:duration=shortest:normalize=0[a]")
                    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), *voice_in, "-filter_complex", fc,
                         "-map", "0:v", "-map", "[a]", "-t", f"{secs:.2f}", "-c:v", "copy", "-c:a", "aac",
                         "-ar", "44100", "-ac", "2", str(part)])
                else:
                    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), *voice_in, "-af", "apad",
                         "-t", f"{secs:.2f}", "-c:v", "copy", "-c:a", "aac", "-ar", "44100", "-ac", "2", str(part)])
                silent.unlink(missing_ok=True)
            lst.append(part)
        if not lst:
            sys.exit("Koi scene video nahi bana.")
        listf = root / "parts" / "list.txt"
        listf.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in lst), encoding="utf-8")
        joined = root / "joined.mp4"
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listf), "-c", "copy", str(joined)])
        out = Path(a.out) if a.out else root.with_name(root.name + ".mp4")
        music = Path(a.music) if a.music else next(iter(root.glob("music.*")), None)
        if music and music.exists():
            print("[music] background music mila rahi hai")
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(joined), "-stream_loop", "-1", "-i", str(music),
                 "-filter_complex", f"[1:a]volume={a.music_volume}[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
                 "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", str(out)])
        else:
            shutil.copy(joined, out)
        print(f"\nTayyar: {out}  ({dur(out)/60:.1f} minute)")


if __name__ == "__main__":
    main()
