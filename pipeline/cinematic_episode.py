#!/usr/bin/env python3
# FVS-CINEMATIC-PIPELINE  (yeh line cinematic.bat ki update jaanch ke liye zaroori hai, mat hatayein)
"""
Faheem Video Studio — Cinematic Islamic History episode (bilkul free).

Dashboard ke "Cinematic Islamic" page se project.json download karein, phir:

  pip install edge-tts pillow
  winget install ffmpeg
  python pipeline/cinematic_episode.py project.json
  python pipeline/cinematic_episode.py latest      (Downloads ki sab se nayi cinematic project.json)
  python pipeline/cinematic_episode.py all         (Auto-Pilot: har baqi project ki video, ek ke baad ek)
  ya Windows par cinematic.bat double-click

Yeh khud karta hai (har qadam resume hota hai, ruk jaye to dobara chalayein):
  1. images/001.jpg ...   Pollinations free engine se tasveerein (bina key 1 tasveer har ~47 s; free key se tez)
                          Apni behtar tasveerein (Leonardo / Flow) isi naam se rakh dein to woh istemal hongi.
  2. voice/001.mp3 ...    Microsoft Edge ki free Urdu awaaz (ur-PK-AsadNeural mard, ur-PK-UzmaNeural aurat)
                          Speechma ki MP3 isi naam se rakh dein to woh istemal hogi.
  3. clips/001.mp4 ...    (ikhtiyari) asli video clip (WanGP / Flow). Ho to tasveer ki jagah yeh lagega,
                          awaaz ki lambai jitna kaat kar ya dohra kar.
  4. Video: har scene par smooth (eased) zoom/pan, scenes ke darmiyan naram crossfade, cinematic rang,
     halka film grain, vignette, ur-ti dhool aur halki roshni, title card (Nastaliq), har hisse ka
     chapter card, aakhir mein "Like, Share, Subscribe" card.
  5. Awaaz: sirf scene ke mutabiq qudrati awaaz (hawa, registan, barish, samundar, aag, ghaar, raat...).
     ffmpeg khud banata hai. BACKGROUND MUSIC BILKUL NAHI. Aakhir mein awaaz -14 LUFS (YouTube level).
  6. <naam>.mp4 (1920x1080, 30 fps) + <naam>-chapters.txt (YouTube chapters + hawale)
     + <naam>.srt (Urdu subtitle file, sirf upload ke liye) + <naam>-thumbnail.jpg

Options (sab ke default achhe hain, kuch likhne ki zaroorat nahi):
  --voice ur-PK-UzmaNeural   --rate -5%   --size 1280x720 (tez render)   --only images|voice|video
  --ambience auto|none|wind|desert|storm|rain|sea|river|fire|cave|night|city|birds   --ambience-volume 0.10
  --transition fade|dissolve|smoothleft|smoothright|circleopen|fadeblack|mix|none   --transition-duration 0.6
  --grade cinematic|none   --grain 6 (0 = band)   --no-vignette   --letterbox (2.39:1 patti)   --no-dust
  --voice-style documentary|soft|plain  (default documentary: bhaari garam awaaz, thehrao)
  --no-intro   --no-chapters   --no-outro   --channel "Channel ka naam"   --no-thumbnail   --no-loudnorm
  --subtitles  (Urdu subtitle video par jalana; DEFAULT BAND, channel ka usool: screen par likhai nahi)
  --kb fast    (purane kamzor laptop ke liye halka zoom)
  --pol-key sk_... (ya POLLINATIONS_KEY env)   --model flux

Zaroorat: Python 3.9+, ffmpeg, edge-tts (pip). Internet sirf tasveer/awaaz/font ke liye.
"""
import argparse, asyncio, hashlib, json, math, os, random, re, shutil, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path

VERSION = "2.0 (2026-12-31)"

STYLE_SAFE = ("SAFETY RULE: never show the face or body of any Prophet, Companion or holy figure, only distant "
              "silhouettes in light, never depict Allah, modest clothing, no text, no letters, no logo, no watermark")

FONT_URL = "https://github.com/google/fonts/raw/main/ofl/notonastaliqurdu/NotoNastaliqUrdu%5Bwght%5D.ttf"
FONT_NAME = "Noto Nastaliq Urdu"
FONT_FILE = "NotoNastaliqUrdu.ttf"

# Qudrati awaazein: ffmpeg ke noise generator se, koi download/licence nahi, KOI MUSIC NAHI
AMB = {
    "wind":   "anoisesrc=c=brown:r=48000:a=0.6,lowpass=f=600,highpass=f=60,tremolo=f=0.15:d=0.7",
    "desert": "anoisesrc=c=pink:r=48000:a=0.45,bandpass=f=900:width_type=h:w=900,tremolo=f=0.22:d=0.8",
    "storm":  "anoisesrc=c=brown:r=48000:a=0.9,lowpass=f=900,tremolo=f=0.35:d=0.9",
    "rain":   "anoisesrc=c=pink:r=48000:a=0.5,highpass=f=900,lowpass=f=9000",
    "sea":    "anoisesrc=c=brown:r=48000:a=0.8,lowpass=f=500,tremolo=f=0.1:d=0.95",
    "river":  "anoisesrc=c=pink:r=48000:a=0.35,bandpass=f=1500:width_type=h:w=1800,tremolo=f=1.5:d=0.25",
    "fire":   "anoisesrc=c=pink:r=48000:a=0.4,bandpass=f=1800:width_type=h:w=1500,tremolo=f=9:d=0.6,lowpass=f=5000",
    "cave":   "anoisesrc=c=brown:r=48000:a=0.5,lowpass=f=250,aecho=0.8:0.7:400|900:0.35|0.2",
    "night":  "anoisesrc=c=pink:r=48000:a=0.12,highpass=f=3500,tremolo=f=6:d=0.5",
    "city":   "anoisesrc=c=brown:r=48000:a=0.4,bandpass=f=400:width_type=h:w=500",
    "birds":  "anoisesrc=c=white:r=48000:a=0.06,highpass=f=4000,tremolo=f=11:d=0.9",
    # jang/lashkar: door ki garaj aur ghode/qadmon ki dhamak (music nahi, sirf shor)
    "battle": "anoisesrc=c=brown:r=48000:a=0.9,lowpass=f=180,tremolo=f=2.2:d=0.55,volume=1.4",
    "march":  "anoisesrc=c=brown:r=48000:a=0.7,lowpass=f=140,tremolo=f=1.6:d=0.85",
    "crowd":  "anoisesrc=c=pink:r=48000:a=0.35,bandpass=f=700:width_type=h:w=900,tremolo=f=3:d=0.3",
    "map":    "anoisesrc=c=brown:r=48000:a=0.25,lowpass=f=300,tremolo=f=0.08:d=0.6",
}
AMB_WORDS = [("battle", "battle jang lashkar army armies siege muhasira cavalry ghuraswar fauj"), ("march", "march marching soldiers sipahi qafila caravan"),
             ("map", "map naqsha naqshe route empire saltanat"), ("crowd", "crowd hujoom darbar court"),
             ("storm", "storm toofan thunder lightning flood sailaab"), ("rain", "rain barish"),
             ("sea", "sea ocean samundar waves kashti ship boat whale machhli"), ("river", "river darya nile nehar stream"),
             ("fire", "fire aag flame torch furnace"), ("cave", "cave caves ghaar tunnel"), ("night", "night raat stars moon"),
             ("desert", "desert registan sand dunes"), ("city", "city market bazaar palace crowd shehar"),
             ("birds", "garden baagh birds parinde forest"), ("wind", "")]
MOTIONS = ["zoom-in", "zoom-out", "pan-left", "pan-right"]
SOFT_TRANSITIONS = ["fade", "dissolve", "smoothleft", "fade", "smoothright", "circleopen"]
URDU_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def ambience_for(s, mode):
    """Scene ki qudrati awaaz(ein). Pehle scene["ambience"] (jaise "night" ya "night+wind"), warna lafzon se andaza."""
    if mode != "auto":
        return [] if mode == "none" else [mode]
    raw = str(s.get("ambience") or "").strip().lower()
    if raw:
        if raw == "none":
            return []
        keys = [k for k in re.split(r"[+,/&|\s]+", raw) if k in AMB]
        if keys:
            return list(dict.fromkeys(keys))[:2]
    t = (str(s.get("image_prompt", "")) + " " + str(s.get("narration_roman", ""))).lower()
    for name, words in AMB_WORDS:
        if any(re.search(r"\b" + w + r"\b", t) for w in words.split()):
            return [name]
    return ["wind"]


CWD = [None]


def run(cmd, check=True):
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, cwd=CWD[0], encoding="utf-8", errors="replace")
    if check and p.returncode != 0:
        sys.exit("ffmpeg masla:\n" + " ".join(map(str, cmd))[:1500] + "\n" + p.stderr[-2500:])
    return p


def dur(f):
    p = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(f)])
    return float(json.loads(p.stdout)["format"]["duration"])


def has_audio(f):
    p = run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(f)], check=False)
    return bool(p.stdout.strip())


def ass_escape(t):
    return str(t or "").replace("\\", " ").replace("{", "(").replace("}", ")").replace("\r", "").replace("\n", "\\N").strip()


def ass_time(sec):
    sec = max(0.0, sec)
    h = int(sec // 3600); m = int(sec % 3600 // 60); s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def srt_time(sec):
    ms = int(round(max(0.0, sec) * 1000))
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"


def hms(sec):
    sec = int(sec)
    return f"{sec//3600}:{sec//60%60:02d}:{sec%60:02d}" if sec >= 3600 else f"{sec//60:02d}:{sec%60:02d}"


# ---------------------------------------------------------------- tasveer (Pollinations)
_LAST = [0.0]


def image_prompt_text(scene, style, limit=1500):
    """Safety rule HAMESHA pehle aur poora; style sirf ek dafa; kaata sirf scene ka text jata hai."""
    ip = re.sub(r"\s+", " ", str(scene.get("image_prompt", ""))).strip()
    style = re.sub(r"\s+", " ", str(style or "")).strip()
    # style pehle se prompt mein ho (dashboard yahi kehta hai) to dobara na jorein
    if style and style[:40].lower() in ip.lower():
        style = ""
    head = STYLE_SAFE + ". "
    tail = (", " + style) if style else ""
    room = max(200, limit - len(head) - len(tail))
    if len(ip) > room:
        ip = ip[:room].rsplit(" ", 1)[0]
    out = head + ip + tail
    if len(out) > limit:  # style bohat lamba ho to style kaatein, safety kabhi nahi
        out = out[:limit].rsplit(" ", 1)[0]
    return out


def get_image(scene, style, out, w, h, key, model):
    """Pollinations: bina key 1 tasveer har 47 s (network par). Key ho to tez."""
    import urllib.error
    prompt = image_prompt_text(scene, style)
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
                ctype = r.headers.get("Content-Type", "")
                data = r.read()
            if len(data) > 5000 and ctype.startswith("image/"):
                tmp = out.with_suffix(".part")
                tmp.write_bytes(data)
                os.replace(tmp, out)
                return True
            wait = 15
            print(f"   tasveer {scene['n']}: jawab tasveer nahi tha ({ctype or 'na-maloom'}), {wait} s baad dobara")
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


VOICE_FX = {
    # documentary: thori bhaari, garam, saaf, halki goonj + har scene ke baad saans jitna thehrao (apni awaaz, kisi ki nakal nahi)
    "documentary": "asetrate=24000*0.955,aresample=24000,atempo=1/0.955,highpass=f=70,equalizer=f=140:t=q:w=1:g=3,"
                   "equalizer=f=3200:t=q:w=1.4:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=150:makeup=2,"
                   "aecho=0.8:0.5:35:0.10,apad=pad_dur=0.35",
    # soft: narm aur qareeb, kam goonj
    "soft": "asetrate=24000*0.975,aresample=24000,atempo=1/0.975,highpass=f=70,equalizer=f=200:t=q:w=1:g=2,"
            "lowpass=f=9000,acompressor=threshold=-22dB:ratio=2.5:attack=10:release=200:makeup=2,apad=pad_dur=0.45",
    "plain": "",
}
VOICE_STYLE = ["documentary"]


async def tts(text, voice, rate, out):
    import edge_tts
    tmp = out.with_suffix(".part.mp3")
    await edge_tts.Communicate(text, voice, rate=rate).save(str(tmp))
    fx = VOICE_FX.get(VOICE_STYLE[0], "")
    if fx and shutil.which("ffmpeg"):
        tmp2 = out.with_suffix(".fx.mp3")
        r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-af", fx, "-ar", "24000",
                            "-c:a", "libmp3lame", "-b:a", "128k", str(tmp2)], capture_output=True)
        if r.returncode == 0 and tmp2.exists() and tmp2.stat().st_size > 1000:
            os.replace(tmp2, out); tmp.unlink(missing_ok=True); return
    os.replace(tmp, out)


# ---------------------------------------------------------------- font
def ensure_font(root):
    """Noto Nastaliq Urdu (OFL) ek dafa project folder ke fonts/ mein."""
    fdir = root / "fonts"
    fdir.mkdir(exist_ok=True)
    f = fdir / FONT_FILE
    if f.exists() and f.stat().st_size > 100000:
        return True
    near = Path(__file__).resolve().parent / "fonts" / FONT_FILE
    if near.exists() and near.stat().st_size > 100000:
        shutil.copy(near, f)
        return True
    print("[font] Noto Nastaliq Urdu download ho raha hai (sirf pehli dafa)...")
    try:
        req = urllib.request.Request(FONT_URL, headers={"User-Agent": "faheem-video-studio"})
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
        if len(data) > 100000 and data[:4] in (b"\x00\x01\x00\x00", b"true", b"OTTO"):
            tmp = f.with_suffix(".part")
            tmp.write_bytes(data)
            os.replace(tmp, f)
            return True
        print("   font file sahi nahi lagi, chhor di.")
    except Exception as e:
        print(f"   font download nahi hua ({e}). Urdu likhai system font mein aayegi.")
    return False


# ---------------------------------------------------------------- video look
class Look:
    def __init__(self, a, W, H):
        self.a, self.W, self.H, self.fps = a, W, H, a.fps
        self.bar = int(round((H - W / 2.39) / 2 / 2)) * 2 if a.letterbox else 0

    def finish(self, seed, n0, count):
        """Rang, vignette, dhool, roshni, grain, letterbox. (n0 = pehla frame, seed = scene)"""
        a, W, H, fps = self.a, self.W, self.H, self.fps
        f = []
        if a.grade == "cinematic":
            # naram teal-orange: saaye halke neele/sabz, roshni sunehri; halka S-curve; rang thore kam
            f.append("eq=saturation=0.9:contrast=1.04")
            f.append("curves=r='0/0 0.25/0.23 0.5/0.52 0.8/0.84 1/1':g='0/0 0.5/0.5 1/0.98':"
                     "b='0/0.03 0.3/0.3 0.5/0.47 1/0.92'")
        if a.vignette:
            f.append("vignette=angle=PI/5:eval=init")
        chain = ",".join(f) if f else "null"
        extra, labels = [], []
        if a.dust:
            # ur-ti dhool ke zarre: noise se, har frame naye, bohat halke
            extra.append(f"color=c=black:s={W//2}x{H//2}:r={fps}:d={count/fps+1:.3f},"
                         f"noise=alls=100:allf=t+u:all_seed={seed},format=gray,lut=y='if(gt(val,247),255,0)',"
                         f"gblur=sigma=1.1,scale={W}:{H},format=gray[dm{seed}]")
            extra.append(f"color=c=0xfff0d8:s={W}x{H}:r={fps}:d={count/fps+1:.3f},format=yuva420p[dc{seed}]")
            extra.append(f"[dc{seed}][dm{seed}]alphamerge,colorchannelmixer=aa=0.45[dust{seed}]")
            labels.append(f"dust{seed}")
            # halki garam roshni jo dheere ghoomti hai
            extra.append(f"gradients=s={max(W//4,64)}x{max(H//4,36)}:c0=0xffc47a2a:c1=0x00000000:n=2:type=radial:"
                         f"speed=0.003:seed={seed}:r={fps}:d={count/fps+1:.3f},scale={W}:{H},format=yuva420p[lt{seed}]")
            labels.append(f"lt{seed}")
        post = []
        if a.grain > 0:
            post.append(f"noise=alls={a.grain}:allf=t:all_seed={seed + 7}")
        if self.bar:
            post.append(f"drawbox=x=0:y=0:w=iw:h={self.bar}:color=black:t=fill,drawbox=x=0:y=ih-{self.bar}:w=iw:h={self.bar}:color=black:t=fill")
        post.append(f"format=yuv420p,setsar=1,fps={fps},settb=AVTB")
        return chain, extra, labels, ",".join(post)


def ease(expr):
    return f"((1-cos(PI*{expr}))/2)"


def motion_filter(kind, W, H, N, n0, fps):
    """Smooth Ken Burns: bari (2x+) tasveer se eased zoom/pan, koi integer jhatka nahi."""
    p = f"min(max((n+{n0})/{max(N-1,1)},0),1)"
    e = ease(p)
    if kind in ("zoom-in", "zoom-out", "card"):
        z0, z1 = (1.02, 1.20) if kind == "zoom-in" else (1.20, 1.02) if kind == "zoom-out" else (1.0, 1.07)
        z = f"({z0}+({z1 - z0})*{e})"
        return (f"scale=w='2*trunc({W}*{z}/2)':h='2*trunc({H}*{z}/2)':eval=frame:flags=bicubic,"
                f"crop={W}:{H}:x='(iw-ow)/2':y='(ih-oh)/2'")
    # pan: 2x tasveer mein khidki chalti hai, phir area-scale se aadha (sub-pixel narmi)
    x = f"(iw-ow)*{e}" if kind == "pan-right" else f"(iw-ow)*(1-{e})"
    return f"crop={2*W}:{2*H}:x='{x}':y='(ih-oh)/2',scale={W}:{H}:flags=area"


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Faheem Video Studio cinematic pipeline " + VERSION)
    ap.add_argument("project")
    ap.add_argument("--out", default=None)
    ap.add_argument("--voice", default=None, help="default: project.json ka 'voice' ya ur-PK-AsadNeural")
    ap.add_argument("--rate", default="-8%")
    ap.add_argument("--voice-style", default="documentary", choices=list(VOICE_FX),
                    help="documentary (bhaari, garam, halki goonj), soft (narm), plain (asal)")
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--ambience", default="auto", choices=["auto", "none"] + list(AMB))
    ap.add_argument("--ambience-volume", type=float, default=0.10)
    ap.add_argument("--opt-in-background-music", default=None, metavar="FILE",
                    help="sirf agar aap khud jaan boojh kar music chahte hain (default: kabhi music nahi)")
    ap.add_argument("--music-volume", type=float, default=0.08)
    ap.add_argument("--pol-key", default=os.environ.get("POLLINATIONS_KEY", ""))
    ap.add_argument("--model", default="flux")
    ap.add_argument("--only", choices=["images", "voice", "video"], default=None)
    ap.add_argument("--transition", default="fade",
                    choices=["fade", "dissolve", "smoothleft", "smoothright", "circleopen", "fadeblack", "mix", "none"])
    ap.add_argument("--transition-duration", type=float, default=0.6)
    ap.add_argument("--grade", default="cinematic", choices=["cinematic", "none"])
    ap.add_argument("--grain", type=float, default=6)
    ap.add_argument("--no-vignette", dest="vignette", action="store_false")
    ap.add_argument("--letterbox", action="store_true")
    ap.add_argument("--no-dust", dest="dust", action="store_false")
    ap.add_argument("--no-map-anim", dest="map_anim", action="store_false", help="naqshe wale scenes ki animation band")
    ap.add_argument("--no-intro", dest="intro", action="store_false")
    ap.add_argument("--no-chapters", dest="chapters", action="store_false")
    ap.add_argument("--no-outro", dest="outro", action="store_false")
    ap.add_argument("--channel", default=None)
    ap.add_argument("--no-thumbnail", dest="thumbnail", action="store_false")
    ap.add_argument("--no-loudnorm", dest="loudnorm", action="store_false")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--subtitles", action="store_true", help="Urdu subtitle video par jalayein (default band)")
    ap.add_argument("--kb", default="smooth", choices=["smooth", "fast"])
    ap.add_argument("--crf", type=int, default=19)
    ap.add_argument("--preset", default="veryfast")
    ap.add_argument("--version", action="version", version=VERSION)
    a = ap.parse_args()
    VOICE_STYLE[0] = a.voice_style

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg nahi mila. Install: winget install ffmpeg (phir naya CMD kholein)")
    if a.project.lower() == "all":  # Auto-Pilot: Downloads ki har cinematic project jis ki video abhi nahi bani
        rest = [x for x in sys.argv[1:] if x.lower() != "all"]
        todo = find_all_pending()
        if not todo:
            print("Koi nayi cinematic project.json baqi nahi: sab ki video ban chuki hai.")
            return
        print(f"Auto-Pilot: {len(todo)} episodes ki video banegi.")
        for i, pj in enumerate(todo, 1):
            print(f"\n===== {i}/{len(todo)}: {pj.name} =====")
            subprocess.run([sys.executable, str(Path(__file__).resolve()), str(pj), *rest])
        return
    if a.project.lower() == "latest":
        pj = find_latest()
        print("Project:", pj)
    else:
        pj = Path(a.project)
    P = json.loads(pj.read_text(encoding="utf-8"))
    scenes = [s for s in (P.get("scenes") or []) if isinstance(s, dict)]
    if not scenes:
        sys.exit("project.json mein scenes nahi. Dashboard par pehle 'Script + scenes banao' chalayein.")
    for i, s in enumerate(scenes, 1):  # n hamesha 1,2,3... (dohre / ghayab number theek)
        s["n"] = i
    root = pj.resolve().with_suffix("")
    for d in ("images", "voice", "parts", "clips", "fx", "audio"):
        (root / d).mkdir(parents=True, exist_ok=True)
    W, H = [int(x) for x in a.size.lower().split("x")]
    style = P.get("style", "epic cinematic film still, 16:9")
    voice_name = a.voice or P.get("voice") or "ur-PK-AsadNeural"
    print(f"Faheem cinematic pipeline {VERSION}")
    print(f"{P.get('title','Episode')}: {len(scenes)} scenes -> {root}")

    def find(folder, n, exts):
        for e in exts:
            f = root / folder / f"{n:03d}{e}"
            if f.exists() and f.stat().st_size > 1000:
                return f
        return None

    if a.only in (None, "images"):
        for s in scenes:
            if find("images", s["n"], (".jpg", ".png", ".webp")) or find("clips", s["n"], (".mp4", ".mov", ".webm")):
                continue
            print(f"[tasveer] {s['n']}/{len(scenes)}")
            if not get_image(s, style, root / "images" / f"{s['n']:03d}.jpg", W, H, a.pol_key, a.model):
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
                    asyncio.run(tts(text, voice_name, a.rate, root / "voice" / f"{s['n']:03d}.mp3"))
                    break
                except Exception as e:
                    print("   ", e); time.sleep(5)

    if a.only in (None, "video"):
        if a.map_anim:
            make_map_clips(a, scenes, root, W, H, find)
        render_video(a, P, scenes, root, W, H, find)


def is_map_scene(s):
    if str(s.get("type", "")).lower() == "map" or "map" in str(s.get("ambience", "")).lower():
        return True
    return bool(re.search(r"\b(map|naqsha|naqshe)\b", str(s.get("image_prompt", "")).lower()))


def make_map_clips(a, scenes, root, W, H, find):
    """Naqshe wale scene ko chalti animation banao: sunehri raasta aahista khinchta hai, teer aage barhta hai,
    manzil par roshni ki lehar, aur halka zoom. Sirf Pillow + ffmpeg (free). clips/NNN.mp4 ban jata hai."""
    todo = [s for s in scenes if is_map_scene(s) and find("images", s["n"], (".jpg", ".png", ".webp", ".jpeg"))
            and not find("clips", s["n"], (".mp4", ".mov", ".webm", ".mkv"))]
    if not todo:
        return
    try:
        from PIL import Image, ImageDraw, ImageFilter
    except ImportError:
        print("[map] naqsha animation ke liye: pip install pillow  (abhi saada tasveer chalegi)")
        return
    fps = a.fps
    for s in todo:
        n = s["n"]
        img = find("images", n, (".jpg", ".png", ".webp", ".jpeg"))
        v = find("voice", n, (".mp3", ".wav", ".m4a"))
        D = max(4.0, (dur(v) + 0.4) if v else 6.0)
        N = int(D * fps)
        rnd = random.Random(n * 7919)
        base = Image.open(img).convert("RGB")
        bw, bh = int(W * 1.08), int(H * 1.08)
        base = base.resize((bw, bh), Image.LANCZOS)
        y0 = rnd.uniform(0.35, 0.7)
        A = (bw * rnd.uniform(0.15, 0.3), bh * y0)
        B = (bw * rnd.uniform(0.68, 0.85), bh * min(0.8, max(0.25, y0 + rnd.uniform(-0.3, 0.3))))
        C = ((A[0] + B[0]) / 2, min(A[1], B[1]) - bh * rnd.uniform(0.12, 0.25))
        pts = []
        for i in range(201):
            t = i / 200
            pts.append(((1-t)**2*A[0] + 2*(1-t)*t*C[0] + t*t*B[0], (1-t)**2*A[1] + 2*(1-t)*t*C[1] + t*t*B[1]))
        out = root / "clips" / f"{n:03d}.mp4"
        tmp = out.with_suffix(".part.mp4")
        print(f"[map] scene {n}: naqsha animation ({D:.1f}s)")
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                              "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
        gold, light = (255, 196, 64), (255, 240, 190)
        try:
            for f in range(N):
                t = f / max(1, N - 1)
                prog = min(1.0, max(0.0, (t - 0.08) / 0.62))
                prog = 1 - (1 - prog) ** 2
                k = max(2, int(prog * 200))
                frame = base.copy()
                glow = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
                g = ImageDraw.Draw(glow)
                seg = pts[:k]
                if len(seg) > 1:
                    g.line(seg, fill=gold + (150,), width=22, joint="curve")
                glow = glow.filter(ImageFilter.GaussianBlur(10))
                frame.paste(glow, (0, 0), glow)
                d = ImageDraw.Draw(frame)
                if len(seg) > 1:
                    for j in range(0, len(seg) - 1, 2):  # dash wali line
                        if (j // 6) % 2 == 0:
                            d.line(seg[j:j + 3], fill=light, width=7)
                r0 = 14 + 5 * math.sin(f / fps * 5)
                d.ellipse([A[0]-r0, A[1]-r0, A[0]+r0, A[1]+r0], outline=light, width=5)
                x, y = seg[-1]
                x2, y2 = seg[-2] if len(seg) > 1 else A
                ang = math.atan2(y - y2, x - x2)
                L = 34
                tri = [(x + L*math.cos(ang), y + L*math.sin(ang)), (x + L*0.6*math.cos(ang+2.4), y + L*0.6*math.sin(ang+2.4)),
                       (x + L*0.6*math.cos(ang-2.4), y + L*0.6*math.sin(ang-2.4))]
                d.polygon(tri, fill=light)
                if prog >= 1.0:
                    w = ((t - 0.7) * 3) % 1
                    rr = 20 + 70 * w
                    d.ellipse([B[0]-rr, B[1]-rr, B[0]+rr, B[1]+rr], outline=gold, width=max(1, int(6 * (1 - w))))
                    d.ellipse([B[0]-12, B[1]-12, B[0]+12, B[1]+12], fill=light)
                z = 1.0 + 0.06 * t
                cw, ch = bw / z / 1.08, bh / z / 1.08
                cx, cy = bw / 2, bh / 2
                crop = frame.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((W, H), Image.BILINEAR)
                p.stdin.write(crop.tobytes())
            p.stdin.close(); p.wait()
            if p.returncode == 0 and tmp.exists():
                os.replace(tmp, out)
        except Exception as e:
            print("[map] masla:", e)
            try:
                p.kill()
            except Exception:
                pass


def find_all_pending():
    """Downloads ki saari cinematic project.json (purani pehle) jin ki .mp4 abhi nahi bani."""
    dl = Path.home() / "Downloads"
    out = []
    for p in sorted(dl.glob("*.json"), key=lambda p: p.stat().st_mtime)[-200:]:
        try:
            if p.stat().st_size > 50_000_000:
                continue
            j = json.loads(p.read_text(encoding="utf-8", errors="ignore"))
        except Exception:
            continue
        root = p.resolve().with_suffix("")
        if is_cinematic(j) and not root.with_name(root.name + ".mp4").exists():
            out.append(p)
    return out


def find_latest():
    """Downloads ki sab se nayi ASLI cinematic project.json (kids episode.json / nexus / library export nahi)."""
    dl = Path.home() / "Downloads"
    cands = sorted(dl.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    for p in cands[:200]:
        try:
            if p.stat().st_size > 50_000_000:
                continue
            j = json.loads(p.read_text(encoding="utf-8", errors="ignore"))
        except Exception:
            continue
        if is_cinematic(j):
            return p
    sys.exit("Downloads mein cinematic project.json nahi mili. Dashboard ke 'Cinematic Islamic' page par 'project.json' download karein.")


def is_cinematic(j):
    if not isinstance(j, dict):
        return False
    if j.get("type") == "fvs-cinematic":
        return True
    sc = j.get("scenes")
    # purani files (marker se pehle): parts + visual_bible + narration wale scenes
    return (isinstance(sc, list) and sc and isinstance(sc[0], dict) and "parts" in j and "visual_bible" in j
            and ("narration_urdu" in sc[0] or "narration_roman" in sc[0]) and "image_prompt" in sc[0])


def chapters_of(P, scenes):
    """Dashboard ke 'chapters' (naya) ya 'parts' (purana) se: [{n,name,name_urdu,first_scene,refs}]"""
    ch = P.get("chapters") or []
    parts = P.get("parts") or []
    out = []
    if ch:
        for c in ch:
            out.append({"n": int(c.get("n") or len(out) + 1), "name": c.get("name", ""), "name_urdu": c.get("name_urdu", ""),
                        "first_scene": c.get("first_scene"), "refs": c.get("refs") or []})
    else:
        for p in parts:
            out.append({"n": int(p.get("n") or len(out) + 1), "name": p.get("name", ""), "name_urdu": p.get("name_urdu", ""),
                        "first_scene": None, "refs": p.get("refs") or []})
    for c in out:  # pehla scene: scene["part"] se
        if not c["first_scene"]:
            hit = next((s["n"] for s in scenes if str(s.get("part")) == str(c["n"])), None)
            c["first_scene"] = hit
    return [c for c in out if c["first_scene"]]


def sig_of(obj):
    return hashlib.sha1(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()


def fstat(f):
    if not f:
        return None
    st = Path(f).stat()
    return [str(f), st.st_size, int(st.st_mtime)]


def render_video(a, P, scenes, root, W, H, find):
    global CWD
    CWD[0] = str(root)
    fps = a.fps
    T = 0.0 if a.transition == "none" else max(0.2, min(a.transition_duration, 1.5))
    NT = int(round(T * fps))
    look = Look(a, W, H)
    channel = a.channel or P.get("channel") or "Cinematic Islamic History"
    title = str(P.get("title") or "Episode")
    title_ur = str(P.get("title_urdu") or "")
    series = str(P.get("series") or "")
    chapters = chapters_of(P, scenes) if a.chapters else []
    ch_at = {c["first_scene"]: c for c in chapters}
    need_font = a.intro or a.outro or bool(chapters) or a.subtitles or a.thumbnail
    font_ok = ensure_font(root) if need_font else False

    # ---- har scene ka source (clip > tasveer)
    src = {}
    for s in scenes:
        n = s["n"]
        clip = find("clips", n, (".mp4", ".mov", ".webm", ".mkv"))
        img = find("images", n, (".jpg", ".png", ".webp", ".jpeg"))
        v = find("voice", n, (".mp3", ".wav", ".m4a"))
        if not clip and not img:
            print(f"[video] scene {n}: tasveer/clip nahi, chhor diya")
            continue
        src[n] = {"clip": clip, "img": img, "voice": v, "vdur": dur(v) if v else 0.0}
    if not src:
        sys.exit("Koi scene video nahi bana (images/ ya clips/ khaali).")
    first_n, last_n = min(src), max(src)

    def prep(n, blur=False):
        """Tasveer ko ek dafa 2x (aur thora bara) bana kar rakh lo; card ke liye dhundla."""
        s = src.get(n) or {}
        img = s.get("img")
        if not img and s.get("clip"):
            img = root / "fx" / f"{n:03d}_frame.png"
            if not img.exists():
                run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.5", "-i", s["clip"], "-frames:v", "1", img.relative_to(root)])
                if not img.exists():
                    run(["ffmpeg", "-y", "-loglevel", "error", "-i", s["clip"], "-frames:v", "1", img.relative_to(root)])
        k = 2.0 if a.kb == "smooth" else 1.25
        pw, ph = int(W * k * 1.12) // 2 * 2, int(H * k * 1.12) // 2 * 2
        out = root / "fx" / f"{n:03d}_{'blur' if blur else 'big'}_{pw}.png"
        if not out.exists() or out.stat().st_mtime < Path(img).stat().st_mtime:
            vf = f"scale={pw}:{ph}:force_original_aspect_ratio=increase:flags=lanczos,crop={pw}:{ph}"
            if blur:
                vf += ",gblur=sigma=28,eq=brightness=-0.10:saturation=0.75"
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", Path(img).relative_to(root) if Path(img).is_absolute() else img,
                 "-vf", vf, "-frames:v", "1", out.relative_to(root)])
        return out

    # ---- items ki fehrist: intro, (chapter card), scene, ..., outro
    items = []
    if a.intro:
        items.append({"id": "intro", "kind": "card", "card": "title", "L": 5.5, "n": first_n})
    for s in scenes:
        n = s["n"]
        if n not in src:
            continue
        if n in ch_at:
            items.append({"id": f"ch{ch_at[n]['n']:02d}", "kind": "card", "card": "chapter", "L": 3.2, "n": n, "chapter": ch_at[n]})
        info = src[n]
        L = (0.25 + info["vdur"] + 0.45) if info["voice"] else 4.0
        motion = s.get("motion") if s.get("motion") in MOTIONS else random.Random(n).choice(MOTIONS)
        items.append({"id": f"s{n:03d}", "kind": "scene", "L": max(L, T + 1.0), "n": n, "motion": motion,
                      "amb": ambience_for(s, a.ambience)})
    if a.outro:
        items.append({"id": "outro", "kind": "card", "card": "outro", "L": 6.0, "n": last_n})
    # cards ki awaaz: saath wale scene ki
    for i, it in enumerate(items):
        if it["kind"] == "card":
            nb = next((x for x in items[i + 1:] if x["kind"] == "scene"), None) or next(
                (x for x in reversed(items[:i]) if x["kind"] == "scene"), None)
            it["amb"] = list(nb["amb"]) if nb else (["wind"] if a.ambience != "none" else [])
    for it in items:
        it["N"] = max(int(round(it["L"] * fps)), NT + fps)
        it["L"] = it["N"] / fps

    # ---- card ki likhai (ASS, Nastaliq)
    def card_ass(it):
        fname = f"fx/{it['id']}.ass"
        Lc = it["L"]
        big = FONT_NAME
        lines = []
        if it["card"] == "title":
            main_t = title_ur or title
            lines.append(f"Dialogue: 0,{ass_time(0.25)},{ass_time(Lc)},Big,,0,0,0,,"
                         f"{{\\fad(700,500)\\fscx94\\fscy94\\t(0,2200,0.6,\\fscx100\\fscy100)}}{ass_escape(main_t)}")
            if title_ur and title:
                lines.append(f"Dialogue: 0,{ass_time(0.9)},{ass_time(Lc)},Small,,0,0,0,,{{\\fad(600,500)}}{ass_escape(title)}")
            if series:
                lines.append(f"Dialogue: 0,{ass_time(1.2)},{ass_time(Lc)},Top,,0,0,0,,{{\\fad(600,500)}}{ass_escape(series)}")
        elif it["card"] == "chapter":
            c = it["chapter"]
            lines.append(f"Dialogue: 0,{ass_time(0.15)},{ass_time(Lc)},Top,,0,0,0,,{{\\fad(400,400)}}"
                         f"حصہ {str(c['n']).translate(URDU_DIGITS)}")
            nm = c.get("name_urdu") or c.get("name") or ""
            lines.append(f"Dialogue: 0,{ass_time(0.3)},{ass_time(Lc)},Big,,0,0,0,,"
                         f"{{\\fad(500,400)\\fscx96\\fscy96\\t(0,1500,\\fscx100\\fscy100)}}{ass_escape(nm)}")
            if c.get("name_urdu") and c.get("name"):
                lines.append(f"Dialogue: 0,{ass_time(0.6)},{ass_time(Lc)},Small,,0,0,0,,{{\\fad(500,400)}}{ass_escape(c['name'])}")
        else:
            lines.append(f"Dialogue: 0,{ass_time(0.3)},{ass_time(Lc)},Latin,,0,0,0,,"
                         f"{{\\fad(600,600)\\fscx90\\fscy90\\t(0,900,\\fscx100\\fscy100)}}Like  •  Share  •  Subscribe")
            lines.append(f"Dialogue: 0,{ass_time(0.9)},{ass_time(Lc)},Small,,0,0,0,,{{\\fad(600,600)}}{ass_escape(channel)}")
            lines.append(f"Dialogue: 0,{ass_time(1.3)},{ass_time(Lc)},Top,,0,0,0,,{{\\fad(600,600)}}شکریہ")
        mv = 70 + look.bar
        hdr = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
               "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
               "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
               "MarginR, MarginV, Encoding\n"
               f"Style: Big,{big},210,&H00F2F6FF,&H000000FF,&H64000000,&H80000000,0,0,0,0,100,100,0,0,1,3,2,5,80,80,40,1\n"
               f"Style: Top,{big},120,&H0080D8F0,&H000000FF,&H64000000,&H80000000,0,0,0,0,100,100,0,0,1,2,1,8,80,80,{250 + look.bar},1\n"
               f"Style: Small,DejaVu Sans,40,&H00D8E0E8,&H000000FF,&H64000000,&H80000000,0,0,0,0,100,100,1,0,1,2,1,2,80,80,{250 + look.bar},1\n"
               f"Style: Latin,DejaVu Sans,84,&H00F2F6FF,&H000000FF,&H64000000,&H80000000,1,0,0,0,100,100,2,0,1,3,2,5,80,80,{mv},1\n\n"
               "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
        (root / fname).write_text(hdr + "\n".join(lines) + "\n", encoding="utf-8")
        return fname

    def ass_filter(fname):
        return f"ass={fname}:fontsdir=fonts" if font_ok else f"ass={fname}"

    # ---- ek item ka video: [prev tail] + yeh item -> seg (aur apni tail agle ke liye)
    def source_chain(it, n0, count):
        """(inputs, filter text that ends in [src]) frames n0..n0+count-1"""
        N_all = it["N"] + NT
        if it["kind"] == "scene" and src[it["n"]]["clip"]:
            clip = src[it["n"]]["clip"]
            ins = ["-stream_loop", "-1", "-i", Path(clip).relative_to(root)]
            ch = (f"[0:v]fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
                  f"setsar=1,trim=start_frame={n0}:end_frame={n0 + count},setpts=PTS-STARTPTS[src]")
            return ins, ch
        if it["kind"] == "card":
            big = prep(it["n"], blur=True)
            ins = ["-loop", "1", "-framerate", str(fps), "-t", f"{count / fps + 0.5:.3f}", "-i", big.relative_to(root)]
            txt = card_ass(it)
            ch = (f"[0:v]{motion_filter('card', W, H, N_all, n0, fps)},setsar=1,trim=end_frame={count},"
                  f"setpts=PTS-STARTPTS+{n0 / fps:.4f}/TB,{ass_filter(txt)},setpts=PTS-STARTPTS[src]")
            return ins, ch
        big = prep(it["n"])
        ins = ["-loop", "1", "-framerate", str(fps), "-t", f"{count / fps + 0.5:.3f}", "-i", big.relative_to(root)]
        mf = motion_filter(it["motion"], W, H, N_all, n0, fps)
        if a.kb == "fast" and it["motion"].startswith("pan"):
            mf = mf.replace(f"crop={2*W}:{2*H}", f"crop={int(W*1.25)//2*2}:{int(H*1.25)//2*2}")
        return ins, f"[0:v]{mf},setsar=1,trim=end_frame={count},setpts=PTS-STARTPTS[src]"

    def transition_of(i):
        it = items[i]
        if a.transition == "mix":
            return "fadeblack" if it["kind"] == "card" else SOFT_TRANSITIONS[i % len(SOFT_TRANSITIONS)]
        if it["kind"] == "card" and it.get("card") == "chapter":
            return "fadeblack"
        return a.transition

    look_key = [W, H, fps, T, a.grade, a.grain, a.vignette, a.letterbox, a.dust, a.kb, a.crf, a.preset, font_ok, VERSION]

    def item_key(it):
        s = src.get(it["n"], {})
        k = {k: v for k, v in it.items() if k not in ("amb",)}
        k["chapter"] = it.get("chapter")
        k["src"] = [fstat(s.get("clip")), fstat(s.get("img"))]
        if it["kind"] == "card":
            k["txt"] = hashlib.sha1((root / card_ass(it)).read_bytes()).hexdigest()
        return k

    def render_item(i, it, prev_tail):
        seed = 11 + i * 7
        seg = root / "parts" / f"seg_{it['id']}.mp4"
        tail = root / "parts" / f"tail_{it['id']}.mp4"
        N = it["N"]
        count = N + NT
        ins, sch = source_chain(it, 0, count)
        chain, extra, labels, post = look.finish(seed, 0, count)
        g = [sch, f"[src]{chain}[lk]"] + extra
        cur = "lk"
        for j, lb in enumerate(labels):
            g.append(f"[{cur}][{lb}]overlay=shortest=1:format=auto[o{j}]")
            cur = f"o{j}"
        g.append(f"[{cur}]{post}[m]")
        if NT:
            g.append(f"[m]split[m1][m2]")
            g.append(f"[m2]trim=start_frame={N},setpts=PTS-STARTPTS,fps={fps}[tl]")
            g.append(f"[m1]trim=end_frame={N},setpts=PTS-STARTPTS,fps={fps}[cur]")
        else:
            g.append(f"[m]trim=end_frame={N},setpts=PTS-STARTPTS,fps={fps}[cur]")
        last = i == len(items) - 1
        endfade = f",fade=t=out:st={max(it['L'] - 1.0, 0):.3f}:d=1.0" if last else ""
        if prev_tail is not None and NT:
            ins += ["-i", prev_tail.relative_to(root)]
            k = len([x for x in ins if x == "-i"]) - 1
            g.append(f"[{k}:v]format=yuv420p,setsar=1,fps={fps},setpts=PTS-STARTPTS,fps={fps}[pt]")
            g.append(f"[pt][cur]xfade=transition={transition_of(i)}:duration={NT / fps:.4f}:offset=0{endfade},"
                     f"trim=end_frame={N}[seg]")
        else:
            g.append(f"[cur]fade=t=in:st=0:d={max(T, 0.5):.3f}{endfade}[seg]")
        tmp_seg = seg.with_name(seg.stem + ".part.mp4")
        tmp_tail = tail.with_name(tail.stem + ".part.mp4")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", ";".join(g),
               "-map", "[seg]", "-frames:v", str(N), "-c:v", "libx264", "-preset", a.preset, "-crf", str(a.crf),
               "-pix_fmt", "yuv420p", "-r", str(fps), "-an", tmp_seg.relative_to(root)]
        if NT:
            cmd += ["-map", "[tl]", "-frames:v", str(NT), "-c:v", "libx264", "-preset", a.preset, "-crf", str(max(a.crf - 4, 12)),
                    "-pix_fmt", "yuv420p", "-r", str(fps), "-an", tmp_tail.relative_to(root)]
        run(cmd)
        os.replace(tmp_seg, seg)
        if NT:
            os.replace(tmp_tail, tail)
        return seg, tail

    # ---- render loop (resume: sig mile to dobara nahi banta)
    segs = []
    prev_key = None
    prev_tail = None
    t0 = time.time()
    for i, it in enumerate(items):
        seg = root / "parts" / f"seg_{it['id']}.mp4"
        tail = root / "parts" / f"tail_{it['id']}.mp4"
        sigf = root / "parts" / f"seg_{it['id']}.sig"
        key = item_key(it)
        sig = sig_of([look_key, key, prev_key, transition_of(i), i == len(items) - 1])
        ok = seg.exists() and sigf.exists() and sigf.read_text().strip() == sig and (not NT or tail.exists())
        if not ok:
            label = it["id"] if it["kind"] == "card" else f"scene {it['n']}"
            print(f"[video] {i + 1}/{len(items)} {label} ({it['L']:.1f}s)")
            seg, tail = render_item(i, it, prev_tail if i else None)
            sigf.write_text(sig)
        segs.append((it, seg))
        prev_tail = tail if NT else None
        prev_key = key
    print(f"[video] {len(items)} hisse tayyar ({(time.time() - t0) / 60:.1f} min)")

    # ---- awaaz: voice track + qudrati awaaz (ek jaisi awaaz lagatar, badalne par naram fade)
    adir = root / "audio"
    starts, t = [], 0
    for it, _ in segs:
        starts.append(t / fps)
        t += it["N"]
    total = t / fps
    vlist = []
    for (it, _), st in zip(segs, starts):
        f = adir / f"v_{it['id']}.wav"
        Ld = it["N"] / fps
        v = src.get(it["n"], {}).get("voice") if it["kind"] == "scene" else None
        if v:
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", Path(v).relative_to(root), "-af",
                 f"aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,adelay=250|250,apad,atrim=end_sample={int(round(Ld * 48000))}",
                 "-c:a", "pcm_s16le", f.relative_to(root)])
        else:
            run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-af",
                 f"atrim=end_sample={int(round(Ld * 48000))}", "-c:a", "pcm_s16le", f.relative_to(root)])
        vlist.append(f)
    runs = []
    for (it, _), st in zip(segs, starts):
        key = "+".join(it.get("amb") or []) or "none"
        if runs and runs[-1]["key"] == key:
            runs[-1]["N"] += it["N"]
        else:
            runs.append({"key": key, "N": it["N"]})
    alist = []
    for k, r in enumerate(runs):
        f = adir / f"amb_{k:04d}.wav"
        Ld = r["N"] / fps
        ns = int(round(Ld * 48000))
        fd = min(1.0, Ld / 3)
        names = [] if r["key"] == "none" else r["key"].split("+")
        if names:
            parts = []
            for j, nm in enumerate(names):
                vol = a.ambience_volume * (1.0 if j == 0 else 0.7)
                parts.append(f"{AMB[nm]},aformat=sample_fmts=fltp:channel_layouts=stereo,volume={vol:.3f}[a{j}]")
            mix = (f"[a0][a1]amix=inputs=2:duration=shortest:normalize=0," if len(names) == 2 else "[a0]")
            fc = ";".join(parts) + f";{mix}atrim=end_sample={ns},afade=t=in:d={fd:.2f},afade=t=out:st={max(Ld - fd, 0):.3f}:d={fd:.2f},aformat=sample_fmts=s16[out]"
            run(["ffmpeg", "-y", "-loglevel", "error", "-filter_complex", fc, "-map", "[out]", "-c:a", "pcm_s16le",
                 "-ar", "48000", f.relative_to(root)])
        else:
            run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-af",
                 f"atrim=end_sample={ns}", "-c:a", "pcm_s16le", f.relative_to(root)])
        alist.append(f)

    def concat_list(name, files):
        lf = root / "parts" / name
        lf.write_text("".join(f"file '{Path(p).resolve().as_posix()}'\n" for p in files), encoding="utf-8")
        return lf.relative_to(root)

    vl = concat_list("video.txt", [s for _, s in segs])
    vo = concat_list("voice.txt", vlist)
    am = concat_list("amb.txt", alist)

    # ---- subtitles (.srt hamesha; video par sirf --subtitles se)
    out = Path(a.out).resolve() if a.out else root.with_name(root.name + ".mp4")
    sub_events = []
    by_n = {s["n"]: s for s in scenes}
    for (it, _), st in zip(segs, starts):
        if it["kind"] != "scene":
            continue
        info = src[it["n"]]
        text = str(by_n[it["n"]].get("narration_urdu") or by_n[it["n"]].get("narration_roman") or "").strip()
        if not text or not info["voice"]:
            continue
        words = text.split()
        k = max(1, math.ceil(len(words) / 9))
        chunks = [" ".join(words[j * len(words) // k:(j + 1) * len(words) // k]) for j in range(k)]
        chars = sum(len(c) for c in chunks) or 1
        t1 = st + 0.25
        for c in chunks:
            d = info["vdur"] * len(c) / chars
            sub_events.append((t1, t1 + d, c))
            t1 += d
    srt = out.with_suffix(".srt")
    srt.write_text("".join(f"{i}\n{srt_time(s)} --> {srt_time(e)}\n{c}\n\n" for i, (s, e, c) in enumerate(sub_events, 1)),
                   encoding="utf-8")
    vf_final = None
    if a.subtitles and sub_events:
        sf = root / "fx" / "subtitles.ass"
        hdr = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
               "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
               "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
               "MarginR, MarginV, Encoding\n"
               f"Style: Sub,{FONT_NAME},120,&H00FFFFFF,&H000000FF,&H96000000,&H80000000,0,0,0,0,100,100,0,0,1,3,1,2,120,120,{60 + look.bar},1\n\n"
               "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
        sf.write_text(hdr + "".join(f"Dialogue: 0,{ass_time(s)},{ass_time(e)},Sub,,0,0,0,,{{\\fad(120,120)}}{ass_escape(c)}\n"
                                    for s, e, c in sub_events), encoding="utf-8")
        vf_final = ass_filter("fx/subtitles.ass")
        print("[subtitles] Urdu subtitle video par jal rahe hain (--subtitles)")

    # ---- final: video copy (ya subtitle ke saath encode) + awaaz mix + loudnorm
    music = Path(a.opt_in_background_music) if a.opt_in_background_music else None
    ins = ["-f", "concat", "-safe", "0", "-i", vl, "-f", "concat", "-safe", "0", "-i", vo, "-f", "concat", "-safe", "0", "-i", am]
    mixin = "[1:a][2:a]"
    n_in = 2
    if music and music.exists():
        print("[music] aap ne khud --opt-in-background-music diya hai, halki music mila rahi hai")
        ins += ["-stream_loop", "-1", "-i", music.resolve()]
        pre = f"[3:a]aresample=48000,aformat=channel_layouts=stereo,volume={a.music_volume}[mu];"
        mixin += "[mu]"
        n_in = 3
    else:
        pre = ""
    base = (f"{pre}{mixin}amix=inputs={n_in}:duration=first:normalize=0,"
            f"afade=t=out:st={max(total - 1.2, 0):.3f}:d=1.2")
    afilter = base
    if a.loudnorm:
        meas = run(["ffmpeg", "-hide_banner", "-nostats", *ins, "-filter_complex",
                    base + f",loudnorm=I={a.lufs}:TP=-1.5:LRA=11:print_format=json[a]", "-map", "[a]", "-f", "null", "-"])
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", meas.stderr, re.S)
        if m:
            j = json.loads(m.group(0))
            if float(j.get("input_i", "-inf")) > -70:
                afilter = (base + f",loudnorm=I={a.lufs}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
                           f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
        if afilter == base:
            afilter = base + f",loudnorm=I={a.lufs}:TP=-1.5:LRA=11"
        afilter += ",aresample=48000"
    vcodec = ["-c:v", "copy"]
    vmap = ["-map", "0:v"]
    fc = afilter + "[a]"
    if vf_final:
        fc = f"[0:v]{vf_final},format=yuv420p[v];" + fc
        vmap = ["-map", "[v]"]
        vcodec = ["-c:v", "libx264", "-preset", a.preset, "-crf", str(a.crf), "-pix_fmt", "yuv420p"]
    tmp_out = out.with_name(out.stem + ".part.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", fc, *vmap, "-map", "[a]", *vcodec,
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "-t", f"{total:.3f}", tmp_out])
    os.replace(tmp_out, out)

    # ---- YouTube chapters + hawale
    lines = []
    if chapters:
        first_scene_start = {it["n"]: st for (it, _), st in zip(segs, starts) if it["kind"] == "card" and it.get("card") == "chapter"}
        if a.intro or (chapters and first_scene_start.get(chapters[0]["first_scene"], 0) > 0):
            lines.append("00:00 Shuruaat")
        for c in chapters:
            st = first_scene_start.get(c["first_scene"])
            if st is None:
                continue
            lines.append(f"{hms(st)} {c.get('name') or c.get('name_urdu')}")
    refs = list(dict.fromkeys([r for c in chapters for r in (c.get("refs") or []) if r] + list(P.get("refs") or [])))
    txt = ["CHAPTERS (YouTube description mein paste karein)", *lines]
    if refs:
        txt += ["", "HAWALE", *refs]
    out.with_name(out.stem + "-chapters.txt").write_text("\n".join(txt) + "\n", encoding="utf-8")

    # ---- thumbnail (thumbnail_text ke saath)
    if a.thumbnail:
        try:
            make_thumbnail(a, P, root, src, first_n, out, font_ok, ass_filter)
        except SystemExit as e:
            print("   thumbnail nahi bana:", str(e)[:200])
    print(f"\nTayyar: {out}  ({dur(out) / 60:.1f} minute)")
    print(f"Saath mein: {out.with_name(out.stem + '-chapters.txt').name}, {srt.name}"
          + (f", {out.stem}-thumbnail.jpg" if a.thumbnail else ""))


def make_thumbnail(a, P, root, src, first_n, out, font_ok, ass_filter):
    seo = P.get("seo") or {}
    text = str(P.get("thumbnail_text") or seo.get("thumbnail_text") or "").strip()
    s = src[first_n]
    img = s.get("img") or (root / "fx" / f"{first_n:03d}_frame.png")
    if not Path(img).exists():
        return
    lines = ""
    if text:
        urdu = bool(re.search(r"[\u0600-\u06FF]", text))
        font = FONT_NAME if urdu else "DejaVu Sans"
        size = 200 if urdu else 110
        lines = (f"Dialogue: 0,0:00:00.00,0:00:05.00,T,,0,0,0,,{{\\fn{font}\\fs{size}}}{ass_escape(text)}\n")
    f = root / "fx" / "thumb.ass"
    f.write_text("[Script Info]\nScriptType: v4.00+\nPlayResX: 1280\nPlayResY: 720\nWrapStyle: 0\n\n[V4+ Styles]\n"
                 "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
                 "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
                 "MarginV, Encoding\nStyle: T,DejaVu Sans,110,&H0000E6FF,&H000000FF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,6,4,2,50,50,60,1\n\n"
                 "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + lines, encoding="utf-8")
    vf = "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,eq=contrast=1.12:saturation=1.1:brightness=0.02,vignette=angle=PI/4"
    if lines:
        vf += "," + ass_filter("fx/thumb.ass")
    rel = Path(img).relative_to(root) if Path(img).is_absolute() else img
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", rel, "-vf", vf, "-frames:v", "1", "-q:v", "2",
         out.with_name(out.stem + "-thumbnail.jpg")])


if __name__ == "__main__":
    main()
