{% docs source_file %}
Penanda asal data dari lapisan Bronze (lapisan pertama, tempat data mentah disimpan apa adanya). Nilainya diteruskan tanpa diubah, sehingga setiap baris bisa ditelusuri ke sumber aslinya.
{% enddocs %}

{% docs ingested_at %}
Waktu baris ini dimuat ke lapisan Bronze, lengkap dengan zona waktu. Nilainya diteruskan tanpa diubah dari Bronze.
{% enddocs %}

{% docs silver_loaded_at %}
Waktu proses pembuatan tabel Silver ini dimulai, lengkap dengan zona waktu. Semua baris yang dibuat dalam satu kali proses memiliki nilai yang sama.
{% enddocs %}

{% docs has_timestamp_anomaly %}
Bernilai benar (true) bila urutan waktu pada satu pesanan janggal, yaitu bila salah satu dari ini terjadi: waktu disetujui lebih awal dari waktu pembelian, waktu barang diserahkan ke kurir lebih awal dari waktu disetujui, waktu barang diterima pelanggan lebih awal dari waktu diserahkan ke kurir, waktu diterima pelanggan lebih awal dari waktu pembelian, atau perkiraan tiba lebih awal dari waktu pembelian. Syarat yang salah satu waktunya kosong tidak dihitung. Baris yang janggal tidak dibuang, hanya ditandai.
{% enddocs %}

{% docs is_duplicate_key %}
Bernilai benar (true) bila pasangan review_id dan order_id pada baris ini muncul lebih dari satu kali setelah duplikat persis dibuang. Penanda ini hanya memberi tahu, barisnya tidak dibuang. Pada data saat ini tidak ada baris yang bernilai benar.
{% enddocs %}