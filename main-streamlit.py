"""
main-streamlit.py
-----------------
Antarmuka web Streamlit & pemanggil sistem utama aplikasi Manager File
(Proyek Akhir Dasar-Dasar Pemrograman - Kelompok 18).

Cara menjalankan:
    streamlit run main-streamlit.py
"""

import pandas as pd
import streamlit as st

from logika import (
    STATUS_VALID,
    ItemFile,
    ManajerSusunanData,
    cek_input_kosong,
    cek_status_valid,
)

# ==============================================================================
# BAGIAN 3: AUFA DZAKY ZUHDI WICAKSONO (Pengembang Antarmuka dan Deploy)
# ==============================================================================


def _ambil_opsi_kategori(manajer):
    """Mengambil daftar kategori dari struktur_folder (fallback jika belum diisi)."""
    if hasattr(manajer, "struktur_folder") and isinstance(manajer.struktur_folder, dict):
        kategori = [k for k in manajer.struktur_folder.keys() if k != "Root"]
        if kategori:
            return kategori
    return ["Kuliah", "Organisasi", "Pribadi"]


def _ambil_opsi_status():
    """Mengambil daftar status dari STATUS_VALID (fallback jika belum diisi)."""
    if STATUS_VALID:
        return STATUS_VALID
    return ["Draft", "Proses", "Selesai", "Arsip"]


def render_form_tambah(manajer):
    """Menampilkan form input Streamlit untuk menambah item/file baru."""
    st.subheader("Tambah & Kelompokkan Item")

    opsi_kategori = _ambil_opsi_kategori(manajer)
    opsi_status = _ambil_opsi_status()

    with st.form("form_tambah_item", clear_on_submit=True):
        nama = st.text_input("Nama Item / File", placeholder="Contoh: Laporan_DDP.pdf")
        pilihan_kat = st.selectbox("Kategori / Folder", opsi_kategori + ["+ Kategori Baru"])
        kategori_baru = ""
        if pilihan_kat == "+ Kategori Baru":
            kategori_baru = st.text_input("Nama Kategori Baru", placeholder="Contoh: Tugas")

        col1, col2 = st.columns(2)
        with col1:
            status = st.selectbox("Status", opsi_status)
        with col2:
            ukuran_kb = st.number_input("Ukuran (KB)", min_value=0, step=1, value=0)

        keterangan = st.text_area("Keterangan (opsional)", placeholder="Catatan singkat tentang item ini")
        kirim = st.form_submit_button("Simpan Item")

    if kirim:
        kategori_final = kategori_baru if pilihan_kat == "+ Kategori Baru" else pilihan_kat

        if cek_input_kosong(nama) is True or cek_input_kosong(kategori_final) is True:
            st.error("Nama item dan kategori tidak boleh kosong.")
            return

        if cek_status_valid(status) is False:
            st.error(f"Status '{status}' tidak valid.")
            return

        hasil = manajer.tambah_item(
            nama=nama,
            kategori=kategori_final,
            status=status,
            ukuran_kb=int(ukuran_kb),
            keterangan=keterangan,
        )

        if isinstance(hasil, tuple) and len(hasil) == 2:
            berhasil, pesan = hasil
            if berhasil:
                st.success(pesan)
            else:
                st.error(pesan)
        else:
            st.info("Fungsi tambah_item() di logika.py belum mengembalikan hasil (masih tahap pengerjaan).")


def tampilkan_tabel_data(daftar_item):
    """Mengonversi daftar ItemFile ke pandas.DataFrame dan menampilkannya di Streamlit."""
    if not daftar_item:
        st.info("Belum ada data item untuk ditampilkan.")
        return

    baris = []
    for item in daftar_item:
        if isinstance(item, dict):
            baris.append(item)
        elif hasattr(item, "ke_dict"):
            data_dict = item.ke_dict()
            if isinstance(data_dict, dict):
                baris.append(data_dict)

    if not baris:
        st.info("Data item belum bisa ditampilkan (pastikan ItemFile.ke_dict() sudah mengembalikan dictionary).")
        return

    df = pd.DataFrame(baris)
    st.caption(f"Total item ditemukan: {len(df)}")
    st.dataframe(df, use_container_width=True, hide_index=True)


# ==============================================================================
# SISTEM UTAMA (PEMANGGIL APLIKASI)
# ==============================================================================


def main():
    st.set_page_config(page_title="Manager File - Kelompok 18", layout="wide")
    st.title("Manager File")
    st.caption("Manajemen susunan data berbasis Python & Streamlit — Kelompok 18 (TI-02)")

    if "manajer" not in st.session_state:
        st.session_state.manajer = ManajerSusunanData()
    manajer = st.session_state.manajer

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "1. Tambah Item",
            "2. Telusuri & Filter",
            "3. Penelusuran Berjenjang",
            "4. Perbarui, Hapus & Rekap",
        ]
    )

    # --- Tab 1: Tambah & Kelompokkan ---
    with tab1:
        render_form_tambah(manajer)
        st.divider()
        st.markdown("**Daftar Item Saat Ini:**")
        tampilkan_tabel_data(getattr(manajer, "daftar_item", []))

    # --- Tab 2: Telusuri & Filter ---
    with tab2:
        st.subheader("Telusuri & Filter Susunan Data")
        col_cari, col_kat = st.columns([2, 1])
        with col_cari:
            kata_kunci = st.text_input("Kata kunci pencarian", placeholder="Cari nama item atau keterangan...")
        with col_kat:
            opsi_kat = ["Semua"] + _ambil_opsi_kategori(manajer)
            kategori_dipilih = st.selectbox("Filter Kategori", opsi_kat)

        hasil_cari = manajer.cari_dan_filter(kata_kunci=kata_kunci, kategori=kategori_dipilih)
        if hasil_cari is None:
            st.info("Fungsi cari_dan_filter() di logika.py belum diisi.")
        else:
            tampilkan_tabel_data(hasil_cari)

    # --- Tab 3: Penelusuran Berjenjang / Sub-item (Rekursif) ---
    with tab3:
        st.subheader("Penelusuran Berjenjang (Rekursif)")
        semua_folder = (
            list(manajer.struktur_folder.keys())
            if getattr(manajer, "struktur_folder", None)
            else ["Root"] + _ambil_opsi_kategori(manajer)
        )
        folder_induk = st.selectbox("Pilih Folder Induk", semua_folder)

        hasil_folder = manajer.telusuri_folder_rekursif(folder_induk)
        if hasil_folder is None:
            st.info("Fungsi telusuri_folder_rekursif() di logika.py belum diisi.")
        else:
            st.write("**Cabang folder ditemukan:**", " → ".join(hasil_folder))
            item_terkait = [
                item
                for item in getattr(manajer, "daftar_item", [])
                if getattr(item, "kategori", None) in hasil_folder
            ]
            tampilkan_tabel_data(item_terkait)

    # --- Tab 4: Perbarui, Hapus & Rekap ---
    with tab4:
        st.subheader("Perbarui, Hapus & Rekap Data")
        # TODO (Aufa): lengkapi form edit & tombol hapus setelah perbarui_item() & hapus_item() siap,
        # atau sesuaikan tampilan rekap di bawah ini.

        rekap = manajer.rekap_per_kategori()
        st.markdown("**Rekap Jumlah per Kategori**")
        if isinstance(rekap, dict) and rekap:
            df_rekap = pd.DataFrame([{"Kategori": k, "Jumlah Item": v} for k, v in rekap.items()])
            st.dataframe(df_rekap, use_container_width=True, hide_index=True)
        elif rekap is None:
            st.info("Fungsi rekap_per_kategori() di logika.py belum diisi.")
        else:
            st.info("Belum ada data untuk direkap.")


if __name__ == "__main__":
    main()
