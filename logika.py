"""
logika.py
---------
Susunan fungsi & class untuk aplikasi Manager File
(Proyek Akhir Dasar-Dasar Pemrograman - Kelompok 18).

Pembagian bagian mengikuti peran di Bab III Proposal.
"""

# ==============================================================================
# BAGIAN 1: FATIH ABDULLAH AZZAM (Analis dan Perancang)
# ==============================================================================

STATUS_VALID = ["Draft", "Proses", "Selesai", "Arsip"]


def cek_status_valid(status):
    """Return True kalau status ada di STATUS_VALID, selain itu False."""
    if not isinstance(status, str):
        return False
    return status.strip() in STATUS_VALID


# ==============================================================================
# BAGIAN 2: RAYYIS ANSHAR ATSAL (Pengembang Logika)
# ==============================================================================


class ItemFile:
    """Representasi 1 item file/data."""

    def __init__(self, id_item, nama, kategori, status, ukuran_kb=0, keterangan=""):
        # simpan atribut item
        try:
            ukuran_angka = int(ukuran_kb)
        except ValueError:
            ukuran_angka = 0

        if ukuran_angka < 0:
            ukuran_angka = 0

        self.id_item = str(id_item).strip()
        self.nama = str(nama).strip()
        self.kategori = str(kategori).strip()
        self.status = str(status).strip()
        self.ukuran_kb = ukuran_angka
        self.keterangan = str(keterangan).strip()

    def ke_dict(self):
        # kembalikan data item dalam bentuk dictionary (untuk tabel pandas)
        return {
            "ID": self.id_item,
            "Nama Item": self.nama,
            "Kategori": self.kategori,
            "Status": self.status,
            "Ukuran (KB)": self.ukuran_kb,
            "Keterangan": self.keterangan,
        }


class ManajerSusunanData:
    """Pengelola kumpulan ItemFile dan struktur folder."""

    def __init__(self):
        # siapkan list/dictionary penyimpanan data dan struktur folder
        self.daftar_item = []
        self.struktur_folder = {
            "Root": ["Kuliah", "Organisasi", "Pribadi"],
            "Kuliah": ["DDP"],
            "Organisasi": ["Notulen"],
            "Pribadi": [],
        }
        self._counter_id = 1
        
    def _buat_id_baru(self):
        """Menghasilkan ID unik berurutan seperti ITM-001."""
        id_baru = f"ITM-{self._counter_id:03d}"
        self._counter_id += 1
        return id_baru

    def _pastikan_folder_ada(self, kategori, folder_induk="Root"):
        """Mencatat folder baru di dalam folder induknya."""
        if kategori in self.struktur_folder:
            return
        sudah_punya_induk = any(kategori in isi for isi in self.struktur_folder.values())
        self.struktur_folder[kategori] = []
        if not sudah_punya_induk:
            self.struktur_folder.setdefault(folder_induk, []).append(kategori)

    # Fitur 1: Tambah & Kelompokkan Item/Folder
    def tambah_item(self, nama, kategori, status, ukuran_kb=0, keterangan="", folder_induk="Root"):
        # validasi lalu tambahkan ItemFile ke daftar_item
        if cek_input_kosong(nama) or cek_input_kosong(kategori):
            return False, "Nama item dan kategori tidak boleh kosong."
        elif not cek_status_valid(status):
            return False, f"Status '{status}' tidak valid."

        try:
            ukuran_angka = int(ukuran_kb)
        except ValueError:
            return False, "Ukuran (KB) harus berupa angka bulat."

        if ukuran_angka < 0:
            return False, "Ukuran (KB) tidak boleh bernilai negatif."

        nama_bersih = str(nama).strip()
        kategori_bersih = str(kategori).strip()
        status_bersih = str(status).strip()
        keterangan_bersih = str(keterangan).strip()

        id_baru = self._buat_id_baru()
        item_baru = ItemFile(
            id_item=id_baru,
            nama=nama_bersih,
            kategori=kategori_bersih,
            status=status_bersih,
            ukuran_kb=ukuran_angka,
            keterangan=keterangan_bersih,
        )

        self.daftar_item.append(item_baru)
        self._pastikan_folder_ada(kategori_bersih, folder_induk)
        return True, f"Item '{item_baru.nama}' ({item_baru.id_item}) berhasil ditambahkan."

    # Fitur 2: Telusuri & Filter Susunan Data
    def cari_dan_filter(self, kata_kunci="", kategori="Semua"):
        # cari/filter item berdasarkan kata_kunci dan kategori
        kata_bersih = str(kata_kunci).strip().lower() if kata_kunci is not None else ""
        kategori_bersih = str(kategori).strip() if kategori is not None else "Semua"

        hasil = []
        for item in self.daftar_item:
            if kategori_bersih == "" or kategori_bersih.lower() == "semua":
                cocok_kategori = True
            elif item.kategori.lower() == kategori_bersih.lower():
                cocok_kategori = True
            else:
                cocok_kategori = False

            if kata_bersih == "":
                cocok_kata = True
            elif (
                kata_bersih in item.nama.lower()
                or kata_bersih in item.keterangan.lower()
                or kata_bersih in item.id_item.lower()
            ):
                cocok_kata = True
            else:
                cocok_kata = False

            if cocok_kategori and cocok_kata:
                hasil.append(item)

        return hasil

    # Fitur 3: Penelusuran Berjenjang / Sub-item (Rekursif)
    def telusuri_folder_rekursif(self, folder_induk):
        # telusuri sub-folder secara rekursif (base case + langkah rekursif)
        if cek_input_kosong(folder_induk):
            return []

        folder_awal = str(folder_induk).strip()
        sub_folder_list = self.struktur_folder.get(folder_awal, [])

        # Base case: jika folder tidak memiliki sub-folder
        if not sub_folder_list:
            return [folder_awal]

        # Langkah rekursif: telusuri tiap sub-folder lalu gabungkan hasilnya
        hasil_folder = [folder_awal]
        for sub in sub_folder_list:
            hasil_folder.extend(self.telusuri_folder_rekursif(sub))

        return hasil_folder

    # Fitur 4: Perbarui, Hapus & Rekap Data
    def perbarui_item(self, id_item, nama_baru, kategori_baru, status_baru, ukuran_baru, keterangan_baru):
        # cari berdasarkan id_item lalu perbarui datanya
        target_id = str(id_item).strip()

        if cek_input_kosong(target_id):
            return False, "ID item tidak boleh kosong."
        elif cek_input_kosong(nama_baru) or cek_input_kosong(kategori_baru):
            return False, "Nama item dan kategori baru tidak boleh kosong."
        elif not cek_status_valid(status_baru):
            return False, f"Status '{status_baru}' tidak valid."

        try:
            ukuran_angka = int(ukuran_baru)
        except ValueError:
            return False, "Ukuran baru harus berupa angka bulat."

        if ukuran_angka < 0:
            return False, "Ukuran baru tidak boleh bernilai negatif."

        for item in self.daftar_item:
            if item.id_item == target_id:
                kategori_bersih = str(kategori_baru).strip()
                item.nama = str(nama_baru).strip()
                item.kategori = kategori_bersih
                item.status = str(status_baru).strip()
                item.ukuran_kb = ukuran_angka
                item.keterangan = str(keterangan_baru).strip()
                self._pastikan_folder_ada(kategori_bersih)
                return True, f"Item '{item.id_item}' berhasil diperbarui."

        return False, f"Item dengan ID '{target_id}' tidak ditemukan."

    def hapus_item(self, id_item):
        # cari berdasarkan id_item lalu hapus dari daftar_item
        target_id = str(id_item).strip()

        for indeks, item in enumerate(self.daftar_item):
            if item.id_item == target_id:
                item_terhapus = self.daftar_item.pop(indeks)
                return True, f"Item '{item_terhapus.nama}' ({item_terhapus.id_item}) berhasil dihapus."

        return False, f"Item dengan ID '{target_id}' tidak ditemukan."

    def rekap_per_kategori(self):
        # hitung jumlah item per kategori (return dict)
        rekap = {}
        for item in self.daftar_item:
            kat = item.kategori
            rekap[kat] = rekap.get(kat, 0) + 1
        return rekap


# ==============================================================================
# BAGIAN 4: ISRA AGUSTINA (Penguji dan Dokumentasi)
# ==============================================================================


def cek_input_kosong(teks):
    """Mengembalikan True jika input kosong atau hanya spasi."""
    return teks is None or str(teks).strip() == ""


def jalankan_uji_kasus():
    """Menguji input normal, kosong, dan tidak valid. Mengembalikan jumlah yang gagal."""
    manajer = ManajerSusunanData()

    # (nama uji, hasil nyata, hasil yang diharapkan)
    daftar_uji = [
        ("Teks berisi spasi dianggap kosong", cek_input_kosong("   "), True),
        ("Teks normal tidak kosong", cek_input_kosong("Isra"), False),
        ("Status valid", cek_status_valid("Draft"), True),
        ("Status tidak valid", cek_status_valid("Batal"), False),
        ("Tambah item normal", manajer.tambah_item("Tugas", "Kuliah", "Draft", 10)[0], True),
        ("Tambah dengan ukuran 0", manajer.tambah_item("Kosong", "Kuliah", "Draft", 0)[0], True),
        ("Tambah nama kosong", manajer.tambah_item("", "Kuliah", "Draft")[0], False),
        ("Tambah folder kosong", manajer.tambah_item("Tugas", " ", "Draft")[0], False),
        ("Tambah status salah", manajer.tambah_item("Tugas", "Kuliah", "Batal")[0], False),
        ("Tambah ukuran negatif", manajer.tambah_item("Tugas", "Kuliah", "Draft", -1)[0], False),
        ("Tambah ukuran huruf", manajer.tambah_item("Tugas", "Kuliah", "Draft", "abc")[0], False),
        ("Ubah ID yang tidak ada", manajer.perbarui_item("ITM-999", "A", "B", "Draft", 1, "")[0], False),
        ("Hapus ID yang tidak ada", manajer.hapus_item("ITM-999")[0], False),
        ("Hapus ID yang ada", manajer.hapus_item("ITM-001")[0], True),
    ]

    gagal = 0
    for nama_uji, nyata, harapan in daftar_uji:
        if nyata == harapan:
            print("LULUS", nama_uji)
        else:
            print("GAGAL", nama_uji)
            gagal += 1
    print(f"{len(daftar_uji) - gagal} dari {len(daftar_uji)} uji lulus")
    return gagal


if __name__ == "__main__":
    jalankan_uji_kasus()
