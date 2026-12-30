#!/usr/bin/env python3
"""
episode.json (dashboard se) ko WanGP ke liye tayyar karta hai.

Kya banata hai (out/ folder mein):
  prompts_all.txt      -> har line ek scene ka video prompt (WanGP mein "multiple prompts, one per line" ke liye)
  scenes/001.txt ...   -> har scene ka alag prompt (image-to-video ke waqt copy karne ke liye)
  checklist.csv        -> scene, speaker, dialogue, clip bana/nahi bana

Chalana:
  python wangp_batch.py my-episode.json --out my-episode
Phir WanGP kholein (python wgp.py), model chunein (kam VRAM: Wan 2.1 1.3B ya LTX distilled),
prompts_all.txt ka text "Prompt" box mein paste karein, "one prompt per line" chunein aur Generate.
Bani hui files ko my-episode/clips/001.mp4, 002.mp4 ... naam dein, phir make_episode.py chalayein.
"""
import argparse, csv, json, re
from pathlib import Path

def one_line(s):
    return re.sub(r"\s+", " ", (s or "")).strip()

ap = argparse.ArgumentParser()
ap.add_argument("episode")
ap.add_argument("--out", default="episode")
a = ap.parse_args()
ep = json.loads(Path(a.episode).read_text(encoding="utf-8"))
out = Path(a.out); (out / "scenes").mkdir(parents=True, exist_ok=True)
(out / "clips").mkdir(exist_ok=True); (out / "voice").mkdir(exist_ok=True)
lines = []
with open(out / "checklist.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["scene", "speaker", "dialogue_roman", "clip_done", "voice_done"])
    for s in ep["scenes"]:
        n = int(s["n"])
        p = one_line(s.get("video_prompt"))
        lines.append(p)
        (out / "scenes" / f"{n:03d}.txt").write_text(
            f"IMAGE:\n{s.get('image_prompt','')}\n\nVIDEO:\n{s.get('video_prompt','')}\n\nDIALOGUE:\n{s.get('dialogue_roman','')}\n{s.get('dialogue_urdu','')}\n",
            encoding="utf-8")
        w.writerow([n, s.get("speaker", ""), s.get("dialogue_roman", ""), "", ""])
(out / "prompts_all.txt").write_text("\n".join(lines), encoding="utf-8")
print(f"{len(lines)} scenes tayyar: {out}/prompts_all.txt, scenes/, checklist.csv")
