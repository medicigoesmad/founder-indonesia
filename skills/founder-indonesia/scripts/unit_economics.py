#!/usr/bin/env python3
"""Unit economics untuk tahap CFO founder-indonesia. Hanya standard library, tanpa jaringan.

Membaca satu file JSON tentang bisnis dan menghitung angka yang dicek seorang CFO
sebelum uang keluar: berapa yang ditinggalkan satu unit setelah biayanya sendiri,
margin sebenarnya pada volume rencana, titik impas, tahun pertama bulan per bulan
(termasuk pajak UMKM, THR dan pembayaran tempo), kas yang dibutuhkan, dan kapan
modal awal kembali.

    python3 unit_economics.py founder/numbers.json
    python3 unit_economics.py founder/numbers.json --out founder/cfo.md
    python3 unit_economics.py founder/numbers.json --json
    python3 unit_economics.py founder/numbers.json --harga 42000 --volume 0.8

Kolom input (contoh: assets/contoh-angka.json). Nama kolom sengaja tetap bahasa
Inggris supaya cocok dengan founder-skill asli:

    business          nama usaha, untuk judul laporan
    unit              satuan yang dijual: "cup", "pcs", "pesanan", "klien-bulan"
    price             harga jual per unit, sebelum PPN
    currency          "Rp" (bawaan). Selain "Rp" angka ditulis gaya internasional.
    variable          [{label, cost}] atau [{label, pct}] biaya SATU unit. "pct" adalah
                      persen dari harga jual (0.10 = 10%), untuk biaya admin
                      marketplace, MDR QRIS, komisi afiliasi, komisi reseller.
    fixed_monthly     [{label, cost, thr?}] biaya tetap per bulan. Tandai gaji dengan
                      "thr": true supaya THR satu bulan gaji ikut dihitung.
    startup           [{label, cost}] biaya sekali di awal
    days_per_month    hari jualan per bulan (bawaan 30)
    capacity_per_day  kapasitas maksimal per hari (opsional)
    plan_per_day      volume rencana per hari setelah berjalan normal, ATAU
    plan_per_month    volume rencana per bulan (lebih cocok untuk B2B/pesanan)
    ramp_per_day      12 angka: unit per hari di tiap bulan tahun 1, ATAU
    ramp_per_month    12 angka: unit per bulan di tiap bulan tahun 1
    start_month       bulan kalender untuk bulan ke-1 (1 = Januari, bawaan 1)
    lebaran_month     bulan kalender pembayaran THR (2027: 3 = Maret)
    tax               {"entity": "orang_pribadi" | "pt_perorangan" | "koperasi" |
                      "badan_umum" | "none"}. Bawaan "orang_pribadi": PPh Final
                      0,5% dari omzet, omzet Rp500 juta pertama per tahun pajak bebas.
                      Bisa diubah: "rate", "exempt_annual", "corporate_rate".
    collection        {"upfront": 0.5, "lag_months": 1}: bagian omzet yang dibayar
                      di bulan transaksi (DP), sisanya masuk lag_months kemudian.
                      Untuk sekolah, kantor, instansi yang bayar tempo.
    payables          {"upfront": 0.5, "lag_months": 1}: sama, untuk pembayaranmu ke
                      pemasok (biaya per unit). Bawaan: lunas di bulan transaksi.
    capital_available modal yang benar-benar tersedia (opsional), untuk dicek
                      terhadap kas yang dibutuhkan.

Semua angka di laporan berasal dari file itu. Tidak ada yang dicari atau ditebak.
Kalau ada kolom yang kurang, tool ini bilang, bukan mengisi sendiri.
"""

import argparse
import copy
import json
import math
import sys

BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
PPH_FINAL_RATE = 0.005          # PP 55/2022 jo. PP 20/2026
BEBAS_OP = 500_000_000          # omzet bebas PPh final per tahun untuk orang pribadi
BATAS_UMKM = 4_800_000_000      # batas omzet PPh final dan batas wajib PKP
PPH_BADAN = 0.22                # tarif umum PPh badan
BATAS_31E = 50_000_000_000      # fasilitas Pasal 31E UU PPh


class NumbersError(Exception):
    pass


# ── format angka ────────────────────────────────────────────────────────────────
def _group(v, dec=0, sep=".", dsep=","):
    s = "{:,.{d}f}".format(abs(v), d=dec)
    s = s.replace(",", "\x00").replace(".", dsep).replace("\x00", sep)
    return s


def angka(v, dec=0):
    """1234567.8 -> '1.234.568' (gaya Indonesia)."""
    if v is None:
        return "-"
    if isinstance(v, float) and math.isinf(v):
        return "tidak pernah"
    return ("-" if v < 0 else "") + _group(v, dec)


def uang(v, cur="Rp"):
    if cur == "Rp":
        return ("-" if v < 0 else "") + "Rp" + _group(round(v), 0)
    return ("-" if v < 0 else "") + cur + "{:,.2f}".format(abs(v))


def persen(v, dec=0):
    return _group(v * 100, dec) + "%"


# ── input ───────────────────────────────────────────────────────────────────────
def load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        raise NumbersError("file tidak ada: %s" % path)
    except json.JSONDecodeError as e:
        raise NumbersError("%s bukan JSON yang valid: %s" % (path, e))


def _f(v, where):
    try:
        return float(v)
    except (TypeError, ValueError):
        raise NumbersError("%s bukan angka: %r" % (where, v))


def _sum(items, field):
    total = 0.0
    for i, it in enumerate(items or []):
        if not isinstance(it, dict) or "cost" not in it:
            raise NumbersError("%s[%d] butuh 'cost'" % (field, i))
        total += _f(it["cost"], "%s[%d].cost" % (field, i))
    return total


def variable_per_unit(items, price):
    """Biaya per unit: 'cost' rupiah tetap, atau 'pct' persen dari harga jual."""
    total = 0.0
    for i, it in enumerate(items or []):
        if not isinstance(it, dict) or ("cost" not in it and "pct" not in it):
            raise NumbersError("variable[%d] butuh 'cost' atau 'pct'" % i)
        if "cost" in it:
            total += _f(it["cost"], "variable[%d].cost" % i)
        if "pct" in it:
            p = _f(it["pct"], "variable[%d].pct" % i)
            if p >= 1:
                raise NumbersError("variable[%d].pct ditulis sebagai pecahan: 0.10 untuk 10%%, bukan %s" % (i, it["pct"]))
            total += p * price
    return total


def _twelve(spec, key):
    v = spec.get(key)
    if v is None:
        return None
    if not isinstance(v, list) or len(v) != 12:
        raise NumbersError("'%s' butuh 12 angka, satu per bulan (dapat %s)" % (key, len(v) if isinstance(v, list) else v))
    return [_f(x, key) for x in v]


def monthly_units(spec, volume=1.0):
    """Unit per bulan untuk 12 bulan + volume rencana per bulan."""
    days = _f(spec.get("days_per_month", 30), "days_per_month")
    rm = _twelve(spec, "ramp_per_month")
    rd = _twelve(spec, "ramp_per_day")
    if rm is not None and rd is not None:
        raise NumbersError("pilih salah satu: 'ramp_per_month' atau 'ramp_per_day'")
    if "plan_per_month" in spec:
        plan = _f(spec["plan_per_month"], "plan_per_month")
    elif "plan_per_day" in spec:
        plan = _f(spec["plan_per_day"], "plan_per_day") * days
    else:
        plan = None
    if rm is not None:
        ramp = rm
    elif rd is not None:
        ramp = [d * days for d in rd]
    elif plan is not None:
        ramp = [plan] * 12
    else:
        raise NumbersError("isi 'plan_per_day'/'plan_per_month' atau 'ramp_per_day'/'ramp_per_month' (12 angka)")
    if plan is None or plan == 0:
        nonzero = [u for u in ramp if u > 0]
        plan = (sum(nonzero) / len(nonzero)) if nonzero else 0.0
    return [u * volume for u in ramp], plan * volume, days


# ── pajak ───────────────────────────────────────────────────────────────────────
ENTITIES = ("orang_pribadi", "pt_perorangan", "koperasi", "badan_umum", "none")


def tax_settings(spec):
    t = spec.get("tax", {"entity": "orang_pribadi"})
    if t is None:
        t = {"entity": "none"}
    ent = t.get("entity", "orang_pribadi")
    if ent in ("cv", "firma", "pt"):
        ent = "badan_umum"
    if ent not in ENTITIES:
        raise NumbersError("tax.entity harus salah satu dari %s" % ", ".join(ENTITIES))
    rate = _f(t.get("rate", PPH_FINAL_RATE), "tax.rate")
    exempt = _f(t.get("exempt_annual", BEBAS_OP if ent == "orang_pribadi" else 0), "tax.exempt_annual")
    corp = _f(t.get("corporate_rate", PPH_BADAN), "tax.corporate_rate")
    return {"entity": ent, "rate": rate, "exempt": exempt, "corporate_rate": corp,
            "original": t.get("entity", "orang_pribadi")}


def badan_tax(profit, revenue, corp=PPH_BADAN):
    """PPh badan tarif umum dengan fasilitas Pasal 31E (perkiraan kasar)."""
    if profit <= 0:
        return 0.0
    if revenue <= BATAS_31E and revenue > 0:
        share = min(1.0, BATAS_UMKM / revenue)
        return corp * profit * (1 - 0.5 * share)
    return corp * profit


# ── analisis ────────────────────────────────────────────────────────────────────
def analyse(spec, price=None, volume=1.0, extra_lag=0):
    """Semua angka laporan dalam satu dict. Fungsi murni, mudah dites."""
    if "price" not in spec and price is None:
        raise NumbersError("'price' belum diisi")
    cur = spec.get("currency", "Rp")
    p = _f(price if price is not None else spec["price"], "price")
    if p <= 0:
        raise NumbersError("harga harus di atas nol")
    var = variable_per_unit(spec.get("variable"), p)
    fixed_items = spec.get("fixed_monthly") or []
    fixed = _sum(fixed_items, "fixed_monthly")
    thr_base = sum(_f(it["cost"], "fixed_monthly.cost") for it in fixed_items if it.get("thr"))
    startup = _sum(spec.get("startup"), "startup")
    units, plan, days = monthly_units(spec, volume)

    start = int(spec.get("start_month", 1))
    if not 1 <= start <= 12:
        raise NumbersError("start_month harus 1 sampai 12")
    leb = spec.get("lebaran_month")
    if leb is not None and not 1 <= int(leb) <= 12:
        raise NumbersError("lebaran_month harus 1 sampai 12")
    tax = tax_settings(spec)
    col = spec.get("collection") or {}
    upfront = _f(col.get("upfront", 1.0), "collection.upfront")
    if not 0 <= upfront <= 1:
        raise NumbersError("collection.upfront harus antara 0 dan 1")
    lag = int(col.get("lag_months", 0)) + int(extra_lag)
    pay = spec.get("payables") or {}
    pay_up = _f(pay.get("upfront", 1.0), "payables.upfront")
    if not 0 <= pay_up <= 1:
        raise NumbersError("payables.upfront harus antara 0 dan 1")
    pay_lag = int(pay.get("lag_months", 0))

    contribution = p - var
    contribution_pct = contribution / p
    fixed_avg = fixed + (thr_base / 12.0 if (thr_base and leb) else 0.0)
    be_month = math.inf if contribution <= 0 else fixed_avg / contribution
    be_day = be_month / days if days else math.inf
    margin_at_plan = ((contribution - fixed_avg / plan) / p) if plan else -math.inf

    months, cash_in_queue = [], [0.0] * (12 + lag + 1)
    pay_queue = [0.0] * (12 + pay_lag + 1)
    cum_tax_year, cum_profit, cum_cash = 0.0, 0.0, -startup
    lowest_cash = -startup
    payback = None
    for i, u in enumerate(units):
        m = i + 1
        cal = (start + i - 1) % 12 + 1
        if i > 0 and cal == 1:
            cum_tax_year = 0.0
        revenue = u * p
        variable_cost = u * var
        thr = thr_base if (leb is not None and cal == int(leb)) else 0.0
        if tax["entity"] in ("orang_pribadi", "pt_perorangan", "koperasi"):
            before = max(0.0, cum_tax_year - tax["exempt"])
            cum_tax_year += revenue
            after = max(0.0, cum_tax_year - tax["exempt"])
            tax_m = tax["rate"] * (after - before)
        else:
            cum_tax_year += revenue
            tax_m = 0.0
        profit = revenue - variable_cost - fixed - thr - tax_m
        cash_in_queue[i] += revenue * upfront
        cash_in_queue[i + lag] += revenue * (1 - upfront)
        pay_queue[i] += variable_cost * pay_up
        pay_queue[i + pay_lag] += variable_cost * (1 - pay_up)
        months.append({"month": m, "label": BULAN[cal - 1], "calendar_month": cal, "units": u,
                       "revenue": revenue, "variable": variable_cost, "fixed": fixed, "thr": thr,
                       "tax": tax_m, "profit": profit})
    year_revenue = sum(x["revenue"] for x in months)
    if tax["entity"] == "badan_umum":
        pre = sum(x["revenue"] - x["variable"] - x["fixed"] - x["thr"] for x in months)
        annual = badan_tax(pre, year_revenue, tax["corporate_rate"])
        months[-1]["tax"] += annual
        months[-1]["profit"] -= annual
    for i, x in enumerate(months):
        cash_out = pay_queue[i] + x["fixed"] + x["thr"] + x["tax"]
        x["cash_in"] = cash_in_queue[i]
        x["cash_flow"] = x["cash_in"] - cash_out
        cum_cash += x["cash_flow"]
        cum_profit += x["profit"]
        x["cumulative_cash"] = cum_cash
        lowest_cash = min(lowest_cash, cum_cash)
        if payback is None and cum_cash >= 0:
            payback = x["month"]
    receivable_end = sum(cash_in_queue[12:])
    payable_end = sum(pay_queue[12:])
    year_profit = sum(x["profit"] for x in months)
    year_tax = sum(x["tax"] for x in months)
    year_thr = sum(x["thr"] for x in months)
    cash_needed = -lowest_cash
    cap = spec.get("capacity_per_day")
    modal = spec.get("capital_available")

    flags, notes = [], []
    u_name = spec.get("unit", "unit")
    if contribution <= 0:
        flags.append("Setiap %s rugi sebelum biaya tetap: harga di bawah biaya per unit." % u_name)
    if cap is not None and be_day > float(cap):
        flags.append("Titik impas butuh %s %s per hari, padahal kapasitas %s." % (angka(math.ceil(be_day)), u_name, cap))
    if cap is not None and plan / days > float(cap):
        flags.append("Rencana (%s per hari) di atas kapasitas (%s)." % (angka(plan / days, 1), cap))
    if year_profit < 0:
        flags.append("Tahun 1 rugi secara operasional (%s)." % uang(year_profit, cur))
    if payback is None:
        flags.append("Modal awal belum kembali dalam tahun 1 (dihitung dari kas yang benar-benar masuk).")
    if modal is not None and cash_needed > _f(modal, "capital_available"):
        flags.append("Kas yang dibutuhkan %s lebih besar dari modal tersedia %s." % (uang(cash_needed, cur), uang(_f(modal, "capital_available"), cur)))
    if thr_base and leb is None:
        flags.append("Ada gaji bertanda THR tapi 'lebaran_month' kosong, jadi THR belum dihitung.")
    if cur == "Rp" and year_revenue > BATAS_UMKM:
        flags.append("Omzet tahun 1 %s melewati Rp4,8 miliar: wajib dikukuhkan sebagai PKP (PPN) dan PPh Final 0,5%% tidak berlaku lagi. Tanyakan ke konsultan pajak." % uang(year_revenue, cur))
    if cur == "Rp" and tax["entity"] == "orang_pribadi" and BEBAS_OP < year_revenue <= BATAS_UMKM:
        notes.append("Omzet melewati Rp500 juta: PPh Final 0,5% mulai dibayar atas kelebihannya. Kalau jualan di marketplace, kabari marketplace lewat surat pernyataan omzet (PMK 37/2025).")
    if tax["original"] in ("cv", "firma", "pt"):
        notes.append("CV, firma dan PT biasa yang baru terdaftar tidak lagi bisa memakai PPh Final 0,5% (PP 20/2026). Dihitung dengan tarif umum badan dan fasilitas Pasal 31E sebagai perkiraan.")
    if receivable_end > 0.5:
        notes.append("Piutang yang belum masuk di akhir bulan 12: %s." % uang(receivable_end, cur))
    if payable_end > 0.5:
        notes.append("Utang ke pemasok yang belum dibayar di akhir bulan 12: %s." % uang(payable_end, cur))

    return {
        "business": spec.get("business", ""), "unit": u_name, "currency": cur,
        "price": p, "variable_per_unit": var, "contribution": contribution,
        "contribution_pct": contribution_pct, "fixed_monthly": fixed, "thr_base": thr_base,
        "startup": startup, "plan_per_month": plan, "plan_per_day": plan / days if days else 0,
        "days_per_month": days, "margin_at_plan": margin_at_plan,
        "breakeven_per_month": be_month, "breakeven_per_day": be_day,
        "capacity_per_day": cap, "year1_revenue": year_revenue, "year1_profit": year_profit,
        "year1_tax": year_tax, "year1_thr": year_thr, "year1_after_startup": year_profit - startup,
        "payback_month": payback, "cash_needed": cash_needed, "receivable_end": receivable_end,
        "payable_end": payable_end, "payables": {"upfront": pay_up, "lag_months": pay_lag},
        "tax_entity": tax["entity"], "collection": {"upfront": upfront, "lag_months": lag},
        "capital_available": modal, "months": months, "flags": flags, "notes": notes,
        "variable_items": spec.get("variable", []), "fixed_items": fixed_items,
        "startup_items": spec.get("startup", []),
    }


def scaled(spec, volume):
    s = copy.deepcopy(spec)
    for k in ("plan_per_day", "plan_per_month"):
        if k in s:
            s[k] = float(s[k]) * volume
    for k in ("ramp_per_day", "ramp_per_month"):
        if k in s:
            s[k] = [float(v) * volume for v in s[k]]
    return s


def sensitivity(spec):
    """Skenario yang harus bisa dilewati setiap rencana."""
    base = analyse(spec)
    rows = [("Rencana dasar", base),
            ("Harga -10%", analyse(spec, price=base["price"] * 0.9)),
            ("Volume -20%", analyse(spec, volume=0.8))]
    worse = copy.deepcopy(spec)
    for it in worse.get("variable", []):
        if "cost" in it:
            it["cost"] = float(it["cost"]) * 1.15
        if "pct" in it:
            it["pct"] = float(it["pct"]) * 1.15
    rows.append(("Biaya per unit +15%", analyse(worse)))
    if spec.get("collection"):
        rows.append(("Pelanggan telat bayar 1 bulan lagi", analyse(spec, extra_lag=1)))
    return rows


# ── laporan ─────────────────────────────────────────────────────────────────────
def _items_line(items, cur, price=None):
    out = []
    for it in items:
        if "pct" in it and "cost" not in it:
            out.append("%s %s" % (it.get("label", "biaya"), persen(float(it["pct"]), 1)))
        else:
            out.append("%s %s" % (it.get("label", "biaya"), uang(float(it["cost"]), cur)))
    return ", ".join(out)


def report(spec, a):
    u, cur = a["unit"], a["currency"]
    L = ["# Unit economics: %s" % (a["business"] or "usahamu"), "",
         "Semua angka di bawah berasal dari file input. Tidak ada yang dicari atau ditebak.", "",
         "## Satu %s" % u, "", "| baris | per %s |" % u, "| --- | ---: |",
         "| Harga jual | %s |" % uang(a["price"], cur)]
    for it in a["variable_items"]:
        if "pct" in it and "cost" not in it:
            L.append("| %s (%s dari harga) | -%s |" % (it.get("label", "biaya"), persen(float(it["pct"]), 1),
                                                    uang(float(it["pct"]) * a["price"], cur)))
        else:
            L.append("| %s | -%s |" % (it.get("label", "biaya"), uang(float(it["cost"]), cur)))
    L.append("| **Kontribusi** (sisa per %s untuk menutup biaya tetap) | **%s** (%s) |"
             % (u, uang(a["contribution"], cur), persen(a["contribution_pct"])))
    L += ["", "## Margin yang sebenarnya", ""]
    L.append("Biaya tetap: %s per bulan (%s)." % (uang(a["fixed_monthly"], cur), _items_line(a["fixed_items"], cur) or "tidak ada"))
    if a["thr_base"]:
        L.append("THR: %s, dibayar sekali di bulan Lebaran." % uang(a["thr_base"], cur))
    L.append("")
    if math.isinf(a["breakeven_per_month"]):
        L.append("- **Titik impas: tidak pernah tercapai** (setiap %s rugi)." % u)
    elif a["breakeven_per_month"] == 0:
        L.append("- **Tidak ada biaya tetap**, jadi tidak ada titik impas: setiap %s yang terjual langsung menyisakan %s." % (u, uang(a["contribution"], cur)))
    else:
        L.append("- **Titik impas: %s %s per bulan** (sekitar %s per hari). Di bawah itu, usaha rugi setiap bulan."
                 % (angka(math.ceil(a["breakeven_per_month"])), u, angka(a["breakeven_per_day"], 1)))
    L.append("- **Margin pada rencana** (%s %s per bulan): **%s** dari setiap penjualan, setelah semua biaya, sebelum pajak."
             % (angka(a["plan_per_month"]), u, persen(a["margin_at_plan"])))
    if a["capacity_per_day"] is not None:
        L.append("- Kapasitas: %s per hari." % a["capacity_per_day"])
    L += ["", "## Tahun 1, bulan per bulan", "",
          "| bulan | %s | omzet | pajak | laba | kas masuk | kas kumulatif (setelah modal awal %s) |" % (u, uang(a["startup"], cur)),
          "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for m in a["months"]:
        label = "%d (%s)%s" % (m["month"], m["label"], ", THR" if m["thr"] else "")
        L.append("| %s | %s | %s | %s | %s | %s | %s |" % (label, angka(m["units"]), uang(m["revenue"], cur), uang(m["tax"], cur),
                                                          uang(m["profit"], cur), uang(m["cash_in"], cur), uang(m["cumulative_cash"], cur)))
    L += ["", "- **Laba operasional tahun 1: %s** dari omzet %s, setelah pajak %s%s."
          % (uang(a["year1_profit"], cur), uang(a["year1_revenue"], cur), uang(a["year1_tax"], cur),
             (" dan THR %s" % uang(a["year1_thr"], cur)) if a["year1_thr"] else ""),
          "- Setelah modal awal %s: %s." % (uang(a["startup"], cur), uang(a["year1_after_startup"], cur)),
          "- Modal awal kembali (berdasarkan kas): %s." % (("bulan %d" % a["payback_month"]) if a["payback_month"] else "belum dalam tahun 1"),
          "- **Kas yang dibutuhkan sebelum usaha membiayai dirinya sendiri: %s.**" % uang(a["cash_needed"], cur)]
    if a["capital_available"] is not None:
        L.append("- Modal tersedia: %s." % uang(float(a["capital_available"]), cur))
    if a["collection"]["upfront"] < 1:
        L.append("- Pembayaran pelanggan: %s di muka, sisanya %d bulan kemudian." % (persen(a["collection"]["upfront"]), a["collection"]["lag_months"]))
    if a["payables"]["upfront"] < 1:
        L.append("- Pembayaran ke pemasok: %s di muka, sisanya %d bulan kemudian." % (persen(a["payables"]["upfront"]), a["payables"]["lag_months"]))
    L += ["", "## Bagaimana kalau", "",
          "| skenario | margin pada rencana | titik impas per bulan | laba tahun 1 | kas dibutuhkan |",
          "| --- | ---: | ---: | ---: | ---: |"]
    for name, s in sensitivity(spec):
        L.append("| %s | %s | %s | %s | %s |" % (name, persen(s["margin_at_plan"]),
                                                "tidak pernah" if math.isinf(s["breakeven_per_month"]) else angka(math.ceil(s["breakeven_per_month"])),
                                                uang(s["year1_profit"], cur), uang(s["cash_needed"], cur)))
    L.append("")
    if a["flags"]:
        L += ["## Tanda bahaya", ""] + ["- %s" % f for f in a["flags"]] + [""]
    else:
        L.append("Tidak ada tanda bahaya di angka ini. Angka ini hanya sebaik inputnya: cocokkan setiap biaya dengan penawaran harga asli.")
        L.append("")
    if a["notes"]:
        L += ["## Catatan", ""] + ["- %s" % n for n in a["notes"]] + [""]
    L.append("_Pajak dihitung dengan skema %s. Ini perkiraan, bukan nasihat pajak: cek ke KPP atau konsultan pajak._" % a["tax_entity"].replace("_", " "))
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("numbers", help="file numbers.json usahamu")
    ap.add_argument("--out", help="tulis laporan ke file ini (markdown)")
    ap.add_argument("--json", action="store_true", help="cetak angka sebagai JSON")
    ap.add_argument("--price", "--harga", dest="price", type=float, help="harga untuk skenario")
    ap.add_argument("--volume", type=float, default=1.0, help="pengali volume untuk skenario (0.8 = turun 20%%)")
    args = ap.parse_args(argv)
    try:
        spec = load(args.numbers)
        if args.price is not None:
            spec = dict(spec, price=args.price)
        if args.volume != 1.0:
            spec = scaled(spec, args.volume)
        a = analyse(spec)
        text = None if args.json else report(spec, a)
    except NumbersError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    if args.json:
        out = {k: v for k, v in a.items() if not k.endswith("_items")}
        for k in ("breakeven_per_day", "breakeven_per_month", "margin_at_plan"):
            if isinstance(out[k], float) and math.isinf(out[k]):
                out[k] = None
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return 0
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("ditulis ke %s" % args.out)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
