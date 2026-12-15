# Návod k použití FotoKalendáře

## Obsah
1. [Spuštění](#1-spuštění)
2. [Práce na mobilu, jiném počítači a sdílení](#2-práce-na-mobilu-jiném-počítači-a-sdílení)
3. [Nový projekt](#3-nový-projekt)
4. [Jak se fotky řadí](#4-jak-se-fotky-řadí)
5. [Výběr fotek](#5-výběr-fotek)
6. [Ořez](#6-ořez)
7. [Export do tisku](#7-export-do-tisku)
8. [Data, záloha, přenos na jiný počítač](#8-data-záloha-přenos-na-jiný-počítač)
9. [Řešení problémů](#9-řešení-problémů)

---

## 1. Spuštění
Tento návod najdete i přímo v aplikaci pod tlačítkem **❓ Nápověda**.

- **Windows (.exe):** spusťte `FotoKalendar.exe`.
- **Ze zdrojových kódů:** spusťte `spustit.bat`, nebo v příkazovém řádku `python fotokalendar.py`.

Otevře se černé okno a po chvíli i prohlížeč s adresou `http://localhost:8027`. Okno je server aplikace. Musí zůstat otevřené po celou dobu práce, zavřením aplikaci ukončíte.

Když je port 8027 obsazený, aplikace si sama vezme další volný (8028, …). Přesnou adresu vždy vypíše v okně.

## 2. Práce na mobilu, jiném počítači a sdílení
Ve výchozím nastavení je sdílení v domácí síti **zapnuté** – k aplikaci se může připojit mobil, tablet i jiný počítač. Na nich se nic neinstaluje, stačí prohlížeč.

> ⚠ **Hlavní počítač** (ten, kde běží černé okno) musí být po celou dobu **zapnutý a neuspaný** a okno aplikace otevřené. Fotky i výběr jsou uložené jen na něm.

Nejjednodušší je tlačítko **📱 Připojit další zařízení** (vpravo nahoře). Ukáže adresu a **QR kód**:
- **mobil / tablet:** naskenujte QR kód fotoaparátem,
- **jiný počítač:** otevřete prohlížeč a do adresního řádku napište zobrazenou adresu (např. `http://192.168.1.20:8027`).

Zaškrtnutím *otevřít rovnou tento projekt* se zařízení otevře přímo v rozpracovaném kalendáři. Na služebním počítači bez práv správce zapněte režim **Jen tento počítač** (viz Řešení problémů).

Adresu pro mobil vypíše také černé okno aplikace, třeba `http://192.168.1.20:8027`.
1. Mobil nebo jiný počítač musí být ve **stejné síti** (Wi‑Fi nebo kabel) jako hlavní počítač.
2. Adresu otevřete v prohlížeči na mobilu.
3. Když se Windows při prvním spuštění zeptají na bránu firewall, povolte přístup pro **Soukromé sítě**.

Na jednom projektu může pracovat víc lidí najednou. Změny se ukládají okamžitě a u ostatních se objeví do několika sekund (vpravo nahoře svítí 🟢 *uloženo a sdíleno*). Počítač musí po celou dobu běžet.

## 3. Nový projekt
Na úvodní stránce klikněte na **+ Nový projekt** a vyplňte:

| Pole | Význam |
|---|---|
| Název | Libovolný název, třeba *Kalendář 2028 pro babičku*. |
| Rok kalendáře | Rok, pro který kalendář tisknete. Fotky se mapují na data v tomto roce. |
| Šablona | Typ kalendáře a rozměry fotek (viz [SABLONY.md](SABLONY.md)). Pod výběrem se ukáže shrnutí. |
| Složka s fotkami | Složka, ve které máte fotky připravené. Tlačítko **Procházet…** pomůže ji najít. |
| Včetně podsložek | Načte i fotky z podsložek. |
| Řazení fotek | Viz kapitola 4. |
| Fotky bez data do Nezařazené | Fotky bez data z fotoaparátu se nezařadí podle data uložení souboru, které bývá nespolehlivé. |

Všechno jde později změnit přes **⚙ Nastavení**. Když do složky přidáte nebo z ní odeberete fotky, klikněte na **↻ Načíst složku znovu**.

## 4. Jak se fotky řadí

### Datum pořízení
1. **EXIF** – datum z fotoaparátu nebo mobilu. Je nejspolehlivější.
2. **Název souboru** – např. `IMG_20260319_153000.jpg`, `PXL_20260319…`, `IMG-20260320-WA0007.jpg`. U WhatsAppu je to datum *přijetí*, ne pořízení.
3. **Datum souboru** – poslední možnost, často nesprávné (štítek *datum: soubor*).

Datum u jakékoli fotky změníte tlačítkem **📅 Datum** (nebo kliknutím na datum či štítek pod náhledem): vyberete den v kalendáři a fotka se sama přeřadí. Okno ukáže i odkud datum pochází a umí vrátit původní. Fotky bez data mají červený štítek **⚠ chybí datum – doplnit**, data odhadnutá z názvu souboru štítek **📅 datum z názvu souboru**. Originální soubor fotky se nemění – datum se ukládá jen v projektu.

### Mapování na kalendář
Den a měsíc z fotky se přenesou do roku kalendáře. Fotka z 19. 3. 2026 tedy patří do týdne (nebo měsíce), ve kterém leží 19. 3. 2027. Narozeniny a svátky tak sedí na stejné dny.

U týdenních kalendářů je první stránka týden, ve kterém je 1. ledna. U roku 2027 je to týden 28. 12. 2026 – 3. 1. 2027.

### Režimy řazení
Režim přepnete kdykoli přepínačem **Řadit:** nad seznamem fotek (nebo v ⚙ Nastavení):
- **Podle data rovnou do stránek** – fotky se samy rozřadí do týdnů, čtrnáctidenních období nebo měsíců.
- **Podle měsíců** – nic se nepřiřazuje, v Nezařazených jsou fotky seskupené podle měsíce pořízení. Vhodné, když chcete vybírat ručně.
- **Netřídit** – všechno je v Nezařazených.

Fotky oříznuté přesně na poměr titulní strany se zařadí rovnou do sekce **Titulní strana**.

## 5. Výběr fotek
Nahoře je mřížka všech stránek:
- **zelená** – fotka je vybraná,
- **oranžová** – jsou tu kandidáti, ale nic vybraného,
- **červená** – stránka je prázdná,
- **šedá** – Nezařazené.

Kliknutím na políčko skočíte na danou stránku.

U každé fotky jsou tyto ovládací prvky:
- **Vybrat** – fotka pro tuto stránku. Na stránku jde vybrat jen jedna fotka.
- **✂ Ořez** – viz kapitola 6.
- **✕ Vyřadit** – fotka zmizí ze seznamu. Ukážete ji znovu tlačítkem *Zobrazit vyřazené*, vrátíte přes *↩ Vrátit*.
- **Přesunout do…** – přesun fotky na jinou stránku, na titulní stranu nebo do Nezařazených. U každé stránky ukazuje stav (✅ vybráno, 🟡 počet fotek, ⬜ volný).
- **Kdo je na fotce** – jména oddělená čárkou. Nahoře uvidíte přehled, kolikrát je kdo ve výběru, a pole *Hledat* najde fotky podle jména. **Kliknutím na jméno v přehledu** se ukážou jen stránky s fotkami této osoby (ostatní stránky v liště zešednou); dalším kliknutím nebo tlačítkem *✕ zrušit filtr osoby* filtr zrušíte. S *✅ Jen vybrané* uvidíte, na kterých stránkách už ta osoba ve výběru je.
- **Popisek** – objeví se u vybrané fotky (ta je větší než ostatní a v týdnu je vždy první). Pole se zalamuje, takže je vidět celý text, a ukazuje počet znaků vůči limitu šablony. Enter popisek uloží.

**📤 Přidat fotky** – nahraje fotky z právě používaného zařízení (třeba z mobilu nebo jiného počítače) rovnou do složky s fotkami projektu na hlavním počítači. Fotky se hned zařadí podle data. Umí JPG a PNG; iPhone fotky ve formátu HEIC při nahrávání obvykle sám převede na JPG. Když už ve složce fotka se stejným názvem je, uloží se nová s číslem na konci – nic se nepřepíše.

**🧩 Koláž** – když chcete na jednu stránku víc fotek, klikněte v nadpisu týdne (měsíce) na *🧩 koláž*. Vyberte rozložení (2 vedle sebe, 2 pod sebou, 1 velká + 2, 1 nahoře + 2, 3 vedle sebe, 4 v mřížce), mezery a jejich barvu. Klikněte do políčka a pak na fotku pod náhledem – vloží se do něj. Tažením fotku v políčku posunete, posuvníkem přiblížíte. Do koláže jdou fotky, které jsou v daném týdnu; fotky odjinud sem nejdřív přesuňte přes *Přesunout do…*. Hotová koláž se ukazuje v sekci stránky (tlačítko *Upravit*) a při exportu se z ní složí jeden obrázek v rozměru šablony. Program upozorní, když by některá fotka byla v tisku málo ostrá. Když místo koláže vyberete jednu fotku tlačítkem *Vybrat*, koláž se po potvrzení zruší.

**🎉 Významné dny** – u každého týdne (měsíce) se pod nadpisem ukáže, jaký významný den do něj padne, a v barevné liště má taková stránka malou tečku (žlutá = váš vlastní den; podrobnosti po najetí myší). Program sám zná státní svátky a známé dny – Velikonoce, Den matek, Den otců, Den dětí, Mikuláš, Vánoce, Silvestr a další (dají se vypnout). Přidat můžete i vlastní dny – narozeniny, jmeniny, výročí. Když u nich vyplníte rok, ukáže se, kolikáté to je, např. „Štěpán – narozeniny (4.)“. Významné dny platí pro celý projekt a vidí je všichni připojení.

Tlačítko **Jen nevybrané** skryje hotové stránky. Tlačítko **✅ Jen vybrané** ukáže finální přehled: u každé stránky jen vybranou fotku (stránky bez výběru jsou označené *nevybráno*), takže hned vidíte, jaká fotka bude na jakém týdnu nebo měsíci.

Barevná lišta se stránkami nahoře zůstává při posouvání vidět i na mobilu, takže pořád víte, které stránky jsou ještě volné. Kliknutím na stránku v liště na ni skočíte.

**Automatika:**
- **🪄 Roztřídit automaticky** – nezařazené fotky rozdělí do stránek *podle data pořízení* (fotky bez data zůstanou stranou) nebo *náhodně* (rovnoměrně, nejdřív do prázdných stránek). Hodí se hlavně v režimech *po měsících* a *netřídit*.
- **✨ Vybrat automaticky** – na všech stránkách bez výběru vybere nejvhodnější fotku; u jedné stránky tlačítko **✨ vybrat** v nadpisu. Přednost mají fotky s lidmi (a s těmi, kdo jsou ve výběru zatím méně – vyplňte *Kdo je na fotce*), s dostatečným rozlišením, s datem z fotoaparátu a už oříznuté. Ručně vybrané fotky se nemění.
- Po každé automatické akci se objeví tlačítko **↶ Vrátit zpět**.

**Sbalování:** kliknutím na nadpis týdne, měsíce, titulní strany nebo Nezařazených sekci sbalíte (▸) a rozbalíte (▾). V Nezařazených jdou sbalit i jednotlivé měsíce. Tlačítka **⊟ Sbalit vše** a **⊞ Rozbalit vše** působí na celý projekt. Program si sbalené sekce pamatuje; kliknutí na políčko v mřížce nahoře sekci samo rozbalí.

## 6. Ořez
Ořez nemění originál, ukládá se jen rámeček. Při exportu se fotky oříznou podle něj. Fotky bez ručního ořezu se oříznou automatickým návrhem.

V okně ořezu najdete:
- **Rámeček** – posunete tažením, velikost měníte za rohy.
- **✨ Navrhnout automaticky** – najde výřez s lidmi a detaily a mírně preferuje horní část fotky.
- **⤢ Co největší** – největší možný výřez ve zvoleném poměru.
- **Poměr stran** – výchozí je podle šablony (doporučeno). Lze přepnout na titulku, původní poměr fotky, 1:1, 3:2, 4:3, 16:9 a další, **Volný** nebo **Vlastní…** (např. 5:4).
- **Výplň okrajů** – když má výřez jiný poměr než šablona, doplní se okraje:
  - *Navázat rozmazaným okolím* (doporučeno) – okolí fotky rozmazané, plynule navazuje,
  - *Průměrná barva fotky*,
  - *Bílá*, *Černá*, *Vlastní barva*.
- **Náhled výsledku** – přesně to, co půjde do tisku.
- Údaj **výřez … px** upozorní, když má výřez méně pixelů, než šablona doporučuje. Fotka pak může být v tisku méně ostrá.

## 7. Export do tisku
Tlačítko **⬇ Export do tisku** nejdřív ukáže, které stránky ještě nemají fotku. Po spuštění vytvoří složku (výchozí umístění je `<složka s fotkami>\Do tisku – <název projektu>`, změníte ho v Nastavení) a v ní:

- `000.jpg` – titulní strana (pokud ji šablona má),
- `001.jpg`, `002.jpg`, … – fotky v pořadí stránek, oříznuté na rozměr šablony (u velkých fotek nejvýš na dvojnásobek požadovaných pixelů),
- `popisky.txt` – popisky v pořadí stránek, jeden na řádek,
- `prehled.csv` – tabulka stránek, souborů, popisků a osob (otevřete v Excelu).

Průběh exportu ukazuje okénko v pravém dolním rohu, mezitím můžete dál pracovat. Po dokončení okénko oznámí počet fotek a nabídne tlačítko **📂 Otevřít složku**, které otevře složku na počítači, kde aplikace běží.

Tyto soubory pak nahrajete do objednávky u tiskárny, třeba v asistované objednávce u CDSM.

## Aktualizace
Aplikace si při otevření sama zjistí na GitHubu, jestli nevyšla nová verze. Pokud ano, nahoře se objeví pruh s tlačítkem **⬇ Stáhnout a nainstalovat**:
1. Aplikace stáhne novou verzi (je potřeba internet),
2. nahradí program – **projekty, výběry, ořezy, vlastní šablony i nastavení zůstanou**,
3. sama se restartuje a stránka se načte znovu. Připojená zařízení stačí obnovit.

Aktualizaci lze spustit jen na hlavním počítači (tam, kde běží černé okno). Ručně ověříte novou verzi odkazem *Zkontrolovat aktualizace* v patičce úvodní stránky. Pokud automatická aktualizace selže (např. firemní síť blokuje GitHub), stáhněte zip ručně a nahraďte jím `FotoKalendar.exe`.

## 8. Data, záloha, přenos na jiný počítač
- `projekty\<projekt>\project.json` – výběr, ořezy, popisky, osoby,
- `projekty\<projekt>\cache\` – náhledy (dají se smazat, vytvoří se znovu),
- `sablony.json` – vaše vlastní šablony.

Na jiný počítač stačí zkopírovat celou složku programu. Když tam mají fotky jinou cestu, opravte ji v **⚙ Nastavení → Složka s fotkami**.

## 9. Řešení problémů

**Windows chtějí povolit přístup k síti / práva správce (služební počítač).** Klikněte na **Zrušit** – aplikace na tomto počítači funguje dál, jen nepůjde otevřít z mobilu. Aby se Windows už neptaly, zapněte na úvodní stránce **Nastavení aplikace → Jen tento počítač** a aplikaci restartujte, nebo ji spouštějte přes `FotoKalendar - jen tento pocitac.bat` (u verze ze zdrojových kódů `python fotokalendar.py --local`).

**Mobil se nepřipojí.**
1. Ověřte, že je mobil na stejné Wi‑Fi (ne na mobilních datech nebo síti pro hosty).
2. Povolte FotoKalendář ve firewallu Windows pro soukromé sítě.
3. Zkuste adresu z okna aplikace opsat přesně, včetně čísla portu.

**Fotky se zařadily špatně.** Podívejte se na štítek u data. *datum: soubor* nebo *datum: nazev* znamená odhad. Klikněte na datum a opravte ho.

**Nezobrazují se nové fotky.** Klikněte na **↻ Načíst složku znovu**.

**Windows hlásí „ochránil váš počítač“.** Program není digitálně podepsaný. Klikněte na *Další informace → Přesto spustit*.

**Fotky z mobilu ve formátu HEIC.** Převeďte je na JPG, například přímo v telefonu nastavením fotoaparátu na „nejkompatibilnější“.
