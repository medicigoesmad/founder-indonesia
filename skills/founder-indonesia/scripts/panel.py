#!/usr/bin/env python3
"""Panel pembeli untuk tahap konsumen founder-indonesia. Hanya standard library, tanpa jaringan.

Tool ini mengurus administrasi sekumpulan pembeli simulasi: membagikan satu kartu
persona per pembeli dari profil pelanggan target (penghasilan, umur, kebiasaan
belanja, keberatan, cara bayar, tempat belanja), menulis satu brief per pembeli
untuk dijawab sub-agent, mengecek jawaban, lalu menghitung siapa yang beli, siapa
yang tidak, dan kenapa.

    python3 panel.py init --customer founder/customer.json --pitch founder/pitch.md [--n 100] [--seed 7]
    python3 panel.py prompts [--wave 10]     # satu brief per pembeli yang belum menjawab, dibagi per gelombang
    python3 panel.py check                   # jawaban mana yang belum ada atau rusak
    python3 panel.py save P003 < balasan.txt # simpan JSON milik pembeli itu sendiri yang ia cetak, bukan ia tulis ke file
    python3 panel.py tally [--out founder/panel/results.md]
    python3 panel.py status

State disimpan di founder/panel/ (ubah dengan --dir): panel.json, personas.json,
briefs/<id>.md, answers/<id>.json, results.md, results.json.

Tool ini tidak pernah menjawab untuk pembeli. Semua angka di results.md dihitung
dari file jawaban yang ditulis sub-agent. Pembeli simulasi berguna untuk menemukan
keberatan dan titik lemah dengan cepat dan murah. Mereka bukan pelanggan:
pastikan hal penting dengan orang sungguhan (PO, daftar tunggu, sampel ke calon
pembeli, lapak di bazar).
"""

import argparse
import json
import os
import random
import sys

NAMA = [
    "Budi", "Siti", "Agus", "Dewi", "Rizky", "Putri", "Andi", "Ayu", "Bayu", "Nurul", "Fajar", "Rina", "Hendra",
    "Wulan", "Yoga", "Intan", "Dimas", "Sari", "Arif", "Lestari", "Gilang", "Maya", "Reza", "Fitri", "Teguh",
    "Indah", "Ilham", "Novi", "Wahyu", "Dian", "Bagus", "Kartika", "Taufik", "Ratna", "Eko", "Anisa", "Galih",
    "Mega", "Iqbal", "Yuni", "Rudi", "Citra", "Fikri", "Laras", "Hadi", "Nadia", "Adit", "Desi", "Rangga", "Tari",
    "Joko", "Wening", "Ucok", "Butet", "Tigor", "Rosmauli", "Asep", "Neng", "Ujang", "Euis", "Made", "Komang",
    "Ketut", "Ni Luh", "Wayan", "Kadek", "Ahmad", "Zahra", "Fauzan", "Khadijah", "Yohanes", "Maria", "Petrus",
    "Theresia", "Albert", "Felicia", "Hendrik", "Grace", "Kevin", "Jessica", "Steven", "Angeline", "Erwin", "Lili",
    "Andika", "Salsabila", "Rafi", "Aulia", "Irfan", "Shinta", "Daeng", "Andi Tenri", "Muhammad", "Nur", "Fadli",
    "Rahmawati", "Yusuf", "Halimah", "Bonar", "Ria", "Marten", "Yuliana", "Frans", "Agnes", "Kornelius", "Martha",
    "Samuel", "Ester", "Datuk", "Upik", "Rahmat", "Nofi", "Syahrul", "Inayah", "Gede", "Ayu Komang", "Bambang",
    "Sri", "Slamet", "Tutik", "Rendra", "Lusi", "Danu", "Mira", "Yosua", "Febri", "Ari", "Vina", "Rio", "Tia",
]
REASONS = ["harga", "kebiasaan", "kebutuhan", "kepercayaan", "kualitas", "kemudahan", "waktu", "nilai", "halal",
           "relasi", "lainnya"]
ANSWER_FIELDS = {"id", "buys", "reason_code", "reason"}
WAVE = 10
INCOME_LABEL = "Penghasilanmu sekitar {income} per bulan."


class PanelError(Exception):
    pass


def rupiah(v):
    return "Rp" + "{:,.0f}".format(round(v)).replace(",", ".")


# ── membagi kartu ───────────────────────────────────────────────────────────────
def _quota(items, n, key="share"):
    """Bagi n ke item sesuai porsinya, tepat (largest remainder)."""
    total = sum(float(it.get(key, 1)) for it in items) or 1.0
    raw = [n * float(it.get(key, 1)) / total for it in items]
    counts = [int(r) for r in raw]
    order = sorted(range(len(items)), key=lambda i: raw[i] - counts[i], reverse=True)
    for i in order[: n - sum(counts)]:
        counts[i] += 1
    return counts


def _spread(items, n, rng):
    out = []
    for it, k in zip(items, _quota(items, n)):
        out += [it] * k
    rng.shuffle(out)
    return out


def validate_customer(c):
    for k in ("business", "target", "segments", "behaviours", "objections"):
        if k not in c or c[k] in ("", [], None):
            raise PanelError("customer.json butuh '%s'" % k)
    for s in c["segments"]:
        if "name" not in s or "income" not in s or len(s["income"]) != 2:
            raise PanelError("setiap segmen butuh 'name' dan 'income' [rendah, tinggi] dalam rupiah")
    for b in c["behaviours"]:
        if "name" not in b:
            raise PanelError("setiap kebiasaan belanja butuh 'name'")
    for key in ("payment_methods", "channels"):
        for x in c.get(key) or []:
            if "name" not in x:
                raise PanelError("setiap item '%s' butuh 'name'" % key)
    if "{income}" not in c.get("income_label", INCOME_LABEL):
        raise PanelError("'income_label' harus memuat {income}")


def deal(customer, n=100, seed=7):
    """Bagikan n kartu persona. Pelanggan + n + seed yang sama = kartu yang sama."""
    validate_customer(customer)
    if n < 1:
        raise PanelError("--n minimal 1")
    rng = random.Random(seed)
    age = customer.get("age", [20, 45])
    segs = _spread(customer["segments"], n, rng)
    behs = _spread(customer["behaviours"], n, rng)
    pays = _spread(customer["payment_methods"], n, rng) if customer.get("payment_methods") else [None] * n
    chans = _spread(customer["channels"], n, rng) if customer.get("channels") else [None] * n
    names = NAMA[:]
    rng.shuffle(names)
    k = 2
    while len(names) < n:
        names += ["%s %d" % (x, k) for x in NAMA]
        k += 1
    objections = customer["objections"]
    habits = customer.get("habits") or []
    cards = []
    for i in range(n):
        s, b = segs[i], behs[i]
        lo, hi = float(s["income"][0]), float(s["income"][1])
        step = -5 if hi >= 1_000_000 else -2
        cards.append({
            "id": "P%03d" % (i + 1),
            "name": names[i],
            "age": rng.randint(int(age[0]), int(age[1])),
            "segment": s["name"],
            "income": int(round(rng.uniform(lo, hi), step)),
            "behaviour": b["name"],
            "behaviour_how": b.get("how", ""),
            "objection": objections[rng.randrange(len(objections))],
            "habit": habits[rng.randrange(len(habits))] if habits else "",
            "payment": pays[i]["name"] if pays[i] else "",
            "channel": chans[i]["name"] if chans[i] else "",
        })
    return cards


# ── state ───────────────────────────────────────────────────────────────────────
def _path(d, *p):
    return os.path.join(d, *p)


def _read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _write_json(path, obj):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def init(d, customer_path, pitch_path, n=100, seed=None):
    try:
        customer = _read_json(customer_path)
    except FileNotFoundError:
        raise PanelError("file tidak ada: %s" % customer_path)
    try:
        with open(pitch_path, encoding="utf-8") as fh:
            pitch = fh.read().strip()
    except FileNotFoundError:
        raise PanelError("file tidak ada: %s (tulis pitch dulu: apa yang dijual, harganya, di mana)" % pitch_path)
    if not pitch:
        raise PanelError("pitch masih kosong")
    if seed is None:
        seed = random.SystemRandom().randrange(1, 10 ** 6)
    cards = deal(customer, n, seed)
    _write_json(_path(d, "panel.json"), {"n": n, "seed": seed, "customer": customer, "pitch": pitch})
    _write_json(_path(d, "personas.json"), cards)
    os.makedirs(_path(d, "briefs"), exist_ok=True)
    os.makedirs(_path(d, "answers"), exist_ok=True)
    return cards


def load_state(d):
    try:
        return _read_json(_path(d, "panel.json")), _read_json(_path(d, "personas.json"))
    except FileNotFoundError:
        raise PanelError("belum ada panel di %s: jalankan init dulu" % d)


BRIEF = """Kamu adalah pembeli simulasi di sebuah panel konsumen. Seorang pendiri usaha ingin tahu, sebelum mengeluarkan uang, apakah orang seperti kamu benar-benar akan membeli. Jawabanmu hanya berguna kalau jujur: kebanyakan orang tidak membeli kebanyakan barang, dan "boleh juga" yang sopan lebih buruk daripada "tidak" yang jelas.

Ingat kebiasaan orang Indonesia: banyak yang bilang "nanti dulu", "insyaallah" atau "bagus kok" karena sungkan, padahal tidak membeli. Jawab berdasarkan apa yang benar-benar akan kamu LAKUKAN, bukan apa yang sopan diucapkan.

=== SIAPA KAMU ===
{name}, {age} tahun. {segment}. {income_line}
Cara kamu belanja: {behaviour}. {behaviour_how}
{habit_line}{where_line}{pay_line}{channel_line}Hal pertama yang terlintas saat mendengar tawaran seperti ini: "{objection}"
Kamu termasuk orang-orang ini: {target}.
=== SELESAI ===

=== YANG DITAWARKAN ({seen}) ===
{pitch}
=== SELESAI ===

{decide} Jangan mengiyakan supaya enak. Jangan mengarang fakta tentang usaha ini di luar yang tertulis di atas.

Buat file {out} dengan tool penulis file (jangan hanya mencetak jawaban di balasanmu) yang HANYA berisi JSON ini, tanpa pagar markdown, tanpa teks lain. Tulis isi teksnya dalam bahasa Indonesia sehari-hari, seperti {name} bicara:
{{
  "id": "{id}",
  "buys": true atau false,
  "purchases_first_month": berapa kali kamu akan membeli di bulan pertama (0 kalau tidak beli),
  "reason_code": salah satu dari {reasons},
  "reason": "kenapa, satu atau dua kalimat, dengan gayamu sendiri",
  "objection": "keraguan yang paling berat buatmu, dengan kata-katamu",
  "would_change_my_mind": "satu hal yang akan membalik jawabanmu, atau kosong",
  "cara_bayar": "cara bayar yang akan kamu pakai (QRIS, transfer, COD, e-wallet, paylater, tunai, tempo...) atau kosong",
  "beli_di": "di mana kamu akan membelinya (WhatsApp, Shopee, TikTok Shop, toko langsung...) atau kosong",
  "price_too_cheap": harga dalam rupiah yang terasa terlalu murah sampai kamu ragu kualitasnya (angka saja, tanpa Rp dan titik),
  "price_cheap": harga dalam rupiah yang terasa murah, untung kalau beli (angka saja),
  "price_expensive": harga dalam rupiah yang mulai terasa mahal tapi mungkin masih kamu beli (angka saja),
  "price_too_expensive": harga dalam rupiah yang membuatmu pasti tidak beli (angka saja)
}}
"""


SEEN_B2C = "kamu melihatnya pertama kali, seperti orang yang lewat atau sedang scroll"
SEEN_B2B = "kamu menerimanya pertama kali, seperti surat penawaran atau pesan WhatsApp dari penjual yang belum kamu kenal"
DECIDE_B2C = ("Putuskan seperti {name} akan memutuskan, dengan uang, kebiasaan dan keraguan {name}, di minggu biasa"
              " (bukan saat gajian atau THR, kecuali itu memang disebut di atas).")
DECIDE_B2B = ("Putuskan seperti {name} akan memutuskan untuk organisasinya, bukan untuk dirinya sendiri: dengan anggaran,"
              " proses persetujuan, pemasok yang sudah ada, dan risiko kalau barang telat atau salah. \"Beli\" berarti"
              " organisasimu benar-benar memesan dan membayar DP dalam musim pesanan berikutnya, bukan sekadar minta"
              " penawaran.")


def _brief(state, c, out):
    cust = state["customer"]
    b2b = cust.get("buyer_type", "b2c") == "b2b"
    label = cust.get("income_label", INCOME_LABEL)
    return BRIEF.format(
        pitch=state["pitch"], target=cust["target"], out=os.path.abspath(out),
        income_line=label.format(income=rupiah(c["income"])),
        habit_line=("Keseharianmu: %s.\n" % c["habit"]) if c.get("habit") else "",
        where_line=("Lokasimu: %s.\n" % cust["where"]) if cust.get("where") else "",
        seen=SEEN_B2B if b2b else SEEN_B2C,
        decide=(DECIDE_B2B if b2b else DECIDE_B2C).format(name=c["name"]),
        pay_line=("Biasanya kamu bayar dengan: %s.\n" % c["payment"]) if c.get("payment") else "",
        channel_line=("Kamu paling sering belanja lewat: %s.\n" % c["channel"]) if c.get("channel") else "",
        reasons=" / ".join(REASONS), **c)


def write_briefs(d, wave=WAVE):
    state, cards = load_state(d)
    todo = []
    for c in cards:
        out = _path(d, "answers", c["id"] + ".json")
        if _answer_ok(out, c["id"]) is None:
            continue
        bp = _path(d, "briefs", c["id"] + ".md")
        with open(bp, "w", encoding="utf-8") as fh:
            fh.write(_brief(state, c, out))
        todo.append((c["id"], os.path.abspath(bp)))
    return [todo[i:i + wave] for i in range(0, len(todo), wave)]


def _answer_ok(path, pid):
    """None kalau file jawaban baik, selain itu string singkat masalahnya."""
    if not os.path.exists(path):
        return "belum ada"
    try:
        a = _read_json(path)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return "bukan JSON yang valid"
    if not isinstance(a, dict):
        return "bukan objek JSON"
    missing = ANSWER_FIELDS - set(a)
    if missing:
        return "kurang " + ", ".join(sorted(missing))
    if a.get("id") != pid:
        return "id-nya %r, seharusnya %s" % (a.get("id"), pid)
    if not isinstance(a.get("buys"), bool):
        return "'buys' harus true atau false"
    if a.get("reason_code") not in REASONS:
        return "reason_code %r bukan salah satu dari %s" % (a.get("reason_code"), ", ".join(REASONS))
    return None


def save(d, pid, text):
    """Simpan jawaban MILIK pembeli itu yang ia cetak alih-alih ia tulis. Tidak pernah untuk menjawab atas namanya."""
    _, cards = load_state(d)
    if pid not in {c["id"] for c in cards}:
        raise PanelError("tidak ada pembeli %s di panel ini" % pid)
    start = text.find("{")
    if start < 0:
        raise PanelError("tidak ada objek JSON di balasan")
    try:
        obj, _ = json.JSONDecoder().raw_decode(text[start:])
    except json.JSONDecodeError as e:
        raise PanelError("JSON di balasan tidak bisa dibaca: %s" % e)
    path = _path(d, "answers", pid + ".json")
    _write_json(path, obj)
    prob = _answer_ok(path, pid)
    if prob:
        os.remove(path)
        raise PanelError("jawaban %s tidak valid (%s); jalankan ulang brief-nya" % (pid, prob))
    return path


def check(d):
    _, cards = load_state(d)
    probs = []
    for c in cards:
        p = _answer_ok(_path(d, "answers", c["id"] + ".json"), c["id"])
        if p:
            probs.append((c["id"], p))
    return probs


# ── rekap ───────────────────────────────────────────────────────────────────────
def _rate(rows):
    return (sum(1 for r in rows if r["buys"]) / len(rows)) if rows else 0.0


def _num(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    try:
        return float(str(v).replace("Rp", "").replace(".", "").replace(",", ".").strip())
    except (TypeError, ValueError):
        return None


def tally(d):
    state, cards = load_state(d)
    by_id = {c["id"]: c for c in cards}
    rows, skipped = [], []
    for c in cards:
        path = _path(d, "answers", c["id"] + ".json")
        p = _answer_ok(path, c["id"])
        if p:
            skipped.append((c["id"], p))
            continue
        a = _read_json(path)
        rows.append(dict(by_id[c["id"]], **{k: v for k, v in a.items() if k != "id"}, id=c["id"]))
    if not rows:
        raise PanelError("belum ada jawaban yang valid: jalankan brief-nya dulu (panel.py prompts)")

    def group(key):
        out = {}
        for r in rows:
            if r.get(key):
                out.setdefault(r[key], []).append(r)
        return sorted(((k, len(v), _rate(v)) for k, v in out.items()), key=lambda t: -t[2])

    incomes = sorted(r["income"] for r in rows)
    cut1, cut2 = incomes[len(incomes) // 3], incomes[2 * len(incomes) // 3]
    for r in rows:
        if r["income"] < cut1:
            r["income_band"] = "di bawah %s" % rupiah(cut1)
        elif r["income"] >= cut2:
            r["income_band"] = "%s ke atas" % rupiah(cut2)
        else:
            r["income_band"] = "%s sampai %s" % (rupiah(cut1), rupiah(cut2))

    no = [r for r in rows if not r["buys"]]
    yes = [r for r in rows if r["buys"]]

    def reasons(rs):
        out = {}
        for r in rs:
            out.setdefault(r["reason_code"], []).append(r)
        return sorted(((k, v) for k, v in out.items()), key=lambda kv: -len(kv[1]))

    def mean(vals):
        vals = [v for v in vals if v is not None]
        return sum(vals) / len(vals) if vals else None

    def counts(key, rs):
        out = {}
        for r in rs:
            v = (r.get(key) or "").strip()
            if v:
                out[v] = out.get(v, 0) + 1
        return sorted(out.items(), key=lambda kv: -kv[1])

    return {
        "business": state["customer"]["business"], "seed": state["seed"], "dealt": len(cards),
        "answered": len(rows), "skipped": skipped, "buys": len(yes), "passes": len(no),
        "buy_rate": len(yes) / len(rows),
        "by_segment": group("segment"), "by_behaviour": group("behaviour"), "by_income": group("income_band"),
        "by_payment": group("payment"), "by_channel": group("channel"),
        "why_not": [(k, len(v), [r["reason"] for r in v[:2]], [r["id"] for r in v[:2]]) for k, v in reasons(no)],
        "why_yes": [(k, len(v), [r["reason"] for r in v[:2]], [r["id"] for r in v[:2]]) for k, v in reasons(yes)],
        "flip": [r["would_change_my_mind"] for r in no if (r.get("would_change_my_mind") or "").strip()],
        "buyer_payment": counts("cara_bayar", yes), "buyer_channel": counts("beli_di", yes),
        "purchases_first_month_per_buyer": mean([_num(r.get("purchases_first_month")) for r in yes]),
        "price_answers": sum(1 for r in rows if all(_num(r.get(k)) is not None for k in
                                                     ("price_too_cheap", "price_cheap", "price_expensive", "price_too_expensive"))),
    }


def results_md(res):
    pct = lambda v: "%.0f%%" % (v * 100)
    L = ["# Panel pembeli: %s" % res["business"], ""]
    L.append("**%d beli · %d tidak** (%s beli) dari %d pembeli simulasi. Seed %s, jadi kartu yang sama bisa dibagikan lagi."
             % (res["buys"], res["passes"], pct(res["buy_rate"]), res["answered"], res["seed"]))
    if res["skipped"]:
        L += ["", "%d dari %d pembeli tidak punya jawaban valid dan tidak dihitung: %s." % (
            len(res["skipped"]), res["dealt"], ", ".join("%s (%s)" % s for s in res["skipped"][:10]))]
    L += ["", "Ini pembeli simulasi, bukan pelanggan. Model bahasa cenderung mengiyakan, jadi anggap tingkat beli ini"
              " sebagai batas atas. Pakai untuk menemukan keberatan dan titik lemah, lalu pastikan yang besar dengan"
              " orang sungguhan sebelum mengeluarkan uang."]
    sections = [("Per segmen", "by_segment"), ("Per kebiasaan belanja", "by_behaviour"), ("Per penghasilan", "by_income"),
                ("Per cara bayar", "by_payment"), ("Per tempat belanja", "by_channel")]
    for title, key in sections:
        if not res.get(key):
            continue
        L += ["", "## %s" % title, "", "| kelompok | pembeli | tingkat beli |", "| --- | ---: | ---: |"]
        for k, n, r in res[key]:
            L.append("| %s | %d | %s%s |" % (k, n, pct(r), "  (sedikit)" if n < 8 else ""))
    for title, key in (("Kenapa tidak beli", "why_not"), ("Kenapa beli", "why_yes")):
        L += ["", "## %s" % title, "", "| alasan | pembeli | dengan kata-kata mereka |", "| --- | ---: | --- |"]
        for k, n, quotes, ids in res[key]:
            L.append("| %s | %d | %s |" % (k, n, " · ".join('"%s" (%s)' % (q.replace("|", "/"), i) for q, i in zip(quotes, ids))))
    if res["flip"]:
        L += ["", "## Yang bisa membalik jawaban tidak", ""] + ["- %s" % f for f in res["flip"][:12]]
    if res.get("buyer_payment"):
        L += ["", "Cara bayar yang disebut pembeli: %s." % ", ".join("%s (%d)" % kv for kv in res["buyer_payment"][:6])]
    if res.get("buyer_channel"):
        L += ["", "Tempat beli yang disebut pembeli: %s." % ", ".join("%s (%d)" % kv for kv in res["buyer_channel"][:6])]
    if res["purchases_first_month_per_buyer"] is not None:
        L += ["", "Rata-rata pembeli bilang akan membeli **%s kali** di bulan pertama." % (
            ("%.1f" % res["purchases_first_month_per_buyer"]).replace(".", ","))]
    if res["price_answers"]:
        L += ["", "%d pembeli memberi keempat jawaban harga. Jalankan van_westendorp.py pada folder answers." % res["price_answers"]]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dir", default=os.path.join("founder", "panel"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init")
    i.add_argument("--customer", required=True)
    i.add_argument("--pitch", required=True)
    i.add_argument("--n", type=int, default=100)
    i.add_argument("--seed", type=int)
    p = sub.add_parser("prompts")
    p.add_argument("--wave", type=int, default=WAVE)
    sub.add_parser("check")
    sv = sub.add_parser("save")
    sv.add_argument("id")
    t = sub.add_parser("tally")
    t.add_argument("--out")
    sub.add_parser("status")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "init":
            cards = init(a.dir, a.customer, a.pitch, a.n, a.seed)
            st, _ = load_state(a.dir)
            print("%d pembeli dibagikan (seed %s) ke %s. Berikutnya: panel.py prompts" % (len(cards), st["seed"], a.dir))
        elif a.cmd == "prompts":
            waves = write_briefs(a.dir, a.wave)
            n = sum(len(w) for w in waves)
            if not n:
                print("semua pembeli sudah punya jawaban valid. Berikutnya: panel.py tally")
            else:
                print("%d brief dalam %d gelombang (maks %d). Jalankan satu gelombang per kali:" % (n, len(waves), a.wave))
                for k, w in enumerate(waves, 1):
                    print("gelombang %d: %s" % (k, " ".join("%s=%s" % job for job in w)))
        elif a.cmd == "check":
            probs = check(a.dir)
            if not probs:
                print("semua jawaban ada dan valid")
            for pid, prob in probs:
                print("%s: %s" % (pid, prob))
            return 1 if probs else 0
        elif a.cmd == "save":
            print("tersimpan %s" % save(a.dir, a.id, sys.stdin.read()))
        elif a.cmd == "tally":
            res = tally(a.dir)
            out = a.out or _path(a.dir, "results.md")
            with open(out, "w", encoding="utf-8") as fh:
                fh.write(results_md(res))
            _write_json(_path(a.dir, "results.json"), res)
            print("%d beli · %d tidak (%.0f%%). Ditulis ke %s" % (res["buys"], res["passes"], res["buy_rate"] * 100, out))
        elif a.cmd == "status":
            st, cards = load_state(a.dir)
            probs = check(a.dir)
            print("%d pembeli (seed %s), %d sudah menjawab, %d belum" % (len(cards), st["seed"], len(cards) - len(probs), len(probs)))
    except PanelError as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
