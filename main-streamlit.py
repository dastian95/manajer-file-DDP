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
]


def isi_data_contoh(manajer):
    for nama, kategori, status, ukuran, keterangan in DATA_CONTOH:
        manajer.tambah_item(nama, kategori, status, ukuran, keterangan)


def render_form_tambah(manajer):
    st.header("Tambah Item")

    with st.form("form_tambah", clear_on_submit=True):
        nama = st.text_input("Nama Item / File")
        kategori = st.text_input("Kategori / Folder", placeholder="Contoh: DDP")
        status = st.selectbox("Status", STATUS_VALID)
        ukuran = st.number_input("Ukuran (KB)", min_value=0, step=1)
        keterangan = st.text_input("Keterangan (opsional)")
        kirim = st.form_submit_button("Simpan")

    if kirim:
        if cek_input_kosong(nama) or cek_input_kosong(kategori):
            st.error("Nama dan kategori tidak boleh kosong.")
        elif not cek_status_valid(status):
            st.error("Status tidak valid.")
        else:
            berhasil, pesan = manajer.tambah_item(nama, kategori, status, int(ukuran), keterangan)
            st.success(pesan) if berhasil else st.error(pesan)


def tampilkan_tabel_data(daftar_item):
    """Tabel yang bisa diedit. Mengembalikan (data_awal, data_setelah_diedit)."""
    awal = pd.DataFrame([item.ke_dict() for item in daftar_item])
    awal["Hapus"] = False

    # Kunci berubah setiap isi tabel berubah, supaya editan lama tidak terbawa
    kunci = f"tabel_{st.session_state.get('versi', 0)}_{[i.id_item for i in daftar_item]}"
    baru = st.data_editor(
        awal,
        key=kunci,
        hide_index=True,
        use_container_width=True,
        disabled=["ID"],
        column_config={
            "Nama Item": st.column_config.TextColumn(required=True),
            "Kategori": st.column_config.TextColumn(required=True),
            "Status": st.column_config.SelectboxColumn(options=STATUS_VALID, required=True),
            "Ukuran (KB)": st.column_config.NumberColumn(min_value=0, step=1, required=True),
            "Hapus": st.column_config.CheckboxColumn(help="Centang lalu klik tombol hapus"),
        },
    )
    return awal, baru


def muat_ulang(pesan):
    """Simpan pesan, buat tabel baru, lalu muat ulang halaman."""
    st.session_state.pesan = pesan
    st.session_state.versi = st.session_state.get("versi", 0) + 1
    st.rerun()


def simpan_perubahan(manajer, awal, baru):
    hasil = []
    for lama, ubah in zip(awal.to_dict("records"), baru.to_dict("records")):
        kolom = ["Nama Item", "Kategori", "Status", "Ukuran (KB)", "Keterangan"]
        if any(lama[k] != ubah[k] for k in kolom):
            hasil.append(
                manajer.perbarui_item(
                    lama["ID"],
                    ubah["Nama Item"],
                    ubah["Kategori"],
                    ubah["Status"],
                    ubah["Ukuran (KB)"],
                    ubah["Keterangan"] or "",
                )
            )
    if hasil:
        muat_ulang(hasil)


def render_daftar_item(manajer):
    st.header("Daftar Item")

    # Pesan dari perubahan sebelumnya
    for berhasil, pesan in st.session_state.pop("pesan", []):
        st.success(pesan) if berhasil else st.error(pesan)

    kiri, kanan = st.columns(2)
    kata_kunci = kiri.text_input("Cari nama / keterangan")
    daftar_kategori = sorted({item.kategori for item in manajer.daftar_item})
    kategori = kanan.selectbox("Filter kategori", ["Semua"] + daftar_kategori)

    hasil = manajer.cari_dan_filter(kata_kunci, kategori)
    st.write(f"Jumlah item: **{len(hasil)}**")
    if not hasil:
        st.info("Belum ada data untuk ditampilkan.")
        return

    st.info(
        "Klik dua kali pada sel untuk mengubah data. "
        "Klik judul kolom untuk mengurutkan.",
        icon="✍️",
    )
    awal, baru = tampilkan_tabel_data(hasil)
    simpan_perubahan(manajer, awal, baru)

    dipilih = [baris["ID"] for baris in baru.to_dict("records") if baris["Hapus"]]
    if st.button(f"Hapus item yang dicentang ({len(dipilih)})", disabled=not dipilih):
        muat_ulang([manajer.hapus_item(id_item) for id_item in dipilih])


def render_struktur_folder(manajer):
    st.header("Struktur Folder")
    folder = st.selectbox("Folder induk", list(manajer.struktur_folder))
    cabang = manajer.telusuri_folder_rekursif(folder)
    cabang = list(dict.fromkeys(cabang))  # buang nama folder yang muncul dua kali
    st.write("Cabang folder:", " → ".join(cabang))
    jumlah = sum(1 for item in manajer.daftar_item if item.kategori in cabang)
    st.write(f"Jumlah item di cabang ini: **{jumlah}**")


def render_statistik(manajer):
    st.header("Statistik")
    rekap = manajer.rekap_per_kategori()
    if not rekap:
        st.info("Belum ada data rekap.")
        return

    satu, dua, tiga = st.columns(3)
    satu.metric("Total item", len(manajer.daftar_item))
    dua.metric("Jumlah kategori", len(rekap))
    tiga.metric("Total ukuran (KB)", sum(item.ukuran_kb for item in manajer.daftar_item))

    st.subheader("Jumlah item per kategori")
    st.bar_chart(pd.DataFrame({"Jumlah": rekap}))


# ==============================================================================
# SISTEM UTAMA (PEMANGGIL APLIKASI)
# ==============================================================================


def main():
    st.title("🗂️ Manager File")
    st.write("Tambah, cari, ubah, hapus, dan rekap susunan data dalam satu halaman.")

    if "manajer" not in st.session_state:
        st.session_state.manajer = ManajerSusunanData()
        isi_data_contoh(st.session_state.manajer)
    manajer = st.session_state.manajer

    render_form_tambah(manajer)
    render_daftar_item(manajer)
    render_struktur_folder(manajer)
    render_statistik(manajer)


if __name__ == "__main__":
    main()
