# supply-chain-pipeline

Project portofolio Data Engineer #1: pipeline data end-to-end dengan dataset
Olist Brazilian E-Commerce. Tahap 1 (Bronze layer), Tahap 2 (Silver layer),
dan Tahap 3 (Gold layer) sudah selesai.

## Bronze Layer (Stage 1)

Mengunduh dataset Olist Brazilian E-Commerce dari Kaggle dan memuatnya
apa adanya (sebagai teks) ke schema `bronze` di PostgreSQL, sebagai
fondasi pipeline Silver/Gold di tahap berikutnya.

### Arsitektur

```
Kaggle (olistbr/brazilian-ecommerce)
   ↓ kagglehub
data/raw/*.csv (9 file)
   ↓ pandas (baca per potongan 50.000 baris, semua kolom sebagai teks)
   ↓ + kolom metadata (_source_file, _ingested_at)
PostgreSQL: schema bronze (9 tabel, full refresh)
```

### Prasyarat

- Python 3.12
- PostgreSQL 18.4
- Dataset publik, tidak butuh token Kaggle

### Cara menjalankan

1. Siapkan database (sekali saja). Buka `sql/00_setup.sql`, ganti
   `<PASSWORD>` dengan password pilihanmu, lalu jalankan dengan akun
   superuser PostgreSQL:
   - Baris 1 dan 2 membuat role `data_engineer` dan database
     `supply_chain_data_pipeline`.
   - Pindah koneksi ke database `supply_chain_data_pipeline`, lalu
     jalankan baris 3 untuk membuat schema `bronze`.
2. Buat virtual environment dan aktifkan (PowerShell):
   `python -m venv .venv` lalu `.venv\Scripts\Activate.ps1`
3. Pasang dependensi: `pip install -r requirements.txt`
4. Salin `.env.example` menjadi `.env`, lalu isi `DB_HOST`, `DB_PORT`,
   `DB_NAME`, `DB_USER`, dan `DB_PASSWORD`. Password harus sama dengan
   yang kamu pakai di langkah 1.
5. Jalankan pipeline dari folder utama: `python -m src.main`

### Hasil

Sembilan tabel di schema `bronze`. Jumlah baris tiap tabel sama dengan
file CSV-nya (direkonsiliasi dengan `python -m scripts.reconcile`).

| Tabel                             | Jumlah baris |
| --------------------------------- | ------------ |
| olist_customers_dataset           | 99.441       |
| olist_geolocation_dataset         | 1.000.163    |
| olist_order_items_dataset         | 112.650      |
| olist_order_payments_dataset      | 103.886      |
| olist_order_reviews_dataset       | 99.224       |
| olist_orders_dataset              | 99.441       |
| olist_products_dataset            | 32.951       |
| olist_sellers_dataset             | 3.095        |
| product_category_name_translation | 71           |

Setiap tabel punya dua kolom tambahan: `_source_file` (nama file asal) dan
`_ingested_at` (waktu muat, UTC).

### Tes

Jalankan dari folder utama: `python -m pytest -v`

Tes unit mencakup pembuatan nama tabel, penambahan kolom metadata,
pemuatan konfigurasi, dan validasi file hasil unduhan.

### Verifikasi

Lihat `docs/verification-log.md` untuk hasil rekonsiliasi baris,
pemeriksaan tipe data, uji idempotensi, dan uji kegagalan.

### Struktur folder

| Folder     | Isi                                                                      |
| ---------- | ------------------------------------------------------------------------ |
| `src/`     | Kode pipeline (config, logger, reader, download, database, loader, main) |
| `scripts/` | Skrip bantu, misalnya `reconcile.py`                                     |
| `tests/`   | Tes otomatis dengan pytest                                               |
| `docs/`    | Dokumentasi dan log verifikasi                                           |
| `sql/`     | Skrip SQL penyiapan database dan schema                                  |
| `dbt/`     | Project dbt untuk lapisan Silver dan Gold (model, seed, macro, tes)      |

## Silver Layer (Stage 2)

Lapisan Silver membersihkan dan menyeragamkan 9 tabel Bronze (data mentah) dengan **dbt**
(dbt-core 1.12, adapter PostgreSQL) menjadi 9 model staging `stg_olist__*`.
Silver tidak memuat logika bisnis.

### Arsitektur
```
bronze (9 tabel mentah, kolom data bertipe teks)
   ↓ dbt: source('olist', ...)
silver (9 model stg_olist__*, bertipe dan bersih, 1:1 dengan sumber)
```
- Target `dev` menulis ke schema `dev_silver`; target `prod` menulis ke schema `silver`.
- Standar kebersihan dan alasan desain: [ADR 0002](docs/adr/0002-silver-layer-design.md).

![Lineage Bronze ke Silver](docs/images/silver-lineage.png)

### Cara menjalankan
Perintah berikut untuk PowerShell, dengan virtual environment aktif dan file `.env` terisi.

```powershell
python -m src.main                                    # isi Bronze (dari folder utama)
cd dbt
dotenv -f ..\.env run -- dbt deps                     # pasang package dbt
dotenv -f ..\.env run -- dbt build --select tag:silver   # dev
dotenv -f ..\.env run -- dbt build --select tag:silver --target prod
```

### Kualitas data
- `dbt build` menjalankan 9 model dan 55 tes data: 54 tes lulus, 1 peringatan, 0 error.
- Peringatan: 13 produk memiliki kategori yang tidak ada di tabel terjemahan
  (`pc_gamer` dan `portateis_cozinha_e_preparadores_de_alimentos`).
- Ulasan: `review_id` saja tidak unik, sehingga kunci tabel adalah pasangan `review_id` dan `order_id`.
- Geolokasi: 261.831 baris duplikat persis dibuang (1.000.163 menjadi 738.332 baris).
- Pesanan: 1.382 pesanan dengan urutan waktu yang janggal ditandai, tidak dibuang.
- Rincian keputusan tes: [silver-test-decisions.md](docs/silver-test-decisions.md).

## Gold Layer (Stage 3)

Lapisan Gold menjawab satu pertanyaan bisnis: **pesanan, seller, dan wilayah mana yang
paling sering terlambat?** Berbeda dengan Silver, Gold memuat logika bisnis: aturan
telat, penggabungan antartabel, dan peringkat.

### Arsitektur
```
silver (8 model stg_olist__*) + seed seed_state_region (27 negara bagian → 5 region)
   ↓ dbt: ref(...)
gold (4 dimensi + 2 fakta → 2 mart)
```

| Kelompok | Model | Satu baris per |
|---|---|---|
| Dimensi | `dim_date`, `dim_customers`, `dim_sellers`, `dim_products` | tanggal, pelanggan, seller, produk |
| Fakta | `fct_orders` | pesanan |
| Fakta | `fct_order_items` | barang dalam pesanan |
| Mart | `mart_delivery_by_seller` | seller |
| Mart | `mart_delivery_by_region` | negara bagian pelanggan |

- Target `dev` menulis ke schema `dev_gold`; target `prod` menulis ke schema `gold`.
- Definisi istilah dan aturan bisnis: [gold-design.md](docs/gold-design.md).
- Alasan desain: [ADR 0003](docs/adr/0003-gold-layer-design.md).

![Lineage Silver ke Gold](docs/images/gold-lineage.png)

### Cara menjalankan
Bronze harus sudah terisi (lihat Stage 1). Perintah untuk PowerShell, dengan virtual
environment aktif dan file `.env` terisi.

```powershell
cd dbt
dotenv -f ..\.env run -- dbt deps
dotenv -f ..\.env run -- dbt build --select tag:silver tag:gold                 # dev
dotenv -f ..\.env run -- dbt build --select tag:silver tag:gold --target prod
```

### Kualitas data
- Gold: 8 model, 1 seed, dan 33 tes data. Semua tes Gold lulus.
- Build Silver dan Gold di target `dev`: 106 langkah (17 model, 1 seed, 88 tes data),
  105 lulus, 1 peringatan, 0 error, sekitar 25 detik. Peringatan berasal dari Silver
  (13 produk tanpa terjemahan kategori).
- Tes khusus Gold: `assert_gold_is_late_consistent` (aturan telat),
  `assert_gold_amounts_match` (total uang sama dengan Silver), dan
  `assert_gold_row_counts_match` (kecocokan jumlah baris).

### Temuan
- Tingkat telat keseluruhan: **6,8%** (6.535 dari 96.476 pesanan yang bisa dinilai).
- Negara bagian tertinggi: **AL** (Nordeste), 21,4% (85 dari 397). Tiga teratas
  (AL, MA, SE) semuanya di wilayah Nordeste.
- Seller tertinggi (minimal 30 pesanan): `ede0c036…` dari Ribeirao Preto (SP),
  32,6% (14 dari 43).
- Rincian dan cara membaca hasil: [gold-design.md](docs/gold-design.md).

### Keterbatasan
- Pesanan yang tidak pernah sampai (2.965 pesanan tanpa tanggal terima) tidak
  terhitung telat, sehingga masalah pengiriman sebenarnya bisa lebih besar.
- Keterlambatan seller ikut dipengaruhi kurir. Kolom `is_late_handover` membantu
  memisahkannya, tetapi tidak sepenuhnya.