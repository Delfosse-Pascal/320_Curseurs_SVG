# -*- coding: utf-8 -*-
"""Mesures des vitraux (les 320 SVG, jamais modifiés) : pièces de verre (chemins), couleurs au prorata de leur surface, empreinte.

    python _site/vitraux.py          → _site/cache/vitraux.json

Lecture : chaque SVG ne contient que <svg viewBox> et des <path d fill> (vérifié : 3 204 chemins, aucun transform, aucun dégradé).
Surface : Chrome headless rend les 320 SVG dans une planche (vitraux.mjs, CDP, fond transparent), Pillow compte les pixels.
Cache par taille + date : un SVG inchangé n'est jamais relu.
"""
import json, math, os, re, subprocess, sys

import numpy as np
from PIL import Image

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(RACINE, "_site")
CACHE = os.path.join(SITE, "cache")
CASE = 128          # pixels par vitrail dans la planche de rendu
COLS = 20
REF = ("menu", "theme", "thème", "curseur voulu", "pellicule", "reference", "ref_")


def lister():
    res = []
    for d, sous, fichiers in os.walk(RACINE):
        sous[:] = sorted(s for s in sous if not s.startswith((".", "_")) and s != "node_modules" and not s.endswith("_files")
                         and s.lower() not in ("references", "_references"))
        for f in sorted(fichiers):
            if f.lower().endswith(".svg") and not f.startswith(".") and not f.lower().startswith(REF):
                res.append(os.path.relpath(os.path.join(d, f), RACINE).replace("\\", "/"))
    return res


def cle(rel):
    st = os.stat(os.path.join(RACINE, rel))
    return f"{st.st_size}:{int(st.st_mtime)}"


RE_SVG = re.compile(r"<svg\b([^>]*)>", re.S)
RE_PATH = re.compile(r"<path\b([^>]*?)/?>", re.S)
RE_ATTR = re.compile(r'([\w:-]+)\s*=\s*"([^"]*)"')
RE_HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def lire_svg(rel):
    """→ viewBox (4 nombres) et pièces [[d, #rrggbb], …]. Rien d'autre n'est gardé (les noms et attributs sont des données, jamais du HTML)."""
    t = open(os.path.join(RACINE, rel), encoding="utf-8", errors="replace").read()
    m = RE_SVG.search(t)
    a = dict(RE_ATTR.findall(m.group(1))) if m else {}
    vb = [float(x) for x in re.split(r"[\s,]+", a.get("viewBox", "0 0 1024 1024").strip())][:4]
    style = a.get("style", "")
    fm = re.search(r"fill\s*:\s*(#[0-9a-fA-F]{6})", style)
    defaut = (fm.group(1) if fm else "#000000").lower()
    pieces = []
    for p in RE_PATH.finditer(t):
        pa = dict(RE_ATTR.findall(p.group(1)))
        d = re.sub(r"\s+", " ", pa.get("d", "")).strip()
        if not d or not re.fullmatch(r"[MmLlHhVvCcSsQqTtAaZz0-9eE.,\s+-]+", d):   # chemin SVG pur, sinon ignoré
            continue
        f = pa.get("fill", defaut).lower()
        pieces.append([d, f if RE_HEX.match(f) else defaut])
    assert pieces, rel
    return vb, pieces


def lin(v):
    v = v / 255.0
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def oklab(rgb):
    r, g, b = lin(rgb[..., 0]), lin(rgb[..., 1]), lin(rgb[..., 2])
    l = np.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m = np.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s = np.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                     1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)


def hx(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def plomb(h):
    """Un plomb (résille du vitrail) : couleur sombre et neutre (noir, anthracite, gris foncé)."""
    L, a, b = oklab(hx(h)[None])[0]
    return L < 0.42 and math.hypot(a, b) < 0.06


assert plomb("#000000") and plomb("#433f43") and not plomb("#ffb337") and not plomb("#ad6bdd")


def rendre(rels):
    """Planche des SVG rendue par Chrome headless (fond transparent) → cache/rendu.png."""
    html = ['<!DOCTYPE html><meta charset="UTF-8"><style>html,body{margin:0;background:transparent}'
            f'img{{position:absolute;width:{CASE}px;height:{CASE}px}}</style>']
    for k, r in enumerate(rels):
        x, y = k % COLS * CASE, k // COLS * CASE
        u = "../../" + "/".join(__import__("urllib.parse").parse.quote(p) for p in r.split("/"))
        html.append(f'<img src="{u}" style="left:{x}px;top:{y}px" alt="">')
    os.makedirs(CACHE, exist_ok=True)
    with open(os.path.join(CACHE, "rendu.html"), "w", encoding="utf-8") as f:
        f.write("".join(html))
    lignes = math.ceil(len(rels) / COLS)
    subprocess.run(["node", os.path.join(SITE, "vitraux.mjs"), str(COLS * CASE), str(lignes * CASE)], check=True)
    planche = np.asarray(Image.open(os.path.join(CACHE, "rendu.png")).convert("RGBA")).astype(np.float32)
    for n in ("rendu.html", "rendu.png"):  # planche temporaire : ni page orpheline ni image laissée sur le disque
        os.remove(os.path.join(CACHE, n))
    return planche


def mesurer(planche, k, pieces):
    x, y = k % COLS * CASE, k // COLS * CASE
    c = planche[y:y + CASE, x:x + CASE]
    a = c[..., 3] / 255
    opaque = a > 0.9
    cov = float((a > 0.5).mean())
    teintes = sorted({f for _, f in pieces})
    T = np.array([hx(f) for f in teintes])
    px = c[..., :3][opaque]
    aires = {}
    if len(px):
        idx = np.argmin(((px[:, None, :] - T[None]) ** 2).sum(-1), axis=1)   # chaque pixel → la pièce de verre la plus proche (aplats exacts)
        for j, n in zip(*np.unique(idx, return_counts=True)):
            aires[teintes[j]] = int(n)
    total = max(1, sum(aires.values()))
    part = {f: aires.get(f, 0) / total for f in teintes}
    verres = sorted((f for f in teintes if not plomb(f)), key=lambda f: -part[f])
    lab = oklab(px) if len(px) else np.zeros((1, 3))
    p = np.array([part[f] for f in teintes])
    ent = float(-(p[p > 0] * np.log2(p[p > 0])).sum())
    # empreinte de forme : 8 × 8 cases (couverture, clarté)
    g = np.zeros((8, 8, 2))
    L = oklab(c[..., :3])[..., 0]
    for i in range(8):
        for j in range(8):
            s = slice(i * 16, i * 16 + 16), slice(j * 16, j * 16 + 16)
            aa = a[s]
            g[i, j, 0] = aa.mean()
            g[i, j, 1] = (L[s] * aa).sum() / aa.sum() if aa.sum() > 0 else 0
    # boîte du dessin, rendue carrée et centrée (+6 % d'air) : object-view-box des cartes, toutes les icônes à la même taille ;
    # un fond quasi blanc (pastille #fff5ee…) disparaît sur la crème des ogives : il ne compte pas dans la boîte
    ys, xs = np.nonzero((a > 0.1) & (c[..., :3].min(-1) < 232))
    ov = "0% 0% 0% 0%"
    if len(xs):
        cx, cy = (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2
        d = min(CASE, max(xs.max() + 1 - xs.min(), ys.max() + 1 - ys.min()) * 1.12)
        x0, y0 = min(max(cx - d / 2, 0), CASE - d), min(max(cy - d / 2, 0), CASE - d)
        ov = " ".join(f"{v / CASE * 100:.1f}%" for v in (y0, CASE - x0 - d, CASE - y0 - d, x0))
    return {
        "cadre": ov, "cov": round(cov, 4), "verres": [[f, round(part[f], 4)] for f in verres][:6],
        "plomb": round(sum(part[f] for f in teintes if plomb(f)), 4),
        "L": round(float(lab[:, 0].mean()), 4), "sL": round(float(lab[:, 0].std()), 4),
        "C": round(float(np.hypot(lab[:, 1], lab[:, 2]).mean()), 4), "ent": round(ent, 3),
        "forme": [round(float(v), 3) for v in g.reshape(-1)],
    }


def main():
    rels = lister()
    chemin = os.path.join(CACHE, "vitraux.json")
    cache = json.load(open(chemin, encoding="utf-8")) if os.path.isfile(chemin) else {}
    if all(cache.get(r, {}).get("cle") == cle(r) and "cadre" in cache[r] for r in rels) and len(cache) == len(rels):
        print(f"Vitraux : {len(rels)} SVG, cache à jour")
        return
    planche = rendre(rels)
    res = {}
    for k, r in enumerate(rels):
        vb, pieces = lire_svg(r)
        m = mesurer(planche, k, pieces)
        res[r] = {"cle": cle(r), "vb": vb, "pieces": pieces, **m}
    with open(chemin + ".tmp", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(chemin + ".tmp", chemin)
    n = sum(len(v["pieces"]) for v in res.values())
    print(f"Vitraux : {len(rels)} SVG mesurés, {n} pièces de verre, plomb moyen {np.mean([v['plomb'] for v in res.values()]):.0%}")


if __name__ == "__main__":
    main()
