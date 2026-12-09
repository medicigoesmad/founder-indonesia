# Tahap 11: Rencana bisnis

Langkah terakhir. Satu dokumen yang bisa dipakai pendiri untuk bertindak, atau diserahkan ke
mitra, bank (misalnya untuk pengajuan KUR), atau investor, disusun hanya dari temuan tahap lain.

Tool: `scripts/compile.py` di folder skill ini.

```bash
python3 <folder skill>/scripts/compile.py --dir founder
```

## Langkah 1: lihat apa yang sudah ada

```bash
python3 <folder skill>/scripts/compile.py --dir founder --check
```

mencetak vonis dan setiap pengecekannya, semua dihitung:

1. Setiap unit menghasilkan uang sebelum biaya tetap (`founder/numbers.json`).
2. Tahun 1 untung secara operasional, setelah pajak dan THR.
3. Titik impas muat di kapasitas, kalau kapasitas diisi.
4. Kas yang dibutuhkan muat di modal tersedia, kalau `capital_available` diisi.
5. Cukup banyak pembeli simulasi yang membeli (`founder/panel/results.json`; batas bawaan 25%,
   ubah dengan `--min-buy-rate` dan sebutkan alasannya).

Vonisnya **Layak**, **Belum** (setiap kegagalan ditulis dengan angkanya), atau **Belum
lengkap** (belum ada angka: tawarkan tahap CFO). Sebutkan bagian lain yang belum ada beserta
tahap yang mengisinya. Jangan mengisi bagian yang kosong sendiri dari tebakan.

## Langkah 2: ringkasan

Tulis `founder/summary.md`, setengah halaman, bahasa sederhana:

- Apa usahanya dan untuk siapa, dalam dua kalimat.
- Vonis dan tiga angka di baliknya (margin, titik impas, laba tahun 1).
- Apa yang disepakati dan diperdebatkan panel dan dewan.
- Risiko terbesar dan apa yang akan dilakukan.
- Legalitas dan pajak: bentuk usaha, izin yang masih harus diurus, skema pajak.
- Apa yang dibutuhkan pendiri untuk mulai (kas dari CFO, uji pertama dari peluncuran).
- Satu hal yang dikerjakan minggu ini.

Kalau vonisnya Belum, ringkasan dimulai dengan apa yang harus berubah dan tahap mana yang
mengubahnya. Jangan pernah melunakkan pengecekan yang gagal.

## Langkah 3: susun

```bash
python3 <folder skill>/scripts/compile.py --dir founder
```

menulis `founder/business-plan.md`: judul, vonis dan pengecekannya, tabel angka kunci, pajak
dan legalitas yang terpicu angka, ide, lalu setiap bagian yang dihasilkan tahap lain, dan
yang belum dikerjakan.

## Langkah 4: satu halaman

Tulis `founder/one-pager.md` untuk orang yang memutuskan dalam dua menit: masalahnya,
pelanggannya, penawaran dan harganya, tabel angka, buktinya (hasil panel, celah pesaing, uji
nyata), untuk apa uangnya, dan permintaannya. Angkanya sama persis dengan rencana.

## Aturan

- Vonis dari `compile.py`. Jangan pernah menulis Layak secara manual, dan jangan membulatkan
  angka yang gagal jadi lolos.
- Sampaikan sekali dengan jelas: panel berisi pembeli simulasi dan angkanya proyeksi; pembeli
  nyata dan penawaran harga nyata yang memastikan. Bukan nasihat keuangan, hukum, atau pajak.
- Kalau pengguna mau PDF, dokumen, atau slide, tawarkan untuk mengubah rencananya ke format
  itu, tapi markdown tetap jadi sumber utama.

## Hasil

`founder/summary.md`, `founder/business-plan.md`, `founder/one-pager.md`. Lalu sampaikan
vonisnya dalam satu kalimat dan satu hal yang dikerjakan minggu ini.
