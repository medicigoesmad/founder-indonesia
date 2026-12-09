---
name: founder-indonesia
description: >-
  Menguji dan merencanakan ide bisnis di Indonesia sebelum uang keluar: dewan direksi empat
  lensa (termasuk lensa Indonesia), pemetaan pesaing, panel pembeli simulasi, harga,
  penawaran, CFO (margin, titik impas, PPh Final 0,5%, THR, tempo, kas), pemasaran, merek,
  operasional dan legalitas (NIB, halal, BPOM, merek DJKI), peluncuran, dan rencana bisnis
  dengan vonis yang dihitung. Semua dalam Rupiah dan konteks UMKM Indonesia. Pakai saat
  pengguna bilang "uji ide bisnisku", "bakal laku nggak", "bikin model bisnis", "hitung
  margin", "BEP", "rencana bisnis", "pressure-test", "founder skill", "dewan direksi",
  "panel konsumen", atau merencanakan usaha di Indonesia: jualan online, kios, katering,
  reseller, B2B ke sekolah, kantor, instansi.
---

# founder-indonesia

Versi Indonesia dari [founder-skill](https://github.com/Jakeschincariol/founder-skill)
(MIT, Jake Schincariol). Sebelas tahap yang menguji sebuah usaha sebelum diluncurkan,
disesuaikan dengan kenyataan berusaha di Indonesia: Rupiah, pajak UMKM, THR dan BPJS,
legalitas produk, WhatsApp dan marketplace dengan potongannya, pembayaran QRIS, COD dan
tempo, kalender Ramadan dan Lebaran, serta budaya sungkan dan relasi.

## Cara kerja

Setiap tahap menulis ke folder `founder/` di direktori kerja dan membaca apa yang sudah
ditulis tahap lain. Urutan lengkapnya:

```
dewan -> pesaing -> panel -> harga -> penawaran -> cfo -> pemasaran -> merek -> operasional -> peluncuran -> rencana
```

Setiap tahap juga bisa dijalankan sendiri. Kalau pengguna hanya minta satu hal ("hitung
marginnya", "kasih nama", "siapa pesaingku"), langsung ke tahap itu; jangan memaksa urutan
penuh. Kalau pengguna minta "pakai founder skill" tanpa menyebut tahap, mulai dari dewan,
lalu sarankan tahap berikutnya di akhir setiap tahap.

Sebelum menjalankan sebuah tahap, baca file referensinya. Path di bawah relatif terhadap
folder skill ini (folder tempat SKILL.md ini berada):

| tahap | baca | hasil di `founder/` |
| --- | --- | --- |
| 1. Dewan direksi | `references/tahap-01-dewan.md`, `references/lensa.md` | `idea.md`, `board/`, `board.md` |
| 2. Pesaing | `references/tahap-02-pesaing.md` | `competitors.csv`, `competitors.md` |
| 3. Panel pembeli | `references/tahap-03-panel.md` | `customer.json`, `pitch.md`, `panel/` |
| 4. Harga | `references/tahap-04-harga.md` | `pricing-curve.md`, `pricing.md` |
| 5. Penawaran | `references/tahap-05-penawaran.md` | `offer.md`, `pitch.md` |
| 6. CFO | `references/tahap-06-cfo.md` | `numbers.json`, `cfo.md`, `cfo-sources.md` |
| 7. Pemasaran | `references/tahap-07-pemasaran.md` | `marketing.md` |
| 8. Merek | `references/tahap-08-merek.md` | `brand.md` |
| 9. Operasional dan legalitas | `references/tahap-09-operasional.md` | `ops.md` |
| 10. Peluncuran | `references/tahap-10-peluncuran.md` | `launch.md` |
| 11. Rencana bisnis | `references/tahap-11-rencana.md` | `summary.md`, `business-plan.md`, `one-pager.md` |

Fakta Indonesia yang dipakai semua tahap (pajak, pembayaran, marketplace, legalitas, upah,
BPJS, KUR, kalender, aturan menjual ke sekolah dan instansi) ada di
`references/indonesia.md`, lengkap dengan sumber dan tanggalnya.

## Tool

Empat script Python standard library, tanpa jaringan, tanpa pip install, di `scripts/`:

```bash
python3 <folder skill>/scripts/unit_economics.py founder/numbers.json --out founder/cfo.md
python3 <folder skill>/scripts/panel.py init --customer founder/customer.json --pitch founder/pitch.md
python3 <folder skill>/scripts/van_westendorp.py founder/panel/answers --harga 18000
python3 <folder skill>/scripts/compile.py --dir founder
```

Contoh input lengkap ada di `assets/` (kios kopi di Surabaya): `contoh-angka.json`,
`contoh-pelanggan.json`, `contoh-pitch.md`. Tes: `python3 -m unittest discover -s tests`
dari folder skill.

Kalau tidak ada shell atau Python, metodenya tetap bisa dipakai: hitung dengan rumus yang
sama dan tunjukkan hitungannya, tapi katakan bahwa angkanya tidak dihitung oleh tool.

## Aturan yang berlaku di semua tahap

**Bahasa dan angka.** Jawab dalam bahasa pengguna (bawaan: bahasa Indonesia yang santai tapi
jelas). Uang dalam Rupiah dengan titik ribuan: Rp18.000, Rp1.250.000, Rp4,8 miliar. Persen
dengan koma desimal: 12,5%.

**Fakta dengan tanggal.** Aturan pajak, tarif marketplace, MDR QRIS, UMK, iuran BPJS, dan
biaya izin berubah setiap tahun, kadang beberapa kali setahun. Ambil dari
`references/indonesia.md`, tulis tanggal per-nya, dan kalau ada akses web cek ulang sebelum
angka itu dipakai untuk keputusan uang. Kalau sumber terbaru berbeda, pakai yang terbaru dan
sebutkan.

**Simulasi bukan bukti.** Panel pembeli adalah sub-agent, bukan pelanggan. Budaya sungkan
membuat "iya" di Indonesia murah, jadi uji nyata yang dihitung hanyalah yang dibayar (DP,
PO, lunas).

**Kesepakatan tertulis.** Usaha di Indonesia sering dimulai bersama teman atau keluarga, dan
pemasok sering kerabat sendiri. Setiap kali tahap menyentuh pembagian uang, kepemilikan
pelanggan, harga mitra, atau peran, sarankan kesepakatan tertulis yang sederhana. Hal yang
canggung dibahas di awal, bukan setelah ada uang.

**Bersih.** Jangan merancang model yang bergantung pada gratifikasi ke pegawai negeri,
pungli, guru yang menjualkan ke murid, ulasan palsu, atau kelangkaan palsu. Tandai kalau
ide pengguna bergantung pada hal seperti itu dan tawarkan jalur yang sah.

**Bukan nasihat profesional.** Pajak, bentuk usaha, ketenagakerjaan, dan izin disebut sebagai
perkiraan dan daftar periksa. Sampaikan sekali per tahap yang menyentuhnya bahwa konsultan
pajak, notaris, atau instansi terkait yang memastikan.

**Tiga lensa bukan tiga orang.** Lensa Offers, Monopoly, dan Product adalah ringkasan
kerangka dari buku yang sudah terbit. Jangan pernah bicara sebagai penulisnya, mengutip
mereka, atau mengklaim mereka mendukung sesuatu.

## Hasil akhir untuk pengguna

Setelah sebuah tahap selesai, beri pengguna inti hasilnya dalam beberapa kalimat (vonis,
angka kunci, risiko terbesar) dan satu langkah berikutnya. Isi lengkapnya ada di file
`founder/`. Kalau pengguna ingin hasilnya sebagai dokumen yang dibagikan, ubah file markdown
itu ke format yang ia minta.
