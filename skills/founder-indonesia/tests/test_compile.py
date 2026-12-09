import json
import os
import shutil
import tempfile
import unittest

from _load import load, asset

plan = load("compile")


class Susun(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        with open(os.path.join(self.d, "idea.md"), "w", encoding="utf-8") as fh:
            fh.write("# Kopi Pagi\n\nKios kopi susu gula aren di Jalan Kertajaya.\n")

    def tearDown(self):
        shutil.rmtree(self.d)

    def numbers(self, **change):
        with open(asset("contoh-angka.json"), encoding="utf-8") as fh:
            s = json.load(fh)
        s.update(change)
        with open(os.path.join(self.d, "numbers.json"), "w", encoding="utf-8") as fh:
            json.dump(s, fh)

    def panel(self, buys, n=100):
        os.makedirs(os.path.join(self.d, "panel"), exist_ok=True)
        with open(os.path.join(self.d, "panel", "results.json"), "w") as fh:
            json.dump({"buys": buys, "passes": n - buys, "answered": n, "buy_rate": buys / float(n)}, fh)

    def test_tanpa_angka_belum_lengkap(self):
        v, text = plan.compile_plan(self.d)
        self.assertEqual(v, "Belum lengkap")
        self.assertIn("jalankan tahap CFO", text)

    def test_modal_kurang_membuat_belum(self):
        self.numbers()
        self.panel(40)
        v, text = plan.compile_plan(self.d)
        self.assertEqual(v, "Belum")
        self.assertIn("✗ Kas yang dibutuhkan Rp47.505.368, modal tersedia Rp40.000.000.", text)

    def test_angka_baik_dan_panel_baik_layak(self):
        self.numbers(capital_available=60000000)
        self.panel(40)
        v, text = plan.compile_plan(self.d)
        self.assertEqual(v, "Layak")
        self.assertTrue(text.startswith("# Kopi Pagi · Rencana bisnis"))
        self.assertIn("| Margin pada rencana | 28% per cup |", text)
        self.assertIn("40 beli · 60 tidak", text)
        self.assertIn("Pajak dan legalitas yang terpicu angka", text)
        self.assertIn("- Panel pembeli: jalankan tahap panel konsumen", text)

    def test_tanpa_biaya_tetap(self):
        self.numbers(fixed_monthly=[], startup=[], lebaran_month=None, capital_available=0)
        v, text = plan.compile_plan(self.d)
        self.assertEqual(v, "Layak")
        self.assertIn("| Titik impas | tidak ada, karena tidak ada biaya tetap |", text)

    def test_panel_lemah_belum(self):
        self.numbers(capital_available=60000000)
        self.panel(12)
        v, text = plan.compile_plan(self.d)
        self.assertEqual(v, "Belum")
        self.assertIn("✗ 12 dari 100 pembeli simulasi membeli", text)

    def test_rugi_belum(self):
        self.numbers(price=9000, capital_available=None)
        v, _ = plan.compile_plan(self.d)
        self.assertEqual(v, "Belum")


if __name__ == "__main__":
    unittest.main()
