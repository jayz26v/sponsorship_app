import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sponsorship.services import (ManajemenMitra, filter_mitra, merge_sort,
                                  total_nominal)
from sponsorship.storage import PenyimpananCSV
from sponsorship.validasi import parse_nominal


class TestPengolahanData(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "mitra.csv")
        self.layanan = ManajemenMitra(PenyimpananCSV(self.path))

    def tearDown(self):
        self.folder.cleanup()

    # 1 -------------------------------------------------------------
    def test_tambah_tersimpan_permanen(self):
        self.layanan.tambah(id_mitra="MTR-099", nama_instansi="PT Uji Coba",
                            paket="gold", nominal="Rp 20.000.000",
                            status_bayar="lunas")
        muat_ulang = ManajemenMitra(PenyimpananCSV(self.path))
        baru = muat_ulang.cari_id("MTR-099")
        self.assertIsNotNone(baru)
        self.assertEqual(baru.paket, "Gold")          
        self.assertEqual(baru.nominal, 20000000)     

    # 2 -------------------------------------------------------------
    def test_validasi_nominal_negatif_dan_kosong(self):
        for salah in (-5000, 0, "", "abc", "-100"):
            with self.assertRaises(ValueError):
                parse_nominal(salah)
        with self.assertRaises(ValueError):        
            self.layanan.tambah(id_mitra="MTR-098", nama_instansi="  ",
                                paket="Gold", nominal=1000,
                                status_bayar="Lunas")

    # 3 -------------------------------------------------------------
    def test_id_ganda_ditolak(self):
        with self.assertRaises(ValueError):
            self.layanan.tambah(id_mitra="mtr-001", nama_instansi="Duplikat",
                                paket="Bronze", nominal=1000,
                                status_bayar="Lunas")

    # 4 -------------------------------------------------------------
    def test_cari_nama_dan_id(self):
        by_nama = self.layanan.cari("BANK")
        self.assertEqual([m.id_mitra for m in by_nama], ["MTR-001"])
        by_id = self.layanan.cari("mtr-01")           # MTR-010, 011, 012
        self.assertEqual(len(by_id), 3)
        self.assertEqual(self.layanan.cari("tidak-ada-xyz"), [])
        self.assertEqual(len(self.layanan.cari("")), 12)  # kosong = semua

    # 5 -------------------------------------------------------------
    def test_urut_nominal_terbesar_memakai_lambda(self):
        hasil = self.layanan.urutkan(self.layanan.daftar, "nominal", True)
        nominal = [m.nominal for m in hasil]
        self.assertEqual(nominal, sorted(nominal, reverse=True))
        self.assertEqual(hasil[0].id_mitra, "MTR-001")   # Rp 75 juta
        # merge_sort stabil: nominal sama (5 juta) tetap urut ID semula
        sama = [m.id_mitra for m in hasil if m.nominal == 5000000]
        self.assertEqual(sama, ["MTR-008", "MTR-009"])
        self.assertEqual(merge_sort([3, 1, 2], key=lambda x: x), [1, 2, 3])

    # 6 -------------------------------------------------------------
    def test_filter_kwargs(self):
        gold_lunas = filter_mitra(self.layanan.daftar,
                                  paket="Gold", status_bayar="Lunas")
        self.assertEqual({m.id_mitra for m in gold_lunas},
                         {"MTR-003", "MTR-005"})
        # 'Semua' berarti tanpa filter
        self.assertEqual(len(filter_mitra(self.layanan.daftar, paket="Semua")), 12)
        with self.assertRaises(ValueError):
            filter_mitra(self.layanan.daftar, warna="biru")

    # 7 -------------------------------------------------------------
    def test_total_nominal_args(self):
        a, b = self.layanan.cari_id("MTR-001"), self.layanan.cari_id("MTR-008")
        self.assertEqual(total_nominal(a, b), 80000000)
        self.assertEqual(total_nominal(), 0)
        ringkas = self.layanan.ringkasan()
        self.assertEqual(ringkas["total_komitmen"], 350500000)
        self.assertEqual(ringkas["dana_masuk"] + ringkas["belum_masuk"],
                         ringkas["total_komitmen"])

    # 8 -------------------------------------------------------------
    def test_file_hilang_dan_corrupt_tidak_crash(self):
        # (a) file hilang -> FileNotFoundError ditangani
        os.remove(self.path)
        penyimpanan = PenyimpananCSV(self.path)
        self.assertEqual(len(penyimpanan.muat()), 12)
        self.assertTrue(penyimpanan.peringatan)

        # (b) satu baris nominal rusak -> hanya baris itu yang dilewati
        with open(self.path, "a", encoding="utf-8") as f:
            f.write("MTR-050,PT Rusak,Gold,banyak,Lunas\n")
        penyimpanan = PenyimpananCSV(self.path)
        self.assertEqual(len(penyimpanan.muat()), 12)
        self.assertIn("Baris 14", penyimpanan.peringatan[0])

        # (c) header salah -> file dicadangkan, aplikasi tetap jalan
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("kolom,ngawur\n1,2\n")
        penyimpanan = PenyimpananCSV(self.path)
        self.assertEqual(penyimpanan.muat(), [])
        self.assertTrue(os.path.exists(self.path + ".bak"))

    # 9 -------------------------------------------------------------
    def test_ubah_dan_hapus(self):
        """Ubah & hapus harus tersimpan; mitra tak dikenal memicu ValueError."""
        self.layanan.ubah("MTR-004", nama_instansi="Tokopedia Campus",
                          paket="Gold", nominal=30000000, status_bayar="Lunas")
        self.layanan.hapus("MTR-009")
        muat_ulang = ManajemenMitra(PenyimpananCSV(self.path))
        self.assertEqual(muat_ulang.cari_id("MTR-004").status_bayar, "Lunas")
        self.assertIsNone(muat_ulang.cari_id("MTR-009"))
        with self.assertRaises(ValueError):
            self.layanan.hapus("MTR-404")


if __name__ == "__main__":
    unittest.main(verbosity=2)
