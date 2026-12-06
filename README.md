# Manajemen Data Tenant & Sponsorship Event

Aplikasi desktop (Python + Tkinter) bertema biru untuk mengelola mitra tenant
dan sponsor sebuah event: tambah/ubah/hapus, pencarian, filter, pengurutan,
dan ringkasan dana. Data tersimpan permanen di `data/mitra.csv`.

## Cara menjalankan
```
python main.py                              # menjalankan aplikasi
python -m unittest discover -s tests -v     # menjalankan unit test
```
Tidak perlu install library tambahan (hanya library bawaan Python 3.8+:
`tkinter`, `csv`, `dataclasses`, `re`, `os`, `unittest`).

## Struktur proyek
```
sponsorship_app/
├── main.py                  # titik masuk: merangkai storage -> service -> UI
├── data/mitra.csv           # data tabular (dibuat otomatis bila hilang)
├── sponsorship/             # package
│   ├── models.py            # dataclass Mitra
│   ├── validasi.py          # validasi input (raise ValueError)
│   ├── storage.py           # class PenyimpananCSV (with open: r/w/a/x)
│   ├── services.py          # class ManajemenMitra, merge_sort, *args, **kwargs, lambda
│   └── ui.py                # class AplikasiSponsorship + FormMitra (Tkinter)
└── tests/test_services.py   # unittest: 1 class, 9 fungsi uji (tanpa UI)
```

## Data (untuk Bab "Data" di laporan)
Tema: **Tenant & Sponsorship Event**. Format: CSV UTF-8 dengan header.

| Kolom | Tipe | Aturan |
|---|---|---|
| `id_mitra` | teks | wajib, unik, huruf besar/angka/strip, 2-20 karakter (mis. `MTR-001`) |
| `nama_instansi` | teks | wajib, maksimal 60 karakter |
| `paket` | teks | `Platinum` / `Gold` / `Silver` / `Bronze` |
| `nominal` | bilangan bulat | wajib, > 0 (Rupiah) |
| `status_bayar` | teks | `Lunas` / `Cicilan` / `Belum Lunas` |

Contoh isi: `MTR-001,Bank Nusantara,Platinum,75000000,Lunas`
(12 baris data contoh dibuat otomatis saat pertama dijalankan).

## Pemetaan ke ketentuan ujian
| Ketentuan | Letak di kode |
|---|---|
| `*args` - total dana beberapa mitra | `services.total_nominal(*mitra)` |
| `**kwargs` - filter paket/status | `services.filter_mitra(daftar, paket="Gold", status_bayar="Lunas")` |
| `lambda` - pengurutan nominal | `services.KUNCI_URUT["nominal"] = lambda m: m.nominal` |
| Searching nama / ID | `ManajemenMitra.cari()` (linear search, case-insensitive) |
| Sorting nominal terbesar | `merge_sort()` + `ManajemenMitra.urutkan()` (default nominal menurun) |
| `with open()` r/w/a/x | `storage.py` (`_baca`, `simpan`, `tambah_baris`, `_buat_berkas_awal`) |
| try/except | `PenyimpananCSV.muat()` (FileNotFoundError, ValueError), `FormMitra._simpan()` |
| raise / assert | `validasi.py` (raise ValueError), `services.total_nominal` (assert) |
| Min. 2 class | `PenyimpananCSV`, `ManajemenMitra`, `AplikasiSponsorship`, `FormMitra` |
| Unit test | `tests/test_services.py` (class `TestPengolahanData`, 9 test) |

## Tabel refactoring kode
> Sesuaikan kolom "Sebelum" dengan proses pengerjaan Anda yang sebenarnya.

| No | Sebelum | Sesudah (kode akhir) | Manfaat |
|---|---|---|---|
| 1 | Pengurutan dengan bubble sort bersarang di dalam fungsi UI, O(n²) | `merge_sort()` di `services.py`, O(n log n), stabil, menerima `key` lambda | Lebih cepat untuk data besar; dapat dipakai ulang untuk semua kolom |
| 2 | `if/elif` berderet untuk memilih kolom urut | Dictionary `KUNCI_URUT` berisi lambda per kolom | Menambah kolom urut cukup 1 baris; kode lebih pendek |
| 3 | Pencarian ID dan nama ditulis terpisah dengan perulangan manual | Satu fungsi `cari()` (list comprehension, case-insensitive, kata kunci kosong = semua) | Tidak ada kode ganda; perilaku konsisten |
| 4 | Pengecekan input tersebar di fungsi UI | Dipusatkan di `validasi.py` dengan `raise ValueError` | UI hanya menampilkan pesan; validasi bisa diuji tanpa UI |
| 5 | Kode buka/tulis file diulang di tiap tombol | Class `PenyimpananCSV` (`muat`, `simpan`, `tambah_baris`) | Satu tempat untuk file handling dan error handling |
| 6 | Nilai "Gold", "Lunas", dll. ditulis berulang sebagai string | Konstanta `DAFTAR_PAKET`, `DAFTAR_STATUS` | Mengurangi salah ketik; dropdown UI otomatis sinkron |
