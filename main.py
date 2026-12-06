import os
import tkinter as tk

from sponsorship.services import ManajemenMitra
from sponsorship.storage import PenyimpananCSV
from sponsorship.ui import AplikasiSponsorship

FOLDER = os.path.dirname(os.path.abspath(__file__))
FILE_DATA = os.path.join(FOLDER, "data", "mitra.csv")


def main():
    layanan = ManajemenMitra(PenyimpananCSV(FILE_DATA))
    root = tk.Tk()
    AplikasiSponsorship(root, layanan)
    root.mainloop()


if __name__ == "__main__":
    main()
