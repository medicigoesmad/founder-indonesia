#!/usr/bin/env python3
"""Menyusun rencana bisnis untuk tahap rencana founder-indonesia. Hanya standard library, tanpa jaringan.

Membaca semua yang ditulis tahap lain ke folder founder/ dan menyusun satu dokumen,
founder/business-plan.md, dengan vonis di paling atas. Vonis dihitung dari angka,
tidak pernah ditulis tangan:

    Layak         semua pengecekan yang punya data lolos
    Belum         minimal satu pengecekan gagal (setiap kegagalan ditulis dengan angkanya)
    Belum lengkap belum ada angka (jalankan tahap CFO dulu)

Pengecekan:
    1. setiap unit menghasilkan uang sebelum biaya tetap      (founder/numbers.json)
    2. tahun 1 untung secara operasional, setelah pajak dan THR (founder/numbers.json)
    3. titik impas muat di kapasitas, kalau kapasitas diisi
    4. kas yang dibutuhkan muat di modal tersedia, kalau capital_available diisi
    5. cukup banyak pembeli panel yang membeli                (founder/panel/results.json, --min-buy-rate, bawaan 25%)

    python3 compile.py                       # membaca ./founder, menulis ./founder/business-plan.md
    python3 compile.py --dir path/ke/founder --min-buy-rate 0.3
    python3 compile.py --check               # cetak vonis, keluar 0 kalau Layak, 1 kalau tidak
"""

import argparse
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SECTIONS = [  # (file di founder/, judul, tahap yang menulisnya)
    ("summary.md", "Ringkasan", "rencana"),
    ("board.md", "Kata dewan direksi", "dewan direksi"),
    ("competitors.md", "Persaingan", "pesaing"),
    ("panel/results.md", "Panel pembeli", "panel konsumen"),
    ("pricing.md", "Harga", "harga"),
    ("offer.md", "Penawaran", "penawaran"),
    ("cfo.md", "Angka", "CFO"),
    ("marketing.md", "Pemasaran", "pemasaran"),
    ("brand.md", "Merek", "merek"),
    ("ops.md", "Operasional dan legalitas", "operasional"),
    ("launch.md", "Rencana peluncuran", "peluncuran"),
]
VERDICTS = ("Layak", "Belum", "Belum lengkap")


def _load_unit_economics():
    path = os.path.join(HERE, "unit_economics.py")
    spec = importlib.util.spec_from_file_location("founder_id_unit_economics", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read().strip()
    except FileNotFoundError:
        return None


def _strip_h1(text):
    lines = text.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    return "\n".join(("#" + l) if l.startswith("#") else l for l in lines).strip()


def verdict(d, min_buy_rate=0.25):
    """(vonis, cek, angka, panel). cek = [(lolos, teks)]."""
    ue = _load_unit_economics()
    checks, numbers, panel = [], None, None
    raw = _read(os.path.join(d, "numbers.json"))
    if raw:
        numbers = ue.analyse(json.loads(raw))
        u, cur = numbers["unit"], numbers["currency"]
        c = numbers["contribution"]
        checks.append((c > 0, ("Setiap %s menyisakan %s sebelum biaya tetap (kontribusi %s)." % (u, ue.uang(c, cur), ue.persen(numbers["contribution_pct"])))
                       if c > 0 else "Setiap %s RUGI %s sebelum biaya tetap." % (u, ue.uang(-c, cur))))
        y = numbers["year1_profit"]
        checks.append((y > 0, ("Laba operasional tahun 1, setelah pajak dan THR: %s." % ue.uang(y, cur)) if y > 0
                       else "RUGI operasional tahun 1: %s." % ue.uang(-y, cur)))
        be, cap = numbers["breakeven_per_day"], numbers["capacity_per_day"]
        if cap is not None:
            fits = not math.isinf(be) and be <= float(cap)
            checks.append((fits, "Titik impas %s %s per hari, kapasitas %s." % (
                "tidak pernah tercapai" if math.isinf(be) else ue.angka(math.ceil(be)), u, cap)))
        modal = numbers["capital_available"]
        if modal is not None:
            ok = numbers["cash_needed"] <= float(modal)
            checks.append((ok, "Kas yang dibutuhkan %s, modal tersedia %s." % (ue.uang(numbers["cash_needed"], cur), ue.uang(float(modal), cur))))
    raw = _read(os.path.join(d, "panel", "results.json"))
    if raw:
        panel = json.loads(raw)
        r = panel["buy_rate"]
        checks.append((r >= min_buy_rate, "%d dari %d pembeli simulasi membeli (%.0f%%, batasnya %.0f%%)." % (
            panel["buys"], panel["answered"], r * 100, min_buy_rate * 100)))
    if numbers is None:
        v = "Belum lengkap"
    elif all(ok for ok, _ in checks):
        v = "Layak"
    else:
        v = "Belum"
    return v, checks, numbers, panel


def compile_plan(d, min_buy_rate=0.25):
    ue = _load_unit_economics()
    idea = _read(os.path.join(d, "idea.md"))
    name = None
    if idea:
        first = idea.splitlines()[0]
        name = first[2:].strip() if first.startswith("# ") else None
    v, checks, numbers, panel = verdict(d, min_buy_rate)
    title = name or (numbers["business"] if numbers and numbers.get("business") else "Usahamu")
    L = ["# %s · Rencana bisnis" % title, "", "**Vonis: %s**" % v, ""]
    for ok, text in checks:
        L.append("- %s %s" % ("✓" if ok else "✗", text))
    if v == "Belum lengkap":
        L.append("- Belum ada angka. Jalankan tahap CFO, lalu susun ulang.")
    L.append("")
    if numbers:
        cur = numbers["currency"]
        be = numbers["breakeven_per_month"]
        L += ["| angka kunci | |", "| --- | ---: |",
              "| Harga | %s per %s |" % (ue.uang(numbers["price"], cur), numbers["unit"]),
              "| Margin pada rencana | %s per %s |" % (ue.persen(numbers["margin_at_plan"]), numbers["unit"]),
              ("| Titik impas | tidak ada, karena tidak ada biaya tetap |" if be == 0 else
               "| Titik impas | %s %s per bulan |" % ("tidak pernah" if math.isinf(be) else ue.angka(math.ceil(be)), numbers["unit"])),
              "| Omzet tahun 1 | %s |" % ue.uang(numbers["year1_revenue"], cur),
              "| Laba operasional tahun 1 | %s |" % ue.uang(numbers["year1_profit"], cur),
              "| Pajak tahun 1 (perkiraan) | %s |" % ue.uang(numbers["year1_tax"], cur),
              "| Modal awal | %s |" % ue.uang(numbers["startup"], cur),
              "| Kas yang dibutuhkan sebelum usaha membiayai dirinya | %s |" % ue.uang(numbers["cash_needed"], cur),
              "| Modal awal kembali | %s |" % (("bulan %d" % numbers["payback_month"]) if numbers["payback_month"] else "belum di tahun 1")]
        if panel:
            L.append("| Panel pembeli | %d beli · %d tidak |" % (panel["buys"], panel["passes"]))
        L.append("")
        if numbers["notes"] or numbers["flags"]:
            L += ["## Pajak dan legalitas yang terpicu angka", ""]
            L += ["- %s" % x for x in numbers["flags"] + numbers["notes"]]
            L.append("")
    if idea:
        L += ["## Ide", "", _strip_h1(idea), ""]
    missing = []
    for fname, heading, stage in SECTIONS:
        text = _read(os.path.join(d, fname))
        if text:
            L += ["## %s" % heading, "", _strip_h1(text), ""]
        else:
            missing.append((heading, stage))
    if missing:
        L += ["## Belum dikerjakan", ""]
        for heading, stage in missing:
            L.append("- %s: jalankan tahap %s" % (heading, stage))
        L.append("")
    L.append("_Panel berisi pembeli simulasi dan angkanya proyeksi dari input. Pastikan permintaan dengan pelanggan"
             " sungguhan dan biaya dengan penawaran harga asli sebelum mengeluarkan uang. Bukan nasihat keuangan,"
             " hukum, atau pajak._")
    return v, "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dir", default="founder")
    ap.add_argument("--min-buy-rate", type=float, default=0.25)
    ap.add_argument("--check", action="store_true", help="cetak vonis saja; keluar 0 kalau Layak")
    ap.add_argument("--out", help="bawaan: <dir>/business-plan.md")
    a = ap.parse_args(argv)
    if not os.path.isdir(a.dir):
        print("error: folder %s/ tidak ada. Jalankan tahap lain dulu." % a.dir, file=sys.stderr)
        return 2
    v, text = compile_plan(a.dir, a.min_buy_rate)
    if a.check:
        _, checks, _, _ = verdict(a.dir, a.min_buy_rate)
        print("Vonis: %s" % v)
        for ok, t in checks:
            print("  %s %s" % ("✓" if ok else "✗", t))
        return 0 if v == "Layak" else 1
    out = a.out or os.path.join(a.dir, "business-plan.md")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text)
    print("Vonis: %s. Ditulis ke %s" % (v, out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
