# ADR 0002: Desain Lapisan Silver

## Status
Diterima

## Konteks
Bronze menyimpan data mentah sebagai teks. Silver perlu data yang bertipe dan bersih,
dengan aturan yang bisa dipertanggungjawabkan tanpa administrator database.

## Keputusan
- Alat: dbt-core 1.12 dan dbt-postgres 1.11, di subfolder `dbt/` pada repo yang sama,
  dengan virtual environment yang sama.
- Model staging 1:1 dengan tabel Bronze (`stg_olist__<entitas>`), tanpa join dan tanpa
  logika bisnis.
- Model disimpan sebagai `table`, bukan `view`, agar pemuatan ulang Bronze (tabel dihapus
  lalu dibuat lagi) tidak terhalang dependensi.
- Target `dev` dan `prod` dipisah dengan macro `generate_schema_name` buatan sendiri
  (`dev_silver` dan `silver`).
- Pembersihan lewat macro (`clean_text`, `safe_cast_*`). Pengubahan tipe memakai pola regex,
  sehingga nilai tidak valid menjadi NULL dan terdeteksi oleh tes kehilangan data.
- Kode pos tetap teks; uang `numeric(12,2)`; waktu `timestamp` tanpa zona (diasumsikan
  waktu lokal Brasil, tidak dikonversi).
- Duplikat persis dibuang. Kunci ganda hanya ditandai (`is_duplicate_key`), begitu juga
  urutan waktu yang janggal (`has_timestamp_anomaly`).
- Kredensial disimpan di `.env` dan dimuat dengan `dotenv -f ..\.env run --`;
  `profiles.yml` membacanya lewat `env_var()`.

## Alternatif yang dipertimbangkan
- Model sebagai `view`: ditolak karena menghalangi penghapusan tabel Bronze.
- Membuang baris anomali di Silver: ditolak, itu keputusan bisnis milik lapisan Gold.
- Menggabungkan terjemahan kategori di Silver: ditolak, staging harus 1:1.
- `profiles.yml` di folder pengguna, di luar repo: ditolak agar project mudah dijalankan
  ulang (file di repo tidak memuat rahasia).

## Konsekuensi
- Build penuh di `dev` memakan waktu sekitar 23 detik: 9 model dan 55 tes data,
  54 lulus dan 1 peringatan.
- Peringatan: 13 produk berkategori `pc_gamer` atau
  `portateis_cozinha_e_preparadores_de_alimentos`, yang tidak ada di tabel terjemahan.
  Diterima karena data sumbernya memang tidak lengkap.
- Tantangan saat membangun:
  - `dbt compile` lolos meskipun SQL salah; kesalahan SQL baru muncul saat `dbt run`.
  - Presisi `numeric(12,2)` hilang jika hanya diterapkan di dalam `CASE`; seluruh `CASE`
    harus ikut di-cast.
  - Tanpa virtual environment aktif, perintah `dbt` menjalankan versi lain dan gagal
    membaca `profiles.yml`.
- Model *incremental* (hanya memproses data baru) belum dipakai; dipertimbangkan saat
  data streaming lewat Kafka masuk.