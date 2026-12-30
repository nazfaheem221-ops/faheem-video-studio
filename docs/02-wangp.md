# WanGP — apne PC par bilkul free video

Official: https://github.com/deepbeepmeep/WanGP (website wangp.ai)

## Zaroorat
- NVIDIA (GTX 10xx se RTX 50xx) ya AMD graphics card.
- Kuch models 4 GB VRAM + 8 GB RAM par, behtar 6 GB+ VRAM. 12 GB+ par bare (14B) models.
- 32 GB RAM aur SSD se kaafi farq parta hai.
- **Abhi wale 8 GB PC (bina graphics card) par nahi chalega.**

## Install (Windows)
1. Repo download / `git clone https://github.com/deepbeepmeep/WanGP.git`
2. `scripts\install.bat` chalayein, phir `scripts\run.bat`.
3. Browser mein WanGP khulega. Guides tab se recommended model chunein.

## Kaun sa model
| Kaam | Model | VRAM |
|---|---|---|
| Tez drafts | LTX distilled | 6-8 GB |
| Text se video | Wan 2.1 T2V 1.3B | 6 GB |
| Tasveer se video | Wan 2.2 I2V / Wan Fun InP 1.3B | 6 GB+ |
| Behtar quality | Wan 14B models | 12 GB+ |

## Is studio ke saath
1. Dashboard se `episode.json` download.
2. `python pipeline\wangp_batch.py episode.json --out meri-episode`
3. `prompts_all.txt` WanGP mein paste (one prompt per line), ya har scene ki tasveer + `scenes\001.txt` se image-to-video.
4. Clips `meri-episode\clips\001.mp4 ...` naam se rakhein, phir `make_episode.py`.

## Andaza (8 GB GPU, 32 GB RAM)
- Ek 5 second clip: tez model se 1-2 minute, Wan quality se ~9-15 minute.
- 20 minute episode (~240 clips): tez models se ~1 din, Wan se ~3 din, laptop chalta rahe to. (Andaza, test nahi.)
