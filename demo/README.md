# Online ukázka

Ukázková verze FotoKalendáře, která běží celá v prohlížeči (bez instalace a bez serveru):
**https://kubacul.github.io/FotoKalendar/**

- `demo/demo.js` – nahrazuje serverové API (`api/...`) v prohlížeči; stav se ukládá do `localStorage`, export se stáhne jako ZIP.
- `demo/build.py` – sestaví web do `_site/` (náhledy fotek, `data.js`, `index.html` = `app.html` + demo skript).
- `demo/fotky/<sada>/` – ukázkové fotky. **Každá podsložka = jedna ukázková sada** (projekt v ukázce).
  Volitelný `kdo.json` v podsložce (`{"soubor.jpg": "Micka, Rexík"}`) předvyplní pole „kdo je na fotce“.
  Fotky bez data v EXIF ani v názvu se v ukázce chovají jako „bez data“ (jdou do Nezařazené).
  Používejte jen fotky, které se smějí volně šířit (vlastní, Pexels, Unsplash, Pixabay…), bez lidí.

Web se nasazuje automaticky (`.github/workflows/pages.yml`) po každé změně v `main`.
Jednorázově je potřeba v repozitáři zapnout **Settings → Pages → Source: GitHub Actions**.

Lokální vyzkoušení: `python demo/build.py` a pak `python -m http.server -d _site`.
