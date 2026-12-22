# Manager File — Proyek Akhir DDP (Kelompok 18)

Aplikasi manajemen susunan data/file berbasis **Python**, **Streamlit**, dan **pandas** untuk mata kuliah Dasar-Dasar Pemrograman (TI-02).

**Aplikasi:** https://manajerfile-ddp-k18.streamlit.app

---

## 1. Struktur File Proyek

| File | Fungsi |
| --- | --- |
| `logika.py` | Tempat validasi data, `class` inti, logika pencarian/rekursif/CRUD, dan pengujian. |
| `main-streamlit.py` | Tempat antarmuka web Streamlit (`render_form_tambah`, `tampilkan_tabel_data`) dan pemanggil sistem utama (`main`). |
| `app.py` | Titik masuk: menjalankan `main-streamlit.py`. |
| `requirements.txt` | Daftar pustaka Python (`streamlit`, `pandas`) yang dibutuhkan saat dijalankan atau di-deploy. |

---

## 2. Panduan Tiap Bagian & Hal yang Perlu Dipelajari

Setiap anggota cukup mengedit di **blok komentar bagiannya masing-masing** yang bertanda `# TODO`. Jangan mengubah nama fungsi/class dan parameternya agar tetap nyambung dengan bagian lain.

---

### Bagian 1 — Fatih Abdullah Azzam (Analis & Perancang)
- **Lokasi:** `logika.py` → `STATUS_VALID` dan `cek_status_valid(status)`
- **Target hasil:**
  - `STATUS_VALID` berisi daftar status yang diperbolehkan, misalnya `["Draft", "Proses", "Selesai", "Arsip"]`.
  - `cek_status_valid(status)` mengembalikan `True` jika `status` ada di `STATUS_VALID`, dan `False` jika tidak.
- **Konsep & kata kunci Python yang perlu dicari:**
  - `list` untuk menyimpan daftar status
  - `isinstance(data, str)` untuk memastikan input berupa teks
  - `.strip()` untuk menghapus spasi di awal/akhir teks
  - Operator keanggotaan `in` (contoh pola: `nilai in daftar`)
  - Percabangan `if / else` dan `return True` / `return False`

---

### Bagian 2 — Rayyis Anshar Atsal (Pengembang Logika)
- **Lokasi:** `logika.py` → `class ItemFile` dan `class ManajerSusunanData`
- **Target hasil:**
  1. **`class ItemFile`**
     - `__init__(...)`: menyimpan atribut `id_item`, `nama`, `kategori`, `status`, `ukuran_kb`, `keterangan` (gunakan *casting* seperti `int(...)` dan `str(...)`).
     - `ke_dict(self)`: mengembalikan `dict` berisi data item (agar mudah diubah menjadi tabel `pandas`).
  2. **`class ManajerSusunanData`**
     - `self.daftar_item`: `list` berisi objek-objek `ItemFile`.
     - `self.struktur_folder`: `dict` pasangan `"Folder Induk": ["Subfolder 1", "Subfolder 2"]` untuk fitur rekursif.
     - `tambah_item(...)`: cek input lewat `cek_input_kosong()` & `cek_status_valid()`, buat objek `ItemFile`, simpan dengan `.append()`, lalu kembalikan `(True/False, "pesan")`.
     - `cari_dan_filter(kata_kunci, kategori)`: loop `for` ke `self.daftar_item`, cocokkan dengan `.lower()`, `in`, `and`, `or`, lalu kembalikan `list` hasil yang cocok.
     - `telusuri_folder_rekursif(folder_induk)`:
       - **Base case:** jika folder tidak punya sub-folder (kosong), langsung `return [folder_induk]`.
       - **Langkah rekursif:** loop tiap sub-folder dan panggil `self.telusuri_folder_rekursif(sub)` lalu gabungkan dengan `.extend(...)`.
     - `perbarui_item(...)`: cari item berdasarkan `id_item`, ubah atributnya, kembalikan `(True/False, "pesan")`.
     - `hapus_item(id_item)`: cari item berdasarkan `id_item`, hapus dengan `.pop(index)` atau `.remove(item)`, kembalikan `(True/False, "pesan")`.
     - `rekap_per_kategori()`: hitung jumlah item per kategori dalam `dict`, misalnya `{"DDP": 2, "Notulen": 1}`.
- **Konsep & kata kunci Python yang perlu dicari:**
  - OOP dasar: `class`, `def __init__(self, ...)`, atribut `self.nama`
  - Tipe data koleksi: `list` (`.append()`, `.extend()`, `.pop()`), `dict` (`.get(key, default)`)
  - Perulangan `for`, `enumerate(...)`, percabangan `if / elif / else`
  - Fungsi rekursif (*base case* dan pemanggilan diri sendiri)
  - Penanganan error konversi angka: `try / except ValueError`

---

### Bagian 3 — Aufa Dzaky Zuhdi Wicaksono (Pengembang Antarmuka & Deploy)
- **Lokasi:** `main-streamlit.py` → `render_form_tambah(manajer)`, `tampilkan_tabel_data(daftar_item)`, dan `main()`
- **Target hasil:**
  1. `render_form_tambah(manajer)`: menampilkan form input (nama item, kategori/folder, status, ukuran KB, keterangan), lalu saat tombol ditekan memanggil `manajer.tambah_item(...)` dan menampilkan notifikasi sukses/error.
  2. `tampilkan_tabel_data(daftar_item)`: mengubah list `ItemFile` menjadi `[item.ke_dict() for item in daftar_item]`, membuat `pd.DataFrame(...)`, lalu menampilkannya ke layar beserta jumlah item.
  3. `main()`: melengkapi isi `tab1` sampai `tab4` untuk memanggil method-method dari `manajer`.
- **Komponen / fungsi Streamlit & pandas yang perlu dicari:**
  - Tata letak: `st.title()`, `st.subheader()`, `st.tabs([...])`, `st.columns(2)`, `st.divider()`
  - Form & input: `with st.form("nama_form"):`, `st.text_input()`, `st.selectbox()`, `st.number_input()`, `st.text_area()`, `st.form_submit_button()`
  - Output & notifikasi: `st.success()`, `st.error()`, `st.warning()`, `st.info()`, `st.caption()`, `st.write()`
  - Tabel data: `pd.DataFrame(data)` dan `st.dataframe(df, use_container_width=True)`
  - Penyimpanan state halaman: `st.session_state` dan `st.rerun()`

---

### Bagian 4 — Isra Agustina (Penguji & Dokumentasi)
- **Lokasi:** `logika.py` → `cek_input_kosong(teks)` dan `jalankan_uji_kasus()`
- **Target hasil:**
  1. `cek_input_kosong(teks)`: mengembalikan `True` jika `teks` bernilai `None`, string kosong `""`, atau hanya berisi spasi `"   "`.
  2. `jalankan_uji_kasus()`: menguji semua fitur di `logika.py`, baik skenario normal maupun *edge case*:
     - Input nama/kategori kosong
     - Status tidak valid
     - Ukuran file negatif atau bukan angka
     - Tambah, cari/filter, penelusuran rekursif, perbarui, hapus, dan rekap kategori
     - Update/hapus dengan ID yang tidak ada
- **Konsep & kata kunci Python yang perlu dicari:**
  - `is None`, `str(teks).strip() == ""`
  - Pengujian sederhana dengan `assert kondisi, "pesan jika gagal"`
  - `print("[PASS] ...")` untuk melihat ringkasan hasil uji di terminal

---

## 3. Cara Menjalankan & Menguji

1. **Install pustaka (sekali saja di awal):**
   ```bash
   pip install -r requirements.txt
   ```
2. **Uji bagian logika (tanpa menyalakan web):**
   ```bash
   python logika.py
   ```
3. **Jalankan aplikasi web Streamlit:**
   ```bash
   streamlit run main-streamlit.py
   ```

---

## 4. Aturan Kerja Bersama di Git

Agar kode tidak saling menimpa (*merge conflict*):
1. Selalu jalankan `git pull` sebelum mulai mengedit.
2. Edit hanya di blok bagian masing-masing.
3. Setelah selesai dan dites, lakukan `git add`, `git commit -m "pesan jelas"`, lalu `git push`.
4. Jika butuh mengubah nama fungsi atau parameter yang dipakai anggota lain, kabari di grup terlebih dahulu.

---

## 5. Referensi Dokumentasi Resmi

- Python Data Structures: https://docs.python.org/3/tutorial/datastructures.html
- Python Classes: https://docs.python.org/3/tutorial/classes.html
- Streamlit API Reference: https://docs.streamlit.io/develop/api-reference
- pandas DataFrame: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html
