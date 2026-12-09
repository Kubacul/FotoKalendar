"""Sestaví online ukázku FotoKalendáře do složky _site (pro GitHub Pages).
Použití: python demo/build.py [cílová složka]"""
import hashlib, json, os, shutil, sys
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import fotokalendar as fk  # noqa: E402

OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "_site"))
SRC = os.path.join(ROOT, "demo", "fotky")
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(os.path.join(OUT, "demo", "t")); os.makedirs(os.path.join(OUT, "demo", "p"))

media, sets, h = {}, {}, hashlib.sha1()
# každá podsložka demo/fotky/<sada>/ = jedna ukázková sada (projekt); soubory přímo v demo/fotky = sada „Ukázkové fotky“
dirs = [(d, os.path.join(SRC, d)) for d in sorted(os.listdir(SRC)) if os.path.isdir(os.path.join(SRC, d))]
if any(f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")) for f in os.listdir(SRC)):
    dirs.insert(0, ("Ukázkové fotky", SRC))
for sada, folder in dirs:
    kdo = {}
    if os.path.exists(os.path.join(folder, "kdo.json")):
        kdo = json.load(open(os.path.join(folder, "kdo.json"), encoding="utf-8"))
    for f in sorted(os.listdir(folder)):
        if not f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            continue
        path = os.path.join(folder, f)
        m = fk.read_meta(path)
        if m["dsrc"] == "soubor":          # bez data – v ukázce pevné datum souboru
            m["date"] = "2026-10-10T12:00:00"
        rel = sada + "/" + os.path.splitext(f)[0] + ".jpg"
        for k in ("t", "p"):
            os.makedirs(os.path.join(OUT, "demo", k, sada), exist_ok=True)
        im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
        p = im.copy(); p.thumbnail((2400, 2400), Image.LANCZOS); p.save(os.path.join(OUT, "demo", "p", rel), quality=86)
        t = im.copy(); t.thumbnail((400, 400), Image.LANCZOS); t.save(os.path.join(OUT, "demo", "t", rel), quality=82)
        m["w"], m["h"] = p.size            # ukázka pracuje se zmenšenou verzí
        if kdo.get(f): m["who"] = kdo[f]
        media[rel] = {k: m[k] for k in ("w", "h", "date", "dsrc", "who") if k in m}
        sets.setdefault(sada, []).append(rel)
        h.update(rel.encode()); h.update(m["date"].encode())

tpls = [dict(t, group="Vlastní šablony") for t in fk.DEFAULT_TEMPLATES]
tpls += json.load(open(os.path.join(ROOT, "sablony_cdsm.json"), encoding="utf-8"))
data = {"version": h.hexdigest()[:10], "media": media, "sets": sets, "templates": tpls}
with open(os.path.join(OUT, "demo", "data.js"), "w", encoding="utf-8") as fh:
    fh.write("window.DEMO_DATA=" + json.dumps(data, ensure_ascii=False) + ";\n")
shutil.copy(os.path.join(ROOT, "demo", "demo.js"), os.path.join(OUT, "demo", "demo.js"))
shutil.copytree(os.path.join(ROOT, "docs"), os.path.join(OUT, "docs"))

html = open(os.path.join(ROOT, "app.html"), encoding="utf-8").read()
inject = ('<script src="demo/data.js"></script>\n'
          '<script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>\n'
          '<script src="demo/demo.js"></script>\n<script>')
assert "\n<script>\n" in html
html = html.replace("\n<script>\n", "\n" + inject + "\n", 1)
html = html.replace("<title>FotoKalendář</title>", "<title>FotoKalendář – ukázka</title>", 1)
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(html)
open(os.path.join(OUT, ".nojekyll"), "w").close()
print(f"Hotovo: {len(media)} fotek -> {OUT}")
