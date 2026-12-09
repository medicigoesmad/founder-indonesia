import csv
import json
import os
import shutil
import tempfile
import unittest

from _load import load

vw = load("van_westendorp")


def rows(n=40):
    out = []
    for i in range(n):
        k = i / float(n - 1)
        out.append((25000 + 10000 * k, 40000 + 10000 * k, 60000 + 15000 * k, 75000 + 20000 * k))
    return out


class Harga(unittest.TestCase):
    def test_titik_berurutan_dan_di_dalam_jawaban(self):
        p = vw.analyse(rows())["points"]
        for k in ("PMC", "PME", "OPP", "IPP"):
            self.assertIsNotNone(p[k], k)
            self.assertTrue(25000 <= p[k] <= 95000, (k, p[k]))
        self.assertLess(p["PMC"], p["PME"])
        self.assertLessEqual(p["PMC"], p["OPP"])
        self.assertLessEqual(p["OPP"], p["PME"])

    def test_baca_angka_gaya_indonesia(self):
        cases = {"Rp15.000": 15000, "15rb": 15000, "15k": 15000, "1,5jt": 1500000, "15.000,50": 15000.5,
                 "Rp 1.250.000": 1250000, "12,5rb": 12500, "36000": 36000, "6.50": 6.5, "15,000": 15000}
        for raw, want in cases.items():
            self.assertAlmostEqual(vw._f(raw), want, msg=raw)
        for bad in ("abc", "", None, "0", True):
            self.assertIsNone(vw._f(bad), bad)

    def test_jawaban_panel_berformat_rupiah_terbaca(self):
        d = tempfile.mkdtemp()
        try:
            for i, r in enumerate(rows(6)):
                with open(os.path.join(d, "P%03d.json" % i), "w") as fh:
                    json.dump({"price_too_cheap": "Rp%s" % "{:,.0f}".format(r[0]).replace(",", "."),
                               "price_cheap": "%drb" % (r[1] // 1000), "price_expensive": r[2],
                               "price_too_expensive": str(int(r[3]))}, fh)
            got, dropped = vw.read(d)
            self.assertEqual((len(got), dropped), (6, 0))
        finally:
            shutil.rmtree(d)

    def test_baris_tidak_berurutan_dan_kurang_dibuang(self):
        d = tempfile.mkdtemp()
        path = os.path.join(d, "p.csv")
        with open(path, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(vw.KEYS)
            for r in rows(10):
                w.writerow(r)
            w.writerow((90000, 40000, 60000, 80000))
            w.writerow((30000, "", 60000, 80000))
        got, dropped = vw.read(path)
        self.assertEqual((len(got), dropped), (10, 2))
        shutil.rmtree(d)

    def test_jawaban_terlalu_sedikit_ditolak(self):
        with self.assertRaises(vw.PricingError):
            vw.analyse(rows(4))

    def test_harga_bulat_di_dalam_rentang(self):
        b = vw.harga_bulat(14200, 21800)
        self.assertTrue(all(14200 <= x <= 21800 for x in b))
        self.assertTrue(any(x % 1000 == 900 for x in b))
        self.assertEqual(vw.harga_bulat(None, 5), [])

    def test_laporan_menempatkan_harga(self):
        res = vw.analyse(rows())
        self.assertIn("**di dalam** rentang", vw.report(res, 0, price=55000))
        self.assertIn("**di atas** rentang", vw.report(res, 0, price=400000))
        self.assertIn("Rentang yang bisa diterima: Rp", vw.report(res, 0))


if __name__ == "__main__":
    unittest.main()
