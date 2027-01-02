# v3.8.0 (2027-01-02): Chalta background

Sab tabdeeliyan izafi hain; koi purana function, button ya setting nahi badla.

## Badli hui files
- `index.html`
  - Pehle `<style>` block ke aakhir mein `html.fx-on` wali CSS (sirf jab background chal raha ho): `#fxBg` canvas (fixed, peeche, pointer-events none), body transparent, side bar / top bar / cards par halka dark parda taake likhai saaf parhi jaye.
  - `APP_VERSION` 3.7.0 se 3.8.0.
  - Aakhir mein naya `<script>` block (v3.8.0): `shaders@4.0.4` ka vanilla JS API (`createShader`, `isWebGPUSupported`) `https://cdn.jsdelivr.net/npm/shaders@4.0.4/dist/js/bundle.js` se `import()`. Effect: `MeshGradient` (6 tez rang: gulabi, jamni, neela, hara, peela, narangi) + upar `Aurora` (`blendMode: screen`, opacity 0.6). `disableTelemetry: true`.
  - Settings ke aakhir mein "Chalta background" card aur switch (localStorage `fvs_fxBg`: `1`/`0`; khali ho to WebGPU + bina reduced motion par ON).
  - Fallback: `navigator.gpu` na ho to library load hi nahi hoti; CDN / import / GPU fail (`onError`) ya 8 second mein pehla frame na aaye to canvas hata kar purana background.
  - `visibilitychange` par `pause()` / `resume()`; `prefers-reduced-motion` par ek frame ke baad `pause()` (ruki hui tasveer), aur default OFF.
  - Resolution: canvas chhota bana kar CSS `scale` se poori screen; asal pixel ratio 1x tak. FPS: library khud ~60 fps par rokti hai (is ki public API mein FPS hadd nahi).
- `version.json` — 3.8.0, Roman Urdu notes.
- `README.md` — "Naya kya hai (v3.8.0)" hissa.
- `CHANGES-3.8.0.md` — yeh file.
- `sw.js` — nahi badla: yeh sirf apni origin cache karta hai, CDN wali file seedha network (aur browser ki HTTP cache, `immutable`) se aati hai. Offline par import fail = saada background.
- `classic.html` — nahi badla (is mein Settings nahi, switch ke liye naya UI banana parta).

## Jaanch
- `node --check` har inline script par (15) — pass.
- jsdom: `navigator.gpu` na ho to page bina naye error ke khulta hai (sirf purana `addColorStop` canvas stub wala error, jo 3.7.0 mein bhi hai), switch mojood aur disabled, canvas nahi bana. Nakli (mock) library ke saath: MeshGradient+Aurora bana, `fx-on` laga, tab chhupne par pause / wapas resume, switch OFF par `destroy` aur canvas hata.
- Asal WebGPU browser mein abhi nahi dekha (sandbox mein GPU browser nahi).
