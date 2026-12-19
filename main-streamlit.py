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


def render_form_tambah(manajer):
    st.subheader("Tambah & Kelompokkan Item")
    opsi_status = STATUS_VALID or ["Draft", "Proses", "Selesai", "Arsip"]

    with st.form("form_tambah", clear_on_submit=True):
        nama = st.text_input("Nama Item / File")
        kategori = st.text_input("Kategori / Folder", placeholder="Contoh: DDP / Notulen")
        status = st.selectbox("Status", opsi_status)
        ukuran = st.number_input("Ukuran (KB)", min_value=0, step=1)
        keterangan = st.text_input("Keterangan (opsional)")
        kirim = st.form_submit_button("Simpan")

    if kirim:
        if cek_input_kosong(nama) or cek_input_kosong(kategori):
            st.error("Nama dan kategori tidak boleh kosong.")
        elif cek_status_valid(status) is False:
            st.error("Status tidak valid.")
        else:
            hasil = manajer.tambah_item(nama, kategori, status, int(ukuran), keterangan)
            if hasil:
                berhasil, pesan = hasil
                st.success(pesan) if berhasil else st.error(pesan)


def tampilkan_tabel_data(daftar_item):
    if not daftar_item:
        st.info("Belum ada data untuk ditampilkan.")
        return

    df = pd.DataFrame([item.ke_dict() for item in daftar_item])
    st.caption(f"Jumlah item: {len(df)}")
    st.dataframe(df, use_container_width=True, hide_index=True)


# ==============================================================================
# SISTEM UTAMA (PEMANGGIL APLIKASI)
# ==============================================================================


def main():
    st.title("Manager File")
    if "manajer" not in st.session_state:
        st.session_state.manajer = ManajerSusunanData()
    manajer = st.session_state.manajer

    tab1, tab2, tab3, tab4 = st.tabs(
        ["1. Tambah", "2. Cari & Filter", "3. Sub-item (Rekursif)", "4. Ubah, Hapus & Rekap"]
    )

    with tab1:
        render_form_tambah(manajer)
        tampilkan_tabel_data(manajer.daftar_item)

    with tab2:
        kata_kunci = st.text_input("Cari nama / keterangan")
        kategori = st.text_input("Filter kategori", value="Semua")
        hasil = manajer.cari_dan_filter(kata_kunci, kategori)
        tampilkan_tabel_data(hasil)

    with tab3:
        folder = st.text_input("Nama folder induk", value="Root")
        cabang = manajer.telusuri_folder_rekursif(folder)
        if cabang:
            st.write("Cabang folder:", " → ".join(cabang))
            tampilkan_tabel_data([i for i in manajer.daftar_item if i.kategori in cabang])

    with tab4:
        # TODO (Aufa): tambah form ubah & tombol hapus setelah logika.py siap
        rekap = manajer.rekap_per_kategori()
        if rekap:
            st.table(pd.DataFrame(list(rekap.items()), columns=["Kategori", "Jumlah"]))
        else:
            st.info("Belum ada data rekap.")


if __name__ == "__main__":
    main()
