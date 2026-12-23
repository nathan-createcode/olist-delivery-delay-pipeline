# Keputusan Tes Lapisan Silver

Dokumen ini mencatat setiap tes data pada sembilan model Silver yang tidak lulus penuh, beserta keputusannya. Tes yang lulus tidak dicatat satu per satu.

## Ringkasan

Pada proses build tanggal 18 Desember 2026: 64 pemeriksaan dijalankan (9 pembuatan model dan 55 tes data). Hasilnya 63 lulus, 1 memberi peringatan, dan 0 gagal.

## Cara membaca dokumen ini

- **Peringatan (warn):** tes menemukan baris yang melanggar, tetapi proses tetap berlanjut.
- **Gagal (error):** tes menemukan baris yang melanggar dan proses dihentikan.
- Setiap tes yang tidak lulus penuh diberi salah satu keputusan: *perbaiki model*, *turunkan ke peringatan dengan alasan tertulis*, atau *terima dan dokumentasikan sebagai temuan kualitas data sumber*.

## Tes yang memberi peringatan atau gagal

| Tes | Hasil | Klasifikasi | Alasan |
|---|---|---|---|
| Setiap nilai `product_category_name` pada tabel produk harus ada di tabel terjemahan kategori | Peringatan: 13 produk | Turunkan ke peringatan, terima sebagai temuan kualitas data sumber | Dua nama kategori di data sumber tidak punya terjemahan: `pc_gamer` (3 produk) dan `portateis_cozinha_e_preparadores_de_alimentos` (10 produk). Ini kekurangan pada dataset asli, bukan kesalahan pembersihan. Produk tetap dipertahankan dan nama kategorinya tidak diubah. |

## Tes yang lulus penuh

- Kunci utama tiap model tidak kosong dan tidak kembar.
- Hubungan antartabel (pesanan ke pelanggan, barang, pembayaran, dan ulasan ke pesanan, barang ke produk dan penjual) tidak ada yang yatim.
- Nilai kategorikal (status pesanan, jenis pembayaran, nilai ulasan) hanya berisi nilai yang sah.
- Nilai uang tidak negatif, dan koordinat berada dalam rentang yang wajar.
- Tidak ada string kosong atau hanya spasi di 13 kolom teks yang dibersihkan.
- Tidak ada nilai tidak kosong di data mentah yang berubah menjadi kosong di Silver karena gagal diubah tipenya.