"""Package aplikasi Manajemen Data Tenant & Sponsorship Event.

Susunan modul:
    models.py     -> struktur data (dataclass Mitra)
    validasi.py   -> validasi & normalisasi input (raise ValueError)
    storage.py    -> baca/tulis file CSV (with open + try/except)
    services.py   -> logika bisnis: cari, urutkan, filter, total dana
    ui.py         -> antarmuka grafis (Tkinter) bertema biru
"""
