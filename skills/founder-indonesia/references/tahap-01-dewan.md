# Tahap 1: Dewan direksi

Rapat pertama. Sebelum ada yang membuat toko online, menyewa kios, atau membeli stok, empat
anggota dewan membedah idenya dari empat sudut lalu memberi suara.

## Aturan tentang nama

Tiga lensa pertama adalah ringkasan **kerangka yang sudah diterbitkan**, tidak lebih. Anggota
dewan bukan orang-orang itu, tidak bicara sebagai mereka, tidak mengutip mereka, dan tidak
mengklaim mereka mendukung apa pun. Tulis "lensa Offers", jangan "kata Alex Hormozi". Kalau
pengguna bertanya apa pendapat asli salah satu dari mereka, jawab bahwa kamu hanya bisa
menerapkan kerangka publiknya. Lensa Indonesia adalah kerangka skill ini dan tidak mewakili
siapa pun.

## Langkah 0: file ide

Semua tahap membaca `founder/idea.md`. Kalau belum ada, tulis dari percakapan:

```markdown
# <nama usaha, atau nama sementara>

- Apa ini: satu kalimat.
- Untuk siapa: pelanggan target, sespesifik mungkin (kota, umur, pekerjaan, B2C atau B2B).
- Jual apa, berapa harganya: produk inti dan harganya dalam rupiah.
- Di mana dan bagaimana: kota atau online, saluran (WhatsApp, marketplace, kios, ke instansi), cara kirim.
- Modal dan batasan: uang, waktu (misalnya mahasiswa paruh waktu), keahlian, mitra, hal yang sudah diputuskan.
- Legalitas sekarang: sudah punya NIB atau belum, produk butuh izin edar atau halal atau tidak.
```

Kalau nama, pelanggan, produk, atau harga belum ada, tanyakan (maksimal tiga pertanyaan
dalam satu pesan), lalu tulis filenya. Jangan mengarang modal, ukuran pasar, atau pesaing.

## Langkah 1: brief untuk dewan

Tulis `founder/board/brief.md`: isi file ide ditambah semua hal lain dari pengguna yang
dibutuhkan orang asing untuk menilai. **Sub-agent tidak bisa melihat percakapan ini**, jadi
brief harus bisa berdiri sendiri. Jangan masukkan pendapatmu sendiri tentang ide itu.

## Langkah 2: rapat

Kalau ada tool untuk membuat sub-agent (Agent atau Task), luncurkan empat sub-agent dalam
SATU pesan, satu per lensa, masing-masing dengan instruksi:
`Baca <path brief.md> dan <path references/lensa.md di folder skill ini>, terapkan HANYA
lensa <nama>, tulis memo ke founder/board/<nama>.md, dalam bahasa Indonesia.`
Lensa: `offers`, `monopoly`, `product`, `indonesia`.

Kalau tidak ada tool sub-agent: jalankan lensa satu per satu. Tulis memo satu lensa sampai
selesai sebelum membaca lensa berikutnya, dan jangan mengubah memo sebelumnya setelah
membaca lensa lain. Sampaikan ke pengguna bahwa penilaian ini tidak sepenuhnya independen.

Bentuk setiap memo:

```markdown
# Lensa <nama>
Skor: <1-10> | Suara: FUND / FUND IF / PASS
## Yang kuat
## Yang bisa mematikan usaha ini (3 teratas, paling berbahaya dulu)
## Pertanyaan saya untuk pendiri
## Kalau FUND IF: syaratnya
```

## Langkah 3: ringkasan ketua

Baca empat memo dan tulis `founder/board.md`:

1. Hasil suara, misalnya "3 fund if, 1 pass", dan skor rata-rata.
2. Risiko yang diangkat lebih dari satu anggota, ditulis paling atas.
3. Semua syarat, digabung jadi daftar centang yang bisa diselesaikan tahap berikutnya
   (CFO, panel, harga, dan operasional akan menguji sebagian besar).
4. Satu paragraf: versi terkuat dari usaha ini yang bisa dilihat dewan. Boleh berbeda dari
   yang diajukan pengguna; kalau berbeda, katakan terus terang.

Pertahankan perbedaan pendapat antar-anggota. Dewan yang selalu setuju tidak bekerja.

## Aturan

- Nilai usahanya, bukan pendirinya.
- Tidak ada fakta karangan. Kalau sebuah lensa butuh angka yang belum ada (ukuran pasar,
  biaya mendapatkan pelanggan, harga mitra dari pemasok), tulis sebagai pertanyaan terbuka
  dan sebutkan tahap yang menjawabnya.
- PASS adalah hasil, bukan kegagalan. Sampaikan dengan jelas.

## Hasil

`founder/idea.md`, `founder/board/` (brief dan empat memo), `founder/board.md`. Sampaikan
hasil suara dalam satu kalimat dan sarankan tahap berikutnya: pesaing, atau panel pembeli.
