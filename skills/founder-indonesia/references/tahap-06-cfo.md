# Tahap 6: CFO

Orang yang selalu bertanya "terus biayanya berapa?". Margin menentukan apakah ide bagus
adalah usaha. Tahap ini mencarinya, dengan setiap angka bisa dilacak ke inputnya.

Tool: `scripts/unit_economics.py` di folder skill ini.

```bash
python3 <folder skill>/scripts/unit_economics.py founder/numbers.json --out founder/cfo.md
```

## Langkah 1: kumpulkan input

Tulis `founder/numbers.json` (bentuk lengkapnya: `assets/contoh-angka.json`, kios kopi di
Surabaya). Kolom utama:

| kolom | isinya |
| --- | --- |
| `unit` | satu penjualan itu apa: cup, pcs, pesanan, paket, klien-bulan |
| `price` | harga per unit, sebelum PPN |
| `variable` | biaya SATU unit. Rupiah tetap pakai `cost`; persen dari harga pakai `pct` (0.10 = 10%) untuk biaya admin marketplace, komisi aplikasi pesan-antar, komisi afiliasi atau reseller, MDR QRIS di atas batas gratis |
| `fixed_monthly` | biaya tetap per bulan: sewa, gaji, BPJS bagian pemberi kerja, listrik, internet, langganan aplikasi. Tandai gaji dengan `"thr": true` |
| `startup` | biaya sekali di awal: alat, renovasi, stok awal, sampel, legalitas (merek Rp500.000 per kelas untuk UMK), promo pembukaan |
| `plan_per_day` atau `plan_per_month` | volume setelah berjalan normal. Usaha pesanan dan B2B lebih cocok per bulan |
| `ramp_per_day` atau `ramp_per_month` | 12 angka volume tahun 1, realistis |
| `capacity_per_day` | batas fisik per hari, kalau ada |
| `start_month` | bulan kalender untuk bulan ke-1 (1 = Januari) |
| `lebaran_month` | bulan pembayaran THR (2027: 3) |
| `tax` | `{"entity": "orang_pribadi"}` bawaan. Pilihan: `pt_perorangan`, `koperasi`, `badan_umum` (CV, firma, PT biasa), `none` |
| `collection` | `{"upfront": 0.5, "lag_months": 1}` kalau pembeli bayar DP lalu pelunasan atau tempo |
| `payables` | bentuk yang sama untuk pembayaranmu ke pemasok. Kalau syarat ke pemasok disamakan dengan syarat dari pembeli (DP sama, pelunasan setelah pembeli melunasi), kas yang harus ditalangi turun jauh; ini bahan negosiasi yang penting |
| `capital_available` | modal yang benar-benar ada, untuk dicek terhadap kas yang dibutuhkan |

Dari mana angkanya, dengan urutan ini:

1. Penawaran harga, nota, faktur, kontrak sewa, dan daftar harga pemasok milik pengguna.
2. Harga publik yang bisa dicek (katalog pemasok, iklan sewa, tarif marketplace, UMK, iuran
   BPJS). Tulis sumbernya di sebelah angka di `founder/cfo-sources.md`. Fakta umum ada di
   `indonesia.md`, tapi cek ulang tanggalnya.
3. Perkiraanmu, ditandai jelas sebagai perkiraan dengan alasannya. Jangan pernah menyajikan
   perkiraan sebagai fakta.

Tanyakan ke pengguna hal yang hanya ia ketahui (harga dari pemasok, sewa yang ditawarkan,
gaji yang akan dibayar). Kalau pendiri tidak menggaji dirinya sendiri, katakan bahwa laba
yang dihitung belum memotong upah pendiri.

**Ramp adalah tempat rencana berbohong.** Bulan 1 hampir tidak pernah sama dengan volume
rencana. Kalau panel sudah jalan, pakai tingkat beli dan jumlah pembelian bulan pertama untuk
mengecek ramp, dan jelaskan caranya. Ingat musim: Ramadan, Lebaran, tahun ajaran, liburan.

## Langkah 2: jalankan

```bash
python3 <folder skill>/scripts/unit_economics.py founder/numbers.json --out founder/cfo.md
```

Laporannya berisi: tabel per unit dan kontribusinya, biaya tetap dan THR, titik impas per
bulan dan per hari, margin pada rencana, tahun 1 bulan per bulan dengan PPh Final 0,5% (omzet
Rp500 juta pertama per tahun bebas untuk orang pribadi), THR di bulan Lebaran, kas masuk
sesuai cara bayar pelanggan dan syarat bayar ke pemasok, kas yang dibutuhkan, bulan modal kembali, dan tabel skenario (harga -10%,
volume -20%, biaya per unit +15%, dan pelanggan telat bayar kalau ada tempo). Tool menandai
harga di bawah biaya, titik impas di atas kapasitas, rugi tahun 1, modal yang tidak kembali,
kas yang melebihi modal tersedia, THR yang belum dihitung, dan omzet yang melewati Rp4,8
miliar (PKP).

Skenario tanpa mengubah file:

```bash
python3 <folder skill>/scripts/unit_economics.py founder/numbers.json --harga 20000
python3 <folder skill>/scripts/unit_economics.py founder/numbers.json --volume 0.8
```

## Langkah 3: catatan CFO

Tambahkan bagian pendek di atas `founder/cfo.md`, dengan bahasa sederhana:

- **Marginnya:** margin pada rencana dan kontribusi per unit.
- **Baris yang diawasi:** satu biaya atau asumsi yang paling menggerakkan hasil (biasanya
  ramp, sewa, harga mitra dari pemasok, atau potongan marketplace), dengan skenario yang
  membuktikannya.
- **Kas:** berapa uang yang dibutuhkan pendiri sebelum usaha membiayai dirinya sendiri, dan
  dari mana uang itu (tabungan, setoran pendiri yang dicatat, KUR).
- **Tiga cara memperbaiki margin**, masing-masing dengan angka yang berubah dan besarnya
  (jalankan skenarionya, jangan menebak).
- Apakah syarat keuangan dari dewan (`founder/board.md`) sudah terpenuhi.

## Aturan

- Setiap angka di catatanmu berasal dari output tool atau input yang bisa disebutkan.
- Harga sebelum PPN. Kalau usaha nanti jadi PKP, harga ke konsumen ditambah PPN efektif 11%.
- Pajak dari tool adalah perkiraan. Sampaikan sekali bahwa bentuk usaha, pajak, dan BPJS
  harus dicek dengan konsultan pajak atau KPP sebelum uang bergerak. Bukan nasihat keuangan,
  pajak, atau hukum.

## Hasil

`founder/numbers.json`, `founder/cfo.md`, `founder/cfo-sources.md`. Berikutnya: rencana
memakai angka ini untuk vonis; tahap harga kalau marginnya tipis.
