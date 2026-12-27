# Desain Lapisan Gold

Lapisan Gold berisi tabel siap analisis yang dibangun dari lapisan Silver (data yang sudah dibersihkan).

## Pertanyaan bisnis

Pesanan, penjual (seller), dan wilayah mana yang paling sering terlambat?

## Definisi

| Istilah | Aturan |
|---|---|
| `delay_days` | Tanggal terima pelanggan dikurangi tanggal estimasi, dalam hari kalender (jam diabaikan). Nilai negatif berarti datang lebih cepat. |
| `is_late` | Benar jika `delay_days` lebih dari 0. Kosong (NULL) jika tanggal terima kosong. |
| Status pesanan | Tidak menentukan `is_late`. Pesanan berstatus `canceled` yang punya tanggal terima tetap dihitung. |
| `is_late_handover` | Benar jika waktu penyerahan ke kurir melewati `shipping_limit_date` (batas kirim penjual), dibandingkan lengkap dengan jamnya. Kosong jika waktu penyerahan atau batas kirim kosong. |
| Anomali waktu | Pesanan dengan urutan waktu yang janggal (misalnya diterima pelanggan sebelum diserahkan ke kurir) tetap dihitung dan diberi penanda. |
| Persentase telat | Jumlah pesanan telat dibagi jumlah pesanan yang `is_late`-nya tidak kosong. |
| Persentase telat serah | Jumlah yang telat serah dibagi jumlah yang `is_late_handover`-nya tidak kosong. |
| Review | Dipakai satu review terbaru per pesanan menurut tanggal review dibuat. Jika waktunya sama, ditentukan oleh `review_id`. |
| Pembayaran | Dijumlahkan per pesanan sebelum digabung dengan data lain. |
| Kategori produk | Nama bahasa Inggris. Jika tidak ada terjemahan, dipakai nama bahasa Portugis. Jika kategori kosong, diisi `unknown`. |
| Peringkat | Hanya penjual atau wilayah dengan minimal 30 pesanan. |

## Keterbatasan

Pesanan yang tidak pernah sampai ke pelanggan tidak punya tanggal terima, sehingga tidak terhitung telat. Akibatnya, masalah pengiriman yang sebenarnya bisa lebih besar daripada angka persentase telat.

## Model

*Grain* adalah arti satu baris di sebuah tabel. Tabel fakta (`fct_`) mencatat kejadian, tabel dimensi (`dim_`) menjelaskan siapa, apa, dan kapan, sedangkan tabel ringkasan (`mart_`) menjawab pertanyaan bisnis.

| Model | Grain (satu baris per) |
|---|---|
| `seed_state_region` | `state_code` |
| `dim_date` | `date_day` |
| `dim_customers` | `customer_id` |
| `dim_sellers` | `seller_id` |
| `dim_products` | `product_id` |
| `fct_orders` | `order_id` |
| `fct_order_items` | (`order_id`, `order_item_id`) |
| `mart_delivery_by_seller` | `seller_id` |
| `mart_delivery_by_region` | `customer_state` |

## Sumber dan kolom utama

| Model | Sumber | Kolom utama |
|---|---|---|
| `seed_state_region` | Berkas CSV yang diketik sendiri (*seed*) | `state_code`, `region` |
| `dim_date` | Deret tanggal yang dibuat otomatis (*date spine*) | `date_day`, tahun, bulan, hari |
| `dim_customers` | Data pelanggan Silver dan `seed_state_region` | `customer_id`, `customer_unique_id`, kota, negara bagian, region |
| `dim_sellers` | Data penjual Silver dan `seed_state_region` | `seller_id`, kota, negara bagian, region |
| `dim_products` | Data produk dan terjemahan kategori Silver | `product_id`, kategori, ukuran, berat |
| `fct_orders` | Data pesanan, barang pesanan, pembayaran, dan review Silver | `order_id`, `customer_id`, tanggal, status, `delay_days`, `is_late`, penanda anomali, total nilai, total bayar, skor review |
| `fct_order_items` | Data barang pesanan dan pesanan Silver | `order_id`, `order_item_id`, `seller_id`, `product_id`, `price`, `freight_value`, `is_late`, `is_late_handover` |
| `mart_delivery_by_seller` | `fct_order_items` dan `dim_sellers` | `seller_id`, jumlah pesanan unik, jumlah telat, persentase telat, telat serah, penanda minimal 30 pesanan |
| `mart_delivery_by_region` | `fct_orders` dan `dim_customers` | `customer_state`, region, jumlah pesanan, jumlah telat, persentase telat |

## Relasi

```mermaid
erDiagram
    dim_customers ||--o{ fct_orders : customer_id
    dim_date ||--o{ fct_orders : "tanggal pembelian"
    fct_orders ||--o{ fct_order_items : order_id
    dim_sellers ||--o{ fct_order_items : seller_id
    dim_products ||--o{ fct_order_items : product_id
    seed_state_region ||--o{ dim_customers : state_code
    seed_state_region ||--o{ dim_sellers : state_code
```

## Angka acuan

Dipakai untuk mencocokkan hasil tabel Gold nanti. Dihitung dari data Silver di lingkungan pengembangan.

| Ukuran | Jumlah |
|---|---|
| Seluruh pesanan | 99.441 |
| Pesanan yang bisa dinilai (punya tanggal terima) | 96.476 |
| Pesanan telat | 6.535 |
| Baris barang pesanan | 112.650 |

## Temuan awal

Sebuah pesanan disebut **terlambat** kalau diterima pelanggan setelah tanggal estimasi. Persentase telat dihitung hanya dari pesanan yang **bisa dinilai**, yaitu yang punya tanggal terima. Secara keseluruhan, 6.535 dari 96.476 pesanan terlambat (6,8%).

### Seller dengan persentase telat tertinggi

Hanya seller dengan minimal 30 pesanan yang bisa dinilai. **Telat serah** berarti seller menyerahkan barang ke kurir melewati batas waktunya, dan dihitung dari pesanan yang data serah dan batasnya lengkap.

| Seller | Kota (negara bagian) | Total pesanan | Telat / bisa dinilai | Persentase telat | Persentase telat serah |
|---|---|---|---|---|---|
| ede0c03645598cdfc63ca8237acbe73d | Ribeirao Preto (SP) | 46 | 14 / 43 | 32,6% | 17,8% |
| ad781527c93d00d89a11eecd9dcad7c1 | Sao Jose do Rio Preto (SP) | 44 | 12 / 38 | 31,6% | 46,2% |
| 54965bbe3e4f07ae045b90b0b8541f52 | Foz do Iguacu (PR) | 78 | 22 / 73 | 30,1% | 53,9% |

### Negara bagian dengan persentase telat tertinggi

| Negara bagian | Wilayah | Total pesanan | Telat / bisa dinilai | Persentase telat |
|---|---|---|---|---|
| AL | Nordeste | 413 | 85 / 397 | 21,4% |
| MA | Nordeste | 747 | 125 / 717 | 17,4% |
| SE | Nordeste | 350 | 51 / 335 | 15,2% |

### Catatan membaca hasil

- Lima negara bagian teratas semuanya berada di wilayah Nordeste.
- RJ memiliki persentase 12,1%, lebih rendah dari AL, tetapi jumlah pesanan telatnya jauh lebih besar (1.495). Persentase dan jumlah perlu dibaca bersama.
- Telat serah tidak selalu sejalan dengan telat sampai. Data ini belum cukup untuk menyimpulkan penyebab keterlambatan.
- Pesanan yang tidak pernah sampai tidak terhitung terlambat.