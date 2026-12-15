# Změny

## 1.11.2 – 2026-12-15
- **Vybraná fotka je větší** a v sekci týdne je vždy první; na mobilu přes celou šířku.
- **Popisek je vidět celý** – pole se zalamuje na více řádků podle délky textu a ukazuje počet znaků vůči limitu šablony (např. 60 / 83). Enter popisek uloží.

## 1.11.1 – 2026-12-13
- **Oprava aktualizací:** když program zkontroloval aktualizace hned po vydání nové verze (GitHub ještě připravoval balíček ke stažení), ukazoval novou verzi bez tlačítka *Stáhnout a nainstalovat* až 6 hodin. Teď napíše, že se verze připravuje, a za pár minut to zkusí znovu (nebo tlačítkem *↻ Zkontrolovat znovu*).

## 1.11.0 – 2026-12-13
- **🎉 Významné dny:** u týdnů a měsíců se ukáže, jaký významný den do nich padne (pod nadpisem stránky a tečkou v barevné liště). Program zná státní svátky a známé dny včetně pohyblivých (Velikonoce, Den matek, Den otců, 1. advent…) a dají se doplnit vlastní – narozeniny, jmeniny, výročí; s rokem narození ukáže i kolikáté.

## 1.10.1 – 2026-12-09
- **Tlačítko Zpět v prohlížeči / na mobilu** zavře otevřený detail fotky nebo okno (ořez, koláž, datum…) a nechá vás v projektu – už neskočí na předchozí stránku. U rozdělaného ořezu nebo koláže se nejdřív zeptá, jestli zavřít bez uložení.
- **Ořez:** ztmavne jen část fotky mimo výřez, ovládání (poměr stran, výplň okrajů) zůstává světlé.

## 1.10.0 – 2026-12-09
- **🧩 Koláž:** víc fotek na jednu stránku – 6 rozložení (2–4 fotky), nastavitelné mezery a jejich barva, posun a přiblížení fotky v každém políčku, živý náhled. Export z koláže složí jeden obrázek v rozměru šablony; v přehledu osob se počítají i fotky z koláží.

## 1.9.1 – 2026-12-09
- **Filtr podle osoby:** kliknutím na jméno v přehledu osob se ukážou jen stránky s fotkami, kde ta osoba je; ostatní stránky v liště zešednou.
- **Tlačítko ↑ Nahoru:** po odscrollování dolů se vlevo dole objeví plovoucí tlačítko pro rychlý návrat nahoru.

## 1.9.0 – 2026-12-09
- **📤 Přidat fotky:** fotky jde nahrát přímo z mobilu nebo jiného připojeného zařízení – uloží se do složky projektu na hlavním počítači a hned se zařadí podle data. Nic se nepřepíše (stejný název dostane číslo).

## 1.8.0 – 2026-12-09
- **✅ Jen vybrané:** finální přehled – u každé stránky jen vybraná fotka, takže je hned vidět, co bude na kterém týdnu/měsíci.
- **Plovoucí lišta stránek na mobilu:** barevná mřížka týdnů zůstává nahoře i při posouvání, kliknutí na stránku na ni skočí (a neschová ji pod lištu).
- **Online ukázka** v prohlížeči: https://kubacul.github.io/FotoKalendar/

## 1.7.0 – 2026-12-09
- **🪄 Roztřídit automaticky:** nezařazené fotky rozdělí do stránek podle data pořízení, nebo náhodně (rovnoměrně, nejdřív do prázdných stránek).
- **✨ Vybrat automaticky:** doplní vybranou fotku na všech stránkách bez výběru – nebo jen na jedné tlačítkem *✨ vybrat* v jejím nadpisu. Přednost mají fotky s lidmi (a s těmi, kdo jsou ve výběru zatím méně), s dostatečným rozlišením a datem z fotoaparátu.
- Obě akce jdou hned vrátit tlačítkem *↶ Vrátit zpět*.

## 1.6.1 – 2026-12-09
- Oprava: po automatické aktualizaci se program .exe sám znovu nespustil (nový proces dědil dočasnou složku starého). Při přechodu z 1.6.0 je ještě potřeba spustit program jednou ručně, další aktualizace už restartují samy.
- Deník `fotokalendar.log` vedle programu (průběh aktualizací, chyby při spuštění).

## 1.6.0 – 2026-12-09
- **Sbalitelné sekce:** každý týden/měsíc, titulní strana i Nezařazené (a jejich měsíční skupiny) jdou kliknutím na nadpis sbalit a rozbalit; tlačítka *Sbalit vše / Rozbalit vše*. Program si stav pamatuje.
- **Řazení přímo na hlavní obrazovce:** přepínač *Řadit: do stránek / po měsících / netřídit* nad seznamem (už ne jen v Nastavení).

## 1.5.0 – 2026-12-09
- **Úprava data přímo v programu:** u každé fotky tlačítko *📅 Datum* (kalendář pro výběr data, zdroj data, vrácení původního). Fotky bez data mají výrazný štítek *⚠ chybí datum – doplnit*, odhadnutá data (z názvu souboru) jsou označená.

## 1.4.1 – 2026-12-09
- **Automatická aktualizace:** tlačítko *⬇ Stáhnout a nainstalovat* stáhne novou verzi, nahradí program (projekty, výběry a šablony zůstanou) a aplikaci sám restartuje.
- Okno **Připojit další zařízení** počítá i s jiným počítačem (stačí prohlížeč) a výrazně upozorňuje, že hlavní počítač musí zůstat zapnutý.

## 1.3.0 – 2026-12-09
- Tlačítko **📱 Připojit mobil**: adresa pro ostatní zařízení s **QR kódem**, volba „otevřít rovnou tento projekt“, rady při potížích. V režimu *Jen tento počítač* nabídne povolení sdílení.
- **❓ Nápověda** přímo v aplikaci (návod a popis šablon), funguje i bez internetu.

## 1.2.0 – 2026-12-09
- Nový režim **Jen tento počítač** (Nastavení aplikace na úvodní stránce, nebo spouštěč `FotoKalendar - jen tento pocitac.bat`): aplikace se neotevírá do sítě, takže Windows nežádají povolení brány firewall ani práva správce – vhodné pro služební počítače. Sdílení na mobil je v tomto režimu vypnuté.

## 1.1.0 – 2026-12-09
- Export do tisku ukazuje průběh (ukazatel v rohu obrazovky) a po dokončení oznámí výsledek s tlačítkem **📂 Otevřít složku**.
- Kontrola aktualizací: aplikace sama zjistí novou verzi na GitHubu a nabídne stažení; ruční kontrola odkazem v patičce úvodní stránky.

## 1.0.0 – 2026-12-09
První veřejná verze.
- Projekty (rok, šablona, složka s fotkami), sdílení přes Wi‑Fi na mobil.
- Šablony: týdenní, čtrnáctidenní, měsíční, dvouměsíční a volné strany; katalog 57 šablon CDSM.
- Automatické řazení podle data z EXIFu nebo z názvu souboru, ruční oprava data.
- Režimy řazení: podle data do stránek / podle měsíců / netřídit; kategorie Nezařazené.
- Výběr fotky pro stránku, vyřazení, přesun, jména osob se statistikou, popisky.
- Ořez v aplikaci s automatickým návrhem, volbou poměru stran a živým náhledem.
- Výplň okrajů při jiném poměru: rozmazané okolí, průměrná barva, bílá, černá, vlastní barva.
- Export do tisku: 000.jpg (titulka), 001…, popisky.txt, prehled.csv.
