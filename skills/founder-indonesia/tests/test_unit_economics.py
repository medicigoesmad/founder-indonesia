import copy
import json
import math
import os
import subprocess
import sys
import unittest

from _load import load, asset, SCRIPTS

ue = load("unit_economics")


def spec():
    with open(asset("contoh-angka.json"), encoding="utf-8") as fh:
        return json.load(fh)


def simple(**kw):
    s = {"business": "uji", "unit": "pcs", "price": 10000, "variable": [{"label": "bahan", "cost": 6000}],
         "fixed_monthly": [{"label": "sewa", "cost": 1000000}], "startup": [{"label": "alat", "cost": 2000000}],
         "plan_per_month": 1000, "tax": {"entity": "none"}}
    s.update(kw)
    return s


class Contoh(unittest.TestCase):
    def test_contoh_sesuai_hitungan_manual(self):
        a = ue.analyse(spec())
        self.assertAlmostEqual(a["contribution"], 10120, places=2)
        self.assertEqual(a["year1_revenue"], 548100000)
        self.assertAlmostEqual(a["year1_tax"], 240500, places=2)       # 0,5% x (548,1 jt - 500 jt)
        self.assertAlmostEqual(a["year1_thr"], 10577592, places=2)
        self.assertEqual(round(a["year1_profit"]), 107608804)
        self.assertEqual(math.ceil(a["breakeven_per_month"]), 1650)
        self.assertEqual(round(a["margin_at_plan"] * 100), 28)
        self.assertEqual(a["payback_month"], 8)
        self.assertEqual(round(a["cash_needed"]), 47505368)
        self.assertEqual(len(a["flags"]), 1)
        self.assertIn("modal tersedia", a["flags"][0])

    def test_thr_hanya_di_bulan_lebaran(self):
        a = ue.analyse(spec())
        thr = [m for m in a["months"] if m["thr"]]
        self.assertEqual([m["label"] for m in thr], ["Mar"])

    def test_laporan_berbahasa_indonesia_dan_rupiah(self):
        s = spec()
        text = ue.report(s, ue.analyse(s))
        self.assertIn("Rp18.000", text)
        self.assertIn("Titik impas", text)
        self.assertIn("3 (Mar), THR", text)
        self.assertIn("Tanda bahaya", text)
        self.assertNotIn("$", text)


class Format(unittest.TestCase):
    def test_uang_dan_angka(self):
        self.assertEqual(ue.uang(1234567.4), "Rp1.234.567")
        self.assertEqual(ue.uang(-2500), "-Rp2.500")
        self.assertEqual(ue.uang(6.5, "$"), "$6.50")
        self.assertEqual(ue.angka(1234.56, 1), "1.234,6")
        self.assertEqual(ue.persen(0.125, 1), "12,5%")


class Pajak(unittest.TestCase):
    def test_orang_pribadi_bebas_sampai_500_juta(self):
        a = ue.analyse(simple(price=40000000, variable=[], plan_per_month=1, tax={"entity": "orang_pribadi"}))
        # omzet 480 jt setahun: di bawah Rp500 juta, tidak ada pajak
        self.assertEqual(a["year1_tax"], 0)
        b = ue.analyse(simple(price=50000000, variable=[], plan_per_month=1, tax={"entity": "orang_pribadi"}))
        self.assertAlmostEqual(b["year1_tax"], 0.005 * (600000000 - 500000000))

    def test_pt_perorangan_tanpa_pembebasan(self):
        a = ue.analyse(simple(price=10000000, variable=[], plan_per_month=1, tax={"entity": "pt_perorangan"}))
        self.assertAlmostEqual(a["year1_tax"], 0.005 * 120000000)

    def test_tahun_pajak_mulai_ulang_di_januari(self):
        s = simple(price=60000000, variable=[], plan_per_month=1, start_month=7, tax={"entity": "orang_pribadi"})
        a = ue.analyse(s)
        # Jul-Des 360 jt (bebas), Jan-Jun 360 jt (bebas, tahun pajak baru)
        self.assertEqual(a["year1_tax"], 0)
        self.assertEqual(a["months"][6]["label"], "Jan")

    def test_badan_umum_pakai_fasilitas_31e(self):
        a = ue.analyse(simple(tax={"entity": "cv"}))
        pre = 12 * (1000 * 4000 - 1000000)
        self.assertAlmostEqual(a["year1_tax"], 0.22 * pre * 0.5)
        self.assertTrue(any("PP 20/2026" in n for n in a["notes"]))

    def test_omzet_di_atas_48_miliar_ditandai(self):
        a = ue.analyse(simple(price=500000000, variable=[], plan_per_month=1))
        self.assertTrue(any("PKP" in f for f in a["flags"]))


class Biaya(unittest.TestCase):
    def test_biaya_persen_dari_harga(self):
        a = ue.analyse(simple(variable=[{"label": "bahan", "cost": 6000}, {"label": "admin", "pct": 0.1}]))
        self.assertAlmostEqual(a["variable_per_unit"], 7000)
        b = ue.analyse(simple(variable=[{"label": "bahan", "cost": 6000}, {"label": "admin", "pct": 0.1}]), price=20000)
        self.assertAlmostEqual(b["variable_per_unit"], 8000)

    def test_pct_ditulis_sebagai_persen_ditolak(self):
        with self.assertRaises(ue.NumbersError):
            ue.analyse(simple(variable=[{"label": "admin", "pct": 10}]))

    def test_tempo_menaikkan_kebutuhan_kas_bukan_laba(self):
        tunai = ue.analyse(simple())
        tempo = ue.analyse(simple(collection={"upfront": 0.3, "lag_months": 2}))
        self.assertEqual(round(tunai["year1_profit"]), round(tempo["year1_profit"]))
        self.assertGreater(tempo["cash_needed"], tunai["cash_needed"])
        self.assertAlmostEqual(tempo["receivable_end"], 0.7 * 10000 * 1000 * 2)

    def test_tempo_ke_pemasok_menurunkan_kebutuhan_kas(self):
        lunas = ue.analyse(simple(collection={"upfront": 0.5, "lag_months": 1}))
        cocok = ue.analyse(simple(collection={"upfront": 0.5, "lag_months": 1},
                                  payables={"upfront": 0.5, "lag_months": 1}))
        self.assertEqual(round(lunas["year1_profit"]), round(cocok["year1_profit"]))
        self.assertLess(cocok["cash_needed"], lunas["cash_needed"])
        self.assertAlmostEqual(cocok["payable_end"], 0.5 * 6000 * 1000)
        with self.assertRaises(ue.NumbersError):
            ue.analyse(simple(payables={"upfront": 2}))

    def test_volume_per_bulan_dan_per_hari_setara(self):
        a = ue.analyse(simple(plan_per_month=900))
        s = simple(plan_per_day=30)
        del s["plan_per_month"]
        b = ue.analyse(s)
        self.assertAlmostEqual(a["year1_profit"], b["year1_profit"])

    def test_input_salah_ditolak(self):
        with self.assertRaises(ue.NumbersError):
            ue.analyse(simple(ramp_per_month=[1, 2, 3]))
        with self.assertRaises(ue.NumbersError):
            ue.analyse(simple(ramp_per_month=[1] * 12, ramp_per_day=[1] * 12))
        s = simple()
        del s["plan_per_month"]
        with self.assertRaises(ue.NumbersError):
            ue.analyse(s)
        with self.assertRaises(ue.NumbersError):
            ue.analyse(simple(tax={"entity": "yayasan"}))

    def test_tanpa_biaya_tetap_tidak_ada_titik_impas(self):
        s = simple(fixed_monthly=[], startup=[])
        a = ue.analyse(s)
        self.assertEqual(a["breakeven_per_month"], 0)
        self.assertEqual(a["cash_needed"], 0)
        self.assertIn("Tidak ada biaya tetap", ue.report(s, a))

    def test_harga_di_bawah_biaya_ditandai(self):
        a = ue.analyse(simple(price=5000))
        self.assertTrue(math.isinf(a["breakeven_per_month"]))
        self.assertTrue(any("rugi sebelum biaya tetap" in f for f in a["flags"]))

    def test_thr_tanpa_bulan_lebaran_ditandai(self):
        a = ue.analyse(simple(fixed_monthly=[{"label": "gaji", "cost": 1000000, "thr": True}]))
        self.assertEqual(a["year1_thr"], 0)
        self.assertTrue(any("lebaran_month" in f for f in a["flags"]))

    def test_skenario_bergerak_ke_arah_yang_benar(self):
        rows = dict(ue.sensitivity(spec()))
        base = rows["Rencana dasar"]
        self.assertLess(rows["Harga -10%"]["year1_profit"], base["year1_profit"])
        self.assertLess(rows["Volume -20%"]["year1_profit"], base["year1_profit"])
        self.assertLess(rows["Biaya per unit +15%"]["year1_profit"], base["year1_profit"])
        tempo = dict(ue.sensitivity(simple(collection={"upfront": 0.5, "lag_months": 1})))
        self.assertGreater(tempo["Pelanggan telat bayar 1 bulan lagi"]["cash_needed"], tempo["Rencana dasar"]["cash_needed"])


class Cli(unittest.TestCase):
    def test_json_dan_harga_bahasa_indonesia(self):
        out = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "unit_economics.py"), asset("contoh-angka.json"),
                              "--json", "--harga", "20000"], capture_output=True, text=True, check=True).stdout
        a = json.loads(out)
        self.assertEqual(a["price"], 20000)

    def test_file_rusak_keluar_dua(self):
        r = subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "unit_economics.py"), "/tidak/ada.json"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("tidak ada", r.stderr)


if __name__ == "__main__":
    unittest.main()
