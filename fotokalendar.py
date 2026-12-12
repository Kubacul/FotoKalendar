# -*- coding: utf-8 -*-
"""FotoKalendář – lokální aplikace pro výběr a přípravu fotek do kalendářů.
(c) 2026 Jakub Culek – jen pro osobní použití, viz LICENSE.
Spuštění: py fotokalendar.py   (nebo spustit.bat)
Potřebuje: Python 3.9+ a Pillow (pip install pillow).
"""
import datetime as dt, hashlib, io, json, os, re, socket, sys, threading, time, traceback, urllib.parse, webbrowser
import http.server
try:
    from PIL import Image, ImageOps, ImageFilter, ImageEnhance
except ImportError:
    print("Chybí knihovna Pillow. Nainstaluj: py -m pip install pillow"); input("Enter pro konec"); sys.exit(1)
Image.MAX_IMAGE_PIXELS = 400_000_000

__version__ = "1.11.1"
FROZEN = getattr(sys, "frozen", False)
# RES = přibalené soubory (app.html, katalog šablon); APP = složka pro data uživatele (projekty, vlastní šablony)
RES = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
APP = os.path.dirname(sys.executable) if FROZEN else os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(APP, "projekty")
TPL_FILE = os.path.join(APP, "sablony.json")
PORT = int(os.environ.get("FOTOKAL_PORT", "8027"))
CONFIG_FILE = os.path.join(APP, "nastaveni.json")

def app_config():
    c = {"jen_tento_pc": False}
    try:
        with open(CONFIG_FILE, encoding="utf-8") as f:
            c.update(json.load(f))
    except Exception:
        pass
    return c

# Jen tento počítač = server poslouchá jen na 127.0.0.1 → Windows se neptají na firewall ani admin práva
LOCAL_ONLY = "--local" in sys.argv or "--jen-tento-pc" in sys.argv or bool(app_config().get("jen_tento_pc"))
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".heic")
os.makedirs(PROJ, exist_ok=True)
LOCKS = {}
GLOCK = threading.Lock()
EXPORTS = {}

def lock_for(pid):
    with GLOCK:
        return LOCKS.setdefault(pid, threading.RLock())

def jload(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def jsave(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)

# ---------------- šablony ----------------
DEFAULT_TEMPLATES = [
    {"id": "mesicni-a4", "name": "Měsíční – vlastní rozměry (12+1)", "type": "monthly", "count": 12,
     "slot": {"w_mm": 210, "h_mm": 148, "w_px": 2480, "h_px": 1748},
     "title": {"w_mm": 210, "h_mm": 148, "w_px": 2480, "h_px": 1748}, "caption_max": 80, "note": "uprav rozměry podle tiskárny"},
    {"id": "volne-ctverec", "name": "Volné strany – čtverec (24)", "type": "free", "count": 24,
     "slot": {"w_mm": 150, "h_mm": 150, "w_px": 1772, "h_px": 1772}, "title": None, "caption_max": 100, "note": ""},
]

CATALOG_FILE = os.path.join(RES, "sablony_cdsm.json")

def user_templates():
    t = jload(TPL_FILE, None)
    if t is None:
        t = DEFAULT_TEMPLATES
        jsave(TPL_FILE, t)
    return t

def templates():
    """Vlastní šablony + katalog CDSM (katalog jen pro čtení)."""
    own = user_templates()
    ids = {x["id"] for x in own}
    for x in own:
        x.setdefault("group", "Vlastní šablony")
    return own + [x for x in jload(CATALOG_FILE, []) if x["id"] not in ids]

MONTHS = ["leden", "únor", "březen", "duben", "květen", "červen", "červenec", "srpen", "září", "říjen", "listopad", "prosinec"]

def make_slots(tpl, year):
    slots = []
    t = tpl["type"]; n = int(tpl.get("count") or 0)
    if t == "weekly":
        j1 = dt.date(year, 1, 1)
        start = j1 - dt.timedelta(days=j1.weekday())
        for i in range(n):
            m = start + dt.timedelta(weeks=i); s = m + dt.timedelta(days=6)
            wk = m.isocalendar()[1]
            rng = f"{m.day}. {m.month}.–{s.day}. {s.month}. {s.year}" if m.year == s.year else f"{m.day}. {m.month}. {m.year}–{s.day}. {s.month}. {s.year}"
            slots.append({"id": str(i + 1), "label": f"Týden {wk}", "sub": rng, "from": m.isoformat(), "to": s.isoformat()})
    elif t == "biweekly":
        j1 = dt.date(year, 1, 1)
        start = j1 - dt.timedelta(days=j1.weekday())
        for i in range(n):
            m = start + dt.timedelta(weeks=2 * i); s = m + dt.timedelta(days=13)
            w1 = m.isocalendar()[1]; w2 = (m + dt.timedelta(days=7)).isocalendar()[1]
            rng = f"{m.day}. {m.month}.–{s.day}. {s.month}. {s.year}" if m.year == s.year else f"{m.day}. {m.month}. {m.year}–{s.day}. {s.month}. {s.year}"
            slots.append({"id": str(i + 1), "label": f"Týdny {w1}–{w2}", "sub": rng, "from": m.isoformat(), "to": s.isoformat()})
    elif t == "bimonthly":
        for i in range(n):
            m1 = (2 * i) % 12; y = year + (2 * i) // 12
            a = dt.date(y, m1 + 1, 1); m3 = m1 + 2; b = (dt.date(y + (m3 > 11), m3 % 12 + 1, 1) - dt.timedelta(days=1))
            slots.append({"id": str(i + 1), "label": f"{MONTHS[m1].capitalize()}–{MONTHS[(m1 + 1) % 12]} {y}", "sub": "", "from": a.isoformat(), "to": b.isoformat()})
    elif t == "monthly":
        for i in range(n):
            mth = i % 12; y = year + i // 12
            a = dt.date(y, mth + 1, 1); b = (dt.date(y + (mth == 11), (mth + 1) % 12 + 1, 1) - dt.timedelta(days=1))
            slots.append({"id": str(i + 1), "label": f"{MONTHS[mth].capitalize()} {y}", "sub": "", "from": a.isoformat(), "to": b.isoformat()})
    else:
        for i in range(n):
            slots.append({"id": str(i + 1), "label": f"Strana {i + 1}", "sub": "", "from": None, "to": None})
    return slots

def natural_slot(datestr, slots, year, tpl):
    if not datestr or tpl["type"] == "free":
        return None
    d = dt.date.fromisoformat(datestr[:10])
    for y in (year, year - 1, year + 1):
        try:
            c = dt.date(y, d.month, d.day)
        except ValueError:
            c = dt.date(y, d.month, 28)
        for s in slots:
            if s["from"] and s["from"] <= c.isoformat() <= s["to"]:
                return s["id"]
    return None

# ---------------- fotky ----------------
RX = [
    (re.compile(r"(?<!\d)(20\d{2})(\d{2})(\d{2})[_-]?(\d{2})(\d{2})(\d{2})"), "dt"),
    (re.compile(r"(?<!\d)(20\d{2})[-_.]?(\d{2})[-_.]?(\d{2})(?!\d)"), "d"),
    (re.compile(r"(?<!\d)(1[3-9]\d{11})(?!\d)"), "ms"),
]

def date_from_name(name):
    for rx, kind in RX:
        m = rx.search(name)
        if not m:
            continue
        try:
            if kind == "ms":
                return dt.datetime.fromtimestamp(int(m.group(1)) / 1000).strftime("%Y-%m-%dT%H:%M:%S")
            y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if kind == "dt":
                hh, mi, ss = int(m.group(4)), int(m.group(5)), int(m.group(6))
                return dt.datetime(y, mo, d, hh, mi, ss).strftime("%Y-%m-%dT%H:%M:%S")
            return dt.datetime(y, mo, d, 12).strftime("%Y-%m-%dT%H:%M:%S")
        except ValueError:
            continue
    return None

def read_meta(path):
    im = Image.open(path)
    w, h = im.size
    ex = im.getexif()
    if ex.get(0x0112) in (5, 6, 7, 8):
        w, h = h, w
    d = None
    try:
        sub = ex.get_ifd(0x8769)
        d = sub.get(36867) or sub.get(36868)
    except Exception:
        pass
    d = d or ex.get(306)
    iso, src = None, None
    if d:
        try:
            iso = dt.datetime.strptime(str(d).strip()[:19], "%Y:%m:%d %H:%M:%S").strftime("%Y-%m-%dT%H:%M:%S"); src = "exif"
        except ValueError:
            pass
    if not iso:
        iso = date_from_name(os.path.basename(path)); src = "nazev" if iso else None
    if not iso:
        iso = dt.datetime.fromtimestamp(os.path.getmtime(path)).strftime("%Y-%m-%dT%H:%M:%S"); src = "soubor"
    return {"w": w, "h": h, "date": iso, "dsrc": src}

def pdir(pid):
    return os.path.join(PROJ, pid)

def scan(pid, proj):
    src = proj["source"]
    cache = pdir(pid)
    media = jload(os.path.join(cache, "media.json"), {})
    found = {}
    if os.path.isdir(src):
        walker = os.walk(src) if proj.get("recursive") else [(src, [], os.listdir(src))]
        for root, dirs, files in walker:
            if proj.get("recursive"):
                dirs[:] = [d for d in dirs if not d.startswith("Do tisku")]
            for f in files:
                if not f.lower().endswith(IMG_EXT):
                    continue
                full = os.path.join(root, f)
                rel = os.path.relpath(full, src).replace("\\", "/")
                st = os.stat(full)
                key = f"{st.st_size}-{int(st.st_mtime)}"
                old = media.get(rel)
                if old and old.get("key") == key:
                    found[rel] = old; continue
                try:
                    m = read_meta(full)
                except Exception as e:
                    print("Nelze načíst", full, e); continue
                m["key"] = key; m["size"] = st.st_size
                found[rel] = m
    jsave(os.path.join(cache, "media.json"), found)
    return found

def oriented(path, draft=None):
    im = Image.open(path)
    if draft and im.format == "JPEG":
        im.draft("RGB", draft)
    im = ImageOps.exif_transpose(im)
    if im.mode not in ("RGB", "L"):
        im = im.convert("RGB")
    return im

SEM = threading.Semaphore(3)
PREFETCH = set()

def prefetch(pid, proj):
    if pid in PREFETCH:
        return
    PREFETCH.add(pid)
    def run():
        try:
            for rel in list(jload(os.path.join(pdir(pid), "media.json"), {})):
                try: cache_img(pid, proj, rel, "t")
                except Exception as e: print("Náhled se nepovedl:", rel, e)
        finally:
            PREFETCH.discard(pid)
    threading.Thread(target=run, daemon=True).start()

def cache_img(pid, proj, rel, kind):
    media = jload(os.path.join(pdir(pid), "media.json"), {})
    m = media.get(rel)
    if not m:
        return None
    hsh = hashlib.md5((rel + m["key"]).encode()).hexdigest()[:16]
    d = os.path.join(pdir(pid), "cache"); os.makedirs(d, exist_ok=True)
    out = os.path.join(d, f"{kind}_{hsh}.jpg")
    if not os.path.exists(out):
      with SEM:
       if not os.path.exists(out):
        im = oriented(os.path.join(proj["source"], rel), (1600, 1600))
        im.thumbnail((400, 400) if kind == "t" else (1600, 1600), Image.LANCZOS)
        im.convert("RGB").save(out + ".tmp", "JPEG", quality=80 if kind == "t" else 86)
        os.replace(out + ".tmp", out)
    return out

# ---------------- automatický ořez ----------------
_CASCADE = None
def faces(im):
    global _CASCADE
    try:
        import cv2, numpy as np
    except Exception:
        return []
    if _CASCADE is None:
        p = os.path.join(getattr(cv2, "data", None).haarcascades if hasattr(cv2, "data") else "", "haarcascade_frontalface_default.xml")
        _CASCADE = cv2.CascadeClassifier(p) if os.path.exists(p) else False
    if not _CASCADE:
        return []
    g = np.array(im.convert("L"))
    r = _CASCADE.detectMultiScale(g, 1.1, 5, minSize=(max(12, g.shape[1] // 40),) * 2)
    return [tuple(int(v) for v in f) for f in r]

def autocrop(img, ratio):
    """img = orientovaný náhled (PIL). ratio = šířka/výška cíle. Vrací [x,y,w,h] normované 0–1."""
    W, H = img.size
    if abs(W / H - ratio) / ratio < 0.015:
        return [0, 0, 1, 1]
    small = img.copy(); small.thumbnail((160, 160))
    sw, sh = small.size
    rgb = small.convert("RGB"); ycc = small.convert("YCbCr")
    edges = small.convert("L").filter(ImageFilter.FIND_EDGES)
    P, Y, E = rgb.load(), ycc.load(), edges.load()
    score = [[0.0] * sw for _ in range(sh)]
    for y in range(sh):
        for x in range(sw):
            _, cb, cr = Y[x, y]
            skin = 1.0 if (77 <= cb <= 127 and 133 <= cr <= 173) else 0.0
            score[y][x] = E[x, y] / 255.0 + 1.6 * skin + 0.25 * (1 - y / sh)
    for (fx, fy, fw, fh) in faces(img):
        k = sw / W
        for y in range(int(fy * k), min(sh, int((fy + fh) * k) + 1)):
            for x in range(int(fx * k), min(sw, int((fx + fw) * k) + 1)):
                score[y][x] += 12
    integ = [[0.0] * (sw + 1) for _ in range(sh + 1)]
    for y in range(sh):
        row = 0.0
        for x in range(sw):
            row += score[y][x]; integ[y + 1][x + 1] = integ[y][x + 1] + row
    if sw / sh > ratio:
        ch = sh; cw = max(1, round(sh * ratio))
    else:
        cw = sw; ch = max(1, round(sw / ratio))
    best, bx, by = -1, 0, 0
    for y in range(0, sh - ch + 1):
        for x in range(0, sw - cw + 1):
            s = integ[y + ch][x + cw] - integ[y][x + cw] - integ[y + ch][x] + integ[y][x]
            if s > best:
                best, bx, by = s, x, y
    fw, fh = cw / sw, ch / sh
    # dorovnání přesného poměru v normovaných souřadnicích
    if (fw * W) / (fh * H) > ratio:
        fw = fh * H * ratio / W
    else:
        fh = fw * W / ratio / H
    x0 = min(max(0, bx / sw), 1 - fw); y0 = min(max(0, by / sh), 1 - fh)
    return [round(x0, 5), round(y0, 5), round(fw, 5), round(fh, 5)]

# ---------------- projekty ----------------
EMPTY_STATE = {"sel": {}, "who": {}, "cap": {}, "move": {}, "out": {}, "crop": {}, "date": {}, "fill": {}, "col": {}, "dny": {}}

def load_project(pid):
    p = jload(os.path.join(pdir(pid), "project.json"), None)
    if p:
        for k, v in EMPTY_STATE.items():
            p.setdefault("state", {}).setdefault(k, json.loads(json.dumps(v)))
        p.setdefault("version", 0)
    return p

def save_project(pid, p):
    jsave(os.path.join(pdir(pid), "project.json"), p)

def slug(s):
    s = s.lower()
    tr = str.maketrans("áčďéěíňóřšťúůýž", "acdeeinorstuuyz")
    s = re.sub(r"[^a-z0-9]+", "-", s.translate(tr)).strip("-")
    return s or "projekt"

def project_payload(pid, p, media=None):
    if media is None:
        media = jload(os.path.join(pdir(pid), "media.json"), {})
    tpl = p["template"]; slots = make_slots(tpl, int(p["year"]))
    sr = tpl["slot"]["w_px"] / tpl["slot"]["h_px"]
    tr = (tpl["title"]["w_px"] / tpl["title"]["h_px"]) if tpl.get("title") else None
    items = []
    for rel, m in sorted(media.items(), key=lambda kv: (kv[1]["date"], kv[0])):
        d = p["state"]["date"].get(rel) or m["date"]
        r = m["w"] / m["h"]
        shape = "S" if abs(r - sr) / sr < 0.015 else ("T" if tr and abs(r - tr) / tr < 0.015 else "?")
        sort = p.get("sort", "slot")
        nodate = p.get("noexif_u", True) and (rel not in p["state"]["date"]) and m["dsrc"] in ("soubor",)
        if sort != "slot" or nodate:
            nat = None
        else:
            nat = "T" if shape == "T" else natural_slot(d, slots, int(p["year"]), tpl)
        items.append({"f": rel, "w": m["w"], "h": m["h"], "date": d, "dsrc": "ručně" if rel in p["state"]["date"] else m["dsrc"],
                      "nat": nat or "U", "shape": shape,
                      "dslot": None if nodate else natural_slot(d, slots, int(p["year"]), tpl)})
    return {"id": pid, "name": p["name"], "source": p["source"], "year": p["year"], "template": tpl,
            "recursive": p.get("recursive", False), "export_dir": export_dir(pid, p),
            "sort": p.get("sort", "slot"), "noexif_u": p.get("noexif_u", True),
            "slots": slots, "items": items, "state": p["state"], "version": p["version"]}

def export_dir(pid, p):
    return p.get("export_dir") or os.path.join(p["source"], "Do tisku – " + p["name"])

def apply_ops(p, ops):
    st = p["state"]
    for o in ops:
        k = o.get("k")
        if k not in EMPTY_STATE:
            continue
        d = st.setdefault(k, {})
        i = str(o.get("id"))
        if o.get("sub") is not None:  # crop: id = soubor, sub = "S"/"T"
            dd = d.setdefault(i, {})
            if o.get("v") is None:
                dd.pop(o["sub"], None)
                if not dd: d.pop(i, None)
            else:
                dd[o["sub"]] = o["v"]
            continue
        if o.get("v") is None:
            d.pop(i, None)
        else:
            d[i] = o["v"]
    p["version"] = p.get("version", 0) + 1

# ---------------- export ----------------
def fill_canvas(full, box, ratio, mode):
    """Doplní výřez `box` z fotky `full` na poměr `ratio`.
    'blur' = navazující okolí fotky rozmazané (kde okolí chybí, roztáhne se),
    'avg' = průměrná barva výřezu, '#rrggbb' = zvolená barva."""
    im = full.crop(box)
    cr = im.width / im.height
    cw, ch = (im.width, round(im.width / ratio)) if cr > ratio else (round(im.height * ratio), im.height)
    if mode == "blur":
        W, H = full.size
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        # okolí výřezu v poměru šablony; když je větší než fotka, vezme se celá a roztáhne
        ew, eh = cw, ch
        k = max(ew / W, eh / H, 1)
        ew, eh = ew / k, eh / k
        x0 = min(max(0, cx - ew / 2), W - ew); y0 = min(max(0, cy - eh / 2), H - eh)
        bg = full.crop((round(x0), round(y0), round(x0 + ew), round(y0 + eh)))
        r = max(4, cw // 70)
        small = bg.resize((max(1, cw // 4), max(1, ch // 4)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / 4))
        bg = ImageEnhance.Brightness(small.resize((cw, ch), Image.BICUBIC)).enhance(0.92)
        px, py = round((box[0] - x0) / ew * cw) if k == 1 else (cw - im.width) // 2, round((box[1] - y0) / eh * ch) if k == 1 else (ch - im.height) // 2
        px = min(max(0, px), cw - im.width); py = min(max(0, py), ch - im.height)
    else:
        if mode == "avg":
            col = im.resize((1, 1), Image.BOX).getpixel((0, 0))
        else:
            try:
                col = tuple(int(mode.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
            except Exception:
                col = (255, 255, 255)
        bg = Image.new("RGB", (cw, ch), col)
        px, py = (cw - im.width) // 2, (ch - im.height) // 2
    bg.paste(im, (px, py))
    return bg

# rozložení koláží (shodné s app.html): [x, y, šířka, výška] v podílech stránky
LAYOUTS = {"2v": [[0, 0, .5, 1], [.5, 0, .5, 1]], "2h": [[0, 0, 1, .5], [0, .5, 1, .5]],
           "3l": [[0, 0, .6, 1], [.6, 0, .4, .5], [.6, .5, .4, .5]], "3t": [[0, 0, 1, .6], [0, .6, .5, .4], [.5, .6, .5, .4]],
           "3c": [[0, 0, 1 / 3, 1], [1 / 3, 0, 1 / 3, 1], [2 / 3, 0, 1 / 3, 1]],
           "4q": [[0, 0, .5, .5], [.5, 0, .5, .5], [0, .5, .5, .5], [.5, .5, .5, .5]]}

def collage_rects(lay, W, H, g):
    gp = g * min(W, H); out = []
    for r in LAYOUTS[lay]:
        x0, y0, x1, y1 = r[0] * W, r[1] * H, (r[0] + r[2]) * W, (r[1] + r[3]) * H
        if r[0] > 0.001: x0 += gp / 2
        if r[0] + r[2] < 0.999: x1 -= gp / 2
        if r[1] > 0.001: y0 += gp / 2
        if r[1] + r[3] < 0.999: y1 -= gp / 2
        out.append((round(x0), round(y0), round(x1), round(y1)))
    return out

def render_collage(source, col, size):
    W, H = size["w_px"], size["h_px"]
    c = col.get("c") or "#ffffff"
    try:
        bgc = tuple(int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    except Exception:
        bgc = (255, 255, 255)
    page = Image.new("RGB", (W, H), bgc)
    for cell, (x0, y0, x1, y1) in zip(col["cells"], collage_rects(col["l"], W, H, float(col.get("g") or 0))):
        path = os.path.join(source, cell["f"])
        if not os.path.exists(path):
            continue
        im = oriented(path).convert("RGB")
        rw, rh = x1 - x0, y1 - y0
        iw, ih = im.size
        sc = max(rw / iw, rh / ih) * float(cell.get("z") or 1)
        w, h = rw / sc, rh / sc
        sx = (iw - w) * float(cell.get("x", .5)); sy = (ih - h) * float(cell.get("y", .35))
        part = im.crop((round(sx), round(sy), round(sx + w), round(sy + h))).resize((rw, rh), Image.LANCZOS)
        page.paste(part, (x0, y0))
    return page

def run_export(pid):
    st = EXPORTS[pid]
    try:
        with lock_for(pid):
            p = load_project(pid)
        pay = project_payload(pid, p)
        tpl = p["template"]; S = p["state"]
        order = ([("T", "000", tpl["title"])] if tpl.get("title") else []) + \
                [(s["id"], f"{i + 1:03d}", tpl["slot"]) for i, s in enumerate(pay["slots"])]
        out = export_dir(pid, p); os.makedirs(out, exist_ok=True)
        label = {s["id"]: s["label"] + (" (" + s["sub"] + ")" if s["sub"] else "") for s in pay["slots"]}; label["T"] = "Titulní strana"
        st.update(total=len(order), done=0, missing=[], dir=out)
        caps, rows = [], ["poradi;slot;soubor;popisek;osoby"]
        for sid, num, size in order:
            f = S["sel"].get(sid)
            col = S.get("col", {}).get(sid)
            if col and col.get("l") in LAYOUTS and col.get("cells"):
                im = render_collage(p["source"], col, size)
                dpi = round(size["w_px"] / (size["w_mm"] / 25.4))
                im.save(os.path.join(out, num + ".jpg"), "JPEG", quality=95, dpi=(dpi, dpi), subsampling=0)
                cap = S["cap"].get(f, "") if f else ""; caps.append(cap)
                files = " + ".join(c["f"] for c in col["cells"])
                who = ", ".join(dict.fromkeys(n.strip() for c in col["cells"] for n in re.split(r"[,;]+", S["who"].get(c["f"], "")) if n.strip()))
                rows.append(f"{num};{label[sid]};{files.replace(';', ',')};{cap.replace(';', ',')};{who.replace(';', ',')}")
                st["done"] += 1
                continue
            if not f or not os.path.exists(os.path.join(p["source"], f)):
                st["missing"].append(label[sid]); caps.append(""); rows.append(f"{num};{label[sid]};;;"); st["done"] += 1; continue
            im = oriented(os.path.join(p["source"], f))
            ratio = size["w_px"] / size["h_px"]
            key = "T" if sid == "T" else "S"
            c = (S["crop"].get(f) or {}).get(key)
            if not c:
                pv = im.copy(); pv.thumbnail((800, 800)); c = autocrop(pv, ratio)
            W, H = im.size
            box = (round(c[0] * W), round(c[1] * H), round((c[0] + c[2]) * W), round((c[1] + c[3]) * H))
            im = im.convert("RGB")
            cr = (box[2] - box[0]) / (box[3] - box[1])
            if abs(cr - ratio) / ratio > 0.015:  # jiný poměr než šablona -> doplnit okraje
                im = fill_canvas(im, box, ratio, S.get("fill", {}).get(f, "blur"))
            else:
                im = im.crop(box)
            maxw = size["w_px"] * 2
            if im.width > maxw:
                im = im.resize((maxw, round(maxw / ratio)), Image.LANCZOS)
            dpi = round(size["w_px"] / (size["w_mm"] / 25.4))
            im.convert("RGB").save(os.path.join(out, num + ".jpg"), "JPEG", quality=95, dpi=(dpi, dpi), subsampling=0)
            cap = S["cap"].get(f, ""); caps.append(cap)
            rows.append(f"{num};{label[sid]};{f};{cap.replace(';', ',')};{S['who'].get(f, '').replace(';', ',')}")
            st["done"] += 1
        with open(os.path.join(out, "popisky.txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(caps[1:] if tpl.get("title") else caps) + "\n")
        with open(os.path.join(out, "prehled.csv"), "w", encoding="utf-8-sig") as fh:
            fh.write("\n".join(rows) + "\n")
        st["status"] = "hotovo"; st["files"] = st["done"] - len(st["missing"])
    except Exception as e:
        traceback.print_exc(); st["status"] = "chyba: " + str(e)

# ---------------- HTTP ----------------
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def send(self, code, body=b"", ctype="application/json; charset=utf-8", extra=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(body)
    def body(self):
        n = int(self.headers.get("Content-Length", 0) or 0)
        return json.loads(self.rfile.read(n) or b"null") if n else None
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            self.close_connection = True
    def do_GET(self):
        try: self.route("GET")
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError): pass
        except Exception as e: traceback.print_exc(); self.send(500, {"error": str(e)})
    def do_POST(self):
        try: self.route("POST")
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError): pass
        except Exception as e: traceback.print_exc(); self.send(500, {"error": str(e)})
    def route(self, method):
        u = urllib.parse.urlparse(self.path); q = urllib.parse.parse_qs(u.query)
        parts = [urllib.parse.unquote(x) for x in u.path.strip("/").split("/") if x]
        if not parts or parts == ["index.html"]:
            with open(os.path.join(RES, "app.html"), "rb") as f:
                return self.send(200, f.read(), "text/html; charset=utf-8", {"Cache-Control": "no-store"})
        if parts[0] != "api":
            return self.send(404, {"error": "nenalezeno"})
        if parts[1:] == ["network"]:
            return self.send(200, {"local": LOCAL_ONLY, "port": SRV_PORT, "ips": lan_ips(), "qr": has_qr()})
        if parts[1:] == ["qr"]:
            png = qr_png(q.get("text", [""])[0])
            if not png:
                return self.send(404, {"error": "chybí knihovna qrcode"})
            return self.send(200, png, "image/png")
        if parts[1:2] == ["doc"]:
            name = {"navod": "NAVOD.md", "sablony": "SABLONY.md"}.get(parts[2] if len(parts) > 2 else "navod")
            path = os.path.join(RES, "docs", name or "")
            if not name or not os.path.exists(path):
                return self.send(404, {"error": "dokument nenalezen"})
            with open(path, "rb") as f:
                return self.send(200, f.read(), "text/markdown; charset=utf-8")
        if parts[1:] == ["version"]:
            return self.send(200, {"version": __version__, "local": LOCAL_ONLY})
        if parts[1:] == ["settings"]:
            c = app_config()
            if method == "POST":
                b = self.body() or {}
                if "jen_tento_pc" in b:
                    c["jen_tento_pc"] = bool(b["jen_tento_pc"])
                jsave(CONFIG_FILE, c)
            return self.send(200, {**c, "running_local": LOCAL_ONLY})
        if parts[1:] == ["update"]:
            return self.send(200, check_update(force=bool(q.get("force"))))
        if parts[1:] == ["update", "install"]:
            if method == "POST":
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    return self.send(403, {"error": "Aktualizaci spusťte na hlavním počítači, kde aplikace běží."})
                if UPDATE["status"] in ("stahuji", "instaluji", "restart"):
                    return self.send(409, {"error": "Aktualizace už běží."})
                UPDATE.update(status="stahuji", pct=0, msg="Připravuji…")
                threading.Thread(target=run_update, daemon=True).start()
            return self.send(200, UPDATE)
        if parts[1:] == ["templates"]:
            if method == "POST":
                t = self.body(); ts = user_templates(); t["id"] = t.get("id") or slug(t["name"])
                t.pop("source", None); t["group"] = "Vlastní šablony"
                ts = [x for x in ts if x["id"] != t["id"]] + [t]; jsave(TPL_FILE, ts)
            return self.send(200, templates())
        if parts[1:] == ["projects"]:
            if method == "POST":
                b = self.body(); pid = slug(b["name"]); base = pid; n = 2
                while os.path.exists(pdir(pid)): pid = f"{base}-{n}"; n += 1
                os.makedirs(pdir(pid))
                tpl = next(t for t in templates() if t["id"] == b["template"])
                p = {"name": b["name"], "source": b["source"], "year": int(b["year"]), "template": tpl,
                     "recursive": bool(b.get("recursive")), "sort": b.get("sort", "slot"), "noexif_u": bool(b.get("noexif_u", True)), "state": json.loads(json.dumps(EMPTY_STATE)), "version": 0,
                     "created": dt.datetime.now().isoformat(timespec="seconds")}
                save_project(pid, p)
                return self.send(200, {"id": pid})
            out = []
            for pid in sorted(os.listdir(PROJ)):
                p = load_project(pid)
                if p:
                    out.append({"id": pid, "name": p["name"], "year": p["year"], "template": p["template"]["name"],
                                "source": p["source"], "selected": len(p["state"]["sel"])})
            return self.send(200, out)
        if parts[1:2] == ["fs"]:
            path = q.get("path", [""])[0]
            if not path:
                if os.name == "nt":
                    import string
                    drives = [f"{d}:\\" for d in string.ascii_uppercase if os.path.exists(f"{d}:\\")]
                    return self.send(200, {"path": "", "dirs": [{"name": d, "path": d} for d in drives]})
                path = "/"
            try:
                dirs = sorted(d for d in os.listdir(path) if os.path.isdir(os.path.join(path, d)) and not d.startswith("."))
                n = sum(1 for f in os.listdir(path) if f.lower().endswith(IMG_EXT))
            except Exception as e:
                return self.send(400, {"error": str(e)})
            par = os.path.dirname(os.path.normpath(path))
            if par == os.path.normpath(path): par = ""
            return self.send(200, {"path": path, "parent": par, "dirs": [{"name": d, "path": os.path.join(path, d)} for d in dirs], "images": n})
        if parts[1] == "p":
            pid = parts[2]; L = lock_for(pid)
            p = load_project(pid)
            if not p:
                return self.send(404, {"error": "projekt neexistuje"})
            sub = parts[3] if len(parts) > 3 else ""
            if sub == "":
                with L:
                    media = jload(os.path.join(pdir(pid), "media.json"), None)
                    if media is None:
                        media = scan(pid, p)
                prefetch(pid, p)
                return self.send(200, project_payload(pid, p, media))
            if sub == "upload" and method == "POST":
                n = int(self.headers.get("Content-Length", 0) or 0)
                if n <= 0 or n > 150 * 1024 * 1024:
                    return self.send(400, {"error": "soubor je prázdný nebo příliš velký"})
                data = self.rfile.read(n)
                name = os.path.basename(q.get("name", ["foto.jpg"])[0].replace("\\", "/"))
                name = re.sub(r'[<>:"/\\|?*~\x00-\x1f]', "_", name).strip(" .") or "foto.jpg"
                base, ext = os.path.splitext(name)
                if ext.lower() not in IMG_EXT or ext.lower() == ".heic":
                    return self.send(400, {"error": f"{name}: tenhle formát program neumí (pošlete JPG nebo PNG)"})
                try:
                    Image.open(io.BytesIO(data)).verify()
                except Exception:
                    return self.send(400, {"error": f"{name}: soubor není obrázek, který program umí přečíst"})
                if not os.path.isdir(p["source"]):
                    return self.send(400, {"error": "složka s fotkami projektu neexistuje"})
                dest = os.path.join(p["source"], name); k = 2
                while os.path.exists(dest):
                    dest = os.path.join(p["source"], f"{base}-{k}{ext}"); k += 1
                with open(dest, "wb") as fh:
                    fh.write(data)
                try:  # datum souboru podle zařízení (když fotka nemá EXIF)
                    mt = float(q.get("mtime", ["0"])[0]) / 1000
                    if 946684800 < mt < time.time() + 86400:
                        os.utime(dest, (mt, mt))
                except ValueError:
                    pass
                log(f"Nahrána fotka {os.path.basename(dest)} do projektu {pid}")
                return self.send(200, {"ok": True, "file": os.path.basename(dest)})
            if sub == "scan":
                with L: media = scan(pid, p)
                prefetch(pid, p)
                return self.send(200, project_payload(pid, p, media))
            if sub == "settings" and method == "POST":
                b = self.body()
                with L:
                    p = load_project(pid)
                    for k in ("name", "source", "year", "recursive", "export_dir", "sort", "noexif_u"):
                        if k in b: p[k] = int(b[k]) if k == "year" else b[k]
                    if "template" in b: p["template"] = b["template"]
                    p["version"] += 1; save_project(pid, p)
                    media = scan(pid, p)
                return self.send(200, project_payload(pid, p, media))
            if sub == "state":
                v = int(q.get("v", ["-1"])[0])
                if v == p["version"]:
                    return self.send(200, {"version": v, "same": True})
                return self.send(200, {"version": p["version"], "state": p["state"]})
            if sub == "ops" and method == "POST":
                with L:
                    p = load_project(pid); apply_ops(p, self.body() or []); save_project(pid, p)
                return self.send(200, {"version": p["version"], "state": p["state"]})
            if sub in ("thumb", "preview"):
                rel = "/".join(parts[4:])
                path = cache_img(pid, p, rel, "t" if sub == "thumb" else "p")
                if not path: return self.send(404, {"error": "není"})
                with open(path, "rb") as f:
                    return self.send(200, f.read(), "image/jpeg", {"Cache-Control": "max-age=86400"})
            if sub == "autocrop":
                rel = "/".join(parts[4:]); ratio = float(q["r"][0])
                path = cache_img(pid, p, rel, "p")
                return self.send(200, {"crop": autocrop(Image.open(path), ratio)})
            if sub == "export":
                if method == "POST":
                    if EXPORTS.get(pid, {}).get("status") == "běží":
                        return self.send(409, {"error": "export už běží"})
                    EXPORTS[pid] = {"status": "běží", "done": 0, "total": 0}
                    threading.Thread(target=run_export, args=(pid,), daemon=True).start()
                return self.send(200, EXPORTS.get(pid, {"status": "nic"}))
            if sub == "open-export" and method == "POST":
                d = export_dir(pid, p)
                if not os.path.isdir(d):
                    return self.send(404, {"error": "složka zatím neexistuje"})
                try:
                    open_folder(d); return self.send(200, {"ok": True})
                except Exception as e:
                    return self.send(500, {"error": str(e)})
        self.send(404, {"error": "nenalezeno"})

# ---------------- aktualizace ----------------
REPO = "Kubacul/FotoKalendar"
_UPD = {"t": 0, "data": None}

def _ver(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "0")[:3]) or (0,)

def check_update(force=False):
    """Zjistí na GitHubu nejnovější vydání (výsledek drží 6 hodin)."""
    if not force and _UPD["data"] and time.time() - _UPD["t"] < 6 * 3600:
        return _UPD["data"]
    import urllib.request
    out = {"current": __version__, "latest": None, "newer": False}
    try:
        req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/releases/latest",
                                     headers={"User-Agent": "FotoKalendar/" + __version__, "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=6) as r:
            j = json.load(r)
        zipa = next((a["browser_download_url"] for a in j.get("assets", []) if a["name"].endswith(".zip")), None)
        out.update(latest=j.get("tag_name", "").lstrip("v"), tag=j.get("tag_name"), url=j.get("html_url"), download=zipa,
                   can_install=(not FROZEN) or (os.name == "nt" and bool(zipa)),
                   notes=(j.get("body") or "")[:3000], newer=_ver(j.get("tag_name")) > _ver(__version__))
    except Exception as e:
        if getattr(e, "code", None) != 404:  # 404 = zatím žádné vydání
            out["error"] = str(e)
    # vydání už je, ale GitHub ještě sestavuje instalační balíček – zkusit znovu za pár minut, ne až za 6 hodin
    if out.get("newer") and FROZEN and not out.get("download"):
        out["preparing"] = True
        _UPD.update(t=time.time() - 6 * 3600 + 180, data=out)
    else:
        _UPD.update(t=time.time(), data=out)
    return out

LOG_FILE = os.path.join(APP, "fotokalendar.log")

def log(msg):
    """Krátký deník (aktualizace, chyby při spuštění) – pro hledání potíží."""
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} [{__version__}] {msg}\n")
    except Exception:
        pass

UPDATE = {"status": "nic", "pct": 0, "msg": ""}
SERVER = {"srv": None}
KEEP = ("projekty", "sablony.json", "nastaveni.json", "fotokalendar.log")  # data uživatele – aktualizace se jich nedotkne

def _download(url, dest):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "FotoKalendar/" + __version__})
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0); got = 0
        while True:
            chunk = r.read(256 * 1024)
            if not chunk: break
            f.write(chunk); got += len(chunk)
            if total: UPDATE["pct"] = round(got / total * 100)

def run_update():
    """Stáhne nejnovější verzi z GitHubu, nahradí program (data zůstanou) a aplikaci restartuje."""
    import zipfile, shutil, tempfile
    try:
        info = check_update(force=True)
        if not info.get("newer"):
            UPDATE.update(status="chyba", msg="Novější verze není k dispozici."); return
        UPDATE.update(status="stahuji", pct=0, msg=f"Stahuji verzi {info['latest']}…", target=info["latest"])
        tmp = tempfile.mkdtemp(prefix="fotokal-upd-")
        zpath = os.path.join(tmp, "update.zip")
        if FROZEN:
            _download(info["download"], zpath)
        else:
            _download(f"https://github.com/{REPO}/archive/refs/tags/{info['tag']}.zip", zpath)
        UPDATE.update(status="instaluji", msg="Instaluji…")
        with zipfile.ZipFile(zpath) as z:
            z.extractall(os.path.join(tmp, "x"))
        root = os.path.join(tmp, "x")
        subs = [d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d))]
        if not FROZEN and len(subs) == 1 and not os.path.exists(os.path.join(root, "fotokalendar.py")):
            root = os.path.join(root, subs[0])  # zdrojový zip má vše v podsložce
        exe_name = os.path.basename(sys.executable) if FROZEN else None
        for dirpath, dirs, files in os.walk(root):
            rel_dir = os.path.relpath(dirpath, root)
            if rel_dir.split(os.sep)[0] in KEEP or rel_dir.startswith(".github"):
                continue
            os.makedirs(os.path.join(APP, rel_dir), exist_ok=True)
            for fn in files:
                if fn in KEEP or (rel_dir == "." and fn.startswith(".")):
                    continue
                src = os.path.join(dirpath, fn); dst = os.path.normpath(os.path.join(APP, rel_dir, fn))
                if FROZEN and rel_dir == "." and fn.lower() == "fotokalendar.exe":
                    cur = os.path.join(APP, exe_name)
                    old = cur[:-4] + ".old.exe"
                    if os.path.exists(old): os.remove(old)
                    os.rename(cur, old)  # běžící .exe jde ve Windows přejmenovat
                    shutil.copy2(src, cur)
                    continue
                shutil.copy2(src, dst)
        shutil.rmtree(tmp, ignore_errors=True)
        log(f"Aktualizace na {info['latest']} nainstalována")
        UPDATE.update(status="restart", pct=100, msg="Restartuji aplikaci…")
        threading.Timer(0.8, restart_app).start()
    except Exception as e:
        traceback.print_exc(); log("Aktualizace selhala: " + traceback.format_exc())
        UPDATE.update(status="chyba", msg=f"Aktualizace se nepovedla: {e}")

def restart_app():
    import subprocess
    args = [a for a in sys.argv[1:] if a not in ("--no-browser", "--po-aktualizaci")] + ["--no-browser", "--po-aktualizaci"]
    cmd = ([sys.executable] if FROZEN else [sys.executable, os.path.abspath(__file__)]) + args
    try:
        if SERVER["srv"]:
            SERVER["srv"].server_close()
    except Exception:
        pass
    # Nový proces nesmí zdědit proměnné PyInstalleru – jinak by sáhl do dočasné složky
    # starého procesu (ta se při jeho ukončení maže) a hned spadl.
    env = {k: v for k, v in os.environ.items() if not k.startswith(("_PYI", "_MEIPASS"))}
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    log(f"Restart: {cmd}")
    if os.name == "nt":
        flags = subprocess.CREATE_NEW_CONSOLE | subprocess.CREATE_NEW_PROCESS_GROUP
        subprocess.Popen(cmd, cwd=APP, env=env, creationflags=flags, close_fds=True)
    else:
        subprocess.Popen(cmd, cwd=APP, env=env, close_fds=True, start_new_session=True)
    os._exit(0)

def open_folder(path):
    if os.name == "nt":
        os.startfile(path)
    elif sys.platform == "darwin":
        import subprocess; subprocess.Popen(["open", path])
    else:
        import subprocess; subprocess.Popen(["xdg-open", path])

SRV_PORT = PORT

def lan_ips():
    """Všechny IPv4 adresy počítače v místní síti (bez 127.x a 169.254.x)."""
    ips = []
    first = lan_ip()
    if first: ips.append(first)
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if ip not in ips: ips.append(ip)
    except Exception:
        pass
    return [ip for ip in ips if not ip.startswith(("127.", "169.254."))]

def has_qr():
    try:
        import qrcode  # noqa: F401
        return True
    except Exception:
        return False

def qr_png(text):
    try:
        import qrcode
    except Exception:
        return None
    img = qrcode.make(text, box_size=8, border=2)
    buf = io.BytesIO(); img.save(buf, "PNG")
    return buf.getvalue()

def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.168.0.1", 1)); return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()

def main():
    global PORT, SRV_PORT
    if "--po-aktualizaci" in sys.argv:
        time.sleep(1.5)  # počkat, až původní proces uvolní port
    if FROZEN:
        for fn in os.listdir(APP):
            if fn.lower().endswith(".old.exe"):
                try: os.remove(os.path.join(APP, fn))
                except Exception: pass
    templates()
    srv = None
    for port in range(PORT, PORT + 20):
        try:
            srv = http.server.ThreadingHTTPServer(("127.0.0.1" if LOCAL_ONLY else "0.0.0.0", port), H); PORT = port; SRV_PORT = port; break
        except OSError:
            continue
    if not srv:
        print("Nepodařilo se otevřít síťový port."); input("Enter pro konec"); sys.exit(1)
    print(f"FotoKalendář {__version__} běží.")
    print(f"  Data (projekty, šablony): {APP}")
    print(f"  Na tomto PC:        http://localhost:{PORT}")
    if LOCAL_ONLY:
        print("  Režim: jen tento počítač (sdílení na mobil je vypnuté)")
    else:
        print(f"  Na mobilu (Wi-Fi):  http://{lan_ip()}:{PORT}")
        print("  Když se Windows zeptají na bránu firewall a nemáte admin práva, klikněte Zrušit –")
        print("  na tomto PC vše funguje dál. Trvale vypnete v aplikaci: Nastavení aplikace → Jen tento počítač.")
    print("Ukončení: zavři toto okno.")
    if "--po-aktualizaci" in sys.argv:
        print(f"Aktualizace na verzi {__version__} proběhla. Stránku v prohlížeči stačí obnovit.")
    if "--no-browser" not in sys.argv:
        threading.Timer(1.0, lambda: webbrowser.open(f"http://localhost:{PORT}")).start()
    SERVER["srv"] = srv
    srv.serve_forever()

if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        log("Chyba při spuštění: " + traceback.format_exc())
        traceback.print_exc()
        input("FotoKalendář se nepodařilo spustit (podrobnosti ve fotokalendar.log). Enter pro konec.")
