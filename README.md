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

## 🎬 Cinematic Islamic History (10-30 minute, free)

Dark cinematic narration videos (Qiyamat ki nishaniyan, Anbiya ke qisse) ke liye naya page: sidebar → **Cinematic Islamic**.

1. Mauzoo, doraniya (10/20/30 minute) aur hawale likhein, **Script + scenes banao**. Wahi brain chalta hai jo Settings mein hai (Kimi, Auto free brains, Gemini, Ollama). 30 minute = ~200 scenes, har scene ~9 second, Urdu narration + cinematic image prompt.
2. **project.json** download karein.
3. Laptop par (GPU nahi chahiye):

```bat
pip install edge-tts
winget install ffmpeg
python pipeline\cinematic_episode.py project.json
```

Ya seedha **cinematic.bat** double-click (har dafa pehle GitHub se nayi script khud le leta hai): Downloads ki sab se nayi project.json utha kar sab khud karta hai (ffmpeg aur edge-tts bhi install kar deta hai).

**Background awaaz:** music bilkul nahi. Har scene ke mutabiq halki qudrati awaaz (hawa, registan, barish, toofan, samundar, darya, aag, ghaar, raat, shehar, parinde) ffmpeg khud banata hai. Band karni ho: `cinematic.bat --ambience none`. Ek hi awaaz poori video mein: `--ambience wind`. Halki/tez: `--ambience-volume 0.06`.

**Library:** isi page par sab 25 Anbiya, Quran ke waqiat, Qiyamat ki nishaniyan aur Seerat ki 55 kahaniyan, hawalon ke saath. Har ek par **▶ Video banao**: script + scenes ban kar project.json khud download, phir cinematic.bat.

Script khud: Pollinations se tasveerein (free, bina key), Microsoft Edge ki Urdu awaaz (`ur-PK-AsadNeural`, ya `--voice ur-PK-UzmaNeural`), har tasveer par zoom/pan, aur `music.mp3` ho to halki music, aakhir mein 1080p MP4. Ruk jaye to dobara chalayein, wahin se shuru. Apni behtar tasveerein (Leonardo/Flow) ya Speechma awaaz `images/001.jpg`, `voice/001.mp3` naam se rakh dein to woh lagengi.

Usool: kisi Nabi, Sahabi ya muqaddas shakhsiyat ki shakal nahi (sirf door ka saya/roshni), har baat Quran aur Sahih Hadith se, hawale SEO file mein. Doosre channel ki script ya tasveerein copy na karein.

## Free brains (Auto)

Settings → **Free brains** mein sab free AI ek jagah. Brain = **Auto** rakhein: pehle aap ka Ollama, phir jis ki key ho (Groq, Cerebras, OpenRouter free, Mistral, Gemini), aakhir mein Pollinations (bina key). Ek na chale to agla khud chalta hai. "Sab brains check karo" har ek ki halat batata hai.

**Ollama (laptop, offline):**
1. CMD mein ek dafa: `setx OLLAMA_ORIGINS "*"` phir Ollama band kar ke dobara kholein.
2. Chhota model: `ollama pull qwen3:4b` (ya `llama3.2:3b`, `gemma3:4b`).
3. Dashboard (isi laptop par) Settings → Ollama → **Models load karo** → **Check**. Chrome "local network" ijazat maange to Allow.

Free keys: Groq (console.groq.com), Cerebras (cloud.cerebras.ai), OpenRouter (openrouter.ai, sirf `:free` models), Mistral (console.mistral.ai, Experiment plan), Gemini (aistudio.google.com/apikey). Pollinations ko key nahi chahiye.

## AI Brain (Kimi) · poora dashboard control

Dashboard mein **AI Brain** page (sidebar mein sab se upar). Urdu/Roman Urdu mein hukam likhein, brain khud page kholta hai, fields bharta hai, buttons dabata hai, kids episode banata/badalta hai, awaaz set karta hai, save aur download karta hai.

1. **Settings** mein **Brain** = "Kimi API" chunein, **Kimi API key** daalein (platform.kimi.ai → API Keys). Model: `kimi-k3.2-flash` (sasta) ya `kimi-k3.1-pro` (behtar).
2. Kimi API free nahi: kam az kam $1 recharge chahiye. Gemini key bhi daal dein: Kimi na chale to brain khud Gemini par chala jata hai.
3. **AI Brain** page par likhein, masalan: "sach bolne par 3 minute ki kids episode banao, phir save karo aur video prompts download karo".
4. "Actions khud chalao" band karein to brain pehle bataye ga kya karna hai, aap "haan" likhein to chalega. **Roko** se beech mein rok sakte hain.

Keys sirf aap ke browser (localStorage) mein rehti hain; brain keys na parhta hai na bharta hai. Purana saada dashboard: `classic.html`.

## Dashboard istemal

1. https://aistudio.google.com/apikey se free Gemini key banayein (Google account se).
2. Dashboard kholein, key daalein (sirf aap ke browser mein rehti hai).
3. Mauzoo, doraniya aur kirdar likh kar **Episode banao** dabayein.
4. Har scene ke prompts copy karein, ya 4 files download karein: `episode.json`, awaaz ki lines, image prompts, video prompts.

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
index.html              Faheem AI Studio (Nexus + AI Brain), GitHub Pages
classic.html            Purana saada episode dashboard
prompts/master-prompt.md
pipeline/make_episode.py   clips + awaaz + music -> episode.mp4
pipeline/wangp_batch.py    episode.json -> WanGP prompts + checklist
pipeline/cinematic_episode.py  project.json -> tasveerein + Urdu awaaz + zoom/pan -> lambi MP4
docs/01-free-claude-code.md
docs/02-wangp.md
docs/03-free-tools.md
```
