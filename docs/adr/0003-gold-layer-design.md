# ADR 0003: Desain Lapisan Gold

## Status
Diterima

## Konteks
Silver sudah bersih dan bertipe, tetapi 1:1 dengan sumber dan belum memuat logika
bisnis. Pertanyaan "pesanan, seller, dan wilayah mana yang paling sering terlambat?"
butuh definisi telat yang konsisten dan tabel yang aman digabung tanpa baris berlipat.

## Keputusan
- Star schema: 4 dimensi (`dim_date`, `dim_customers`, `dim_sellers`, `dim_products`)
  dan 2 fakta, yaitu `fct_orders` (satu baris per pesanan) dan `fct_order_items`
  (satu baris per barang pesanan). Dua mart dibangun di atasnya.
- Keterlambatan dibandingkan per tanggal kalender (jam diabaikan), karena estimasi
  hanya berisi tanggal. `is_late` benar jika `delay_days` lebih dari 0.
- `is_late` dihitung kalau tanggal terima ada, apa pun status pesanannya, dan kosong
  kalau tanggal terima kosong.
- `is_late_handover` dihitung terpisah: waktu serah ke kurir dibandingkan dengan
  `shipping_limit_date`, lengkap dengan jamnya, untuk membedakan telat dari sisi seller.
- Kunci memakai ID sumber (`order_id`, `seller_id`, dan seterusnya), tanpa kunci
  buatan, karena sumbernya hanya satu.
- Region berasal dari seed `seed_state_region` (27 negara bagian ke 5 region IBGE).
- Tabel pendamping diringkas menjadi satu baris per pesanan sebelum digabung:
  pembayaran dijumlahkan, dan review diambil yang terbaru (jika seri, ditentukan
  oleh `review_id`).
- Kategori produk memakai nama bahasa Inggris. Jika tidak ada terjemahan, dipakai
  nama Portugis. Jika kosong, diisi `unknown`.
- Peringkat seller hanya untuk yang punya minimal 30 pesanan yang bisa dinilai.
- Target `dev` dan `prod` dipisah dengan macro yang sama seperti Silver
  (`dev_gold` dan `gold`).
- Analisis lanjutan (review, waktu, region, serah ke kurir, kategori) disimpan sebagai
  9 file di `dbt/analyses/`, bukan sebagai model baru. Query-nya tersimpan di repo dan
  diperiksa saat `dbt compile`, tanpa menambah tabel, tes, atau beban build.

## Alternatif yang dipertimbangkan
- Satu fakta per item saja: ditolak, karena nilai dan status pesanan multi-item
  terhitung berulang.
- Membuang pesanan beranomali waktu: ditolak, karena tanggal terima dan estimasinya
  tetap ada sehingga keterlambatannya tetap bisa dinilai. Anomali hanya ditandai.
- Membandingkan keterlambatan lengkap dengan jam: ditolak, karena estimasi tidak
  memuat jam.
- Peringkat tanpa batas minimal pesanan: ditolak, karena seller dengan sangat sedikit
  pesanan bisa mendapat persentase ekstrem (misalnya 1 dari 1 menjadi 100%).
- Geolocation di Gold: ditunda, karena negara bagian sudah cukup untuk pertanyaan ini.
- Model mart baru untuk setiap analisis: ditolak, karena semua pertanyaan bisa dijawab dari
  tabel Gold yang ada, dan model baru menambah tes serta dokumentasi tanpa data baru.

## Konsekuensi
- Semua model disimpan sebagai `table` dan dibangun ulang penuh tiap run. Build
  Silver dan Gold di `dev` memakan waktu sekitar 25 detik.
- Aturan bisnis dijaga oleh tes buatan sendiri, dan dua latihan kegagalan
  membuktikannya:
  - Syarat telat diubah menjadi `>= 0`: model tetap berhasil dibuat, tetapi
    `assert_gold_is_late_consistent` gagal pada 1292 baris.
  - Filter review terbaru dihapus: `fct_orders` naik dari 99.441 menjadi 99.992 baris,
    tes keunikan `order_id` gagal pada 547 pesanan, dan tes kecocokan total uang
    juga gagal.
- Keterlambatan seller ikut dipengaruhi kurir. `is_late_handover` membantu
  memisahkannya, tetapi tidak sepenuhnya, dan telat serah tidak selalu sejalan dengan
  telat sampai.
- Pesanan yang tidak pernah sampai tidak terhitung telat, sehingga persentase telat
  bisa lebih rendah daripada masalah pengiriman sebenarnya.