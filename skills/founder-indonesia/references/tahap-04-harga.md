# Tahap 4: Harga

Harga adalah tuas tercepat untuk margin dan yang paling sering ditebak pendiri. Tahap ini
menetapkannya dari tiga hal yang bisa dicek: kata pembeli, harga pesaing, dan apa yang
dibutuhkan usaha.

Tool: `scripts/van_westendorp.py` di folder skill ini.

```bash
python3 <folder skill>/scripts/van_westendorp.py founder/panel/answers --harga 18000 --out founder/pricing-curve.md
```

## Langkah 1: kata pembeli

Kalau panel sudah jalan, setiap pembeli menjawab empat pertanyaan harga. Jalankan tool pada
`founder/panel/answers`, atau pada CSV survei nyata dengan kolom `too_cheap, cheap,
expensive, too_expensive` (survei nyata selalu lebih baik dari jawaban simulasi; Google Form
ke grup WhatsApp calon pembeli sudah cukup). Angka boleh ditulis "Rp15.000", "15rb", "15k",
atau "1,5jt". Tool melaporkan:

| titik | artinya |
| --- | --- |
| PMC | di bawah ini, terlalu banyak yang menganggapnya terlalu murah untuk bagus |
| OPP | harga dengan penolakan paling sedikit dari kedua arah |
| IPP | sama banyak yang menganggapnya murah dan mahal |
| PME | di atas ini, terlalu banyak yang tidak akan membeli |

PMC sampai PME adalah rentang yang bisa diterima. Tool juga menyarankan harga bulat di
dalam rentang (kelipatan Rp500 atau Rp1.000 dan akhiran 900). Kalau panel belum jalan,
katakan, dan tawarkan panel `--n 20` dulu. Jangan mengarang rentang.

## Langkah 2: harga pesaing

Dari `founder/competitors.md` (atau cari sekarang dari halaman harga publik mereka, dengan
tautan): harga pengganti terdekat untuk kebutuhan yang sama. Catat apa saja yang termasuk,
supaya membandingkan yang setara. Di marketplace, bandingkan harga setelah ongkir dan
promo yang biasa dipakai, bukan harga coret.

## Langkah 3: kebutuhan usaha

Dari `founder/numbers.json`: biaya per unit dan titik impas. Jalankan tool CFO di dua atau
tiga harga kandidat:

```bash
python3 <folder skill>/scripts/unit_economics.py founder/numbers.json --harga 20000
```

**Harga per saluran.** Kalau usaha jual di beberapa saluran, hitung harga minimum per
saluran. Biaya marketplace dan aplikasi pesan-antar dimasukkan sebagai `pct` di `variable`,
jadi harga minimum untuk menjaga kontribusi tertentu adalah:

```latex
\text{harga} = \frac{\text{biaya per unit tetap} + \text{kontribusi target}}{1 - \text{total potongan persen}}
```

Contoh: biaya Rp12.000, kontribusi target Rp6.000, potongan marketplace 15% maka harga
minimal (12.000 + 6.000) / 0,85 = Rp21.176, dibulatkan Rp21.900. Banyak penjual memasang
harga berbeda di toko langsung dan di marketplace; itu sah selama tidak menipu.

## Langkah 4: putuskan

Tulis `founder/pricing.md`:

1. **Harganya**, dan alasannya: posisi di rentang yang bisa diterima, terhadap pesaing, dan
   margin yang dihasilkannya (dari tool, bukan tebakan).
2. **Tangga harga**, kalau bisa: satuan, paket, grosir (misalnya harga 1 pcs, 12 pcs, 100
   pcs), langganan, atau ukuran, dengan alasan untuk naik ke tingkat berikutnya. Harga grosir
   dan harga reseller penting di Indonesia karena banyak penjualan lewat reseller.
3. **Harga per saluran**: langsung, WhatsApp, marketplace, aplikasi pesan-antar, reseller.
4. **Penawaran pembukaan**: harga perkenalan atau bonus dengan tanggal berakhir, yang tidak
   membuat pembeli terbiasa menunggu diskon.
5. **Yang diuji dengan pembeli nyata**: dua harga di dalam rentang dan cara mengujinya (dua
   paket di katalog WhatsApp, PO di dua harga, dua tingkat grosir ke reseller).
6. Tiga keberatan harga teratas dari panel, apa adanya, supaya pemasaran bisa menjawabnya.

## Aturan

- Jawaban harga dari pembeli simulasi dipakai untuk memilih yang diuji. Bukan bukti.
- Jangan pernah menjual di bawah biaya per unit untuk "membeli" pelanggan tanpa mengatakannya,
  dan tanpa menghitung berapa lama usaha sanggup menanggungnya.
- Tidak ada harga coret palsu: harga "sebelum diskon" harus harga yang benar-benar pernah
  berlaku. Ini juga soal perlindungan konsumen.
- Siapkan jawaban untuk "harga teman" dan tawar-menawar: tentukan diskon maksimal sebelum
  ditanya, supaya tidak memutuskan karena sungkan.

## Hasil

`founder/pricing-curve.md`, `founder/pricing.md`. Kalau harga berubah, perbarui
`founder/numbers.json` dan jalankan ulang tahap CFO. Berikutnya: penawaran.
