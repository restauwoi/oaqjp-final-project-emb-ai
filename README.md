# Final project

## Detektor Emosi | IBM Watson NLP dan Flask

Proyek akhir ini menganalisis teks berbahasa Inggris melalui layanan IBM Watson NLP EmotionPredict. Aplikasi menampilkan skor `anger`, `disgust`, `fear`, `joy`, dan `sadness`, lalu menentukan emosi dengan skor tertinggi.

## Menjalankan aplikasi

```sh
python -m pip install -r requirements.txt
python server.py
```

Buka `http://127.0.0.1:5000`. Rute `/emotionDetector` menerima parameter `textToAnalyze`. Input kosong menghasilkan HTTP 400. Gangguan koneksi atau respons model yang tidak valid menghasilkan HTTP 502.

Aplikasi menggunakan endpoint kursus IBM Skills Network. Jalankan dari lingkungan yang dapat menjangkau endpoint tersebut, atau tetapkan `WATSON_EMOTION_URL` ke endpoint EmotionPredict yang kompatibel.

## Pengujian

```sh
python -m pip install -r requirements-dev.txt
python -m unittest -v
python -m pylint server.py
```

Unit test memakai respons simulasi Watson untuk memeriksa kelima emosi, format skor, dan penanganan kesalahan. Tangkapan layar pengumpulan diambil dari Flask yang berjalan lokal. Tangkapan layar prediksi menandai mode demo, dan pengujian input kosong memakai server standar. Endpoint Watson kursus tidak dapat dijangkau dari lingkungan pengujian ini.

- [Jawaban lengkap untuk pengumpulan](JAWABAN.md)
- [Bukti keluaran terminal dan tangkapan layar](evidence/)
