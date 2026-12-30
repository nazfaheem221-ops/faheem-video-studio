# 🎬 Faheem Video Studio

**Ilm Ki Duniya Kids** ke liye bilkul free cartoon video studio: kahani se scenes, prompts, Urdu awaaz aur SEO tak, phir clips jor kar mukammal episode.

**Dashboard (browser mein chalta hai):** https://nazfaheem221-ops.github.io/faheem-video-studio/

---

## Poora raasta (sab free)

| Qadam | Tool | Free kya hai |
|---|---|---|
| 1. Kahani, scenes, prompts, SEO | Is repo ka **Dashboard** + Gemini free key, ya laptop par **free-claude-code** (Kimi / Ollama) brain | Gemini Flash-Lite free tier, FCC free models — docs/01-free-claude-code.md |
| 2. Kirdar aur scenes ki tasveerein | **Leonardo.ai** | 150 tokens rozana, YouTube kamai mein istemal ki ijazat |
| 3. Tasveer se video (abhi) | **Google Flow** | Rozana free credits (taqreeban 5 clips) |
| 3. Tasveer se video (GPU laptop par) | **WanGP** | Bilkul free, bina limit — [docs/02-wangp.md](docs/02-wangp.md) |
| 4. Urdu awaaz | **Speechma** (Hina / Bilal) | Free, commercial use, Urdu script chahiye |
| 5. Jorna | `pipeline/make_episode.py` (ffmpeg) ya OpenCut / CapCut | Free |
| Coding helper | **free-claude-code** | Claude Code app free models ke saath — [docs/01-free-claude-code.md](docs/01-free-claude-code.md) |

## Dashboard istemal (Faheem AI Studio)

Dashboard ab **Faheem AI Studio** hai: Leonardo jaisa dark layout, baen taraf menu, sab browser mein, bilkul free.

| Hissa | Kya karta hai |
|---|---|
| Home | Bara prompt box, mode buttons, featured blueprints, haaliya creations |
| Image Generation | Prompt, Prompt Enhance (Gemini/FCC), model, style, aspect, size, 1-4 tasveerein, negative prompt, fixed seed, reference image, contrast, collection. Free engine: Pollinations (bina key) |
| Video / Motion | Tasveer + camera move + strength + 4/6/8s se Flow/Veo ya WanGP ka video prompt. Free Ken Burns preview aur WebM download |
| Flow State | Ek idea ki be-shumaar variations, scroll par naye bante hain |
| Canvas Editor | Crop, rotate, brush, eraser, text, brightness/contrast/saturation, PNG export |
| Upscaler | Browser upscaler 2x/4x + sharpen (AI nahi) |
| Realtime Canvas | Likhte jayein, 0.8s baad preview |
| Blueprints | Ek click templates: character sheet, thumbnail, background, Islamic-safe scene... |
| Library / Community | Sab tasveerein browser (IndexedDB) mein, search, collections, export/import JSON, public gallery |
| Kids Episode Studio | Purana episode generator (scenes, Speechma awaaz, SEO, downloads, mehfooz episodes) + har scene ka "Image banao" |
| Prompt Store / Settings | Tariq Pathan links, mere prompts; Gemini/FCC brain aur optional Pollinations key |

1. https://aistudio.google.com/apikey se free Gemini key banayein, **Settings** mein daalein (sirf aap ke browser mein).
2. **Image** par prompt likh kar Generate. Free engine par taqreeban har 45 second mein 1 tasveer banti hai (Pollinations ki free limit), queue khud intezar karti hai. Free tasveer ke kone mein Pollinations ka chhota nishan aa sakta hai.
3. **Kids Episode Studio** mein mauzoo, doraniya aur kirdar likh kar **Episode banao**; 4 files download: `episode.json`, awaaz ki lines, image prompts, video prompts.

## Clips jorna (Windows)

```bat
winget install ffmpeg
python pipeline\wangp_batch.py meri-episode.json --out meri-episode
REM clips ko meri-episode\clips\001.mp4, 002.mp4 ... aur awaaz ko meri-episode\voice\001.mp3 ... naam dein
python pipeline\make_episode.py meri-episode --out episode.mp4
```

- Jis scene ki awaaz clip se lambi ho, aakhri frame khud ruk jata hai.
- `music.mp3` folder mein rakhein to halki background music lag jati hai (`--music-volume 0.12`).
- Flow/Veo clips ki apni awaaz bhi chahiye to `--keep-clip-audio`.

## Channel ke usool (dashboard mein pehle se shamil)

- Koi Nabi, Sahabi ya muqaddas shakhsiyat ki shakal nahi. Allah ka koi tasawwur nahi.
- Screen par likhai ya logo nahi. Ba-haya libaas, Pakistani mahol.
- Har 6 second clip mein 12 alfaaz tak.

Master prompt: [prompts/master-prompt.md](prompts/master-prompt.md)

## Folder

```
index.html              Dashboard (GitHub Pages)
prompts/master-prompt.md
pipeline/make_episode.py   clips + awaaz + music -> episode.mp4
pipeline/wangp_batch.py    episode.json -> WanGP prompts + checklist
docs/01-free-claude-code.md
docs/02-wangp.md
docs/03-free-tools.md
```
