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


def anak_folder(manajer, folder):
    """Daftar sub-folder langsung, tanpa nama ganda."""
    anak = list(dict.fromkeys(manajer.struktur_folder.get(folder, [])))
    if folder == "Root":
        # Folder yang sudah berada di dalam folder lain tidak ditampilkan lagi di Root
        di_dalam = {
            sub
            for induk, isi in manajer.struktur_folder.items()
            if induk != "Root"
            for sub in isi
        }
        anak = [nama for nama in anak if nama not in di_dalam]
    return anak


def jalur_folder(manajer, folder):
    """Jalur dari Root sampai folder, dicari secara rekursif."""
    if folder == "Root":
        return ["Root"]
    for induk in manajer.struktur_folder:
        if folder in anak_folder(manajer, induk):
            return jalur_folder(manajer, induk) + [folder]
    return ["Root", folder]


def muat_ulang(pesan):
    """Simpan pesan, buat tabel baru, lalu muat ulang halaman."""
    st.session_state.pesan = pesan
    st.session_state.versi = st.session_state.get("versi", 0) + 1
    st.rerun()


def render_tabel_folder(manajer, folder):
    """Tabel sub-folder. Klik satu baris untuk membuka foldernya."""
    daftar = anak_folder(manajer, folder)
    if not daftar:
        return

    baris = []
    for nama in daftar:
        cabang = manajer.telusuri_folder_rekursif(nama)
        jumlah = sum(1 for item in manajer.daftar_item if item.kategori in cabang)
        baris.append({"Folder": "\U0001F4C1 " + nama, "Jumlah file": jumlah})

    st.subheader("Folder")
    st.caption("Klik kotak di kiri baris untuk membuka folder.")
    pilihan = st.dataframe(
        pd.DataFrame(baris),
        key=f"folder_{folder}_{st.session_state.get('versi', 0)}",
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row",
    )
    if pilihan.selection.rows:
        st.session_state.folder = daftar[pilihan.selection.rows[0]]
        st.rerun()


def tampilkan_tabel_data(daftar_item):
    """Tabel file yang bisa diedit. Mengembalikan (data_awal, data_setelah_diedit)."""
    awal = pd.DataFrame([item.ke_dict() for item in daftar_item])
    awal["Hapus"] = False

    # Kunci berubah setiap isi tabel berubah, supaya editan lama tidak terbawa
    kunci = f"tabel_{st.session_state.get('versi', 0)}_{[i.id_item for i in daftar_item]}"
    baru = st.data_editor(
        awal,
        key=kunci,
        hide_index=True,
        disabled=["ID"],
        column_config={
            "Nama Item": st.column_config.TextColumn(required=True),
            "Kategori": st.column_config.TextColumn("Folder", required=True),
            "Status": st.column_config.SelectboxColumn(options=STATUS_VALID, required=True),
            "Ukuran (KB)": st.column_config.NumberColumn(min_value=0, step=1, required=True),
            "Hapus": st.column_config.CheckboxColumn(help="Centang lalu klik tombol hapus"),
        },
    )
    return awal, baru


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


def render_penjelajah(manajer):
    """Tampilan seperti File Explorer: lokasi, pencarian, folder, lalu file."""
    folder = st.session_state.get("folder", "Root")

    # Pesan dari perubahan sebelumnya
    for berhasil, pesan in st.session_state.pop("pesan", []):
        st.success(pesan) if berhasil else st.error(pesan)

    jalur = jalur_folder(manajer, folder)
    st.header(" / ".join(jalur))
    if folder != "Root" and st.button("\u2b05 Kembali"):
        st.session_state.folder = jalur[-2]
        st.rerun()

    kata_kunci = st.text_input("Cari di folder ini dan sub-foldernya")
    if kata_kunci.strip():
        cabang = manajer.telusuri_folder_rekursif(folder)
        hasil = manajer.cari_dan_filter(kata_kunci, "Semua")
        if folder != "Root":
            hasil = [item for item in hasil if item.kategori in cabang]
        st.subheader("Hasil pencarian")
    else:
        render_tabel_folder(manajer, folder)
        hasil = manajer.cari_dan_filter("", folder)
        st.subheader("File")

    st.write(f"Jumlah file: **{len(hasil)}**")
    if not hasil:
        st.info("Tidak ada file di sini.")
        return

    st.caption("Klik dua kali pada sel untuk mengubah data. Klik judul kolom untuk mengurutkan.")
    awal, baru = tampilkan_tabel_data(hasil)
    simpan_perubahan(manajer, awal, baru)

    dipilih = [baris["ID"] for baris in baru.to_dict("records") if baris["Hapus"]]
    if st.button(f"Hapus file yang dicentang ({len(dipilih)})", disabled=not dipilih):
        muat_ulang([manajer.hapus_item(id_item) for id_item in dipilih])


def render_form_tambah(manajer):
    st.subheader("Tambah & Kelompokkan Item")

    with st.form("form_tambah", clear_on_submit=True):
        nama = st.text_input("Nama Item / File")
        kategori = st.text_input("Kategori / Folder", placeholder="Contoh: DDP / Notulen")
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
        st.success(pesan) if berhasil else st.error(pesan)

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
        kategori = st.text_input("Filter kategori", value="Semua")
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
