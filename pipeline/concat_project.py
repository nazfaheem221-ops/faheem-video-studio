#!/usr/bin/env python3
# FVS-CONCAT
"""
Faheem Video Studio — bani hui clips + awaaz + captions ko Concat (free, open-source CapCut jaisa editor) mein project banata hai.

Concat: https://github.com/jub0t/Concat (AGPL-3.0, Windows / Mac / Linux / Android).
Yeh script Concat ke JSON-RPC API se baat karti hai (docs: https://concatapp.com/docs/transports/json-rpc):
  Concat kholein -> Settings > Automation > "Scripts and apps" ON. Concat apna address + token
  automation.json mein likhta hai (Windows: %APPDATA%\\app.concat.editor\\automation.json), script wahin se utha leti hai.

Kya karti hai (my-episode folder, wahi jo make_episode.py ka hai):
  clips/001.mp4 ...  -> video lane par tarteeb se (har scene ki jagah = clip ya awaaz, jo lambi ho; chhoti clip ka aakhri frame rukta hai)
  voice/001.mp3 ...  -> har scene ki awaaz usi scene ke shuru par
  captions (.srt)    -> Concat ki caption lane (ikhtiyari: --captions)
  export             -> <naam>-concat-16x9.mp4 (1920x1080) aur <naam>-concat-short-9x16.mp4 (1080x1920, pehle --short-len second)
Concat na chal raha ho to bhi kaam ki cheezein bana deti hai (concat/ folder):
  ordered_clips.txt, timeline.csv, <naam>.srt, concat_jsonrpc.jsonl, agent_task.md (Claude + Concat MCP ke liye)

Chalana:
  python pipeline/concat_project.py my-episode
  python pipeline/concat_project.py my-episode --episode my-episode.json --captions --trim-end-card 1.5
  python pipeline/concat_project.py my-episode --no-export      (sirf project, export Concat mein khud)
  python pipeline/concat_project.py my-episode --offline         (sirf files, Concat se baat nahi)
Zaroorat: Python 3.9+. ffprobe (ffmpeg) ho to lambai theek milti hai.
"""
import argparse, itertools, json, os, re, shutil, socket, subprocess, sys
from pathlib import Path

VIDEO_EXT = (".mp4", ".mov", ".webm", ".mkv")
AUDIO_EXT = (".mp3", ".wav", ".m4a", ".ogg")


# ---------------------------------------------------------------- helpers
def num(p):
    m = re.match(r"(\d+)", p.stem)
    return int(m.group(1)) if m else None


def probe(f, default):
    if not shutil.which("ffprobe"):
        return default
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(f)],
                       capture_output=True, text=True)
    try:
        return float(json.loads(p.stdout)["format"]["duration"])
    except Exception:
        return default


def srt_time(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def config_dirs():
    ident = "app.concat.editor"
    home = Path.home()
    out = []
    if os.environ.get("APPDATA"):
        out.append(Path(os.environ["APPDATA"]) / ident)
    out.append(home / "Library" / "Application Support" / ident)
    out.append(Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / ident)
    return out


def find_server(a):
    """Address + token: --address/--token, phir CONCAT_API_ADDRESS/CONCAT_API_TOKEN, phir automation.json."""
    addr = a.address or os.environ.get("CONCAT_API_ADDRESS")
    tok = a.token or os.environ.get("CONCAT_API_TOKEN")
    if addr and tok:
        return addr, tok, "option/env"
    for d in config_dirs():
        f = d / "automation.json"
        if f.exists():
            try:
                j = json.loads(f.read_text(encoding="utf-8"))
                return addr or j["address"], tok or j["token"], str(f)
            except Exception:
                pass
    return addr, tok, None


class Concat:
    """Concat JSON-RPC lines over TCP (docs ka minimal client, thora mazboot)."""

    def __init__(self, address, token, timeout=20):
        host, port = address.rsplit(":", 1)
        self.sock = socket.create_connection((host.strip("[]"), int(port)), timeout=timeout)
        self.sock.settimeout(None)
        self.reader = self.sock.makefile("r", encoding="utf-8")
        self.ids = itertools.count(1)
        self.on_event = lambda e: None
        self._send({"jsonrpc": "2.0", "id": 0, "method": "auth", "params": {"token": token}})
        self._wait(0)

    def call(self, method, **params):
        rid = next(self.ids)
        self._send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        return self._wait(rid)

    def edit(self, path, command):
        return self.call("edit.apply", path=path, command=command)

    def wait_for_job(self, job):
        while True:
            msg = self._read()
            if "id" in msg:
                continue
            self.on_event(msg)
            p = msg.get("params") or {}
            if p.get("job") == job and msg.get("method") in ("export.done", "export.failed"):
                return msg

    def _send(self, obj):
        self.sock.sendall((json.dumps(obj) + "\n").encode("utf-8"))

    def _read(self):
        line = self.reader.readline()
        if not line:
            raise ConnectionError("Concat ne connection band kar diya (token ghalat?)")
        return json.loads(line)

    def _wait(self, rid):
        while True:
            msg = self._read()
            if "id" not in msg:
                self.on_event(msg)
                continue
            if msg["id"] != rid:
                continue
            if "error" in msg:
                e = msg["error"]
                raise RuntimeError(f'{(e.get("data") or {}).get("code", e.get("code"))}: {e.get("message")}')
            return msg["result"]


# ---------------------------------------------------------------- plan
def build_plan(a):
    root = Path(a.folder).resolve()
    clips = sorted([p for p in (root / "clips").glob("*") if p.suffix.lower() in VIDEO_EXT and num(p)], key=num)
    if not clips:
        sys.exit(f"{root / 'clips'} mein 001.mp4 jaisi files rakhein.")
    voices = {}
    if (root / "voice").exists():
        voices = {num(p): p for p in (root / "voice").glob("*") if p.suffix.lower() in AUDIO_EXT and num(p)}
    ep = None
    if a.episode:
        ep = json.loads(Path(a.episode).read_text(encoding="utf-8"))
    else:
        js = sorted(root.glob("*.json"))
        for j in js:
            try:
                d = json.loads(j.read_text(encoding="utf-8"))
                if isinstance(d, dict) and d.get("scenes"):
                    ep = d
                    break
            except Exception:
                pass
    scenes = (ep or {}).get("scenes") or []
    rows, t = [], 0.0
    for c in clips:
        n = num(c)
        L = probe(c, 5.0)
        cut = L - a.trim_end_card if a.trim_end_card > 0 else L
        cut = max(0.5, cut)
        v = voices.get(n)
        vlen = probe(v, 0.0) if v else 0.0
        slot = max(cut, vlen + 0.3) if v else cut
        s = scenes[n - 1] if 0 < n <= len(scenes) else {}
        text = (s.get(a.caption_field) or s.get("dialogue_roman") or "").strip() if s else ""
        rows.append({"n": n, "clip": c, "clip_len": L, "use": cut, "voice": v, "voice_len": vlen,
                     "start": t, "slot": slot, "text": text})
        t += slot
    name = a.name or re.sub(r"[^A-Za-z0-9_-]+", "-", ((ep or {}).get("title") or root.name)).strip("-")[:50] or "episode"
    return root, rows, name, ep


def write_offline(a, root, rows, name):
    out = root / "concat"
    out.mkdir(exist_ok=True)
    (out / "ordered_clips.txt").write_text(
        "".join(f"file '{r['clip'].as_posix()}'\n" + (f"outpoint {r['use']:.3f}\n" if r['use'] < r['clip_len'] - 0.01 else "")
                for r in rows), encoding="utf-8")
    with open(out / "timeline.csv", "w", encoding="utf-8-sig") as f:
        f.write("scene,start,length,clip,clip_used_s,voice,voice_s,text\n")
        for r in rows:
            txt = r["text"].replace('"', "'")
            f.write(f'{r["n"]},{r["start"]:.2f},{r["slot"]:.2f},"{r["clip"].name}",{r["use"]:.2f},'
                    f'"{r["voice"].name if r["voice"] else ""}",{r["voice_len"]:.2f},"{txt}"\n')
    srt = existing_srt(a, root)
    if srt is None:
        cues = [(r["start"], r["start"] + max(r["voice_len"], min(r["slot"], 4.0)), r["text"]) for r in rows if r["text"]]
        srt = out / f"{name}.srt"
        srt.write_text("".join(f"{i}\n{srt_time(s)} --> {srt_time(e)}\n{c}\n\n" for i, (s, e, c) in enumerate(cues, 1)),
                       encoding="utf-8")
    proj = (Path(a.location).resolve() if a.location else root / "concat") / f"{name}-concat"
    lines, rid = [], itertools.count(1)
    add = lambda m, p: lines.append(json.dumps({"jsonrpc": "2.0", "id": next(rid), "method": m, "params": p}))
    add("project.create", {"location": str(proj.parent), "name": proj.name,
                           "video": {"width": 1920, "height": 1080, "rateNum": a.fps, "rateDen": 1}})
    for r in rows:
        add("media.import", {"path": str(proj), "file": str(r["clip"])})
        if r["voice"]:
            add("media.import", {"path": str(proj), "file": str(r["voice"])})
    add("captions.import", {"path": str(proj), "file": str(srt), "placement": "bottom", "size": "medium"})
    add("project.save", {"path": str(proj)})
    (out / "concat_jsonrpc.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    task = [f"# Concat mein episode jorna: {name}", "",
            "Tum Concat MCP (`concat --mcp`) se jure ho. Yeh karo:",
            f"1. `project_create` location `{proj.parent}`, name `{proj.name}`, 1920x1080, {a.fps} fps.",
            "2. Neeche ki har clip `media_import` karo aur video lane par diye gaye `start` par rakho (`clip_add`).",
            "   Agar 'use' clip ki lambai se kam ho to clip ka aakhri hissa (ZSky title card) `clip_trim` se kaat do.",
            "   Agar scene ki lambai clip se zyada ho to aakhri frame rok do (freeze) taake khaali jagah na ho.",
            "3. Har scene ki awaaz (voice) usi scene ke `start` par audio lane mein rakho.",
            f"4. `captions_add` / captions import: {srt}",
            f"5. `export_start` 1920x1080 -> {root / (name + '-concat-16x9.mp4')}, `export_wait`.",
            f"6. Naya timeline 1080x1920, pehle {a.short_len:.0f} second, har clip 'fill' framing, export -> {root / (name + '-concat-short-9x16.mp4')}.",
            "7. `project_save`.", "", "| scene | start | length | clip | use (s) | voice |", "|---|---|---|---|---|---|"]
    task += [f"| {r['n']} | {r['start']:.2f} | {r['slot']:.2f} | {r['clip']} | {r['use']:.2f} | {r['voice'] or ''} |" for r in rows]
    (out / "agent_task.md").write_text("\n".join(task) + "\n", encoding="utf-8")
    print(f"Files tayyar: {out} (ordered_clips.txt, timeline.csv, {srt.name}, concat_jsonrpc.jsonl, agent_task.md)")
    print(f"ffmpeg se seedha jorna ho: ffmpeg -f concat -safe 0 -i \"{out / 'ordered_clips.txt'}\" -c:v libx264 -c:a aac out.mp4")
    return srt


def existing_srt(a, root):
    if a.srt:
        f = Path(a.srt)
        return f if f.exists() else None
    for f in sorted(root.glob("*.srt")):
        return f
    return None


# ---------------------------------------------------------------- drive Concat
def clips_of(view):
    p = view["project"]
    tl = next((t for t in p["timelines"] if t.get("id") == p.get("activeTimelineId")), p["timelines"][0])
    return tl, tl.get("clips") or []


def place_timeline(c, proj, rows, media, limit=None, fill=False):
    """Clips aur awaaz active timeline par. limit: itne second ke baad ruk jao (short ke liye)."""
    for r in rows:
        if limit is not None and r["start"] >= limit:
            break
        if not media.get(r["clip"]):
            continue
        view = c.edit(proj, {"op": "addClipAtFirstFree", "mediaId": media[r["clip"]], "start": round(r["start"], 3)})
        cid = view.get("createdId")
        if not cid:
            continue
        if r["use"] < r["clip_len"] - 0.01:
            try:
                c.edit(proj, {"op": "trimClip", "clipId": cid, "edge": "end", "delta": -round(r["clip_len"] - r["use"], 3)})
            except RuntimeError as e:
                print(f"  scene {r['n']}: trim nahi hua ({e}); Concat mein haath se kaat lein")
        gap = r["slot"] - r["use"]
        if gap > 0.05:
            try:
                c.edit(proj, {"op": "freezeFrame", "clipId": cid, "time": round(r["start"] + r["use"] - 0.05, 3),
                              "duration": round(gap + 0.05, 3)})
            except RuntimeError as e:
                print(f"  scene {r['n']}: aakhri frame nahi ruka ({e})")
        if fill:
            try:
                c.edit(proj, {"op": "frameClip", "clipId": cid, "framing": "fill"})
            except RuntimeError as e:
                print(f"  scene {r['n']}: fill nahi hua ({e})")
        if r["voice"] and media.get(r["voice"]):
            c.edit(proj, {"op": "addClipAtFirstFree", "mediaId": media[r["voice"]], "start": round(r["start"], 3)})
        print(f"  scene {r['n']:03d} @ {r['start']:.2f}s")


def export(c, proj, output, w, h, fps):
    started = c.call("export.run", path=proj, output=str(output), width=w, height=h, rateNum=fps, rateDen=1, crf=20)
    last = [-1]

    def show(ev):
        p = ev.get("params") or {}
        if ev.get("method") == "export.progress" and p.get("total"):
            pct = int(100 * p["frame"] / p["total"])
            if pct // 10 != last[0]:
                last[0] = pct // 10
                print(f"    {p.get('stage', '')} {pct}%")
    c.on_event = show
    end = c.wait_for_job(started["job"])
    c.on_event = lambda e: None
    if end["method"] == "export.done":
        print(f"  Export tayyar: {end['params']['output']}")
        return True
    print(f"  Export fail: {((end.get('params') or {}).get('error') or {}).get('message')}")
    return False


def drive(a, root, rows, name, srt):
    addr, tok, src = find_server(a)
    if not addr or not tok:
        print("Concat ka server nahi mila. Concat kholein, Settings > Automation > 'Scripts and apps' ON karein,"
              " phir yeh script dobara chalayein (ya --address 127.0.0.1:7420 --token ...).")
        return False
    try:
        c = Concat(addr, tok)
    except (OSError, ConnectionError, RuntimeError) as e:
        print(f"Concat se connection nahi hua ({addr}, {src}): {e}")
        return False
    ver = c.call("version")
    print(f"Concat {ver.get('concat')} (API {ver.get('apiVersion')}) se jur gaye: {addr}")
    location = Path(a.location).resolve() if a.location else root / "concat"
    location.mkdir(parents=True, exist_ok=True)
    proj_name = f"{name}-concat"
    proj = str(location / proj_name)
    if (location / proj_name).exists():
        c.call("project.open", path=proj)
        print(f"Project pehle se mojood: {proj} (khol diya; naya banana ho to folder hata dein)")
        return True
    c.call("project.create", location=str(location), name=proj_name,
           video={"width": 1920, "height": 1080, "rateNum": a.fps, "rateDen": 1})
    media = {}
    for r in rows:
        for f in filter(None, (r["clip"], r["voice"])):
            view = c.call("media.import", path=proj, file=str(f))
            mid = view.get("createdId")
            if not mid:  # pehle se bin mein tha: id path se dhoondo
                try:
                    items = view["project"].get("media") or []
                    items = items.values() if isinstance(items, dict) else items
                    mid = next((m.get("id") for m in items if Path(m.get("path", "")) == f), None)
                except Exception:
                    mid = None
            if not mid:
                print(f"  {f.name}: import ka id nahi mila, chhor diya")
            media[f] = mid
    print("Lamba video (16:9) timeline:")
    place_timeline(c, proj, rows, media)
    if a.captions and srt:
        try:
            c.call("captions.import", path=proj, file=str(srt), placement="bottom", size="medium")
            print(f"  captions: {srt.name}")
        except RuntimeError as e:
            print(f"  captions import nahi hui ({e})")
    c.call("project.save", path=proj)
    ok = True
    if not a.no_export:
        ok = export(c, proj, root / f"{name}-concat-16x9.mp4", 1920, 1080, a.fps)
    if not a.no_short:
        print(f"Short (9:16, pehle {a.short_len:.0f} s) timeline:")
        c.edit(proj, {"op": "addTimeline"})
        c.call("project.setVideo", path=proj, video={"width": 1080, "height": 1920, "rateNum": a.fps, "rateDen": 1})
        place_timeline(c, proj, rows, media, limit=a.short_len, fill=True)
        _, placed = clips_of(c.call("project.get", path=proj))
        over = [cl["id"] for cl in placed if cl.get("start", 0) >= a.short_len]
        if over:
            c.edit(proj, {"op": "removeClips", "clipIds": over})
        if a.captions and srt:
            try:
                c.call("captions.import", path=proj, file=str(srt), placement="middle", size="large")
            except RuntimeError as e:
                print(f"  captions import nahi hui ({e})")
        c.call("project.save", path=proj)
        if not a.no_export:
            ok = export(c, proj, root / f"{name}-concat-short-9x16.mp4", 1080, 1920, a.fps) and ok
    print(f"Concat project: {proj}  (Concat mein File > Open se kholein, ya window mein Recents)")
    return ok


def main():
    ap = argparse.ArgumentParser(description="Episode clips + awaaz + captions ko Concat project banao")
    ap.add_argument("folder", help="episode folder (clips/, voice/)")
    ap.add_argument("--episode", default=None, help="episode.json (captions ke liye dialogue)")
    ap.add_argument("--srt", default=None, help="tayyar .srt (warna folder ki .srt, warna episode.json se banti hai)")
    ap.add_argument("--caption-field", default="dialogue_roman", help="episode.json ka field (dialogue_roman / dialogue_urdu)")
    ap.add_argument("--captions", action="store_true", help="captions video par bhi (default band: channel ka usool, .srt alag banti hai)")
    ap.add_argument("--trim-end-card", type=float, default=0.0, metavar="SEC", help="har clip ke aakhir se itne second (ZSky free card ~1.5)")
    ap.add_argument("--name", default=None)
    ap.add_argument("--location", default=None, help="Concat project kahan bane (default: <folder>/concat). Home folder ke andar ho")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--short-len", type=float, default=58.0)
    ap.add_argument("--no-short", action="store_true")
    ap.add_argument("--no-export", action="store_true")
    ap.add_argument("--offline", action="store_true", help="Concat se baat na karo, sirf files")
    ap.add_argument("--address", default=None, help="masalan 127.0.0.1:7420")
    ap.add_argument("--token", default=None)
    a = ap.parse_args()
    root, rows, name, ep = build_plan(a)
    print(f"{len(rows)} scenes, kul {sum(r['slot'] for r in rows) / 60:.1f} minute")
    srt = write_offline(a, root, rows, name)
    if a.offline:
        return
    if not drive(a, root, rows, name, srt):
        print("Concat ke baghair: upar wali files kaafi hain. Ya seedha: python pipeline/make_episode.py", root)


if __name__ == "__main__":
    main()
