#!/usr/bin/env python3
"""
Faheem Video Studio — clips + awaaz ko jor kar mukammal episode banata hai (free, ffmpeg).

Folder tarteeb:
  my-episode/
    clips/   001.mp4 002.mp4 ...   (Google Flow / WanGP se, scene number ke naam se)
    voice/   001.mp3 002.mp3 ...   (Speechma se; jis scene mein awaaz nahi, file na rakhein)
    (music: default bilkul nahi. Sirf agar khud chahein: --opt-in-background-music meri.mp3)
    intro.mp4 / outro.mp4          (ikhtiyari)

Chalana:
  python make_episode.py my-episode --out episode.mp4
  python make_episode.py my-episode --size 1920x1080
  python make_episode.py my-episode --trim-end-card 1.5 --detect-end-card   (ZSky free clips ka aakhri title card kaato)

Zaroorat: Python 3.9+ aur ffmpeg (PATH mein).
"""
import argparse, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit("ffmpeg masla:\n" + " ".join(cmd) + "\n" + p.stderr[-2000:])
    return p.stdout

def duration(f):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(f)])
    return float(json.loads(out)["format"]["duration"])

def has_audio(f):
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(f)],
                       capture_output=True, text=True)
    return bool(p.stdout.strip())

def end_card_cut(clip, seconds, detect=False, length=None):
    """ZSky free clips ke aakhir mein chhota zsky.ai title card hota hai. Clip kahan kaatna hai (seconds mein) woh batata hai.
    seconds <= 0: kuch nahi kaatna. detect=True: aakhri hisse mein ffmpeg scene-change dhoondta hai (card shuru hone ki jagah),
    na mile to seedha 'seconds' kaat deta hai."""
    L = length if length is not None else duration(clip)
    if not seconds or seconds <= 0:
        return L
    cut = L - seconds
    if detect:
        start = max(0.0, L - seconds - 1.0)
        p = subprocess.run(["ffmpeg", "-hide_banner", "-ss", f"{start:.2f}", "-i", str(clip), "-an",
                            "-vf", "select='gt(scene,0.35)',showinfo", "-f", "null", "-"], capture_output=True, text=True)
        hits = [start + float(t) for t in re.findall(r"pts_time:([0-9.]+)", p.stderr)]
        hits = [t for t in hits if L * 0.5 < t < L - 0.2]
        if hits:
            cut = min(hits)
    return max(0.5, min(cut, L))

def num(p):
    m = re.match(r"(\d+)", p.stem)
    return int(m.group(1)) if m else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--out", default="episode.mp4")
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--opt-in-background-music", default=None, metavar="FILE",
                    help="sirf jaan boojh kar music chahiye to (default: koi music nahi; music.* khud nahi uthata)")
    ap.add_argument("--music-volume", type=float, default=0.10)
    ap.add_argument("--voice-volume", type=float, default=1.0)
    ap.add_argument("--keep-clip-audio", action="store_true",
                    help="Flow/Veo clips ki apni awaaz bhi rakhein (dheemi karke)")
    ap.add_argument("--trim-end-card", type=float, default=0.0, metavar="SEC",
                    help="har clip ke aakhir se itne second kaatein (ZSky free clip ka title card, taqreeban 1.5). Default 0 = band")
    ap.add_argument("--detect-end-card", action="store_true",
                    help="--trim-end-card ke saath: card ki asal jagah ffmpeg se dhoondein (na mile to wahi seconds kaatein)")
    a = ap.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg nahi mila. Install: winget install ffmpeg")
    root = Path(a.folder)
    clips = sorted([p for p in (root / "clips").glob("*") if p.suffix.lower() in (".mp4", ".mov", ".webm") and num(p)], key=num)
    if not clips:
        sys.exit("clips/ folder mein 001.mp4 jaisi files rakhein.")
    voices = {num(p): p for p in (root / "voice").glob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a") and num(p)} if (root / "voice").exists() else {}
    w, h = a.size.split("x")
    tmp = Path(tempfile.mkdtemp(prefix="fvs_"))
    parts = []

    for extra in ("intro",):
        f = next(iter(root.glob(extra + ".*")), None)
        if f: clips.insert(0, f)
    outro = next(iter(root.glob("outro.*")), None)
    if outro: clips.append(outro)

    for i, clip in enumerate(clips, 1):
        n = num(clip)
        vf = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,fps={a.fps},format=yuv420p"
        out = tmp / f"p{i:04d}.mp4"
        v = voices.get(n)
        clip_len = duration(clip)
        trimmed = False
        if a.trim_end_card > 0 and n is not None:  # intro/outro ko nahi chherte
            cut = end_card_cut(clip, a.trim_end_card, a.detect_end_card, clip_len)
            trimmed = cut < clip_len - 0.01
            clip_len = cut
        keep = a.keep_clip_audio and has_audio(clip)  # WanGP clips mein aksar awaaz nahi hoti
        cmd = ["ffmpeg", "-y"] + (["-t", f"{clip_len:.3f}"] if trimmed else []) + ["-i", str(clip)]
        if v:
            vlen = duration(v)
            length = max(clip_len, vlen + 0.3)
            cmd += ["-i", str(v)]
            # agar awaaz lambi ho to aakhri frame rok kar clip lamba karein
            pad = max(0.0, length - clip_len)
            vf2 = vf + (f",tpad=stop_mode=clone:stop_duration={pad:.2f}" if pad > 0 else "")
            if keep:
                af = f"[0:a]aresample=48000,volume=0.25,apad[a0];[1:a]aresample=48000,volume={a.voice_volume},apad[a1];[a0][a1]amix=inputs=2:duration=longest:normalize=0[aout]"
            else:
                af = f"[1:a]volume={a.voice_volume},apad[aout]"
            cmd += ["-filter_complex", f"[0:v]{vf2}[vout];{af}", "-map", "[vout]", "-map", "[aout]", "-t", f"{length:.2f}"]
        else:
            if keep:
                cmd += ["-vf", vf, "-af", "aresample=48000,apad", "-t", f"{clip_len:.2f}"]
            else:
                cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a", "-vf", vf, "-t", f"{clip_len:.2f}"]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-ar", "48000", "-ac", "2", str(out)]
        run(cmd)
        parts.append(out)
        print(f"[{i}/{len(clips)}] {clip.name}{' + ' + v.name if v else ''}")

    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts))
    joined = tmp / "joined.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(joined)])

    music = Path(a.opt_in_background_music) if a.opt_in_background_music else None  # default: koi music nahi
    if music and music.exists():
        run(["ffmpeg", "-y", "-i", str(joined), "-stream_loop", "-1", "-i", str(music),
             "-filter_complex", f"[1:a]volume={a.music_volume}[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=2:normalize=0[a]",
             "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", a.out])
    else:
        shutil.copy(joined, a.out)
    print(f"Tayyar: {a.out}  ({duration(a.out)/60:.1f} minute)")
    shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    main()
