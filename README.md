# 🎬 Faheem Video Studio

**Ilm Ki Duniya Kids** ke liye bilkul free cartoon video studio: kahani se scenes, prompts, Urdu awaaz aur SEO tak, phir clips jor kar mukammal episode.

**Dashboard (browser mein chalta hai):** https://nazfaheem221-ops.github.io/faheem-video-studio/

## Naya kya hai (v3.8.0): Chalta background

- **Chalta background:** rangeen, chalta hua WebGPU background (open-source [shaders](https://github.com/shader-effects-inc/shaders) library v4.0.4, MIT, jsDelivr se). Settings ke aakhir mein "Chalta background" switch. WebGPU wale browser par khud ON; WebGPU na ho, internet na ho ya GPU mana kare to chup chaap purana saada background. Tab chhupao to ruk jata hai; "kam harkat" (reduced motion) setting par sirf ruki hui tasveer. Phone / purane laptop ke liye resolution 1x tak mehdood.

## Naya kya hai (v3.7.0): ZSky AI, Steve AI, Concat

- **ZSky AI (free 5 second video, awaaz ke saath):** Kids Episode page par "ZSky AI" card: har scene ka prompt ek click mein copy aur zsky.ai/create khulta hai. Video page ke Target mein bhi "ZSky AI". Free clip ke aakhir ka zsky.ai title card jorte waqt khud kat jata hai: `python pipeline\make_episode.py my-episode --trim-end-card 1.5` (`--detect-end-card` = ffmpeg se card ki jagah dhoondo). Claude / free-claude-code ke saath ZSky MCP (`https://zsky.ai/mcp`, free, bina key) se agent saare scenes bana sakta hai: `python pipeline\zsky_batch.py prompts my-episode.json --out my-episode` phir `zsky/agent_task.md` agent ko. ZSky ki API key **paid** hai (prepaid $10 se, 5 s clip ~$0.35); key ho to `python pipeline\zsky_batch.py api my-episode.json --out my-episode` sab clips `clips\001.mp4 ...` mein bana deta hai.
- **Steve AI ko bhejo:** episode ka script Steve AI ke script page ke andaaz mein (har paragraph ek scene, 200 harf, 60 scenes tak), Copy + "Steve AI kholo". Free plan par watermark, aur free download par Steve ki apni pages mein ikhtilaf hai; card par poori haqeeqat likhi hai.
- **Concat mein edit:** Concat (free, open-source CapCut jaisa editor, Windows / Mac / Linux / Android) ke liye `concat.bat` aur `pipeline/concat_project.py`: clips + awaaz + captions ko Concat project banata hai aur 16:9 lambi video + 9:16 short export karta hai. Concat na chale to ordered list, timeline.csv, .srt aur agent_task.md phir bhi ban jate hain. Download links aur Claude MCP command Kids Episode page ke "Concat mein edit" card par.
- Tafseel aur asal free limits: [docs/03-free-tools.md](docs/03-free-tools.md).

## Naya kya hai (v2026.12.31)

- **Music bilkul band.** Cinematic aur clips wali video mein ab khud se koi music nahi lagta. Sirf scene ke mutabiq qudrati awaaz (hawa, barish, samundar...).
- **Har scene ki apni awaaz:** brain har scene ke liye `ambience` chunta hai, do bhi mil sakti hain (`night+wind`).
- **Naya video look:** scenes ke beech naram crossfade, smooth zoom/pan (jhatka nahi), film jaisa rang, halka grain, vignette, ur-ti dhool aur halki roshni, Nastaliq title card, har hisse ka chapter card, aakhir mein "Like, Share, Subscribe" card, awaaz YouTube level (-14 LUFS) par.
- **clips/ folder:** kisi scene ka asli video clip (WanGP / Flow) `clips/005.mp4` naam se rakhein, tasveer ki jagah woh lagega.
- **Urdu subtitles (ikhtiyari):** `--subtitles`. Default band, kyunke channel ka usool hai: screen par likhai nahi. `.srt` file hamesha saath banti hai (YouTube upload ke liye).
- **💬 Kimi Chat page:** likh kar, bol kar (🎤), tasveer/PDF/CSV bhej kar Kimi se baat. 🔴 Live baat. Chat se studio ke kaam bhi.
- **Theek kiye:** `#brain`, `#kids`, `#cine` jaise links (app shortcuts) ab sahi page kholte hain, fonts aur Urdu Nastaliq font ab load hota hai, lambi tasveer prompt mein safety usool ab kabhi nahi katta, `latest` ab sirf asli cinematic project.json uthata hai, AI Brain mitane wale kaam se pehle hamesha poochta hai, `cinematic.bat` ka update ab jaanch kar lagta hai.

---

## Poora raasta (sab free)

| Qadam | Tool | Free kya hai |
|---|---|---|
| 1. Kahani, scenes, prompts, SEO | Is repo ka **Dashboard** + Gemini free key, ya laptop par **free-claude-code** (Kimi / Ollama) brain | Gemini Flash-Lite free tier, FCC free models — docs/01-free-claude-code.md |
| 2. Kirdar aur scenes ki tasveerein | **Leonardo.ai** | 150 tokens rozana, YouTube kamai mein istemal ki ijazat |
| 3. Tasveer se video (abhi) | **Google Flow** | Rozana free credits (taqreeban 5 clips) |
| 3. Tasveer se video (GPU laptop par) | **WanGP** | Bilkul free, bina limit — [docs/02-wangp.md](docs/02-wangp.md) |
| 4. Urdu awaaz | **Speechma** (Hina / Bilal) | Free, commercial use, Urdu script chahiye |
| 3. Scene se video (free, bina GPU) | **ZSky AI** (zsky.ai/create ya ZSky MCP) | Bina limit 5 s 720p video awaaz ke saath; aakhir mein title card (pipeline kaat deti hai) |
| 3. Script se poora cartoon (aazmaish) | **Steve AI** | 1200 s free, watermark; free download ghair wazeh |
| 5. Jorna | `pipeline/make_episode.py` (ffmpeg) ya OpenCut / CapCut | Free |
| 5. Editor mein jorna | **Concat** + `concat.bat` / `pipeline/concat_project.py` | Bilkul free, open-source |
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

**Background awaaz:** music bilkul nahi, kabhi khud se nahi lagta (`music.mp3` rakhne se bhi nahi). Har scene ke mutabiq halki qudrati awaaz (hawa, registan, barish, toofan, samundar, darya, aag, ghaar, raat, shehar, parinde) ffmpeg khud banata hai.

- Dashboard ab brain se har scene ka `ambience` maangta hai (wind, desert, storm, rain, sea, river, fire, cave, night, city, birds, none). Do awaazein ek saath: `night+wind`. Agar `ambience` na ho to script lafzon se andaza lagati hai (kashti = samundar, aag = aag...).
- Ek jaisi awaaz lagatar chalti hai, badalne par naram fade.
- Band karni ho: `cinematic.bat --ambience none`. Ek hi awaaz poori video mein: `--ambience wind`. Halki/tez: `--ambience-volume 0.06`.

**Video ka naya look (sab free, sirf ffmpeg; default hi achha hai, kuch likhne ki zaroorat nahi):**

| Cheez | Default | Badalna ho to |
|---|---|---|
| Scenes ke beech naram crossfade | `fade`, 0.6 s | `--transition dissolve` / `smoothleft` / `circleopen` / `mix` (badal badal kar) / `none`, `--transition-duration 0.8` |
| Smooth zoom/pan (bari tasveer se, eased) | on | kamzor laptop: `--kb fast` |
| Film jaisa rang (teal-orange) | on | `--grade none` |
| Film grain | 6 | `--grain 0` (band) ya `--grain 10` |
| Vignette | on | `--no-vignette` |
| Ur-ti dhool + halki roshni | on | `--no-dust` |
| Letterbox (2.39:1 kaali patti) | band | `--letterbox` |
| Title card (Nastaliq, dhundli pehli tasveer par) | on | `--no-intro` |
| Har hisse ka chapter card | on | `--no-chapters` |
| Aakhri "Like, Share, Subscribe" card | on | `--no-outro`, naam: `--channel "Mera Channel"` |
| Awaaz -14 LUFS (YouTube level) | on | `--no-loudnorm` |
| Thumbnail (thumbnail text ke saath) | on | `--no-thumbnail` |
| Urdu subtitle video par | **band** | `--subtitles` |

Saath mein yeh files bhi banti hain: `<naam>-chapters.txt` (YouTube description ke liye chapters ke waqt + hawale), `<naam>.srt` (Urdu subtitle file, sirf upload ke liye, video par nahi), `<naam>-thumbnail.jpg`.

**Urdu subtitles:** `cinematic.bat --subtitles`. Noto Nastaliq Urdu font pehli dafa khud download ho kar project folder ke `fonts\` mein aa jata hai. Default band hai kyunke channel ka usool (prompts/master-prompt.md) kehta hai screen par subtitle nahi.

**Asli video clips (clips/ folder):** project folder mein `clips\005.mp4` rakhein (WanGP, Google Flow, ya koi bhi clip). Scene 5 mein tasveer ki jagah yeh clip lagega, awaaz ki lambai jitna kaat kar ya dohra kar. Baqi scenes tasveer se.

**Narrator ki awaaz aur channel ka naam:** Cinematic page par chunein, project.json mein chale jate hain (`voice`, `channel`). Command line se badalna ho: `--voice ur-PK-UzmaNeural`.

**Auto update ab mehfooz:** `cinematic.bat` nayi script sirf isi repo ki `main` branch se (https) leta hai, aur tabhi lagata hai jab `python -m py_compile` pass ho aur file mein `FVS-CINEMATIC-PIPELINE` nishaan ho. Warna purani chalti hai; purani copy `cinematic_episode.py.bak` mein.

**Library:** isi page par sab 25 Anbiya, Quran ke waqiat, Qiyamat ki nishaniyan aur Seerat ki 55 kahaniyan, hawalon ke saath. Har ek par **▶ Video banao**: script + scenes ban kar project.json khud download, phir cinematic.bat.

Script khud: Pollinations se tasveerein (free, bina key), Microsoft Edge ki Urdu awaaz (`ur-PK-AsadNeural`, ya `--voice ur-PK-UzmaNeural`), har tasveer par smooth zoom/pan, crossfade, qudrati awaaz (music nahi), aakhir mein 1080p MP4. Ruk jaye to dobara chalayein, wahin se shuru. Apni behtar tasveerein (Leonardo/Flow) ya Speechma awaaz `images/001.jpg`, `voice/001.mp3` naam se rakh dein to woh lagengi.

Usool: kisi Nabi, Sahabi ya muqaddas shakhsiyat ki shakal nahi (sirf door ka saya/roshni), har baat Quran aur Sahih Hadith se, hawale SEO file mein. Doosre channel ki script ya tasveerein copy na karein.

## 💬 Kimi Chat (naya page)

Sidebar mein **AI Brain** ke neeche **Kimi Chat**. Seedha link: `.../faheem-video-studio/#chat`.

1. Settings mein Kimi key, model aur (zaroorat ho to) **Kimi base URL** wahi jo AI Brain ke liye hain. Kimi na chale ya key na ho to khud free brains (Auto) se jawab aata hai.
2. Roman Urdu, Urdu ya English mein likhein; Kimi usi zaban mein jawab deta hai. Jawab likhte likhte aata hai (streaming).
3. **📎 File:** tasveer (Kimi ka model tasveer na mane to bina tasveer dobara bhejta hai aur batata hai), txt, md, JSON, CSV, PDF (bari file ka sirf shuru ka hissa).
4. **🎤 Bolo:** bol kar likhwayein (zaban: Urdu ur-PK ya English en-US). Chrome ya Edge mein chalta hai.
5. **🔴 Live baat:** aap bolein, Kimi bol kar jawab de, phir khud dobara sunay. **⏹ Live band karo** se band.
6. **Studio ke kaam:** "cinematic video banao Hazrat Yunus par 20 minute", "Image page par barish mein masjid ki tasveer banao". Wahi actions jo AI Brain karta hai; mitane/hatane wale kaam se pehle hamesha poochta hai.
7. Chat is browser mein yaad rehti hai; **🗑 Chat saaf karo** se mitayein.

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

Keys sirf aap ke browser (localStorage) mein rehti hain; brain keys na parhta hai na bharta hai. Mitane, hatane ya saaf karne wala koi bhi kaam (saved episode mitana, scene hatana, Library saaf karna) brain tabhi karta hai jab aap browser ke "OK" se ijazat dein. Purana saada dashboard: `classic.html`.

**Keys ki hifazat:** yeh dashboard `nazfaheem221-ops.github.io` par hai, aur is account ki har GitHub Pages site ek hi browser storage share karti hai. Is liye is account par anjaan code na chalayein, sasti/had wali keys rakhein, aur Settings mein **🗑 Keys mitao** se keys mita sakte hain.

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
- Kids episode.json mein ab har kirdar ki awaaz (Kirdar tab: voice, pitch, speed) bhi hoti hai. `wangp_batch.py` usay `checklist.csv`, `scenes\001.txt` aur `voices.txt` mein likhta hai, taake Speechma mein sahi awaaz chunein.
- Music khud se kabhi nahi lagta (`music.mp3` rakhne se bhi nahi). Sirf agar aap jaan boojh kar chahein: `--opt-in-background-music meri.mp3`.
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
pipeline/make_episode.py   clips + awaaz -> episode.mp4 (music nahi)
pipeline/wangp_batch.py    episode.json -> WanGP prompts + checklist
pipeline/cinematic_episode.py  project.json -> tasveerein + Urdu awaaz + qudrati awaaz + crossfade/cards -> lambi MP4
docs/01-free-claude-code.md
docs/02-wangp.md
docs/03-free-tools.md
```

## 🤖 Auto-Pilot + Self-improvement (v3.3.0)
- **Library 82:** nayi qisam *Ahl-e-Bait aur Sahabiyat* (Khadija, Fatima Zahra, Ali-Fatima, Ali, Hamza, Umar ka Islam, Sumayyah, Asma, Karbala) + Mansa Musa. 17 kahaniyon par tayyar **cold-open hook aur zaviya** (Bharo/Video banao par khud prompt mein jata hai).
- **Naye usool:** har kahani rishton aur jazbaat ke zaviye se; title `<Naam> Ka Waqia | <contrast line>`; description: jazbati quote, chapters, hawale, AI disclaimer.
- **🛡️ Pakke usool (hamesha on):** apna original script, jang mein khoon/gore nahi (age-restriction se bachao), kisi group ki tauheen nahi, clickbait nahi, kamzor riwayat ho to bata dena. Upload par YouTube Studio mein "Altered or synthetic content: Yes" (SEO file mein checklist).
- **Dilchasp pattern:** 10-15 second ka cold-open hook, har 2-3 minute naya sawal (open loop), har chapter ke aakhir mein cliffhanger, aakhir mein sabaq + dua, title `(Full Movie) ... | Hindi/Urdu`.
- **Library 72 kahaniyan:** 17 nayi Islami tareekh (Salman Farsi, Abu Bakr, Umar ka adl, Khalid bin Waleed, Yarmouk, Qadisiyyah, Uthman, Umar bin Abdul Aziz, Tariq bin Ziyad, Muhammad bin Qasim, Imam Ahmad, Imam Bukhari, Salahuddin, Baghdad 1258, Ain Jalut, 1453, Ibn Battuta).
- **Cinematic Islamic** page par **Auto-Pilot**: kitni episodes (1/3/5/10) aur kis hisse se chunein, **▶ Auto-Pilot chalao**. Brain (Settings mein Kimi behtar; warna Auto free brains ya Gemini) library ki agli kahaniyan khud chunta hai, poori script + scenes likhta hai, khud jaanch karta hai (Quran/Sahih hawale, muqaddas shakhsiyat ki tasveer nahi, hook, 20-26 alfaaz), 6 tak scenes theek karta hai aur project.json download karta hai.
- **Sabaq (self-improvement):** har jaanch se naye usool yaad hote hain aur har nayi script ke prompt mein jate hain. Apne sabaq khud likhein, ✓/✕ se band/hatao.
- **YouTube natije se seekho:** title, views, average view % likhein; brain dekhta hai kya chala aur naye sabaq + agli kahaniyan batata hai.
- **AI Brain / Chat Room** se hukam: "3 Anbiya ki episodes bana do" → `cine_autopilot`; "Yusuf wali bana do" → `cine_make`; "yaad rakho: shuru sawal se karo" → `add_lesson`. Brain apni nakaam actions bhi yaad rakhta hai.
- Laptop par **autopilot.bat** double-click: Downloads ki har baqi cinematic project.json ki video ek ke baad ek (`python pipeline/cinematic_episode.py all`).

## 📱 Har platform (v3.4.0)
- **shorts.bat** (ya `python pipeline/make_shorts.py all`): har bani hui video se 1080x1920 clips: shuru ka hook + har chapter (55 s, zyada se zyada 6), peeche blur, upar title, aakhir mein "Poori video channel par". `shorts/captions.txt` mein YouTube Shorts, TikTok, Instagram Reels aur Facebook ke captions + hashtags. Music nahi.
- **autopilot.bat** ab video ke baad khud shorts bhi banata hai.
- **Documentary look:** brain har 2-4 minute naqshe wala scene (purana naqsha, sunehri raaste) dalta hai; jang ke liye `battle`/`march` awaaz (door ki garaj, gore nahi).
- **Library 112:** 30 nayi *Documentary (badi tareekh)* kahaniyan apne zaviye aur hook ke saath. Aaj ki siyasat, shiddat-pasandi aur afwah wale mauzoo jaan boojh kar nahi (YouTube safety).

## 🎙️ Awaaz aur andaz (v3.5.0)
- Script ab narm, pur-sukoon kahani-go andaz mein: chhote jumle, raaz wala aaghaz, "..." par thehrao, chapter ke aakhir mein agle daur ka pul.
- Pipeline Urdu awaaz ko **documentary voice** banati hai (thori bhaari, garam, saaf, halki goonj, har scene ke baad saans jitna thehrao). `--voice-style soft` narm, `--voice-style plain` asal. Raftaar default `-8%`.
- Kisi aur channel ki awaaz ya audio kabhi istemal nahi hota: Content ID pakar leta hai.

