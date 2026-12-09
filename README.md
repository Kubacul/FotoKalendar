# FotoKalendář

**Výběr a příprava fotek do tištěných kalendářů – týdenních, měsíčních i volných.**

Ukážete složku s fotkami za celý rok a FotoKalendář je podle data pořízení sám rozřadí do týdnů nebo měsíců. Vy jen vyberete nejhezčí fotku pro každou stránku, ořízněte ji a jedním tlačítkem vyexportujete hotové soubory `000.jpg`, `001.jpg`, … přesně v rozměrech, které chce tiskárna.

Aplikace běží na vašem počítači a otevírá se v prohlížeči. Z mobilu nebo jiného počítače se k ní připojíte přes domácí síť (stačí naskenovat QR kód), takže fotky můžete vybírat společně s rodinou. Fotky nikam neodcházejí a originály zůstávají beze změny.

🐣 **[Vyzkoušejte online ukázku](https://kubacul.github.io/FotoKalendar/)** – běží rovnou v prohlížeči, bez instalace, s ukázkovými fotkami.

![Projekt kalendáře](docs/img/02-projekt.png)

## Co umí

- **Projekty**: každý kalendář má svůj rok, šablonu a složku s fotkami.
- **Šablony**:
  - týdenní (53+1), čtrnáctidenní, měsíční, dvouměsíční a volné strany,
  - přibalený katalog **57 šablon CDSM** (všechny stolní a vybrané nástěnné),
  - vlastní šablony s rozměry v mm a px.
- **Automatické řazení podle data** z EXIFu nebo z názvu souboru (WhatsApp, Pixel, …). Fotka z 19. 3. 2026 se zařadí do týdne, ve kterém je 19. 3. 2027.
- **Tři režimy řazení**:
  - rovnou do stránek,
  - po měsících,
  - netřídit.

  Přepínají se jedním kliknutím na hlavní obrazovce. Fotky bez data padají do kategorie **Nezařazené**, datum jim doplníte přímo v programu (**📅 Datum**).
- **Automatika**: **🪄 Roztřídit automaticky** (podle data nebo náhodně) a **✨ Vybrat automaticky** (všude nebo u jedné stránky; přednost mají fotky s lidmi a dobrým rozlišením). Vše jde vrátit zpět.
- **Přehlednost i pro stovky fotek**: sekce týdnů, měsíců a Nezařazených jdou sbalit, program si to pamatuje.
- **Výběr**: vybrat, vyřadit, přesunout. U každé stránky vidíte, jestli je volná, má kandidáty, nebo je vybraná.
- **Osoby**: ke každé fotce napíšete, kdo je na ní, a hned vidíte, kolikrát je kdo v kalendáři (třeba aby tam byly všechny babičky a dědové).
- **Ořez přímo v aplikaci**:
  - automatický návrh podle lidí a detailů,
  - poměr stran podle šablony nebo libovolný,
  - **živý náhled** výsledku.
- **Výplň okrajů**, když chcete jiný poměr než šablona:
  - navázání rozmazaným okolím fotky,
  - průměrná barva,
  - bílá, černá nebo vlastní barva.
- **Popisky** k fotkám s hlídáním počtu znaků podle šablony.
- **Export do tisku**: `000.jpg` (titulka) a `001…` v pořadí stránek, `popisky.txt` a `prehled.csv`.
- **Mobil, další počítače a sdílení**: více lidí najednou přes domácí síť (QR kód pro mobil), změny se průběžně ukládají a synchronizují. Hlavní počítač musí být zapnutý.
- **Režim „Jen tento počítač“** pro služební počítače – bez dotazu na firewall a práva správce.
- **Nápověda přímo v aplikaci** (funguje i bez internetu) a **automatické aktualizace** jedním tlačítkem; data zůstanou zachovaná.

## Stažení a spuštění

### Varianta A – hotový program pro Windows (doporučeno)
1. Stáhněte **[FotoKalendar-windows.zip](https://github.com/Kubacul/FotoKalendar/releases/latest/download/FotoKalendar-windows.zip)** (vždy nejnovější verze).
   Na stránce [Releases](https://github.com/Kubacul/FotoKalendar/releases) je to soubor v části **Assets**, ne *Source code (zip)*, to jsou jen zdrojové kódy.
2. Rozbalte ho do libovolné složky, třeba `Dokumenty\FotoKalendar`.
3. Spusťte `FotoKalendar.exe`. Otevře se prohlížeč s aplikací.
   - Když Windows ukáže „Systém Windows ochránil váš počítač“, klikněte na **Další informace → Přesto spustit**. Program není digitálně podepsaný.
   - Černé okno nechte otevřené, je to „server“ aplikace. Zavřením okna aplikaci ukončíte.

### Varianta B – ze zdrojových kódů (Windows, macOS, Linux)
Potřebujete Python 3.9 nebo novější.
```
pip install -r requirements.txt
python fotokalendar.py
```
Na Windows stačí dvojklik na `spustit.bat`. Chybějící knihovnu Pillow si doinstaluje sám.

## Rychlý návod

1. **+ Nový projekt**: zadejte název, rok, šablonu a složku s fotkami.
2. Fotky se rozřadí. U každé stránky klikněte na **Vybrat** u té nejlepší.
3. Kde je potřeba, klikněte na **✂ Ořez**, posuňte rámeček a uložte.
4. **⬇ Export do tisku** vytvoří složku `Do tisku – <název projektu>`. Tu nahrajete do objednávky u tiskárny.

Podrobně je vše popsané v [docs/NAVOD.md](docs/NAVOD.md). Jak přidat šablonu jiného kalendáře, najdete v [docs/SABLONY.md](docs/SABLONY.md).

| | | |
|---|---|---|
| ![Projekty](docs/img/01-projekty.png) | ![Ořez s náhledem a výplní](docs/img/03-orez.png) | ![Mobil](docs/img/05-mobil.png) |
| ![Nezařazené po měsících](docs/img/06-mesice.png) | ![Připojit další zařízení](docs/img/07-pripojit.png) | ![Export](docs/img/04-export.png) |

## Kde jsou moje data

Vedle programu vzniká složka `projekty` (výběry, ořezy, náhledy) a soubor `sablony.json` (vaše šablony). Zálohujete je prostým zkopírováním. Originální fotky se nikdy nemění.

## Licence

© 2026 Jakub Culek. **Jen pro osobní, nekomerční použití**, podrobnosti jsou v souboru [LICENSE](LICENSE).
Rozměry šablon CDSM pocházejí z veřejných stránek www.cdsm.cz a slouží jen pro informaci. Projekt není s CDSM nijak spojen. Před objednávkou si rozměry ověřte na stránce produktu.
