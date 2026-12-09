import json
import os
import shutil
import tempfile
import unittest

from _load import load, asset

panel = load("panel")


def customer():
    with open(asset("contoh-pelanggan.json"), encoding="utf-8") as fh:
        return json.load(fh)


class Bagi(unittest.TestCase):
    def test_seed_sama_kartu_sama(self):
        self.assertEqual(panel.deal(customer(), 100, 7), panel.deal(customer(), 100, 7))
        self.assertNotEqual(panel.deal(customer(), 100, 7), panel.deal(customer(), 100, 8))

    def test_kuota_tepat_dan_nama_unik(self):
        cards = panel.deal(customer(), 100, 3)
        count = lambda key: {k: sum(1 for c in cards if c[key] == k) for k in {c[key] for c in cards}}
        self.assertEqual(count("segment"), {"Mahasiswa": 45, "Pekerja baru (gaji sekitar UMK)": 40, "Pekerja mapan": 15})
        self.assertEqual(count("payment")["QRIS"], 50)
        self.assertEqual(count("channel")["Datang langsung ke kios"], 55)
        self.assertEqual(len({c["name"] for c in cards}), 100)
        self.assertEqual(cards[0]["id"], "P001")
        self.assertEqual(cards[-1]["id"], "P100")
        for c in cards:
            seg = next(s for s in customer()["segments"] if s["name"] == c["segment"])
            self.assertTrue(seg["income"][0] - 50000 <= c["income"] <= seg["income"][1] + 50000)
            self.assertIn(c["objection"], customer()["objections"])

    def test_daftar_nama_cukup_dan_tanpa_duplikat(self):
        self.assertGreaterEqual(len(set(panel.NAMA)), 120)
        self.assertEqual(len(panel.NAMA), len(set(panel.NAMA)))
        cards = panel.deal(customer(), 300, 1)
        self.assertEqual(len({c["name"] for c in cards}), 300)

    def test_profil_rusak_ditolak(self):
        c = customer()
        del c["objections"]
        with self.assertRaises(panel.PanelError):
            panel.deal(c)
        c = customer()
        c["income_label"] = "tanpa penanda"
        with self.assertRaises(panel.PanelError):
            panel.deal(c)

    def test_tanpa_cara_bayar_tetap_jalan(self):
        c = customer()
        del c["payment_methods"], c["channels"]
        cards = panel.deal(c, 10, 2)
        self.assertEqual({x["payment"] for x in cards}, {""})


class Alur(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        panel.init(self.d, asset("contoh-pelanggan.json"), asset("contoh-pitch.md"), n=20, seed=5)

    def tearDown(self):
        shutil.rmtree(self.d)

    def answer(self, pid, buys, code="harga", **extra):
        a = {"id": pid, "buys": buys, "reason_code": code, "reason": "karena %s" % pid,
             "purchases_first_month": 4 if buys else 0, "would_change_my_mind": "" if buys else "harga lebih murah",
             "cara_bayar": "QRIS" if buys else "", "beli_di": "datang langsung" if buys else ""}
        a.update(extra)
        with open(os.path.join(self.d, "answers", pid + ".json"), "w", encoding="utf-8") as fh:
            json.dump(a, fh)

    def test_brief_memuat_kartu_pitch_dan_peringatan_sungkan(self):
        waves = panel.write_briefs(self.d, wave=10)
        self.assertEqual([len(w) for w in waves], [10, 10])
        with open(waves[0][0][1], encoding="utf-8") as fh:
            brief = fh.read()
        self.assertIn("Kopi Pagi", brief)
        self.assertIn('"id": "P001"', brief)
        self.assertIn("Jangan mengiyakan", brief)
        self.assertIn("sungkan", brief)
        self.assertIn("Rp", brief)
        self.assertIn("Jalan Kertajaya", brief)
        self.assertIn("halal", brief)

    def test_brief_b2b_bicara_soal_organisasi(self):
        c = customer()
        c["buyer_type"] = "b2b"
        with open(os.path.join(self.d, "b2b.json"), "w", encoding="utf-8") as fh:
            json.dump(c, fh)
        d2 = os.path.join(self.d, "b2b")
        panel.init(d2, os.path.join(self.d, "b2b.json"), asset("contoh-pitch.md"), n=3, seed=1)
        with open(panel.write_briefs(d2)[0][0][1], encoding="utf-8") as fh:
            brief = fh.read()
        self.assertIn("untuk organisasinya", brief)
        self.assertIn("surat penawaran", brief)
        self.assertNotIn("sedang scroll", brief)

    def test_yang_sudah_menjawab_tidak_dapat_brief_baru(self):
        self.answer("P001", True, "kualitas")
        ids = [j[0] for w in panel.write_briefs(self.d) for j in w]
        self.assertNotIn("P001", ids)
        self.assertEqual(len(ids), 19)

    def test_cek_dan_rekap(self):
        for i in range(1, 21):
            pid = "P%03d" % i
            self.answer(pid, i <= 8, "kualitas" if i <= 8 else ("harga" if i <= 15 else "kebiasaan"))
        self.answer("P020", False, "vibes")
        probs = dict(panel.check(self.d))
        self.assertEqual(list(probs), ["P020"])
        res = panel.tally(self.d)
        self.assertEqual((res["buys"], res["passes"], res["answered"]), (8, 11, 19))
        self.assertEqual(res["why_not"][0][:2], ("harga", 7))
        self.assertEqual(res["skipped"][0][0], "P020")
        self.assertEqual(res["buyer_payment"], [("QRIS", 8)])
        text = panel.results_md(res)
        self.assertIn("**8 beli · 11 tidak**", text)
        self.assertIn("bukan pelanggan", text)
        self.assertIn("Per cara bayar", text)
        self.assertIn("QRIS (8)", text)

    def test_simpan_jawaban_yang_dicetak_dan_tolak_sampah(self):
        reply = 'Ini jawabanku:\n```json\n{"id": "P002", "buys": false, "reason_code": "harga", "reason": "kemahalan"}\n```'
        panel.save(self.d, "P002", reply)
        self.assertNotIn("P002", dict(panel.check(self.d)))
        with self.assertRaises(panel.PanelError):
            panel.save(self.d, "P003", '{"id": "P003", "buys": "mungkin", "reason_code": "harga", "reason": "x"}')
        self.assertEqual(dict(panel.check(self.d))["P003"], "belum ada")
        with self.assertRaises(panel.PanelError):
            panel.save(self.d, "P999", '{"id": "P999"}')

    def test_rekap_tanpa_jawaban_ditolak(self):
        with self.assertRaises(panel.PanelError):
            panel.tally(self.d)


if __name__ == "__main__":
    unittest.main()
