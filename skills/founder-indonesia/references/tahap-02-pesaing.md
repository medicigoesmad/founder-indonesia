# Tahap 2: Pemetaan pesaing

Setiap pembeli sudah menyelesaikan masalahnya dengan suatu cara. Tahap ini mencari tahu
caranya, berapa yang mereka bayar, dan apa yang mereka keluhkan, supaya usaha baru dimulai
dari celah, bukan tebakan.

## Aturan

- **Hanya sumber publik, setiap fakta ada tautannya.** Tidak pernah mengarang pesaing, harga,
  rating, atau ulasan. Kalau sebuah sumber tidak bisa dibuka, katakan.
- **Baca seperti orang membaca, jangan scraping.** Hormati ketentuan setiap situs.
- **Kutipan apa adanya**, pendek, dengan tautan. Kutipan adalah bahan riset, bukan testimoni.

## Langkah 1: siapa saja di sana

| jenis | artinya | contoh untuk kios kopi |
| --- | --- | --- |
| Langsung | menjual hal yang sama ke pembeli yang sama | kedai kopi susu lain dalam radius 1 km |
| Tidak langsung | produk lain untuk kebutuhan yang sama | warung kopi, minimarket dengan kopi siap minum |
| Pengganti | cara pembeli menyelesaikannya tanpa usaha | kopi sachet, bikin sendiri di rumah |

Tempat mencari di Indonesia:

- **Lokal:** Google Maps di area yang persis sama (nama, rating, jumlah ulasan, foto menu dan harga).
- **Online:** Shopee, Tokopedia dan TikTok Shop (harga, label "terjual", rating, ulasan),
  Instagram dan TikTok (akun usaha sejenis, harga di highlight atau katalog), grup Facebook
  dan komunitas.
- **B2B dan grosir:** Indotrading, Ralali, katalog pabrik dan distributor, pasar grosir
  setempat (Pasar Atom dan Kapasan di Surabaya, Tanah Abang di Jakarta, dan sejenisnya).
- **Pengadaan pemerintah:** katalog elektronik pengadaan dan sistem belanja sekolah, kalau
  pembelinya instansi atau sekolah negeri.
- **Impor murah:** cari produk yang sama di marketplace dengan kata kunci "import" atau
  harga sangat rendah. Ini sering pesaing terbesar yang tidak terlihat.

Targetkan 5 sampai 10 pesaing langsung dan tidak langsung, ditambah pengganti utamanya.

## Langkah 2: faktanya

Satu baris per pesaing di `founder/competitors.csv`:

`name,type,url,location_or_channel,price_of_comparable_item,what_it_sells,positioning_line,rating,review_count,sold_count,source_date`

`price_of_comparable_item` dalam rupiah, untuk barang yang paling mirip, dengan apa saja yang
termasuk (ukuran, isi, ongkir). `sold_count` diisi dari label terjual di marketplace kalau
ada. Label itu sinyal permintaan, bukan angka pasti.

## Langkah 3: apa kata pelanggan mereka

Untuk 3 sampai 5 pesaing teratas, baca ulasan bintang 1 sampai 3 dulu, lalu bintang 4 yang
berbunyi "bagus, tapi...". Catat keluhan yang berulang sebagai tema dengan jumlahnya dan satu
atau dua kutipan bertautan. Tema dengan kurang dari tiga ulasan ditandai tipis. Keluhan khas
Indonesia yang sering muncul: pengiriman lama, barang beda dari foto, admin lambat balas
chat, kemasan rusak, tidak bisa COD, tidak ada label halal.

## Langkah 4: peta dan celah

Tulis `founder/competitors.md`:

1. Tabel dari CSV, diurutkan dari yang paling langsung bersaing.
2. Rentang harga: terendah, median, tertinggi untuk barang yang sebanding.
3. Peta posisi dalam teks: dua sumbu yang penting bagi pembeli ini (harga dan kemudahan,
   kualitas dan kecepatan), dan posisi setiap pesaing.
4. Keluhan, diurutkan, dengan tautan.
5. **Celahnya:** apa yang tidak dikerjakan dengan baik oleh siapa pun dan bisa dikerjakan
   usaha ini, diikat ke bukti. Kalau tidak ada celah, katakan terus terang. Itu hasil paling
   berguna dari tahap ini.
6. Ancaman: siapa yang paling cepat bisa meniru, termasuk pemasokmu sendiri kalau ia juga
   menjual langsung ke pembeli yang sama.

## Hasil

`founder/competitors.csv`, `founder/competitors.md`. Berikutnya: panel pembeli memakai
keluhan untuk menulis keberatan yang nyata; tahap harga memakai rentang harganya.
