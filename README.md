# founder-indonesia

Skill Claude untuk menguji ide bisnis di Indonesia sebelum uang keluar. Semua dalam Rupiah
dan memakai konteks UMKM Indonesia: pajak UMKM, THR dan BPJS, izin dan halal, WhatsApp dan
marketplace beserta potongannya, QRIS, COD dan tempo, kalender Ramadan dan Lebaran, serta
budaya sungkan.

> **Kredit.** Repo ini adalah adaptasi dari **[founder-skill](https://github.com/Jakeschincariol/founder-skill)**
> karya **Jake Schincariol** ([opusjake.ai](https://opusjake.ai)), dirilis dengan lisensi MIT.
> Metode sebelas tahap, ketiga lensa dewan direksi, panel pembeli simulasi, dan desain keempat
> tool Python berasal dari karya aslinya. Terima kasih untuk Jake karena membukanya untuk umum.
> Perubahan untuk Indonesia dirinci di [NOTICE.md](NOTICE.md). Kalau kamu memakai skill ini,
> beri bintang juga ke [repo aslinya](https://github.com/Jakeschincariol/founder-skill).

## Apa yang dilakukan

Sebelas tahap. Setiap tahap menulis ke folder `founder/` dan membaca hasil tahap lain:

```
dewan -> pesaing -> panel -> harga -> penawaran -> cfo -> pemasaran -> merek -> operasional -> peluncuran -> rencana
```

| tahap | isinya |
| --- | --- |
| Dewan direksi | Empat anggota dewan menilai, menyebut risiko yang bisa mematikan usaha, lalu memberi suara. Tiga lensa dari karya asli (Offers, Monopoly, Product) ditambah **lensa Indonesia**. |
| Pesaing | Peta pesaing dari Google Maps, Shopee, Tokopedia, TikTok Shop, Instagram, pasar grosir, dan katalog pengadaan, lengkap dengan harga, label terjual, dan keluhan. |
| Panel pembeli | Sub-agent pembeli simulasi dengan nama Indonesia, penghasilan per bulan dalam Rupiah, cara bayar, dan tempat belanja. Ada mode B2B untuk menjual ke sekolah dan kantor. |
| Harga | Van Westendorp dalam Rupiah (membaca "15rb", "1,5jt"), harga per saluran setelah potongan marketplace, dan saran harga bulat. |
| Penawaran | Tumpukan penawaran yang menjawab keberatan khas Indonesia: takut tertipu, ongkir, halal, tempo. |
| CFO | Margin, titik impas, tahun pertama bulan per bulan dengan PPh Final 0,5%, THR, DP dan tempo dari pembeli maupun ke pemasok, kebutuhan kas, dan cek modal. |
| Pemasaran | WhatsApp, Instagram, TikTok, marketplace, Google Maps, bazar, dan jalur B2B, dengan kalender yang mengikuti musim di Indonesia. |
| Merek | Nama, cek merek di PDKI dan DJKI, domain .id, suara merek, dan brief tampilan. |
| Operasional | Pemasok, orang, SOP, NIB, izin edar, halal, SNI, dan daftar risiko (termasuk minggu Lebaran). |
| Peluncuran | Uji nyata yang dibayar (PO dengan DP, bazar, sampel ke calon pembeli B2B), hitung mundur, dan 30 hari pertama. |
| Rencana | Rencana bisnis dengan vonis yang dihitung, bukan ditulis tangan: **Layak**, **Belum**, atau **Belum lengkap**. |

Fakta Indonesia yang dipakai (per 9 Desember 2026, dengan sumber) ada di
[`skills/founder-indonesia/references/indonesia.md`](skills/founder-indonesia/references/indonesia.md).
Aturan dan tarif berubah, jadi skill ini selalu meminta pengecekan ulang sebelum angka dipakai
untuk keputusan uang.

## Pasang

**claude.ai:** unduh folder `skills/founder-indonesia`, zip foldernya, lalu unggah sebagai skill
di Settings, atau tempel tautan repo ini ke Claude dan minta "install skill".

**Claude Code:**

```bash
git clone https://github.com/medicigoesmad/founder-indonesia.git
cp -r founder-indonesia/skills/founder-indonesia ~/.claude/skills/
```

atau sebagai plugin:

```
/plugin marketplace add medicigoesmad/founder-indonesia
/plugin install founder-indonesia@founder-indonesia
```

Lalu bilang: "uji ide bisnisku", "hitung marginnya", atau "bikin rencana bisnis".

## Tool

Empat script Python standard library, tanpa jaringan, tanpa pip install (Python 3.8 ke atas):

```bash
S=skills/founder-indonesia/scripts
python3 $S/unit_economics.py founder/numbers.json --out founder/cfo.md   # margin, titik impas, pajak, THR, kas
python3 $S/panel.py init --customer founder/customer.json --pitch founder/pitch.md
python3 $S/van_westendorp.py founder/panel/answers --harga 18000           # rentang harga
python3 $S/compile.py --dir founder                                        # rencana dan vonisnya
```

Contoh lengkap ada di `skills/founder-indonesia/assets/` (kios kopi susu gula aren di Surabaya).
Coba:

```bash
python3 skills/founder-indonesia/scripts/unit_economics.py skills/founder-indonesia/assets/contoh-angka.json
```

Tes:

```bash
cd skills/founder-indonesia && python3 -m unittest discover -s tests -v
```

## Catatan penting

**Lensa dewan bukan orangnya.** Lensa Offers, Monopoly, dan Product adalah ringkasan kerangka
dari *$100M Offers* (Alex Hormozi), *Zero to One* (Peter Thiel dan Blake Masters), dan biografi
*Steve Jobs* karya Walter Isaacson. Dewan tidak pernah bicara sebagai mereka atau mengklaim
mereka mendukung sesuatu. Proyek ini tidak berafiliasi dengan mereka, maupun dengan Jake
Schincariol selain sebagai adaptasi karya terbukanya.

**Panel pembeli adalah simulasi, bukan pelanggan.** Gunanya menemukan keberatan dan titik lemah
dengan cepat. Anggap tingkat belinya batas atas, dan pastikan dengan uji nyata yang dibayar.

**Bukan nasihat keuangan, pajak, atau hukum.** Bentuk usaha, pajak, ketenagakerjaan, dan izin
dipastikan ke konsultan pajak, notaris, atau instansi terkait.

## Lisensi

MIT. Hak cipta karya asli tetap milik Jake Schincariol, dan pemberitahuan lisensinya
dipertahankan utuh di [LICENSE](LICENSE).
