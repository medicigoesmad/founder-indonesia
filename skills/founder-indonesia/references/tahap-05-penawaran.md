# Tahap 5: Penawaran

Kebanyakan usaha menjual produk. Usaha yang bagus menjual penawaran: produk ditambah semua
hal yang membuat membeli jadi keputusan yang gampang. Tahap ini menyusunnya memakai lensa
Offers di `lensa.md` sebagai metode (ringkasan kerangka *$100M Offers* karya Alex Hormozi;
jangan pernah menyajikannya sebagai kata-katanya).

## Langkah 1: baca yang sudah diketahui

- `founder/idea.md` dan `founder/pitch.md`: apa yang dijual sekarang.
- `founder/panel/results.md`: kenapa pembeli tidak membeli, dengan kata-kata mereka. Ini
  bahan mentahnya: setiap keberatan utama harus dijawab sesuatu di penawaran.
- `founder/competitors.md`: keluhan pelanggan pesaing.
- `founder/numbers.json`: biaya setiap tambahan, supaya tumpukannya tetap untung.
- `founder/board.md`: syarat dari dewan.

## Langkah 2: daftar masalah

Tulis setiap hambatan antara pembeli dan hasil yang ia mau, dengan kata-katanya: sebelum
membeli (ragu, harga, takut tertipu, repot pindah dari langganan), saat membeli (menunggu,
ongkir, cara bayar, minimal order), dan sesudahnya (awet atau tidak, kalau rusak bagaimana,
kalau telat bagaimana). Targetkan 15 sampai 30. Ambil dari keberatan panel dan keluhan
pesaing dulu.

Hambatan yang sering ada di Indonesia dan patut dicek:

- **Takut tertipu belanja online:** foto asli, video proses, alamat dan toko fisik, rekening
  atas nama usaha, ulasan asli, bisa COD atau rekening bersama.
- **Ongkir:** gratis ongkir dengan minimal belanja, ongkir disubsidi untuk kota tertentu.
- **Halal dan izin:** label halal dan nomor izin edar yang jelas untuk pangan dan kosmetik.
- **Pembeli B2B dan instansi:** penawaran harga resmi (kop surat), faktur, sampel fisik,
  tanggal kirim tertulis, tempo pembayaran, kesediaan masuk sistem pengadaan mereka.
- **Jumlah dan sisa:** cadangan beberapa persen untuk yang rusak atau tambahan mendadak.

## Langkah 3: solusi, dipangkas dan ditumpuk

Ubah setiap masalah jadi solusi (fitur, layanan, garansi, format). Beri nilai untuk pembeli
(1 sampai 5) dan biaya memberikannya (1 sampai 5, dari angka CFO). Simpan yang nilainya
tinggi dan biayanya rendah. Tumpuk sisanya jadi:

- **Inti:** produknya, digambarkan dari hasilnya, bukan bahannya.
- **Bonus:** dua atau tiga, masing-masing mematikan satu keberatan tertentu.
- **Garansi:** apa yang terjadi kalau tidak sesuai. Modelkan biayanya di tingkat klaim yang
  realistis dengan tool CFO sebelum dijanjikan (misalnya tambahkan biaya garansi per unit
  sebagai baris di `variable`).
- **Urgensi dan kelangkaan:** hanya kalau benar (kuota produksi sebelum Lebaran, batch
  pertama terbatas, harga perkenalan sampai tanggal tertentu). Jangan pernah hitung mundur
  palsu atau "sisa 3" palsu.
- **Nama:** nama yang jelas dan spesifik untuk penawaran, bukan nama perusahaan.

## Langkah 4: beri nilai

Pada persamaan nilai, sebelum dan sesudah, 1 sampai 10: hasil impian, seberapa yakin
pembeli mendapatkannya, waktu sampai hasil, dan usaha atau pengorbanan. Sebutkan elemen
tumpukan mana yang menggerakkan nilai mana.

## Langkah 5: uji ulang

Tulis penawaran baru ke `founder/pitch.md` (simpan yang lama sebagai `founder/pitch-v1.md`)
dan jalankan panel `--n 20` dengan seed yang sama. Laporkan tingkat beli sebelum dan sesudah
dan keberatan mana yang hilang. Kalau tidak ada yang bergerak, katakan: masalahnya mungkin
di pasar atau harga, bukan di penawaran.

## Aturan

- Setiap janji harus bisa ditepati dan terjangkau biayanya; cek dengan CFO.
- Tidak ada ulasan palsu, testimoni palsu, kelangkaan palsu, diskon palsu, atau "seperti yang
  diliput di" palsu.
- Ikuti aturan iklan dan perlindungan konsumen untuk klaim dan garansi, terutama klaim
  kesehatan (BPOM) dan label halal. Bukan nasihat hukum.

## Hasil

`founder/offer.md` (daftar masalah, tumpukan, biaya, nilai persamaan, hasil uji ulang) dan
`founder/pitch.md` yang diperbarui. Berikutnya: jalankan ulang CFO dengan tumpukan ini, lalu
pemasaran.
