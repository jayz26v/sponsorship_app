"""Modul storage: menyimpan & memuat data mitra secara permanen (CSV).

Semua operasi file memakai context manager `with open(...)`:
    'r' -> membaca seluruh data saat aplikasi dibuka
    'w' -> menulis ulang seluruh data (setelah ubah / hapus)
    'a' -> menambah satu baris di akhir file (saat tambah mitra)
    'x' -> membuat file baru berisi data contoh (hanya jika belum ada)
"""
import csv
import os

from .validasi import validasi_mitra

DATA_AWAL = [
    ("MTR-001", "Bank Nusantara", "Platinum", 75000000, "Lunas"),
    ("MTR-002", "Telkomsel Regional", "Platinum", 60000000, "Cicilan"),
    ("MTR-003", "Kopi Senja Indonesia", "Gold", 35000000, "Lunas"),
    ("MTR-004", "Tokopedia Campus", "Gold", 30000000, "Belum Lunas"),
    ("MTR-005", "Indofood Sukses", "Gold", 28000000, "Lunas"),
    ("MTR-006", "Gramedia Digital", "Silver", 15000000, "Lunas"),
    ("MTR-007", "Pocari Sweat Event", "Silver", 12500000, "Cicilan"),
    ("MTR-008", "Warung Mahasiswa", "Bronze", 5000000, "Lunas"),
    ("MTR-009", "Studio Kreatif Nusa", "Bronze", 5000000, "Belum Lunas"),
    ("MTR-010", "Bukalapak UMKM", "Silver", 10000000, "Lunas"),
    ("MTR-011", "Pertamina Muda", "Platinum", 50000000, "Belum Lunas"),
    ("MTR-012", "Jasa Raharja Peduli", "Gold", 25000000, "Cicilan"),
]


class PenyimpananCSV:
    """Mengelola satu file CSV berisi data mitra.

    Atribut:
        path       : lokasi file CSV
        peringatan : daftar pesan masalah yang ditemui saat memuat data
                     (file hilang, baris rusak, dst.) untuk ditampilkan UI
    """

    KOLOM = ["id_mitra", "nama_instansi", "paket", "nominal", "status_bayar"]

    def __init__(self, path):
        self.path = path
        self.peringatan = []

    # ------------------------------------------------------------ memuat
    def muat(self):

        self.peringatan = []
        try:
            return self._baca()
        except FileNotFoundError:
            self.peringatan.append(
                "File data tidak ditemukan. Dibuat file baru berisi data contoh.")
            self._buat_berkas_awal()
            return self._baca()
        except (ValueError, csv.Error) as err:
            self.peringatan.append(
                f"File data rusak ({err}). File lama dicadangkan, dibuat file kosong.")
            self._cadangkan()
            self.simpan([])
            return []

    def _baca(self):

        hasil, id_terlihat = [], set()
        with open(self.path, "r", newline="", encoding="utf-8") as berkas:
            pembaca = csv.DictReader(berkas)
            if pembaca.fieldnames != self.KOLOM:
                raise ValueError("header kolom tidak sesuai")
            for no_baris, baris in enumerate(pembaca, start=2):
                try:
                    mitra = validasi_mitra(**baris)
                except (ValueError, TypeError) as err:
                    self.peringatan.append(f"Baris {no_baris} dilewati: {err}")
                    continue
                if mitra.id_mitra in id_terlihat:
                    self.peringatan.append(
                        f"Baris {no_baris} dilewati: ID {mitra.id_mitra} ganda.")
                    continue
                id_terlihat.add(mitra.id_mitra)
                hasil.append(mitra)
        return hasil

    # ------------------------------------------------------------ menulis
    def simpan(self, daftar_mitra):
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(self.path, "w", newline="", encoding="utf-8") as berkas:
            penulis = csv.writer(berkas)
            penulis.writerow(self.KOLOM)
            penulis.writerows(m.ke_baris() for m in daftar_mitra)

    def tambah_baris(self, mitra):
        with open(self.path, "a", newline="", encoding="utf-8") as berkas:
            csv.writer(berkas).writerow(mitra.ke_baris())

    def _buat_berkas_awal(self):
        folder = os.path.dirname(self.path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        try:
            with open(self.path, "x", newline="", encoding="utf-8") as berkas:
                penulis = csv.writer(berkas)
                penulis.writerow(self.KOLOM)
                penulis.writerows(DATA_AWAL)
        except FileExistsError:
            pass  # sudah dibuat proses lain; aman diabaikan

    def _cadangkan(self):
        try:
            os.replace(self.path, self.path + ".bak")
        except OSError:
            pass  # kalau gagal, file akan ditimpa oleh simpan([])
