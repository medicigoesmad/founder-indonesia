import json
import os
import re
import unittest

from _load import ROOT

EM = chr(0x2014)  # dibangun di kode supaya file ini tidak gagal oleh pengecekannya sendiri


def text_files():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
        for f in files:
            if f.endswith((".md", ".py", ".json", ".txt")) or f == "LICENSE":
                yield os.path.join(base, f)


class Skill(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8") as fh:
            self.text = fh.read()
        m = re.match(r"^---\n(.*?)\n---\n", self.text, re.S)
        self.assertIsNotNone(m, "SKILL.md butuh frontmatter")
        self.fm = m.group(1)

    def test_frontmatter(self):
        self.assertIn("name: founder-indonesia\n", self.fm + "\n")
        desc = " ".join(self.fm.split("description:", 1)[1].replace(">-", "").split())
        self.assertGreater(len(desc), 300)
        self.assertLessEqual(len(desc), 1024)
        self.assertNotIn("<", desc)

    def test_semua_file_yang_disebut_ada(self):
        names = set(re.findall(r"`((?:references|scripts|assets)/[\w.\-]+)`", self.text))
        for tahap in sorted(os.listdir(os.path.join(ROOT, "references"))):
            with open(os.path.join(ROOT, "references", tahap), encoding="utf-8") as fh:
                names |= set(re.findall(r"`((?:references|scripts|assets)/[\w.\-]+)`", fh.read()))
        self.assertGreater(len(names), 15)
        for n in names:
            self.assertTrue(os.path.exists(os.path.join(ROOT, n)), n)

    def test_sebelas_tahap_terdaftar(self):
        tahap = sorted(f for f in os.listdir(os.path.join(ROOT, "references")) if f.startswith("tahap-"))
        self.assertEqual(len(tahap), 11)
        for t in tahap:
            self.assertIn("references/%s" % t, self.text)

    def test_empat_lensa(self):
        with open(os.path.join(ROOT, "references", "lensa.md"), encoding="utf-8") as fh:
            lensa = fh.read()
        for name in ("Lensa Offers", "Lensa Monopoly", "Lensa Product", "Lensa Indonesia"):
            self.assertIn("## " + name, lensa)

    def test_fakta_punya_tanggal_dan_sumber(self):
        with open(os.path.join(ROOT, "references", "indonesia.md"), encoding="utf-8") as fh:
            fakta = fh.read()
        self.assertIn("9 Desember 2026", fakta)
        self.assertGreater(fakta.count("https://"), 20)

    def test_contoh_valid(self):
        for rel in ("assets/contoh-angka.json", "assets/contoh-pelanggan.json"):
            with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
                json.load(fh)

    def test_lisensi_asli_dipertahankan(self):
        with open(os.path.join(ROOT, "LICENSE"), encoding="utf-8") as fh:
            lic = fh.read()
        self.assertIn("MIT License", lic)
        self.assertIn("Jake Schincariol", lic)

    def test_tanpa_em_dash(self):
        for path in text_files():
            with open(path, encoding="utf-8") as fh:
                self.assertNotIn(EM, fh.read(), os.path.relpath(path, ROOT))


if __name__ == "__main__":
    unittest.main()
