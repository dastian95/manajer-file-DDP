"""
main-streamlit.py - Antarmuka Streamlit Manager File (Kelompok 18)
Jalankan: streamlit run main-streamlit.py
"""

import pandas as pd
import streamlit as st
from logika import (
    STATUS_VALID,
    ManajerSusunanData,
    cek_input_kosong,
    cek_status_valid,
)

# ==============================================================================
# BAGIAN 3: AUFA DZAKY ZUHDI WICAKSONO (Pengembang Antarmuka dan Deploy)
# ==============================================================================

# Data contoh: (nama, kategori, status, ukuran KB, keterangan)
DATA_CONTOH = [
    ("Proposal Proyek DDP", "DDP", "Selesai", 420, "Dikumpulkan ke dosen"),
    ("Laporan Akhir DDP", "DDP", "Proses", 310, "Menunggu hasil pengujian"),
    ("Kode logika.py", "DDP", "Selesai", 12, "Fungsi dan class"),
    ("Video Demo Aplikasi", "DDP", "Draft", 8500, "Belum direkam"),
    ("Jadwal Kuliah TI-02", "Kuliah", "Selesai", 85, "Semester 1"),
    ("Ringkasan Materi Rekursif", "Kuliah", "Draft", 40, "Untuk belajar UAS"),
    ("Notulen Rapat Perdana", "Notulen", "Arsip", 55, "Pembagian tugas"),
    ("Notulen Evaluasi", "Notulen", "Proses", 48, "Belum ditandatangani"),
    ("Daftar Anggota", "Organisasi", "Selesai", 23, "Data pengurus"),
    ("Anggaran Kegiatan", "Organisasi", "Draft", 67, "Menunggu persetujuan"),
    ("Scan Kartu Mahasiswa", "Pribadi", "Arsip", 900, "Salinan cadangan"),
    ("Catatan Harian", "Pribadi", "Proses", 15, "Catatan singkat"),
    ("Slide Presentasi DDP", "DDP", "Draft", 2400, "Untuk presentasi kelompok"),
    ("Tugas Pseudocode", "Kuliah", "Selesai", 34, "Latihan percabangan"),
    ("Modul Praktikum Python", "Kuliah", "Arsip", 1200, "Dari dosen"),
    ("Kartu Rencana Studi", "Kuliah", "Selesai", 150, "Sudah disetujui"),
    ("Notulen Bagi Tugas", "Notulen", "Selesai", 39, "Lima anggota"),
    ("Notulen Persiapan Demo", "Notulen", "Draft", 27, "Jadwal latihan"),
    ("Notulen Revisi Proposal", "Notulen", "Arsip", 44, "Catatan perbaikan"),
    ("Jadwal Rapat Bulanan", "Organisasi", "Proses", 31, "Menunggu konfirmasi"),
    ("Surat Undangan Kegiatan", "Organisasi", "Selesai", 95, "Sudah dikirim"),
    ("Laporan Kas", "Organisasi", "Proses", 76, "Rekap bulan ini"),
    ("Pas Foto", "Pribadi", "Selesai", 640, "Latar biru"),
    ("Daftar Target Semester", "Pribadi", "Draft", 18, "Rencana belajar"),
    ("Sertifikat Seminar", "Pribadi", "Arsip", 780, "Seminar teknologi"),
]


def isi_data_contoh(manajer):
    for nama, kategori, status, ukuran, keterangan in DATA_CONTOH:
        manajer.tambah_item(nama, kategori, status, ukuran, keterangan)


def render_form_tambah(manajer):
    st.subheader("Tambah & Kelompokkan Item")

    if "pesan_tambah" in st.session_state:
        st.success(st.session_state.pop("pesan_tambah"))

    semua_folder = list(dict.fromkeys(manajer.telusuri_folder_rekursif("Root")))

    with st.form("form_tambah", clear_on_submit=True):
        nama = st.text_input("Nama Item / File")
        folder_lama = st.selectbox("Pilih folder yang sudah ada", semua_folder[1:])
        folder_baru = st.text_input("Atau buat folder baru (kosongkan jika tidak perlu)")
        folder_induk = st.selectbox("Folder baru diletakkan di dalam", semua_folder)
        status = st.selectbox("Status", STATUS_VALID)
        ukuran = st.number_input("Ukuran (KB)", min_value=0, step=1)
        keterangan = st.text_input("Keterangan (opsional)")
        kirim = st.form_submit_button("Simpan")

    if kirim:
        kategori = folder_lama
        if not cek_input_kosong(folder_baru):
            kategori = folder_baru.strip()
            # Nama yang sama (beda huruf besar/kecil) dianggap folder yang sudah ada
            for folder in semua_folder:
                if folder.lower() == kategori.lower():
                    kategori = folder

        if cek_input_kosong(nama) or cek_input_kosong(kategori):
            st.error("Nama dan folder tidak boleh kosong.")
        elif not cek_status_valid(status):
            st.error("Status tidak valid.")
        else:
            berhasil, pesan = manajer.tambah_item(
                nama, kategori, status, int(ukuran), keterangan, folder_induk
            )
            if berhasil:
                st.session_state.pesan_tambah = pesan
                st.rerun()  # supaya folder baru langsung muncul di pilihan
            else:
                st.error(pesan)


def tampilkan_tabel_data(daftar_item):
    if not daftar_item:
        st.info("Belum ada data untuk ditampilkan.")
        return

    df = pd.DataFrame([item.ke_dict() for item in daftar_item])
    st.write(f"Jumlah item: {len(df)}")
    st.table(df.set_index("ID"))


def muat_ulang(hasil):
    """Simpan pesan lalu muat ulang, supaya semua tabel menampilkan data terbaru."""
    st.session_state.pesan = hasil
    st.rerun()


def render_ubah_hapus(manajer):
    st.subheader("Ubah & Hapus Item")

    if "pesan" in st.session_state:
        berhasil, pesan = st.session_state.pop("pesan")
        if berhasil:
            st.success(pesan)
        else:
            st.error(pesan)

    if not manajer.daftar_item:
        st.info("Belum ada data untuk diubah.")
        return

    pilihan = {item.id_item: item for item in manajer.daftar_item}
    id_item = st.selectbox(
        "Pilih item", list(pilihan), format_func=lambda i: f"{i} - {pilihan[i].nama}"
    )
    item = pilihan[id_item]

    with st.form(f"form_ubah_{id_item}"):
        nama = st.text_input("Nama Item / File", value=item.nama)
        kategori = st.text_input("Kategori / Folder", value=item.kategori)
        status = st.selectbox("Status", STATUS_VALID, index=STATUS_VALID.index(item.status))
        ukuran = st.number_input("Ukuran (KB)", min_value=0, step=1, value=item.ukuran_kb)
        keterangan = st.text_input("Keterangan", value=item.keterangan)
        simpan = st.form_submit_button("Simpan Perubahan")

    if simpan:
        muat_ulang(manajer.perbarui_item(id_item, nama, kategori, status, int(ukuran), keterangan))

    yakin = st.checkbox("Saya yakin ingin menghapus item ini", key=f"yakin_{id_item}")
    if st.button("Hapus Item", disabled=not yakin):
        muat_ulang(manajer.hapus_item(id_item))


# ==============================================================================
# SISTEM UTAMA (PEMANGGIL APLIKASI)
# ==============================================================================


def main():
    st.title("Manager File")
    if "manajer" not in st.session_state:
        st.session_state.manajer = ManajerSusunanData()
        isi_data_contoh(st.session_state.manajer)
    manajer = st.session_state.manajer

    tab1, tab2, tab3, tab4 = st.tabs(
        ["1. Tambah", "2. Cari & Filter", "3. Sub-item (Rekursif)", "4. Ubah, Hapus & Rekap"]
    )

    with tab1:
        render_form_tambah(manajer)
        tampilkan_tabel_data(manajer.daftar_item)

    with tab2:
        kata_kunci = st.text_input("Cari nama / keterangan")
        daftar_kategori = sorted({item.kategori for item in manajer.daftar_item})
        kategori = st.selectbox("Filter kategori", ["Semua"] + daftar_kategori)
        tampilkan_tabel_data(manajer.cari_dan_filter(kata_kunci, kategori))

    with tab3:
        folder = st.text_input("Nama folder induk", value="Root")
        cabang = manajer.telusuri_folder_rekursif(folder)
        cabang = list(dict.fromkeys(cabang))  # buang nama folder yang muncul dua kali
        if cabang:
            st.write("Cabang folder:", " → ".join(cabang))
            tampilkan_tabel_data([i for i in manajer.daftar_item if i.kategori in cabang])

    with tab4:
        render_ubah_hapus(manajer)
        st.subheader("Rekap per Kategori")
        rekap = manajer.rekap_per_kategori()
        if rekap:
            tabel = pd.DataFrame(list(rekap.items()), columns=["Kategori", "Jumlah"])
            st.table(tabel.set_index("Kategori"))
        else:
            st.info("Belum ada data rekap.")


if __name__ == "__main__":
    main()
