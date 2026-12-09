# Vydání nové verze (pro autora)

1. V `fotokalendar.py` zvyš `__version__` (např. `1.2.0`).
2. Do `CHANGELOG.md` přidej nahoru sekci `## 1.2.0 – datum` se seznamem změn.
3. Commit a push do `main`.
4. Na GitHubu *Releases → Draft a new release* → tag `1.2.0` (stejné číslo jako `__version__`) → *Publish release*.
   Název ani popis vyplňovat nemusíš.
5. Akce **Sestavení pro Windows** sama:
   - sestaví `FotoKalendar.exe` a přiloží `FotoKalendar-windows.zip` (stálý odkaz na nejnovější verzi: `releases/latest/download/FotoKalendar-windows.zip`),
   - doplní název vydání „FotoKalendář 1.2.0“ a popis podle sekce v `CHANGELOG.md`.
6. Uživatelům verze 1.1.0 a novějších se v aplikaci objeví nabídka aktualizace.

Pokud tag neodpovídá `__version__`, sestavení skončí chybou, aby nevznikla verze se špatným číslem.
