# v3.7.0 (2027-01-02): ZSky AI, Steve AI, Concat

Sab tabdeeliyan izafi hain; koi purana function, button ya pipeline option nahi badla.

## Nayi files
- `pipeline/zsky_batch.py` — ZSky AI scene clips. `prompts` (free: har scene ka prompt + `zsky/agent_task.md` Claude + ZSky MCP ke liye), `api` (paid X-API-Key: har scene ka 5 s 720p clip `clips/NNN.mp4` mein; `images/NNN.png` ho to image-to-video; `--dry-run`, `--only`, kharche ki tasdeeq), `trim` (clips/ se ZSky ka aakhri title card kaato, asal `clips_original/` mein).
- `pipeline/concat_project.py` — episode folder (clips/ + voice/ + .srt ya episode.json) ko Concat ke JSON-RPC API se project banata hai: clips tarteeb se, chhoti clip ka aakhri frame awaaz tak (freezeFrame), awaaz har scene par, captions (`--captions`), export 16:9 (1920x1080) aur 9:16 short (1080x1920, `--short-len`, "fill"). Concat ka address/token `automation.json` (Windows: `%APPDATA%\app.concat.editor`) ya `--address/--token` / `CONCAT_API_ADDRESS/CONCAT_API_TOKEN` se. Concat na chale to `concat/` folder: `ordered_clips.txt`, `timeline.csv`, `.srt`, `concat_jsonrpc.jsonl`, `agent_task.md`.
- `concat.bat` — launcher (doosri .bat files jaisa: GitHub se `FVS-CONCAT` nishaan wali script ka mehfooz update, Concat khud kholta hai, folder poochta hai).
- `CHANGES-3.7.0.md` — yeh file.

## Badli hui files
- `index.html` — aakhir mein ek naya `<script>` block (v3.7.0) aur `APP_VERSION` 3.7.0. Naya UI (purana look, Roman Urdu):
  - Settings: "ZSky AI (video engine)" card — API key (localStorage `fvs_zskyKey`), title card kaatne ke seconds (`fvs_zskyTrim`, default 1.5), "card ki jagah khud dhoondo" switch.
  - Video / Motion page: Target mein "ZSky AI" aur "ZSky kholo" link (prompt copy karta hai).
  - Kids Episode page: "ZSky AI: scene clips" card (free website / free MCP / paid API tareeqe, har scene "Copy + ZSky kholo" aur "Tasveer se video", agent task download, commands copy), "Steve AI ko bhejo" card (Steve ke script page ke andaaz mein script, 200 harf / 60 scenes ki hadd, copy + kholo, free plan ki asal haqeeqat), "Concat mein edit" card (Windows .exe, Android APK, Mac/Linux, MCP guide, Roman Urdu steps, pipeline / concat.bat / Claude Code MCP / Claude Desktop JSON / ZSky MCP commands).
- `pipeline/make_episode.py` — naye option `--trim-end-card SEC` (default 0 = band) aur `--detect-end-card` (ffmpeg scene detect se card ki jagah); naya helper `end_card_cut()`. Intro/outro ko nahi chherta. Option na dein to pehle jaisa hi.
- `version.json` — 3.7.0, Roman Urdu notes.
- `README.md` — "Naya kya hai (v3.7.0)" hissa, raaste wali table mein ZSky / Steve AI / Concat.
- `docs/03-free-tools.md` — table mein teen nayi lines + "ZSky AI, Steve AI, Concat" ka poora hissa (asal limits aur sources).

## Jaanch
- `node --check` har inline script par (14) — pass.
- `python -m py_compile` — zsky_batch.py, concat_project.py, make_episode.py pass.
- jsdom 31 smoke test: page load hota hai, tamam naye cards/buttons mojood, ZSky copy + open, API command, Steve script (200 harf hadd, 60 se zyada par Hissa 2), Concat commands. Sirf ek error jo purane 3.6.0 mein bhi bilkul waisa hi aata hai (jsdom mein canvas ka stub: `addColorStop`).
- ffmpeg ke saath asal test: 6.5 s clips (aakhri 1.5 s safed "card") par `--trim-end-card 1.5 --detect-end-card` se 5.0 s kat'ti hain; episode 20.35 s se 17.35 s; `zsky_batch.py trim` aur `prompts`, `api --dry-run` chale.
- `concat_project.py` ek nakli (mock) Concat JSON-RPC server ke saath chala: auth, version, project.create, media.import, addClipAtFirstFree, trimClip, freezeFrame, captions.import, export.run + events, addTimeline, project.setVideo, frameClip "fill". Asal Concat app par abhi nahi chala.
