import tkinter as tk
from tkinter import messagebox, ttk

from .services import total_nominal
from .validasi import DAFTAR_PAKET, DAFTAR_STATUS

# ---- Palet warna (tema biru) ------------------------------------------
BIRU_TUA = "#1E3A8A"
BIRU = "#2563EB"
BIRU_MUDA = "#DBEAFE"
BIRU_PUDAR = "#EFF6FF"
LATAR = "#F1F5F9"
TEKS = "#0F172A"
ABU = "#64748B"
PUTIH = "#FFFFFF"
MERAH = "#B91C1C"

FONT = "Segoe UI"

# Pilihan pengurutan pada dropdown: label -> (kolom, menurun?)
PILIHAN_URUT = {
    "Nominal Terbesar": ("nominal", True),
    "Nominal Terkecil": ("nominal", False),
    "Nama A - Z": ("nama_instansi", False),
    "ID Mitra": ("id_mitra", False),
    "Paket Tertinggi": ("paket", True),
}

# Definisi kolom tabel: (id kolom, judul, lebar, rata)
KOLOM_TABEL = [
    ("id_mitra", "ID Mitra", 100, "center"),
    ("nama_instansi", "Nama Instansi", 280, "w"),
    ("paket", "Paket", 110, "center"),
    ("nominal", "Nominal", 160, "e"),
    ("status_bayar", "Status Bayar", 130, "center"),
]


def format_rupiah(angka):
    return "Rp " + f"{angka:,}".replace(",", ".")


class FormMitra(tk.Toplevel):

    def __init__(self, induk, judul, id_awal, data_awal=None, on_simpan=None,
                 id_terkunci=False):
        """
        Args:
            induk       : jendela pemilik dialog
            judul       : judul jendela dialog
            id_awal     : ID yang ditampilkan pada kolom ID
            data_awal   : dict nilai awal (untuk mode ubah), None untuk baru
            on_simpan   : fungsi yang dipanggil dengan **data saat Simpan;
                          boleh melempar ValueError / OSError
            id_terkunci : True jika ID tidak boleh diubah (mode ubah)
        """
        super().__init__(induk)
        self.on_simpan = on_simpan
        data = data_awal or {}

        self.title(judul)
        self.configure(bg=PUTIH, padx=24, pady=20)
        self.resizable(False, False)
        self.transient(induk)

        tk.Label(self, text=judul, bg=PUTIH, fg=BIRU_TUA,
                 font=(FONT, 15, "bold")).grid(row=0, column=0, columnspan=2,
                                               sticky="w", pady=(0, 14))

        self.var_id = tk.StringVar(value=id_awal)
        self.var_nama = tk.StringVar(value=data.get("nama_instansi", ""))
        self.var_paket = tk.StringVar(value=data.get("paket", DAFTAR_PAKET[1]))
        self.var_nominal = tk.StringVar(value=str(data.get("nominal", "")))
        self.var_status = tk.StringVar(
            value=data.get("status_bayar", DAFTAR_STATUS[2]))

        # Baris-baris form: (label, widget)
        entri_id = ttk.Entry(self, textvariable=self.var_id, width=34,
                             state="readonly" if id_terkunci else "normal")
        entri_nama = ttk.Entry(self, textvariable=self.var_nama, width=34)
        combo_paket = ttk.Combobox(self, textvariable=self.var_paket,
                                   values=DAFTAR_PAKET, state="readonly", width=32)
        entri_nominal = ttk.Entry(self, textvariable=self.var_nominal, width=34)
        combo_status = ttk.Combobox(self, textvariable=self.var_status,
                                    values=DAFTAR_STATUS, state="readonly", width=32)
        baris = [("ID Mitra", entri_id), ("Nama Instansi", entri_nama),
                 ("Paket", combo_paket), ("Nominal (Rp)", entri_nominal),
                 ("Status Bayar", combo_status)]
        for no, (label, widget) in enumerate(baris, start=1):
            tk.Label(self, text=label, bg=PUTIH, fg=ABU,
                     font=(FONT, 10)).grid(row=no, column=0, sticky="w",
                                           pady=6, padx=(0, 16))
            widget.grid(row=no, column=1, sticky="ew", pady=6)

        # Label pesan error (merah) di bawah form
        self.lbl_error = tk.Label(self, text="", bg=PUTIH, fg=MERAH,
                                  font=(FONT, 9), wraplength=360, justify="left")
        self.lbl_error.grid(row=6, column=0, columnspan=2, sticky="w", pady=(6, 0))

        tombol = tk.Frame(self, bg=PUTIH)
        tombol.grid(row=7, column=0, columnspan=2, sticky="e", pady=(14, 0))
        ttk.Button(tombol, text="Batal", style="Sekunder.TButton",
                   command=self.destroy).pack(side="right", padx=(8, 0))
        ttk.Button(tombol, text="Simpan", style="Utama.TButton",
                   command=self._simpan).pack(side="right")

        self.bind("<Return>", lambda _e: self._simpan())
        self.bind("<Escape>", lambda _e: self.destroy())

        # Tampilkan di tengah jendela induk, lalu kunci fokus (modal)
        self.update_idletasks()
        x = induk.winfo_rootx() + (induk.winfo_width() - self.winfo_width()) // 2
        y = induk.winfo_rooty() + (induk.winfo_height() - self.winfo_height()) // 3
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        (entri_id if not id_terkunci else entri_nama).focus_set()
        self.grab_set()

    def _simpan(self):
        """Kirim isi form ke on_simpan; tampilkan pesan jika input tidak valid."""
        data = {
            "id_mitra": self.var_id.get(),
            "nama_instansi": self.var_nama.get(),
            "paket": self.var_paket.get(),
            "nominal": self.var_nominal.get(),
            "status_bayar": self.var_status.get(),
        }
        try:
            self.on_simpan(**data)
        except ValueError as err:       # validasi gagal -> tetap di form
            self.lbl_error.config(text=str(err))
            return
        except OSError as err:          # gagal menulis file
            self.lbl_error.config(text=f"Gagal menyimpan file: {err}")
            return
        self.destroy()


class AplikasiSponsorship:

    def __init__(self, root, layanan):
        """
        Args:
            root    : objek tk.Tk
            layanan : objek services.ManajemenMitra
        """
        self.root = root
        self.layanan = layanan
        self.kolom_urut = "nominal"     # kolom pengurutan aktif
        self.urut_menurun = True        # True = terbesar -> terkecil
        self._abaikan_trace = False     # True saat dropdown diubah lewat kode

        root.title("Manajemen Tenant & Sponsorship Event")
        root.geometry("1000x680")
        root.minsize(860, 560)
        root.configure(bg=LATAR)

        self._atur_gaya()
        self._bangun_header()
        self._bangun_kartu()
        self._bangun_toolbar()
        self._bangun_tabel()
        self._bangun_statusbar()
        self.segarkan()

        # Tampilkan peringatan dari storage (file hilang / rusak) bila ada
        if self.layanan.peringatan:
            pesan = "\n".join(self.layanan.peringatan[:6])
            root.after(300, lambda: messagebox.showwarning(
                "Info Pemuatan Data", pesan, parent=root))

    # ----------------------------------------------------------- tampilan
    def _atur_gaya(self):
        gaya = ttk.Style(self.root)
        gaya.theme_use("clam")
        gaya.configure("Treeview", background=PUTIH, fieldbackground=PUTIH,
                       foreground=TEKS, rowheight=32, borderwidth=0,
                       font=(FONT, 10))
        gaya.configure("Treeview.Heading", background=BIRU, foreground=PUTIH,
                       font=(FONT, 10, "bold"), relief="flat", padding=(8, 8))
        gaya.map("Treeview.Heading", background=[("active", BIRU_TUA)])
        gaya.map("Treeview", background=[("selected", "#BFDBFE")],
                 foreground=[("selected", TEKS)])
        for nama, warna, warna_aktif, teks in (
                ("Utama.TButton", BIRU, BIRU_TUA, PUTIH),
                ("Sekunder.TButton", BIRU_MUDA, "#BFDBFE", BIRU_TUA)):
            gaya.configure(nama, background=warna, foreground=teks,
                           font=(FONT, 10, "bold"), padding=(14, 7),
                           borderwidth=0, focusthickness=0)
            gaya.map(nama, background=[("active", warna_aktif)])
        gaya.configure("TEntry", padding=5)
        gaya.configure("TCombobox", padding=4)

    def _bangun_header(self):
        header = tk.Frame(self.root, bg=BIRU_TUA)
        header.pack(fill="x")
        tk.Label(header, text="Manajemen Tenant & Sponsorship Event",
                 bg=BIRU_TUA, fg=PUTIH,
                 font=(FONT, 20, "bold")).pack(anchor="w", padx=28, pady=(18, 0))
        tk.Label(header, text="Kelola mitra, paket, nominal kontribusi, dan "
                 "status pembayaran dalam satu tempat",
                 bg=BIRU_TUA, fg=BIRU_MUDA,
                 font=(FONT, 10)).pack(anchor="w", padx=28, pady=(2, 16))

    def _bangun_kartu(self):
        baris = tk.Frame(self.root, bg=LATAR)
        baris.pack(fill="x", padx=24, pady=(16, 8))
        self.nilai_kartu = {}
        daftar_kartu = [
            ("total_mitra", "Total Mitra"),
            ("total_komitmen", "Total Komitmen"),
            ("dana_masuk", "Dana Masuk (Lunas)"),
            ("belum_masuk", "Belum Masuk"),
        ]
        for no, (kunci, judul) in enumerate(daftar_kartu):
            baris.columnconfigure(no, weight=1, uniform="kartu")
            kartu = tk.Frame(baris, bg=PUTIH)
            kartu.grid(row=0, column=no, sticky="ew", padx=6)
            tk.Frame(kartu, bg=BIRU, width=5).pack(side="left", fill="y")
            isi = tk.Frame(kartu, bg=PUTIH)
            isi.pack(side="left", fill="both", expand=True, padx=14, pady=12)
            tk.Label(isi, text=judul, bg=PUTIH, fg=ABU,
                     font=(FONT, 9)).pack(anchor="w")
            nilai = tk.Label(isi, text="-", bg=PUTIH, fg=BIRU_TUA,
                             font=(FONT, 15, "bold"))
            nilai.pack(anchor="w")
            self.nilai_kartu[kunci] = nilai

    def _bangun_toolbar(self):
        bar = tk.Frame(self.root, bg=PUTIH)
        bar.pack(fill="x", padx=30, pady=(8, 8))
        dalam = tk.Frame(bar, bg=PUTIH)
        dalam.pack(fill="x", padx=14, pady=12)

        self.var_cari = tk.StringVar()
        self.var_paket = tk.StringVar(value="Semua")
        self.var_status = tk.StringVar(value="Semua")
        self.var_urut = tk.StringVar(value="Nominal Terbesar")

        def buat_kolom(no, label, widget):
            sel = tk.Frame(dalam, bg=PUTIH)
            sel.grid(row=0, column=no, sticky="w", padx=(0, 12))
            tk.Label(sel, text=label, bg=PUTIH, fg=ABU,
                     font=(FONT, 9)).pack(anchor="w")
            widget(sel).pack(anchor="w")

        buat_kolom(0, "Cari (nama instansi / ID)",
                   lambda p: ttk.Entry(p, textvariable=self.var_cari, width=26))
        buat_kolom(1, "Paket", lambda p: ttk.Combobox(
            p, textvariable=self.var_paket, state="readonly", width=10,
            values=("Semua",) + DAFTAR_PAKET))
        buat_kolom(2, "Status Bayar", lambda p: ttk.Combobox(
            p, textvariable=self.var_status, state="readonly", width=12,
            values=("Semua",) + DAFTAR_STATUS))
        buat_kolom(3, "Urutkan", lambda p: ttk.Combobox(
            p, textvariable=self.var_urut, state="readonly", width=18,
            values=tuple(PILIHAN_URUT)))

        # Pencarian "live": tabel diperbarui setiap kali teks/pilihan berubah
        self.var_cari.trace_add("write", lambda *_: self.segarkan())
        self.var_paket.trace_add("write", lambda *_: self.segarkan())
        self.var_status.trace_add("write", lambda *_: self.segarkan())
        self.var_urut.trace_add("write", lambda *_: self._ganti_urut())

        tombol = tk.Frame(dalam, bg=PUTIH)
        tombol.grid(row=0, column=4, sticky="se")
        dalam.columnconfigure(4, weight=1)
        for teks, perintah, gaya in (
                ("Reset", self._reset, "Sekunder.TButton"),
                ("Hapus", self._hapus, "Sekunder.TButton"),
                ("Ubah", self._ubah, "Sekunder.TButton"),
                ("+ Tambah Mitra", self._tambah, "Utama.TButton")):
            ttk.Button(tombol, text=teks, command=perintah,
                       style=gaya).pack(side="right", padx=(6, 0))

    def _bangun_tabel(self):
        kotak = tk.Frame(self.root, bg=PUTIH)
        kotak.pack(fill="both", expand=True, padx=30, pady=(0, 8))

        self.tabel = ttk.Treeview(kotak, show="headings", selectmode="browse",
                                  columns=[k[0] for k in KOLOM_TABEL])
        for kolom, judul, lebar, rata in KOLOM_TABEL:
            self.tabel.heading(kolom, text=judul,
                               command=lambda k=kolom: self._urut_kolom(k))
            self.tabel.column(kolom, width=lebar, anchor=rata, minwidth=70)

        gulir = ttk.Scrollbar(kotak, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=gulir.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        gulir.pack(side="right", fill="y")

        # Warna teks status & garis selang-seling agar mudah dibaca
        self.tabel.tag_configure("Lunas", foreground="#15803D")
        self.tabel.tag_configure("Cicilan", foreground="#B45309")
        self.tabel.tag_configure("Belum Lunas", foreground=MERAH)
        self.tabel.tag_configure("genap", background=BIRU_PUDAR)
        self.tabel.bind("<Double-1>", lambda _e: self._ubah())

    def _bangun_statusbar(self):
        self.lbl_status = tk.Label(self.root, text="", bg=LATAR, fg=ABU,
                                   font=(FONT, 9), anchor="w")
        self.lbl_status.pack(fill="x", padx=32, pady=(0, 10))

    # ------------------------------------------------------- penyegaran
    def segarkan(self):
        # Filter dikirim sebagai keyword argument (**kwargs)
        hasil = self.layanan.tampilkan(
            kata_kunci=self.var_cari.get(),
            kolom=self.kolom_urut,
            menurun=self.urut_menurun,
            paket=self.var_paket.get(),
            status_bayar=self.var_status.get(),
        )
        pilihan = self.tabel.selection()
        self.tabel.delete(*self.tabel.get_children())
        for no, m in enumerate(hasil):
            tag = (m.status_bayar, "genap") if no % 2 else (m.status_bayar,)
            self.tabel.insert("", "end", iid=m.id_mitra, tags=tag, values=(
                m.id_mitra, m.nama_instansi, m.paket,
                format_rupiah(m.nominal), m.status_bayar))
        if pilihan and self.tabel.exists(pilihan[0]):
            self.tabel.selection_set(pilihan[0])

        for kolom, judul, _l, _r in KOLOM_TABEL:
            panah = ""
            if kolom == self.kolom_urut:
                panah = "  ▼" if self.urut_menurun else "  ▲"
            self.tabel.heading(kolom, text=judul + panah)

        ringkas = self.layanan.ringkasan()
        self.nilai_kartu["total_mitra"].config(text=str(ringkas["total_mitra"]))
        for kunci in ("total_komitmen", "dana_masuk", "belum_masuk"):
            self.nilai_kartu[kunci].config(text=format_rupiah(ringkas[kunci]))

        total_tampil = total_nominal(*hasil)   # *args: total baris yang tampil
        self.lbl_status.config(
            text=f"Menampilkan {len(hasil)} dari {ringkas['total_mitra']} mitra"
                 f"   •   Total nominal yang tampil: {format_rupiah(total_tampil)}")

    # ---------------------------------------------------- pengurutan
    def _ganti_urut(self):
        if self._abaikan_trace:
            return
        pilihan = PILIHAN_URUT.get(self.var_urut.get())
        if pilihan:
            self.kolom_urut, self.urut_menurun = pilihan
            self.segarkan()

    def _urut_kolom(self, kolom):
        if kolom == self.kolom_urut:
            self.urut_menurun = not self.urut_menurun
        else:
            self.kolom_urut = kolom
            self.urut_menurun = kolom in ("nominal", "paket")

        label = next((k for k, v in PILIHAN_URUT.items()
                      if v == (self.kolom_urut, self.urut_menurun)), None)
        if label is None:
            arah = "↓" if self.urut_menurun else "↑"
            label = f"Kolom {kolom} {arah}"
        self._abaikan_trace = True      # cegah _ganti_urut menimpa pilihan klik
        self.var_urut.set(label)
        self._abaikan_trace = False
        self.segarkan()

    def _id_terpilih(self):
        pilihan = self.tabel.selection()
        if not pilihan:
            messagebox.showinfo("Pilih Data", "Pilih satu baris pada tabel dulu.",
                                parent=self.root)
            return None
        return pilihan[0]

    def _tambah(self):
        FormMitra(self.root, "Tambah Mitra", self.layanan.id_berikutnya(),
                  on_simpan=self._simpan_baru)

    def _simpan_baru(self, **data):
        self.layanan.tambah(**data)
        self.segarkan()

    def _ubah(self):
        id_mitra = self._id_terpilih()
        if id_mitra is None:
            return
        m = self.layanan.cari_id(id_mitra)

        def simpan(**data):
            data.pop("id_mitra", None)      # ID tidak boleh berubah
            self.layanan.ubah(id_mitra, **data)
            self.segarkan()

        FormMitra(self.root, "Ubah Data Mitra", m.id_mitra, on_simpan=simpan,
                  id_terkunci=True, data_awal={
                      "nama_instansi": m.nama_instansi, "paket": m.paket,
                      "nominal": m.nominal, "status_bayar": m.status_bayar})

    def _hapus(self):
        id_mitra = self._id_terpilih()
        if id_mitra is None:
            return
        m = self.layanan.cari_id(id_mitra)
        if not messagebox.askyesno(
                "Hapus Mitra", f"Hapus {m.nama_instansi} ({m.id_mitra})?",
                parent=self.root):
            return
        try:
            self.layanan.hapus(id_mitra)
        except (ValueError, OSError) as err:
            messagebox.showerror("Gagal Menghapus", str(err), parent=self.root)
            return
        self.segarkan()

    def _reset(self):
        self.var_cari.set("")
        self.var_paket.set("Semua")
        self.var_status.set("Semua")
        self.var_urut.set("Nominal Terbesar")
