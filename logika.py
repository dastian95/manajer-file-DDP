"""
logika.py
---------
Template susunan fungsi & class untuk aplikasi Manager File
(Proyek Akhir Dasar-Dasar Pemrograman - Kelompok 18).

Silakan isi masing-masing bagian sesuai pembagian peran di Bab III Proposal.
"""

# ==============================================================================
# BAGIAN 1: FATIH ABDULLAH AZZAM (Analis dan Perancang)
# ==============================================================================

STATUS_VALID = []  # TODO: isi daftar status yang diizinkan (mis. Draft, Proses, Selesai)


def cek_status_valid(status):
    """TODO: periksa apakah status termasuk dalam STATUS_VALID (return True/False)."""
    pass


# ==============================================================================
# BAGIAN 2: RAYYIS ANSHAR ATSAL (Pengembang Logika)
# ==============================================================================


class ItemFile:
    """TODO: representasi 1 item file/data."""

    def __init__(self, id_item, nama, kategori, status, ukuran_kb=0, keterangan=""):
        # TODO: simpan atribut item
        pass

    def ke_dict(self):
        # TODO: kembalikan data item dalam bentuk dictionary (untuk tabel pandas)
        pass


class ManajerSusunanData:
    """TODO: pengelola kumpulan ItemFile dan struktur folder."""

    def __init__(self):
        # TODO: siapkan list/dictionary penyimpanan data dan struktur folder
        self.daftar_item = []
        self.struktur_folder = {}

    # Fitur 1: Tambah & Kelompokkan Item/Folder
    def tambah_item(self, nama, kategori, status, ukuran_kb=0, keterangan=""):
        # TODO: validasi lalu tambahkan ItemFile ke daftar_item
        pass

    # Fitur 2: Telusuri & Filter Susunan Data
    def cari_dan_filter(self, kata_kunci="", kategori="Semua"):
        # TODO: cari/filter item berdasarkan kata_kunci dan kategori
        pass

    # Fitur 3: Penelusuran Berjenjang / Sub-item (Rekursif)
    def telusuri_folder_rekursif(self, folder_induk):
        # TODO: telusuri sub-folder secara rekursif (base case + langkah rekursif)
        pass

    # Fitur 4: Perbarui, Hapus & Rekap Data
    def perbarui_item(self, id_item, nama_baru, kategori_baru, status_baru, ukuran_baru, keterangan_baru):
        # TODO: cari berdasarkan id_item lalu perbarui datanya
        pass

    def hapus_item(self, id_item):
        # TODO: cari berdasarkan id_item lalu hapus dari daftar_item
        pass

    def rekap_per_kategori(self):
        # TODO: hitung jumlah item per kategori (return dict)
        pass


# ==============================================================================
# BAGIAN 4: ISRA AGUSTINA (Penguji dan Dokumentasi)
# ==============================================================================


def cek_input_kosong(teks):
    """TODO: kembalikan True jika input kosong atau hanya spasi."""
    pass


def jalankan_uji_kasus():
    """TODO: tulis skenario pengujian (input normal & edge case) di sini."""
    pass


if __name__ == "__main__":
    jalankan_uji_kasus()
