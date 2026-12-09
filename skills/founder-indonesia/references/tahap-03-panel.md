# Tahap 3: Panel pembeli

Daripada menebak apakah orang mau membeli, tanyakan ke seratus orang, masing-masing
sub-agent yang memerankan satu pembeli dari pelanggan target. Kamu moderatornya. Kamu
tidak pernah menjawab untuk pembeli.

## Tool

Semua administrasi lewat `scripts/panel.py` di folder skill ini:

```bash
python3 <folder skill>/scripts/panel.py <perintah>
```

Di bawah, `PANEL` berarti perintah itu. State tersimpan di `founder/panel/`.

## Langkah 1: pelanggan target

Tulis `founder/customer.json` (bentuknya: `assets/contoh-pelanggan.json`):

- `business`, dan `target`: siapa pelanggannya, satu baris yang spesifik.
- `where`: kota atau kawasan.
- `segments`: 2 sampai 4 kelompok dengan `share` dan `income` [rendah, tinggi] dalam rupiah
  per bulan. Pakai UMK kota itu sebagai patokan untuk pekerja (lihat `indonesia.md`).
- `income_label` (opsional): kalimat penghasilan dengan `{income}`. Untuk pembeli B2B,
  ubah jadi anggaran, misalnya `"Anggaran sekolahmu untuk perlengkapan siswa sekitar {income} per tahun."`
- `behaviours`: 4 sampai 8 kebiasaan belanja dengan `share` dan `how` (pelanggan harian,
  pemburu promo, ikut tren, setia ke langganan, hemat, minta rekomendasi grup WA...).
- `objections`: 4 sampai 8 keraguan yang benar-benar dimiliki pembeli seperti ini.
- `habits` (opsional): konteks harian (gajian tanggal 25, lewat jalan tertentu, musim hujan).
- `payment_methods` dan `channels` (opsional, sangat disarankan): cara bayar (QRIS, tunai,
  transfer, COD, e-wallet, paylater, tempo) dan tempat belanja (datang langsung, WhatsApp,
  Shopee, TikTok Shop, aplikasi pesan-antar) dengan `share`.

Untuk usaha B2B (menjual ke sekolah, kantor, toko), tambahkan `"buyer_type": "b2b"` supaya
brief meminta pembeli memutuskan atas nama organisasinya dan menghitung "beli" hanya kalau
organisasinya benar-benar memesan dan membayar DP. Segmennya adalah jenis organisasi dan
pembelinya adalah orang yang memutuskan: pemilik, kepala sekolah, bendahara yayasan, bagian
pengadaan. Tulis keberatan dari sudut mereka (anggaran, proses persetujuan, takut telat,
sudah punya pemasok langganan).

Dasarkan pada yang nyata. Pakai yang diketahui pengguna tentang pelanggannya, dan keluhan
dari `founder/competitors.md` kalau ada. Kalau pengguna punya data asli (wawancara, ulasan,
hasil survei), utamakan itu dan sebutkan bagian mana yang tebakan. Tunjukkan profilnya ke
pengguna dalam beberapa baris dan biarkan ia mengoreksi sebelum membagikan kartu: pelanggan
yang salah membuat seluruh panel salah.

## Langkah 2: pitch

Tulis `founder/pitch.md`: apa yang benar-benar dilihat pembeli. Produk, harga dalam rupiah,
di mana dan bagaimana mendapatkannya, cara bayar, promo pembukaan kalau ada. Tiga sampai
enam baris polos, tanpa kata superlatif, tanpa janji yang tidak bisa ditepati. Semua pembeli
melihat teks yang persis sama.

## Langkah 3: bagikan dan jalankan

```bash
PANEL init --customer founder/customer.json --pitch founder/pitch.md --n 100
PANEL prompts
```

`init` membagikan kartu persona (seed sama, kartu sama; seed dicatat). `prompts` menulis
satu brief per pembeli dan membaginya dalam gelombang 10. Untuk setiap gelombang, kirim SATU
pesan berisi satu panggilan tool Agent per pembeli:

- `subagent_type`: `general-purpose`
- `description`: `panel <id>`
- `prompt`: `Baca <path brief> dan ikuti persis. Itu seluruh brief-mu.`

Tunggu satu gelombang selesai sebelum gelombang berikutnya. Setelah gelombang terakhir:

```bash
PANEL check      # jawaban yang belum ada atau rusak
PANEL prompts    # tulis ulang brief hanya untuk yang itu; jalankan sekali lagi
PANEL tally
```

Kalau pembeli mencetak JSON di balasannya alih-alih menulis file, simpan balasan MILIKNYA
dengan `PANEL save <id>` (balasan lewat stdin); `save` menolak apa pun yang bukan jawaban
valid. Pembeli yang gagal dua kali dikeluarkan dan dicatat di hasil. Jangan pernah menulis
jawaban untuk pembeli.

Sebelum panel 100 pembeli, beri tahu pengguna bahwa itu 100 panggilan sub-agent dan sarankan
`--n 20` untuk gambaran pertama. Kalau tidak ada tool sub-agent sama sekali, jangan
mensimulasikan 100 pembeli sendiri di satu jawaban: hasilnya bukan panel. Sarankan uji
nyata dari tahap peluncuran (PO lewat WhatsApp, sampel ke 10 calon pembeli) sebagai gantinya.

## Langkah 4: sampaikan ke pengguna

`PANEL tally` menulis `founder/panel/results.md` dan `results.json`. Sampaikan:

1. Judulnya: "40 beli · 60 tidak" dan tingkat belinya.
2. Siapa yang beli dan tidak: baris segmen, kebiasaan, cara bayar, dan tempat belanja yang
   paling berbeda.
3. Kenapa tidak beli: tiga alasan teratas dengan satu kutipan masing-masing, apa adanya.
4. Apa yang bisa membalik jawaban tidak: jawaban yang paling sering muncul.
5. Satu kalimat tentang apa yang harus diubah sebelum mengeluarkan uang, dan tahap mana yang
   mengerjakannya (harga, penawaran, pemasaran).

## Keterbatasan, sampaikan sekali

Ini pembeli simulasi. Mereka bagus untuk memunculkan keberatan, segmen, dan pilihan kata yang
belum terpikirkan, dan buruk untuk meramal penjualan nyata. Model bahasa cenderung mengiyakan,
dan budaya sungkan membuat "iya" di Indonesia lebih murah lagi, jadi anggap tingkat beli ini
batas atas. Pastikan keputusan besar dengan orang sungguhan (PO dengan DP, daftar tunggu,
sampel ke calon pembeli) sebelum menandatangani apa pun. Jangan pernah memakai kutipan panel
sebagai testimoni pelanggan.

## Hasil

`founder/customer.json`, `founder/pitch.md`, `founder/panel/` (kartu, brief, jawaban, hasil).
Berikutnya: tahap harga membaca jawaban harga, tahap penawaran dan pemasaran membaca keberatannya.
