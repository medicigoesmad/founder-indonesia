#!/usr/bin/env python3
"""Sensitivitas harga (Van Westendorp) untuk tahap harga founder-indonesia. Hanya standard library.

Setiap pembeli di panel menjawab empat pertanyaan: di harga berapa terlalu murah
sampai tidak dipercaya, murah, mulai mahal, dan terlalu mahal untuk dibeli.
Digabung, empat jawaban itu memberi rentang harga yang bisa diterima dan harga
yang membuat paling sedikit orang kecewa.

    python3 van_westendorp.py founder/panel/answers
    python3 van_westendorp.py survei.csv --out founder/pricing-curve.md
    python3 van_westendorp.py founder/panel/answers --json --harga 42000

Input: folder answers dari panel (satu JSON per pembeli) atau CSV dengan kolom
too_cheap, cheap, expensive, too_expensive (satu baris per responden; kolom
lain diabaikan). Angka boleh ditulis gaya Indonesia: "Rp15.000", "15rb", "15k",
"1,5jt". Responden yang jawabannya kurang atau tidak berurutan (terlalu murah
harus paling rendah, terlalu mahal paling tinggi) dibuang dan dihitung.

Empat titik yang dilaporkan:

    PMC  batas murah     di bawah ini, terlalu banyak yang menganggapnya terlalu murah
    PME  batas mahal     di atas ini, terlalu banyak yang menganggapnya terlalu mahal
    OPP  harga optimal   sama banyak yang bilang "terlalu murah" dan "terlalu mahal"
    IPP  harga netral    sama banyak yang bilang "murah" dan "mahal"

PMC sampai PME adalah rentang yang bisa diterima. Ini jawaban pembeli simulasi:
pakai rentangnya untuk memilih harga yang DIUJI, lalu uji ke orang sungguhan.
"""

import argparse
import csv
import glob
import json
import math
import os
import sys

KEYS = ("too_cheap", "cheap", "expensive", "too_expensive")


class PricingError(Exception):
    pass


def _f(v):
    """Baca angka harga, termasuk gaya Indonesia: Rp15.000, 15rb, 15k, 1,5jt, 15.000,50."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        x = float(v)
        return x if x > 0 else None
    t = str(v).strip().lower().replace("rp", "").replace("$", "").replace(" ", "")
    mult = 1.0
    for suf, m in (("juta", 1e6), ("jt", 1e6), ("ribu", 1e3), ("rb", 1e3), ("k", 1e3)):
        if t.endswith(suf):
            t, mult = t[: -len(suf)], m
            break
    if not t:
        return None
    if "," in t and "." in t:
        t = t.replace(".", "").replace(",", ".")
    elif "," in t:
        head, _, tail = t.rpartition(",")
        if len(tail) == 3 and mult == 1.0:
            t = head.replace(",", "") + tail
        else:
            t = head.replace(",", "") + "." + tail
    elif "." in t:
        parts = t.split(".")
        if mult == 1.0 and len(parts) > 1 and all(len(p) == 3 for p in parts[1:]):
            t = "".join(parts)
    try:
        x = float(t) * mult
    except ValueError:
        return None
    return x if x > 0 else None


def read(path):
    """(rows, dropped); rows berisi (too_cheap, cheap, expensive, too_expensive)."""
    raw = []
    if os.path.isdir(path):
        for fp in sorted(glob.glob(os.path.join(path, "*.json"))):
            try:
                with open(fp, encoding="utf-8") as fh:
                    a = json.load(fh)
            except (json.JSONDecodeError, UnicodeDecodeError):
                raw.append(None)
                continue
            raw.append(tuple(_f(a.get("price_" + k)) for k in KEYS))
    elif path.endswith(".csv"):
        with open(path, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                raw.append(tuple(_f(r.get(k)) for k in KEYS))
    else:
        raise PricingError("berikan folder answers dari panel atau file .csv")
    rows, dropped = [], 0
    for r in raw:
        if r is None or any(v is None for v in r) or not (r[0] <= r[1] <= r[2] <= r[3]):
            dropped += 1
            continue
        rows.append(r)
    return rows, dropped


def curves(rows, grid):
    n = float(len(rows))
    tc = [sum(1 for r in rows if r[0] >= p) / n for p in grid]          # too cheap at p (falls)
    ch = [sum(1 for r in rows if r[1] >= p) / n for p in grid]          # a bargain at p (falls)
    ex = [sum(1 for r in rows if r[2] <= p) / n for p in grid]          # expensive at p (rises)
    te = [sum(1 for r in rows if r[3] <= p) / n for p in grid]          # too expensive at p (rises)
    return tc, ch, ex, te


def cross(grid, falling, rising):
    """Harga pertama tempat kurva naik bertemu kurva turun (interpolasi linear)."""
    for i in range(1, len(grid)):
        d0 = rising[i - 1] - falling[i - 1]
        d1 = rising[i] - falling[i]
        if d0 <= 0 <= d1 and d1 != d0:
            t = -d0 / (d1 - d0)
            return grid[i - 1] + t * (grid[i] - grid[i - 1])
        if d0 == 0:
            return grid[i - 1]
    return None


def analyse(rows, step=None):
    if len(rows) < 5:
        raise PricingError("butuh minimal 5 jawaban lengkap (baru ada %d)" % len(rows))
    lo = min(r[0] for r in rows)
    hi = max(r[3] for r in rows)
    step = step or max(0.01, round((hi - lo) / 400, 2))
    grid, p = [], lo
    while p <= hi + 1e-9:
        grid.append(round(p, 4))
        p += step
    tc, ch, ex, te = curves(rows, grid)
    not_cheap = [1 - v for v in ch]
    not_exp = [1 - v for v in ex]
    pts = {
        "PMC": cross(grid, tc, not_cheap),
        "PME": cross(grid, not_exp, te),
        "OPP": cross(grid, tc, te),
        "IPP": cross(grid, ch, ex),
    }
    return {"n": len(rows), "points": pts, "range": [pts["PMC"], pts["PME"]],
            "median": {k: sorted(r[i] for r in rows)[len(rows) // 2] for i, k in enumerate(KEYS)}}


def _harga(v):
    if v is None:
        return "-"
    if v >= 1000:
        return "Rp" + "{:,.0f}".format(round(v)).replace(",", ".")
    return "Rp" + ("%.2f" % v).replace(".", ",")


def harga_bulat(lo, hi):
    """Harga yang enak dibaca di dalam rentang: kelipatan 500/1.000/5.000 dan akhiran 900."""
    if lo is None or hi is None or hi <= lo:
        return []
    step = 500 if hi < 20000 else (1000 if hi < 100000 else 5000)
    cands = set()
    p = math.ceil(lo / step) * step
    while p <= hi:
        cands.add(p)
        if p - 100 >= lo:
            cands.add(p - 100)
        p += step
    mid = (lo + hi) / 2.0
    return sorted(sorted(cands, key=lambda x: abs(x - mid))[:4])


def report(res, dropped, price=None):
    p = res["points"]
    L = ["# Sensitivitas harga", "",
         "%d jawaban lengkap%s. Pembeli simulasi: pakai ini untuk memilih harga yang diuji, bukan keputusan akhir." % (
             res["n"], (", %d dibuang (kurang lengkap atau tidak berurutan)" % dropped) if dropped else ""), "",
         "| titik | harga | artinya |", "| --- | ---: | --- |",
         "| PMC | %s | di bawah ini, terlalu banyak yang menganggapnya terlalu murah untuk bagus |" % _harga(p["PMC"]),
         "| OPP | %s | sama banyak yang bilang terlalu murah dan terlalu mahal: penolakan paling sedikit |" % _harga(p["OPP"]),
         "| IPP | %s | sama banyak yang bilang murah dan mahal |" % _harga(p["IPP"]),
         "| PME | %s | di atas ini, terlalu banyak yang bilang terlalu mahal untuk dibeli |" % _harga(p["PME"]), "",
         "**Rentang yang bisa diterima: %s sampai %s.**" % (_harga(p["PMC"]), _harga(p["PME"])), ""]
    md = res["median"]
    L.append("Median jawaban: terlalu murah %s, murah %s, mulai mahal %s, terlalu mahal %s." % (
        _harga(md["too_cheap"]), _harga(md["cheap"]), _harga(md["expensive"]), _harga(md["too_expensive"])))
    bulat = harga_bulat(p["PMC"], p["PME"])
    if bulat:
        L += ["", "Harga bulat di dalam rentang yang layak diuji: %s." % ", ".join(_harga(x) for x in bulat)]
    if price is not None and p["PMC"] is not None and p["PME"] is not None:
        where = "di dalam" if p["PMC"] <= price <= p["PME"] else ("di bawah" if price < p["PMC"] else "di atas")
        L += ["", "Harga sekarang, %s, berada **%s** rentang yang bisa diterima." % (_harga(price), where)]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("source", help="folder answers dari panel, atau CSV")
    ap.add_argument("--price", "--harga", dest="price", type=float, help="harga sekarang, untuk ditempatkan di rentang")
    ap.add_argument("--out", help="tulis laporan ke file ini (markdown)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        rows, dropped = read(a.source)
        res = analyse(rows)
    except (PricingError, FileNotFoundError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(dict(res, dropped=dropped, round_prices=harga_bulat(*res["range"])), indent=1))
        return 0
    text = report(res, dropped, a.price)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("ditulis ke %s" % a.out)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
