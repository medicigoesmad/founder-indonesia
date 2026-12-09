# Fakta usaha di Indonesia

Lembar fakta yang dipakai semua tahap. **Per 9 Desember 2026.** Aturan dan tarif di sini
sering berubah. Sebelum angka ini masuk ke rencana yang akan dipakai untuk mengambil
keputusan uang, buka sumbernya lagi atau cari versi terbaru, lalu tulis tanggal cek di
dokumen. Kalau sumber terbaru berbeda, sumber terbaru yang dipakai. Bukan nasihat
pajak atau hukum.

## Pajak

| hal | ketentuan | sumber |
| --- | --- | --- |
| PPh Final UMKM | 0,5% dari omzet. Hanya untuk orang pribadi, PT Perorangan yang didirikan 1 orang, dan koperasi, dengan omzet sampai Rp4,8 miliar per tahun. Untuk orang pribadi dan PT Perorangan tidak ada batas waktu lagi. | [PP 20/2026, pajak.go.id](https://www.pajak.go.id/id/artikel/pp-202026-tarif-pph-05-bagi-umkm-orang-pribadi-berlaku-selamanya) |
| Omzet bebas pajak | Omzet Rp500 juta pertama per tahun pajak untuk orang pribadi tidak dikenai PPh. Pajak 0,5% hanya atas kelebihannya. | [pajak.go.id](https://pajak.go.id/id/artikel/pp-202026-tarif-pph-05-bagi-umkm-orang-pribadi-berlaku-selamanya) |
| CV, firma, PT biasa | Yang baru terdaftar tidak lagi bisa memakai PPh Final 0,5% dan memakai tarif umum badan (22%, dengan fasilitas Pasal 31E UU PPh untuk omzet sampai Rp50 miliar). Yang sudah terdaftar sebelumnya tetap bisa sampai jangka waktunya habis. | [hukumonline](https://www.hukumonline.com/klinik/a/aturan-baru-pph-final-untuk-umkm-lt6a20d86dac3fd) |
| Pajak di marketplace | Marketplace memungut PPh 22 sebesar 0,5% dari omzet pedagang (PMK 37/2025). Pedagang orang pribadi dengan omzet sampai Rp500 juta tidak dipungut, asal menyerahkan surat pernyataan bermeterai ke marketplace. Kalau informasinya tidak diserahkan, bisa ikut dipungut. | [pajak.go.id](https://pajak.go.id/id/tentang-pajak/marketplace) |
| PPN | Tarif 12% dengan DPP nilai lain 11/12 untuk barang dan jasa bukan mewah, jadi efektif 11%. Wajib dikukuhkan sebagai PKP kalau omzet melewati Rp4,8 miliar per tahun. | [DDTCNews](https://news.ddtc.co.id/berita/nasional/1812992/tak-berubah-tarif-ppn-12-tetap-berlaku-untuk-barang-mewah-di-2026) |

Akibat praktis untuk usaha pemula: daftarkan usaha sebagai orang pribadi atau PT
Perorangan kalau ingin tetap di PPh Final 0,5%. Mendirikan CV baru sekarang berarti
tarif umum badan. Pilihan bentuk usaha dibahas dengan konsultan pajak sebelum didaftarkan.

## Pembayaran

| hal | ketentuan | sumber |
| --- | --- | --- |
| MDR QRIS usaha mikro | 0% untuk transaksi sampai Rp500.000, 0,3% di atasnya. | [Bank Indonesia](https://www.bi.go.id/id/publikasi/ruang-media/cerita-bi/pages/mdr-qris.aspx) |
| MDR QRIS usaha kecil, menengah, besar | Sejak 1 Oktober 2026: 0% sampai Rp100.000, 0,7% di atasnya. Pendidikan 0,6%. | [Bank Indonesia](https://www.bi.go.id/id/publikasi/ruang-media/cerita-bi/Pages/mdr-QRIS.aspx) |
| Biaya MDR | Ditanggung pedagang, tidak boleh dibebankan ke pembeli. | [Metro TV](https://www.metrotvnews.com/read/kM6C4njO-mdr-qris-gratis-mulai-1-oktober-2026-ini-batas-transaksinya) |

Cara bayar lain yang perlu dimodelkan: COD (risiko retur dan uang tertahan), transfer
bank, e-wallet, paylater, dan tempo atau termin untuk pembeli B2B dan instansi (DP lalu
pelunasan; di unit_economics.py pakai kolom `collection`).

## Marketplace

| hal | ketentuan | sumber |
| --- | --- | --- |
| Biaya admin Shopee 2026 | Bervariasi per kategori, sekitar 2,5% sampai 11,7%, plus biaya proses Rp1.250 per pesanan dan biaya program yang diikuti (gratis ongkir, promo). | [Bisnis.com](https://teknologi.bisnis.com/read/20260521/266/1975364/biaya-wajib-seller-tiktok-shop-vs-shopee-siapa-paling-banyak), [Metro TV](https://www.metrotvnews.com/read/NxGCP3en-shopee-kerek-biaya-admin-mulai-2026-segini-nominalnya) |
| TikTok Shop dan Tokopedia | Komisi dinamis platform (disesuaikan 18 Mei 2026) dan biaya layanan logistik sejak 1 Mei 2026. Dengan afiliasi, total potongan bisa 20% sampai 35% dari harga jual. | [Katadata](https://katadata.co.id/digital/e-commerce/6a1025262a9ca/biaya-admin-marketplace-naik-seller-mulai-lirik-kanal-penjualan-mandiri) |
| Diskon untuk UMK | Sejak 25 Oktober 2026, marketplace wajib memotong biaya layanan minimal 50% bagi usaha mikro dan kecil terverifikasi yang hanya menjual produk dalam negeri (Permen UMKM 3/2026). Daftar lewat aplikasi SAPA UMKM. Pangan olahan siap saji dan elektronik buatan industri besar dikecualikan. | [DDTCNews](https://news.ddtc.co.id/berita/nasional/1823414/biaya-layanan-e-commerce-untuk-umk-dipangkas-50-mulai-25-oktober), [Warta Ekonomi](https://wartaekonomi.co.id/read618270/permen-umkm-32026-terbit-shopee-hingga-tokped-wajib-potong-biaya-layanan-50) |

Biaya marketplace masuk ke `variable` sebagai `pct` (persen dari harga). Tarifnya naik
beberapa kali sepanjang 2026, jadi selalu cek halaman pusat edukasi penjual masing-masing
platform pada hari perhitungan.

## Legalitas produk dan usaha

| hal | ketentuan | sumber |
| --- | --- | --- |
| NIB | Nomor Induk Berusaha lewat OSS (oss.go.id), gratis, memakai KBLI yang sesuai kegiatan usaha. | oss.go.id |
| Halal | Produk makanan dan minuman usaha mikro dan kecil wajib bersertifikat halal sejak 18 Oktober 2026 (PP 42/2024). Ada jalur sertifikasi gratis (Sehati) untuk UMK yang memenuhi syarat. Bahan baku dan bahan penolong ikut tercakup. | [BPJPH](https://bpjph.halal.go.id/read/samb-utwajibhalal-oktober-2026-kepala-bpjph-serukan-tertib-halal-sebagai-strategi-penguatan-bisnis), [Jawa Pos](https://www.jawapos.com/nasional/2510220191/wajib-halal-berlaku-pada-17-oktober-2026-pedagang-kaki-lima-tak-perlu-takut-karena-ada-layanan-sertifikasi-gratis) |
| Izin edar pangan | Pangan olahan rumah tangga memakai SPP-IRT (PIRT), selain itu izin edar BPOM. Cek kategori produk di OSS dan BPOM. | oss.go.id, pom.go.id |
| Merek | Pendaftaran di DJKI (merek.dgip.go.id): Rp500.000 per kelas untuk usaha mikro dan kecil, Rp2.800.000 per kelas untuk pemohon umum sejak 1 Agustus 2026 (PP 30/2026). Target selesai 4 bulan untuk permohonan sejak 1 Oktober 2026. | [UKM Indonesia](https://ukmindonesia.id/baca-deskripsi-posts/mau-daftar-merek-ini-yang-berubah-sejak-1-oktober-2026), [Kontan](https://nasional.kontan.co.id/news/pengusaha-bersiap-pemerintah-naikkan-tarif-pendaftaran-merek-hingga-56) |
| Cek merek | Pangkalan data PDKI (pdki-indonesia.dgip.go.id), per kelas Nice. | DJKI |

## Tenaga kerja

| hal | ketentuan | sumber |
| --- | --- | --- |
| UMK Jawa Timur 2026 | Surabaya Rp5.288.796, Gresik Rp5.195.401, Sidoarjo Rp5.191.541, terendah Situbondo Rp2.483.962. UMK 2027 sudah ditetapkan November 2026 (Surabaya sekitar Rp5,66 juta), cek angka resminya untuk rencana 2027. | [Jawa Pos](https://www.jawapos.com/surabaya-raya/2512250021/resmi-ini-daftar-umk-38-kabupatenkota-di-jawa-timur-2026-surabaya-nyaris-rp-53-juta), [Databoks](https://databoks.katadata.co.id/ketenagakerjaan/statistik/6b07e0b26b715/daftar-umk-2027-di-jawa-timur-kota-surabaya-tertinggi) |
| BPJS Ketenagakerjaan | Pemberi kerja: JHT 3,7%, JKK 0,24% sampai 1,74% (sesuai risiko), JKM 0,3%, JP 2% (batas upah JP Rp10.547.400). Pekerja: JHT 2%, JP 1%. | [Online Pajak](https://www.online-pajak.com/?p=45325), [BPJS TK](https://www.bpjsketenagakerjaan.go.id/artikel/18913/artikel-berapa-besaran-iuran-jht-jkk-jkm-jp-dan-jkp) |
| BPJS Kesehatan | 5% dari gaji: 4% pemberi kerja, 1% pekerja. | [Industry.co.id](https://www.industry.co.id/read/151430/perbedaan-bpjs-kesehatan-dan-bpjs-ketenagakerjaan-panduan-lengkap-2026) |
| THR | Satu bulan gaji untuk masa kerja 12 bulan atau lebih, proporsional untuk masa kerja 1 bulan atau lebih, dibayar paling lambat 7 hari sebelum hari raya. Cek peraturan menteri ketenagakerjaan dan surat edaran tahun berjalan. | Kemnaker |

Total beban BPJS pemberi kerja untuk usaha berisiko rendah kira-kira 10% sampai 11% dari
gaji. Masukkan sebagai baris sendiri di `fixed_monthly`, dan tandai baris gaji dengan
`"thr": true`.

## Modal

| hal | ketentuan | sumber |
| --- | --- | --- |
| KUR Mikro | Plafon Rp10 juta sampai Rp100 juta, bunga efektif 6% per tahun untuk penerima pertama, naik bertahap sampai 9% untuk penerima berikutnya. Tanpa agunan tambahan sampai Rp100 juta. | [Detik](https://finance.detik.com/bursa-dan-valas/d-8600696/kur-di-bawah-rp-100-juta-dilarang-pakai-jaminan), [Bisnis.com](https://finansial.bisnis.com/read/20261105/90/2018260/tabel-kur-bri-rp100-juta-november-2026-simulasi-cicilan-dan-besaran-bunganya) |
| KUR Super Mikro | Sampai Rp10 juta, bunga sekitar 3%. Bank biasanya minta usaha sudah berjalan sekitar 6 bulan. | [Bisnis.com](https://finansial.bisnis.com/read/20260420/90/1967841/tabel-kur-mandiri-2026-cicilan-per-bulan-bunga-6-dan-syarat-pengajuan-lengkap) |

## Kalender 2027

| tanggal | hari | dampak untuk usaha |
| --- | --- | --- |
| 5 Januari | Isra Mikraj | libur |
| 5 dan 6 Februari | cuti bersama dan Imlek | libur, permintaan hampers dan angpao |
| Sekitar Februari sampai awal Maret | Ramadan | pola belanja bergeser ke sore dan malam, permintaan takjil, hampers, baju Lebaran naik |
| 8 Maret | Nyepi | libur, Bali tutup total |
| 9 sampai 15 Maret | cuti bersama dan Idul Fitri (10 dan 11 Maret) | THR dibayar paling lambat sekitar 3 Maret; pemasok, ekspedisi dan karyawan libur; arus mudik |
| Mei sampai Juli | kelulusan, penerimaan siswa baru | perlengkapan sekolah, seragam, map rapor dan ijazah |
| tanggal 25 sampai awal bulan | gajian | puncak belanja bulanan |
| 9.9, 10.10, 11.11, 12.12 | tanggal kembar marketplace | promo besar, biaya program promo ikut naik |

Sumber hari libur: [SKB 3 Menteri 2027, Antara](https://www.antaranews.com/berita/5749784/jadwal-libur-lebaran-2027-ada-potensi-libur-panjang-10-hari).
Awal Ramadan dan Idul Fitri ditetapkan Kementerian Agama, jadi cek ulang menjelang tanggalnya.

## Menjual ke sekolah dan instansi pemerintah

- Pendidik dan tenaga kependidikan dilarang menjual buku, bahan ajar, perlengkapan, dan
  seragam kepada peserta didik (PP 17/2010 Pasal 181). Ombudsman rutin menindak praktik
  ini, termasuk lewat koperasi dan paguyuban. Jangan rancang model yang bergantung pada
  guru menjualkan ke orang tua. [Ombudsman](https://ombudsman.go.id/news/download/pwkmedia--meski-dilarang-sejumlah-sekolah-di-diy-masih-jualan-seragam)
- Belanja sekolah dengan dana BOS lewat sistem informasi pembelanjaan kementerian (selama
  ini SIPLah, aturannya diperbarui lewat Permendikdasmen 15/2026). Untuk masuk, usaha
  butuh NIB, NPWP, dan terdaftar sebagai penyedia. [ringkasan](https://kiakrikil.com/?p=976)
- Uang atau hadiah ke pegawai negeri yang berhubungan dengan jabatannya adalah gratifikasi.
  Potongan harga resmi ditulis di faktur atas nama instansi, bukan diberikan ke orangnya.
