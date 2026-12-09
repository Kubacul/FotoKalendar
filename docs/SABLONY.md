# Šablony

Šablona určuje typ kalendáře a rozměry fotek. FotoKalendář podle ní:
- rozřadí fotky do stránek,
- nastaví poměr stran ořezu,
- hlídá rozlišení,
- vyexportuje fotky ve správné velikosti.

## Typy

| Typ | Stránky | Řazení podle data |
|---|---|---|
| Týdenní | obvykle 53 | týden pondělí–neděle, první je týden s 1. lednem |
| Čtrnáctidenní | obvykle 27 | dvoutýdenní období |
| Měsíční | 12 | měsíc |
| Dvouměsíční | 6 | dvojice měsíců |
| Volné strany | libovolně | neřadí se, vše jde do Nezařazených |

## Katalog CDSM
Soubor `sablony_cdsm.json` obsahuje 57 šablon z www.cdsm.cz:
- **všechny stolní kalendáře**: SKN-01 až SKN-39, dětské čtrnáctidenní a stojánkové roční,
- **vybrané nástěnné**: týdenní NKN-73, NKN-74 a NKN-101, rodinný týdenní plánovač, trhací týdenní, čtrnáctidenní NKN-71, NKN-72, NKN-100 a NKN-134, měsíční NKN-01 a NKN-80.

Katalogové šablony nejde přímo měnit. Odkaz **kopírovat a upravit** z nich ale vytvoří vaši vlastní šablonu.

Omezení:
- Activity kalendáře (SKN-23 až 25, 27) a rodinný plánovač mají kromě hlavní fotky ještě malé fotky. FotoKalendář řeší jen hlavní fotku.
- Kalendáře s více fotkami na jedné stránce (např. dvouměsíční NKN-115) zatím podporované nejsou.
- Rozměry si před objednáním vždy ověřte na stránce produktu, výrobce je může změnit.

## Jak přidat šablonu z CDSM (nebo jiné tiskárny)
1. Na stránce produktu najděte tabulku **Příprava fotografií** a vyberte formát, třeba A4.
2. Ve FotoKalendáři klikněte na **+ Nová šablona** a vyplňte:
   - **Typ a počet stran**: podle údaje *Počet fotografií*. Například „53 + 1“ znamená týdenní, 53 stran + titulka.
   - **Fotka – mm / px**: větší z hodnot **Sudá** a **Lichá**. U CDSM často bývá vyplněná jen jedna z nich.
   - **Titulka – mm / px**: hodnota **Titulní**.
   - **Popisek max. znaků**: pokud ho tiskárna uvádí.
3. Pokud znáte jen milimetry, tlačítko **= 300 dpi** dopočítá pixely.

Rozměry se vždy zadávají jako **šířka × výška**.

## Formát souboru (pro pokročilé)
Vlastní šablony se ukládají do `sablony.json` vedle programu:
Komentáře `//` slouží jen pro vysvětlení – do souboru je nepište.
```json
{
  "id": "muj-kalendar",
  "name": "Můj týdenní kalendář",
  "type": "weekly",            // weekly | biweekly | monthly | bimonthly | free
  "count": 53,
  "slot":  {"w_mm": 116, "h_mm": 130, "w_px": 1083, "h_px": 1214},
  "title": {"w_mm": 200, "h_mm": 138, "w_px": 2362, "h_px": 1630},   // nebo null
  "caption_max": 83,           // nebo null
  "note": ""
}
```
