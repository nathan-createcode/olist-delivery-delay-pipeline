{% docs delay_days %}
Selisih hari kalender antara tanggal pesanan diterima pelanggan dan tanggal estimasi tiba (tanggal terima dikurangi tanggal estimasi). Angka positif berarti terlambat, nol berarti tepat di tanggal estimasi, angka negatif berarti lebih cepat. Kosong bila tanggal terima tidak tercatat.
{% enddocs %}

{% docs is_late %}
Bernilai benar (true) bila pesanan diterima pelanggan setelah tanggal estimasi tiba. Kosong bila tanggal terima tidak tercatat, sehingga pesanan itu tidak bisa dinilai. Status pesanan tidak memengaruhi nilai ini.
{% enddocs %}

{% docs is_late_handover %}
Bernilai benar (true) bila penjual menyerahkan barang ke kurir setelah batas waktu pengiriman, dibandingkan sampai jam. Kosong bila salah satu dari kedua waktu itu tidak tercatat.
{% enddocs %}

{% docs late_rate %}
Bagian pesanan yang terlambat sampai, dihitung dari jumlah pesanan telat dibagi jumlah pesanan yang bisa dinilai (tanggal terimanya tercatat). Disimpan sebagai pecahan dari 0 sampai 1, misalnya 0,25 berarti 25 persen. Kosong bila tidak ada pesanan yang bisa dinilai.
{% enddocs %}