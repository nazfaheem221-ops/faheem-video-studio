# Free tools — asal haqeeqat (Dec 2026 tak check)

| Tool | Free mein | Watermark | YouTube kamai |
|---|---|---|---|
| Leonardo.ai | 150 tokens rozana | Nahi | Haan |
| Google Flow | Rozana free credits (~5 clips) | — | Google ki shartein dekhein |
| Speechma | Urdu awaaz, 2,000 harf har baar | Nahi | Haan |
| WanGP | Bina limit (GPU chahiye) | Nahi | Model ki license dekhein |
| Hailuo AI | 150 credits sirf ek baar, 3 din | Haan | Nahi |
| Kling AI | Mahana chand credits | Haan | Nahi |
| ElevenLabs | 10,000 harf mahana | Title mein naam lazmi | Nahi |
| Arena (arena.ai) | Roz 2 generations, 5-8 s | — | Testing ke liye |
| Open Generative AI | App free, cloud models paid (MuAPI) | — | — |
| FlexClip free | 720p, 10 min | Haan | — |
| ZSky AI free | Bina limit tasveerein + 5 s 720p video awaaz ke saath, koi credit nahi, ek waqt mein ek | Video: nahi (aakhir mein chhota title card). Tasveer: chhota watermark | Haan (commercial use ki ijazat) |
| Steve AI free | 1200 s AI video + 200 credits (home page) | Haan | Download par Steve ki pages mein ikhtilaf (band / 720p / 480p) |
| Concat | Bilkul free, open-source (AGPL) editor | Nahi | Haan |

Limits badalte rehte hain; istemal se pehle site par dekh lein.

## ZSky AI, Steve AI, Concat (v3.7.0, 2 Jan 2027 check)

### ZSky AI (zsky.ai): scene clips
- **Free plan** (zsky.ai/free-plan, "checked December 24, 2026"): bina limit tasveerein aur 5 second HD (720p) video awaaz ke saath, image-to-video, koi credit / card nahi. Free jobs shared queue mein, ek waqt mein ek video.
- Free video par watermark nahi, **aakhir mein chhota zsky.ai title card**. Free tasveer par chhota watermark. Commercial use (YouTube) ki ijazat. Creations 7 din rehti hain, Explore mein public (chhupa sakte hain). Free creations training mein istemal ho sakti hain.
- **API** (zsky.ai/api-docs): `https://zsky.ai/api/v1/videos/generate`, header `X-API-Key`. **Paid**: prepaid balance ($10 se), Pro $19 ya Max. Fast 720p video $0.07 / second (5 s = $0.35). API clips par koi wordmark / title card nahi. Ek account par ek waqt mein ek job, 50 videos rozana.
- Browser se API nahi chalti: ZSky ka server browser ko `X-API-Key` header bhejne ki ijazat nahi deta (CORS). Is liye API sirf laptop se: `pipeline/zsky_batch.py api`.
- **MCP (free, bina key)**: `https://zsky.ai/mcp`, ZSky account se sign in. Tools: `zsky_generate_video`, `zsky_animate_image` (sirf ZSky ki apni bani tasveer), `zsky_check_status`. Apni tasveer se video: zsky.ai/create.

Studio mein:
1. Kids Episode page > **ZSky AI** card > "Scenes lao" > har scene par "Copy + ZSky kholo". Video ko `clips/001.mp4` ... naam dein.
2. Jorte waqt title card kaatein: `python pipeline\make_episode.py my-episode --trim-end-card 1.5` (`--detect-end-card` se ffmpeg card ki jagah khud dhoondta hai). Ya pehle hi: `python pipeline\zsky_batch.py trim my-episode` (asal clips `clips_original\` mein).
3. Claude / free-claude-code se batch (free):
   ```bat
   claude mcp add --transport http --scope user zsky https://zsky.ai/mcp
   python pipeline\zsky_batch.py prompts my-episode.json --out my-episode
   ```
   Claude Code mein `/mcp` > zsky > sign in, phir kahein: "my-episode/zsky/agent_task.md parh kar sab clips bana do". (Claude web/desktop: Customize > Connectors > Add custom connector, wahi address. Claude ke free plan par ek hi custom connector.)
4. Paid key ho to sab khud: `set ZSKY_API_KEY=zsky_live_...` phir `python pipeline\zsky_batch.py api my-episode.json --out my-episode` (pehle `--dry-run` se kharcha dekhein; `images\001.png` ho to usi se video).

### Steve AI (steve.ai): script se cartoon
- Free (steve.ai home page): $0, 1200 seconds AI video, 200 credits. Free video par Steve AI watermark; watermark hatana paid (Starter se).
- **Download ka masla**: Steve ki apni help pages mein ikhtilaf: ek (Apr 29, 2026) kehta hai free download hata diya gaya ("Kindly upgrade to download"), doosra (Apr 30, 2026) "HD exports (with limited downloads)", teesra free par 720p. Naye beta plan table mein free = 500 credits, sirf slideshow video, 480p. Pehle ek chhoti video bana kar download check karein.
- Script page: har scene 200 harf tak, ek dafa mein 60 scenes, video 20 minute tak. Public API nahi.
- Studio mein: Kids Episode > **Steve AI ko bhejo** > "Script banao" > Copy > "Steve AI kholo" (app.steve.ai) > Script to Animation > paste. Urdu awaaz ki guarantee nahi; Speechma wali apni Urdu awaaz baad mein lagana behtar.

### Concat: free editor (CapCut jaisa)
- github.com/jub0t/Concat, v0.2.15, AGPL-3.0, Windows / Mac / Linux / Android.
  - Windows: https://github.com/jub0t/Concat/releases/download/v0.2.15/Concat-0.2.15-windows-x86_64-setup.exe
  - Android: https://github.com/jub0t/Concat/releases/download/v0.2.15/Concat-0.2.15-android-arm64.apk
- Concat mein **Settings > Automation > Scripts and apps** ON karein. Concat apna address aur token `%APPDATA%\app.concat.editor\automation.json` mein likhta hai; hamari script wahin se uthati hai.
- `concat.bat my-episode` (ya `python pipeline\concat_project.py my-episode --episode my-episode.json --trim-end-card 1.5`):
  clips tarteeb se video lane par (chhoti clip ka aakhri frame awaaz khatam hone tak rukta hai), har scene ki awaaz usi jagah, captions (`--captions` se video par), phir export `<naam>-concat-16x9.mp4` (1920x1080) aur `<naam>-concat-short-9x16.mp4` (1080x1920, pehle 58 s, "fill").
- Concat na chale to bhi `my-episode\concat\` mein: `ordered_clips.txt` (ffmpeg concat list), `timeline.csv`, `.srt`, `concat_jsonrpc.jsonl`, `agent_task.md`.
- **MCP** (Claude Code / free-claude-code): `claude mcp add concat -- "%LOCALAPPDATA%\Programs\Concat\concat.exe" --mcp`, phir agent se: "my-episode/concat/agent_task.md parh kar episode jor do". Agent sirf home folder ke andar likh sakta hai.
