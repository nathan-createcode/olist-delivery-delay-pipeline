# Catatan Error

## Bronze

### 2026-11-17 dan 2026-12-05 — ModuleNotFoundError saat menjalankan file dengan path
**Konteks:** Menjalankan `scripts/reconcile.py` dan
`tests/test_config.py` dengan tombol Run di VS Code.
**Pesan error:** `ModuleNotFoundError: No module named 'src'`
**Yang dicoba:** `python scripts/reconcile.py` dan tombol Run di VS Code.
Keduanya gagal dengan pesan yang sama.
**Solusi:** Jalankan dari folder utama sebagai modul:
`python -m scripts.reconcile`, dan `python -m pytest -v` untuk tes.
**Pelajaran:** File yang mengimpor dari `src` tidak boleh dijalankan
dengan path atau tombol Run. Ingat ini setiap ada file baru di folder
selain `src/`.

### 2026-11-21 — Password salah, pipeline tetap sukses
**Konteks:** Uji kegagalan pipeline Bronze.
**Pesan error:** Tidak ada. Pipeline sukses semua padahal `DB_PASSWORD`
sengaja diubah.
**Yang dicoba:** Memastikan `.env` benar-benar tersimpan, lalu memeriksa
aturan autentikasi server dengan
`SELECT type, address, auth_method FROM pg_hba_file_rules`.
**Solusi:** Penyebab ditemukan: aturan pertama untuk `127.0.0.1` dan
`::1` bernilai `trust`, jadi password tidak ditanyakan. Uji kegagalan
diganti dengan port salah (5999), yang berhenti dengan
`Connection refused` dan tercatat di log. Pengaturan server tidak saya
ubah.
**Pelajaran:** Tutorial bisa tidak cocok dengan lingkungan sendiri.
Cari bukti penyebabnya sebelum menyimpulkan. `trust` hanya aman untuk
mesin belajar lokal.

### 2026-12-05 — Tes gagal DID NOT RAISE hanya saat dijalankan berurutan
**Konteks:** `tests/test_config.py`, tes `load_settings` dengan
`DB_PASSWORD` hilang.
**Pesan error:** `DID NOT RAISE <class 'ValueError'>`
**Yang dicoba:** Menjalankan tes itu sendirian: lulus. Menjalankannya
setelah tes pertama: gagal.
**Solusi:** Menambahkan `monkeypatch.delenv("DB_PASSWORD", raising=False)`
sehingga keempat tes (saat itu) lulus berurutan. Penyebabnya masih
dugaan: `load_dotenv` di tes pertama meninggalkan `DB_PASSWORD` di
environment. Belum saya periksa langsung.
**Pelajaran:** Hasil tes tidak boleh bergantung pada urutan. Tes yang
lulus sendirian belum tentu benar.

## Silver

### Latihan kegagalan yang disengaja (25–26 Desember 2026)

Ketiga kegagalan di bawah dibuat dengan sengaja di target dev, supaya bentuknya dikenali. Semua perubahan sudah dikembalikan.

#### 1. Tes nilai yang diizinkan gagal

- **Konteks:** nilai `canceled` dinonaktifkan (dijadikan komentar) dari daftar `accepted_values` kolom `order_status`, lalu `dbt test --select stg_olist__orders` dijalankan.
- **Pesan:** `FAIL 1` dan `Got 1 result, configured to fail if != 0`. Ringkasan: `PASS=10 ERROR=1 TOTAL=11`.
- **Yang dicoba:** membuka SQL tes di folder `target/compiled`, lalu menjalankannya di database. Hasilnya satu baris: `canceled` dengan 625 pesanan.
- **Solusi:** nilai `canceled` diaktifkan lagi. Tes ulang: `PASS=11 ERROR=0`.
- **Pelajaran:** angka pada `FAIL` di tes ini adalah banyaknya jenis nilai yang melanggar, bukan banyaknya baris data.

#### 2. Model gagal karena nama kolom salah

- **Konteks:** di model `stg_olist__sellers`, nama kolom sumber `seller_id` sengaja diubah menjadi `seller_di`, lalu `dbt run --select stg_olist__sellers` dijalankan.
- **Pesan:** `column "seller_di" does not exist`, `LINE 17`, dengan petunjuk dari PostgreSQL bahwa yang dimaksud mungkin `source_data.seller_id`.
- **Yang dicoba:** membuka SQL yang dikirim ke database di folder `target/run`. Nomor baris pada pesan error mengacu ke SQL yang dikirim, bukan ke file model.
- **Solusi:** nama kolom dikembalikan. Jalankan ulang: `SELECT 3095`, `PASS=1`.
- **Pelajaran:** baca nama kolom, nomor baris, dan petunjuk dari PostgreSQL sebelum mengubah apa pun.

#### 3. Koneksi database ditolak

- **Konteks:** `DB_PORT` di `.env` sengaja diubah dari `5432` menjadi `5999`, lalu `dbt debug` dijalankan lewat `dotenv`.
- **Pesan:** `connection to server at "localhost", port 5999 failed: Connection refused`.
- **Yang dicoba:** memeriksa baris `port` pada keluaran `dbt debug`.
- **Solusi:** `DB_PORT` dikembalikan ke `5432`. `dbt debug`: `All checks passed`.
- **Pelajaran:** `Connection refused` berarti tidak ada server yang menerima sambungan di alamat dan port itu. Periksa host, port, dan apakah server menyala. Latihan ini memakai port, bukan password, karena koneksi lokal di komputer ini memakai metode `trust` yang tidak memeriksa password.

### Masalah yang muncul saat membangun

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| Variabel koneksi tidak terbaca saat memakai `dotenv run` dari folder `dbt` | file `.env` ada di folder utama | `dotenv -f ..\.env run -- dbt <perintah>` |
| `dbt` berjalan sebagai versi 2.0.14 dan gagal membaca profil | lingkungan virtual `.venv` tidak aktif | aktifkan `.venv` |
| Port dianggap bukan bilangan bulat | nilai dari variabel lingkungan berupa teks | tambahkan filter `as_number`, hanya pada port |
| Kolom uang kehilangan presisi `numeric(12,2)` | konversi tipe hanya ada di dalam `case` | bungkus seluruh `case` dengan konversi tipe |
| Kolom pada file YAML tidak cocok dengan tabel, tetapi `dbt parse` lolos | `dbt parse` tidak memeriksa nama kolom | samakan nama persis, termasuk awalan `_` |
| Tes `expression_is_true` menghasilkan ekspresi yang salah | pada tingkat kolom, nama kolom ditempelkan di depan ekspresi | ekspresi berupa fungsi dipasang pada tingkat model |

### requirements.txt tidak bisa dipasang karena versi protobuf bentrok

- **Tanggal:** 26 Desember 2026
- **Konteks:** menambahkan dbt-core dan dbt-postgres ke `requirements.txt`, lalu memeriksanya
  dengan `pip install --dry-run -r requirements.txt`.
- **Pesan error:** `ERROR: ResolutionImpossible`. File meminta `protobuf==7.36.2`, sedangkan
  `dbt-adapters` 1.25.0 meminta `protobuf>=6.0,<7.0`.
- **Yang dicoba:** `pip show protobuf` menunjukkan versi 7.36.2 terpasang, dan `pip check`
  melaporkan bentrok dengan `dbt-adapters` dan `dbt-common`.
- **Solusi:** `pip install "protobuf>=6.0,<7.0"` (terpasang 6.33.6), lalu versinya
  disamakan di `requirements.txt`.
- **Pelajaran:** dbt yang berjalan belum berarti versi paketnya cocok. Jalankan `pip check`
  sesudah memasang paket baru.

## Gold

### Latihan 1: aturan telat salah

- **Perubahan sengaja:** di model `fct_orders`, pesanan dianggap telat kalau selisih hari `>= 0`, padahal seharusnya `> 0`.
- **Gejala:** tabel berhasil dibuat, tetapi tes `assert_gold_is_late_consistent` gagal dengan 1292 baris.
- **Penyebab:** pesanan yang tiba tepat pada tanggal estimasi ikut dihitung telat.
- **Pemulihan:** file dikembalikan dengan `git restore`, lalu model dibangun ulang.
- **Pelajaran:** SQL yang berjalan tanpa error belum tentu benar. Aturan bisnis perlu tes sendiri.

### Latihan 2: filter review terbaru dihapus

- **Perubahan sengaja:** filter yang mengambil satu review terbaru per pesanan dihapus.
- **Gejala:** jumlah baris `fct_orders` naik dari 99441 menjadi 99992. Tes keunikan `order_id` gagal pada 547 pesanan, dan tes kecocokan total uang dengan Silver juga gagal.
- **Penyebab:** pesanan yang punya beberapa review tergandakan saat digabung (fan-out), sehingga uangnya terhitung lebih dari sekali.
- **Pemulihan:** file dikembalikan dengan `git restore`, lalu model dibangun ulang.
- **Pelajaran:** sebelum digabung, pastikan tabel pendamping hanya satu baris per pesanan.

Kedua latihan dijalankan di lingkungan dev.

Kedua kejadian di bawah adalah latihan kegagalan yang disengaja (langkah 7.2) di
target dev. Semua perubahan dikembalikan dengan `git restore`.

### Desember 2026 (tanggal pasti tidak tercatat): Aturan telat salah
**Konteks:** Di model `fct_orders`, syarat telat sengaja diubah dari selisih hari
`> 0` menjadi `>= 0`, lalu model dibangun ulang.
**Pesan error:** Model berhasil dibuat tanpa error. Yang gagal adalah tes
`assert_gold_is_late_consistent`, dengan 1292 baris.
**Penyebab:** Pesanan yang tiba tepat pada tanggal estimasi ikut dihitung telat.
**Solusi:** File dikembalikan dengan `git restore`, lalu model dibangun ulang.
**Pelajaran:** SQL yang berjalan tanpa error belum tentu benar. Aturan bisnis perlu
tes sendiri.

### Desember 2026 (tanggal pasti tidak tercatat): Filter review terbaru dihapus
**Konteks:** Filter yang mengambil satu review terbaru per pesanan sengaja dihapus
dari `fct_orders`, lalu model dibangun ulang.
**Pesan error:** Jumlah baris `fct_orders` naik dari 99441 menjadi 99992. Tes
keunikan `order_id` gagal pada 547 pesanan, dan tes kecocokan total uang dengan
Silver juga gagal.
**Penyebab:** Pesanan yang punya beberapa review tergandakan saat digabung
(fan-out), sehingga uangnya terhitung lebih dari sekali.
**Solusi:** File dikembalikan dengan `git restore`, lalu model dibangun ulang.
**Pelajaran:** Sebelum digabung, pastikan tabel pendamping hanya satu baris per
pesanan.