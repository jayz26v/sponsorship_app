"""Modul services: logika bisnis pengolahan data (terpisah dari UI).

Berisi:
    - merge_sort()      : algoritma pengurutan (O(n log n), stabil)
    - total_nominal()   : memakai *args  -> akumulasi dana beberapa mitra
    - filter_mitra()    : memakai **kwargs -> filter paket / status_bayar
    - KUNCI_URUT        : kumpulan lambda sebagai kunci pengurutan
    - ManajemenMitra    : class pengelola CRUD + cari + urut + ringkasan
"""
from .models import Mitra
from .validasi import validasi_mitra

# Bobot paket supaya "Platinum" dianggap lebih tinggi dari "Gold", dst.
URUTAN_PAKET = {"Platinum": 4, "Gold": 3, "Silver": 2, "Bronze": 1}

# Kunci pengurutan per kolom, ditulis sebagai lambda.
KUNCI_URUT = {
    "nominal": lambda m: m.nominal,
    "nama_instansi": lambda m: m.nama_instansi.lower(),
    "id_mitra": lambda m: m.id_mitra,
    "paket": lambda m: URUTAN_PAKET.get(m.paket, 0),
    "status_bayar": lambda m: m.status_bayar,
}


def merge_sort(data, key=lambda x: x, reverse=False):
    if len(data) <= 1:
        return list(data)

    tengah = len(data) // 2
    kiri = merge_sort(data[:tengah], key, reverse)
    kanan = merge_sort(data[tengah:], key, reverse)

    hasil, i, j = [], 0, 0
    while i < len(kiri) and j < len(kanan):
        nilai_kiri, nilai_kanan = key(kiri[i]), key(kanan[j])
        # Jika sama, ambil dari kiri dulu agar urutan asli terjaga (stabil)
        ambil_kiri = nilai_kiri >= nilai_kanan if reverse else nilai_kiri <= nilai_kanan
        if ambil_kiri:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])
    return hasil


def total_nominal(*mitra):
    assert all(isinstance(m, Mitra) for m in mitra), "Argumen harus objek Mitra"
    return sum(m.nominal for m in mitra)


def filter_mitra(daftar, **kriteria):
    field_valid = Mitra.__dataclass_fields__
    for nama in kriteria:
        if nama not in field_valid:
            raise ValueError(f"Filter '{nama}' tidak dikenal.")

    # Hanya simpan kriteria yang benar-benar diisi
    aktif = {k: str(v).lower() for k, v in kriteria.items()
             if v not in (None, "", "Semua")}
    return [m for m in daftar
            if all(str(getattr(m, k)).lower() == v for k, v in aktif.items())]


class ManajemenMitra:
  
    def __init__(self, penyimpanan):
        """Muat data awal dari objek penyimpanan (PenyimpananCSV)."""
        self._penyimpanan = penyimpanan
        self._daftar = penyimpanan.muat()
        self.peringatan = list(penyimpanan.peringatan)

    @property
    def daftar(self):
        return list(self._daftar)

    # ------------------------------------------------------------ CRUD
    def cari_id(self, id_mitra):
        """Kembalikan Mitra dengan ID tersebut, atau None jika tidak ada."""
        kunci = str(id_mitra).strip().upper()
        for m in self._daftar:
            if m.id_mitra == kunci:
                return m
        return None

    def id_berikutnya(self):
        """Buat saran ID baru berformat MTR-### (nomor terbesar + 1)."""
        nomor = [int(m.id_mitra[4:]) for m in self._daftar
                 if m.id_mitra.startswith("MTR-") and m.id_mitra[4:].isdigit()]
        return f"MTR-{(max(nomor) if nomor else 0) + 1:03d}"

    def tambah(self, **data):
        """Tambah mitra baru. Menerima id_mitra, nama_instansi, paket, nominal,
        status_bayar sebagai keyword argument.

        Raises:
            ValueError: input tidak valid atau ID sudah dipakai.
        """
        mitra = validasi_mitra(**data)
        if self.cari_id(mitra.id_mitra) is not None:
            raise ValueError(f"ID {mitra.id_mitra} sudah dipakai mitra lain.")
        self._daftar.append(mitra)
        self._penyimpanan.tambah_baris(mitra)  # mode 'a'
        return mitra

    def ubah(self, id_mitra, **data):
        """Perbarui data mitra ber-ID `id_mitra` (ID sendiri tidak berubah).

        Raises:
            ValueError: mitra tidak ditemukan atau input tidak valid.
        """
        lama = self.cari_id(id_mitra)
        if lama is None:
            raise ValueError(f"Mitra {id_mitra} tidak ditemukan.")
        data["id_mitra"] = lama.id_mitra
        baru = validasi_mitra(**data)
        self._daftar[self._daftar.index(lama)] = baru
        self._penyimpanan.simpan(self._daftar)  # mode 'w'
        return baru

    def hapus(self, id_mitra):
        """Hapus mitra ber-ID `id_mitra`.

        Raises:
            ValueError: mitra tidak ditemukan.
        """
        lama = self.cari_id(id_mitra)
        if lama is None:
            raise ValueError(f"Mitra {id_mitra} tidak ditemukan.")
        self._daftar.remove(lama)
        self._penyimpanan.simpan(self._daftar)

    # ------------------------------------------------- cari / urut / olah
    def cari(self, kata_kunci, daftar=None):
        sumber = self._daftar if daftar is None else daftar
        kunci = str(kata_kunci or "").strip().lower()
        if not kunci:
            return list(sumber)
        return [m for m in sumber
                if kunci in m.nama_instansi.lower() or kunci in m.id_mitra.lower()]

    def urutkan(self, daftar, kolom="nominal", menurun=True):
        if kolom not in KUNCI_URUT:
            raise ValueError(f"Kolom '{kolom}' tidak bisa diurutkan.")
        return merge_sort(daftar, key=KUNCI_URUT[kolom], reverse=menurun)

    def tampilkan(self, kata_kunci="", kolom="nominal", menurun=True, **filter_):
        """Pipeline lengkap: filter (**kwargs) -> cari -> urutkan.

        Dipakai UI setiap kali tabel perlu disegarkan.
        """
        hasil = filter_mitra(self._daftar, **filter_)
        hasil = self.cari(kata_kunci, hasil)
        return self.urutkan(hasil, kolom, menurun)

    def ringkasan(self):
        lunas = filter_mitra(self._daftar, status_bayar="Lunas")
        komitmen = total_nominal(*self._daftar)
        masuk = total_nominal(*lunas)
        return {
            "total_mitra": len(self._daftar),
            "total_komitmen": komitmen,
            "dana_masuk": masuk,
            "belum_masuk": komitmen - masuk,
        }
