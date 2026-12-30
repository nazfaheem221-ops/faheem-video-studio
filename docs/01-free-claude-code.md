# free-claude-code — Claude Code app free models ke saath

Official repo (sirf yahi istemal karein, nakli copies se bachein): https://github.com/Alishahryar1/free-claude-code

## Yeh kya hai
- Aap ke PC par ek chhota proxy (localhost:8082) jo Claude Code ki requests free models ko bhejta hai.
- **Andar Claude nahi hota**: NVIDIA Nemotron (default), DeepSeek, Kimi, GLM, Gemini ya OpenRouter ke free models.
- Coding ke liye kaafi achha. License AGPL-3.0, Anthropic ka product nahi.

## Windows par setup (README ke mutabiq)
1. Python 3.14 aur `uv` install karein, aur Claude Code.
2. Repo ke README mein Windows wala install command chalayein (PowerShell).
3. `fcc-server` chalayein, Admin UI kholein, free **NVIDIA NIM** key (build.nvidia.com) ya OpenRouter key daalein.
4. `claude` ki jagah `fcc-claude` chalayein.

## Is studio mein kaam
Is repo ke folder mein `fcc-claude` chala kar kahein, masalan:
- "dashboard mein naya tab banao jo thumbnail prompt alag dikhaye"
- "make_episode.py mein har scene ke darmiyan fade lagao"

Note: chhote local models (1B se kam) tool calls nahi kar paate; free cloud model behtar hai.

## Video dashboard ko FCC brain se chalana
1. Laptop par Free Claude Code chalayein. Admin UI mein apna Kimi model chunein (masalan Kimi Code key ho to `kimi_code/k3`), aur **Fallback Models** mein `ollama/qwen2.5:3b` daal dein.
2. Dashboard kholein, Settings mein **Brain** = "free-claude-code" chunein.
3. **FCC address** `http://127.0.0.1:8082/v1` rehne dein, **FCC model** mein wahi naam likhein jo Admin UI mein hai.
4. Gemini key bhi daal dein: FCC band ho to dashboard khud Gemini par chala jata hai.
5. Agar browser localhost rok de ("FCC se rabta nahi hua"), to `index.html` ko laptop par download kar ke seedha kholein.

Note: Kimi Code plan ki shartein usay "personal interactive coding-agent" ke liye kehti hain (FCC README). Episode likhwane ke liye Kimi API key (`kimi/`) ya koi free model zyada mehfooz hai.
