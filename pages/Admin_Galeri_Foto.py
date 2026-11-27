from pathlib import Path

import streamlit as st


st.title("🖼️ Galeri Foto Admin")

if not st.session_state.get("user_admin", False):
    st.warning("Halaman ini hanya dapat diakses setelah login sebagai Admin Master.")
    st.stop()

st.write("Dokumentasi dan identitas MI Ashsholahiyah")

# Semua file berikut berada di root repository. Path absolut dibuat dari lokasi
# file agar foto tetap terbaca saat aplikasi dijalankan dari direktori lain.
photo_items = [
    ("Logo MI Ashsholahiyah", "LOGO MI.jpg"),
    ("Dokumentasi 1", "IMG_20260723_083642_109.jpg.jpeg"),
    ("Dokumentasi 2", "IMG_20260723_083720_688.jpg (1).jpeg"),
    ("Dokumentasi 3", "IMG_20260723_083756_397.jpg.jpeg"),
    ("Dokumentasi 4", "IMG_20260723_083842_484.jpg.jpeg"),
    ("Dokumentasi 5", "IMG_20260723_083858_241.jpg.jpeg"),
    ("Dokumentasi 6", "IMG_20260723_083924_974.jpg.jpeg"),
    ("Dokumentasi 7", "IMG_20260723_083947_218.jpg.jpeg"),
    ("Foto 1", "1.jpeg"),
    ("Foto 2", "2.jpeg"),
    ("Foto 3", "3.jpeg"),
    ("Foto 4", "4.jpeg"),
    ("Foto 5", "5.jpeg"),
    ("Foto 6", "6.jpeg"),
    ("Foto 7", "7.jpeg"),
    ("Foto 8", "8.jpeg"),
    ("Logo Kementerian Agama", "Kementerian_Agama_new_logo.png"),
    ("Foto Profil Admin", "WIN_20261125_10_54_36_Pro.jpg"),
]

repo_root = Path(__file__).resolve().parent.parent
columns = st.columns(3)

for index, (caption, photo_name) in enumerate(photo_items):
    photo_path = repo_root / photo_name
    with columns[index % len(columns)]:
        if photo_path.is_file():
            st.image(str(photo_path), caption=caption, use_container_width=True)
        else:
            st.warning(f"Foto tidak ditemukan: {photo_name}")
