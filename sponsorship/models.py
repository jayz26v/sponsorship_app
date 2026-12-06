from dataclasses import dataclass


@dataclass
class Mitra:
    id_mitra: str
    nama_instansi: str
    paket: str
    nominal: int
    status_bayar: str

    def ke_baris(self):

        return [self.id_mitra, self.nama_instansi, self.paket,
                self.nominal, self.status_bayar]
