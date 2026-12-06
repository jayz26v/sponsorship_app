import re

from .models import Mitra

DAFTAR_PAKET = ("Platinum", "Gold", "Silver", "Bronze")
DAFTAR_STATUS = ("Lunas", "Cicilan", "Belum Lunas")

POLA_ID = re.compile(r"^[A-Z0-9][A-Z0-9_-]{1,19}$")
MAKS_NAMA = 60


def parse_nominal(nilai):

    if isinstance(nilai, bool):
        raise ValueError("Nominal harus berupa angka.")
    if isinstance(nilai, int):
        angka = nilai
    else:

        teks = str(nilai or "").strip().lower()
        for buang in ("rp", ".", ",", " "):
            teks = teks.replace(buang, "")
        if not teks:
            raise ValueError("Nominal wajib diisi.")
        if not teks.lstrip("-").isdigit():
            raise ValueError("Nominal harus berupa angka.")
        angka = int(teks)
    if angka <= 0:
        raise ValueError("Nominal harus lebih dari 0 (tidak boleh negatif).")
    return angka


def _cocokkan_pilihan(nilai, daftar, nama_field):
    teks = str(nilai or "").strip().lower()
    for item in daftar:
        if item.lower() == teks:
            return item
    raise ValueError(f"{nama_field} tidak valid. Pilih: {', '.join(daftar)}.")


def validasi_mitra(id_mitra, nama_instansi, paket, nominal, status_bayar):

    id_bersih = str(id_mitra or "").strip().upper()
    if not id_bersih:
        raise ValueError("ID Mitra wajib diisi.")
    if not POLA_ID.match(id_bersih):
        raise ValueError("ID Mitra hanya boleh huruf/angka/strip (2-20 karakter).")

    nama_bersih = " ".join(str(nama_instansi or "").split())
    if not nama_bersih:
        raise ValueError("Nama instansi wajib diisi.")
    if len(nama_bersih) > MAKS_NAMA:
        raise ValueError(f"Nama instansi maksimal {MAKS_NAMA} karakter.")

    return Mitra(
        id_mitra=id_bersih,
        nama_instansi=nama_bersih,
        paket=_cocokkan_pilihan(paket, DAFTAR_PAKET, "Paket"),
        nominal=parse_nominal(nominal),
        status_bayar=_cocokkan_pilihan(status_bayar, DAFTAR_STATUS, "Status bayar"),
    )
