# Thread-vs-Process-vs-Asyncio-Evaluasi-pada-Beban-I-O-bound-dan-CPU-bound

## Ringkasan
Proyek ini membandingkan model eksekusi sekuensial (V1), threading (V2), multiprocessing (V3), dan asyncio (V4, V4a, V4b) pada dua workload:

- W1, unduh file (I/O-bound): 200 file diunduh dari server HTTP lokal yang menunda tiap respons secara acak 20 sampai 300 ms dengan ukuran file 10 sampai 200 KB.

- W2, olah gambar (CPU-bound): 300 gambar sintetis 75 × 75 piksel diproses dengan grayscale, operasi_tambahan berupa blur rata-rata 3×3 (dengan clamping indeks tepi ke batas [0, sisi-1]), dan threshold (ambang 5) memakai loop Python murni (tanpa NumPy, Pillow, atau OpenCV; waktu acuan olah satu gambar 75×75 sekitar 21,7 ms).

Setiap varian diuji pada 1, 2, 4, 8, 16, 32, dan 64 worker, masing-masing 6 ulangan (total 306 pengukuran pada Bagian 7, dengan mode_uji_cepat: True). Metrik yang dicatat adalah waktu total, speedup, pemakaian CPU per core, memori puncak (RSS), dan context switch (sukarela dan tidak sukarela).


## Temuan Utama (Median 6 Ulangan, konfig_id: cd34417f)

- Workload W1 (I/O-bound): V2 (ThreadPoolExecutor) dan V4 (asyncio + aiohttp + Semaphore) mampu menekan waktu eksekusi dari baseline V1 (35,596 detik) hingga mencapai speedup sekitar 31,45x (1,132 detik) dan 30,95x (1,150 detik) pada 64 worker. Sementara itu, V3 (ProcessPoolExecutor dengan spawn) memuncak di speedup 8,86x pada 16 worker (4,016 detik), lalu melemah menjadi 6,25x (32 worker) dan 3,69x (64 worker) akibat naiknya RSS hingga sekitar 1.924,56 MB serta meningkatnya context switch.

- Workload W2 (CPU-bound): V2 tidak menunjukkan peningkatan performa berarti (speedup 1,04x pada 4 worker dan 0,98x pada 64 worker) karena batasan GIL. Pola serupa terlihat pada V4a (coroutine biasa dengan Semaphore) yang stagnan di kisaran 1,05x (4 worker) dan 1,01x (64 worker). Sebaliknya, V3 mencapai speedup tertinggi 2,48x pada 8 worker (2,226 detik; 2,17x pada 4 worker), namun turun menjadi 1,65x (16 worker), 1,23x (32 worker), dan merosot di bawah baseline menjadi 0,65x pada 64 worker (8,557 detik). Adapun implementasi V4b di notebook ini (loop.run_in_executor ke ThreadPoolExecutor) bergerak di rentang 0,89x–1,00x (1,00x pada 4 worker).

- Penguncian Hipotesis: Hipotesis untuk 7 kombinasi workload × varian pada 4 worker telah dikunci pada 2026-12-08T22:21:46 dengan hash/sidik af4a48f306c9.


## Struktur repositori

```text
.
├── Proyek_Arsitektur_Komputer_SO.ipynb   notebook utama eksperimen & analisis
├── tugas.py                              fungsi tugas W1 dan W2 untuk worker
├── server_lokal.py                       server HTTP lokal untuk pengujian W1
├── pemantau_lokal.py                     process pemantau CPU, RAM, & context switch
├── konfig_kelompok.json                  identitas dan parameter Kelompok 11
├── hipotesis.json                        hipotesis pengujian tiap varian
├── hasil_mentah.csv                      seluruh data mentah hasil pengujian
├── referensi_cd34417f.json               keluaran V1 sebagai hash referensi
├── grafik1_speedup.png                   grafik perbandingan waktu & speedup
├── grafik2_cpu_per_core.png              grafik utilisasi CPU per core
├── grafik3_context_switch.png            grafik perbandingan context switch
├── laporan.pdf                           laporan evaluasi akhir
└── README.md                             dokumentasi repositori
```

## Konfigurasi eksperimen

| Parameter | Nilai |
| --------- | ----- |
| Kelompok & Anggota | Kelompok 11 — Muhammad Ihsan Ghiffari (26031554163), Kaysa Balqis Naila Salsabila (26031554149), Bagus Febryan (26031554078) |
| Seed | 11002 (11 * 1000 + 2) |
| W1: jumlah file, jeda server, ukuran file | 200 file, 20 sampai 300 ms, 10 sampai 200 KB |
| W2: jumlah gambar, sisi, ambang, operasi | 300 gambar, 75 piksel, ambang 5, blur rata-rata 3×3 |
| Jumlah worker | 1, 2, 4, 8, 16, 32, 64 |
| Ulangan | 6 |
| Metode start process | spawn |
| Mode uji cepat | True |
| ID konfigurasi | cd34417f |

## Varian program

| Varian | Mekanisme |
| --- | --- |
| V1 | Sekuensial, satu thread dan satu process (baseline) |
| V2 | `ThreadPoolExecutor` (`executor.map`) |
| V3 | `ProcessPoolExecutor` / `mp.get_context("spawn").Pool` dengan `chunksize = max(1, len(ids) // (n_worker * 4))` |
| V4 (W1) | `asyncio` + `aiohttp` (`ClientSession`), konkurensi dibatasi `asyncio.Semaphore(n_worker)` (dengan fallback `urllib` + `asyncio.to_thread` jika `aiohttp` tidak tersedia) |
| V4a (W2) | Coroutine biasa yang memanggil fungsi CPU-bound langsung, dibatasi `asyncio.Semaphore(n_worker)` |
| V4b (W2) | `loop.run_in_executor` dengan `asyncio.Semaphore(n_worker)` (pada kode notebook saat ini menggunakan `ThreadPoolExecutor(max_workers=workers)`) |

## Lingkungan yang dipakai

| Komponen | Nilai |
| --- | --- |
| CPU | 8 core logis, 4 core fisik |
| RAM | 2,9 GB |
| Sistem operasi | Linux-6.18.58.1-microsoft-standard-WSL2 (WSL2 Ubuntu di Windows) |
| Python | 3.14.4 (`gil_aktif`: `True`) |
| Lingkungan eksekusi | Jupyter / VS Code di WSL2 Linux |


## Cara menjalankan & pengukuran

Notebook memakai `resource.getrusage` dan `/proc` milik Linux, serta mengandung pemeriksaan `sys.platform.startswith("linux")`. Karena itu notebook **tidak dapat dijalankan di Windows native**. Gunakan WSL2 Ubuntu, VM Ubuntu, atau Linux.

1. Buka terminal WSL, unduh repositori (atau masuk ke folder proyek yang sudah ada), lalu masuk ke foldernya.

   ```bash
   git clone <url-repositori-kelompok-11>
   cd <nama-folder-repositori>

2. buat dan aktifkan virtual environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
  ```

3. pasang library yang dibutuhkan
```bash
pip install psutil pandas matplotlib aiohttp ipykernel
  ```

4. jalankan sel pada notebook secara berurutan dari bagian 0 sampai 8. bagian 7 menjalankan pemanasan/referensi V1 lalu 306 pengukuran dengan ukuran diacak per ulangan memakai seed 11002 dan menyimpan secara bertahap ke hasil_mentah.csv.


## Keterbatasan
- Eksperimen dijalankan di dalam WSL2 dengan spesifikasi 8 core logis (4 core fisik) dan RAM 2,9 GB, sehingga terdapat lapisan virtualisasi dan batas sumber daya.

- Pengukuran saat ini masih menggunakan mode_uji_cepat: True (6 ulangan, n_file=200, n_gambar=300, sisi_gambar=75), sehingga belum memenuhi syarat mode_uji_cepat: False untuk eksperimen akhir.

- Server HTTP lokal (server_lokal.py) dan process pemantau berjalan di mesin yang sama dengan program yang diukur.

- Pada implementasi V4b di notebook ini, run_in_executor meneruskan ThreadPoolExecutor alih-alih process pool terpisah sehingga masih terikat GIL.


## Identitas kelompok

| Informasi | Detail |
| --- | --- |
| Kelompok | Kelompok 11 |
| Anggota | Muhammad Ihsan Ghiffari (26031554163), Kaysa Balqis Naila Salsabila (26031554149), Bagus Febryan (26031554078) |
| Mata kuliah | Arsitektur Komputer dan Sistem Operasi (AKSO) |
| Program studi / Institusi | S1 Sains Data, FMIPA, Universitas Negeri Surabaya (UNESA) |
| ID konfigurasi | `cd34417f` |

