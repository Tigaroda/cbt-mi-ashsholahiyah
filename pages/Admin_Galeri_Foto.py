from pathlib import Path

import streamlit as st


st.title("🖼️ Galeri Foto Admin")

if not st.session_state.get("user_admin", False):
    st.warning("Halaman ini hanya dapat diakses setelah login sebagai Admin Master.")
    st.stop()

st.write("Dokumentasi foto MI Ashsholahiyah")

photo_names = [
    "IMG_20260723_083642_109.jpg.jpeg",
    "IMG_20260723_083720_688.jpg (1).jpeg",
    "IMG_20260723_083756_397.jpg.jpeg",
    "IMG_20260723_083842_484.jpg.jpeg",
    "IMG_20260723_083858_241.jpg.jpeg",
    "IMG_20260723_083924_974.jpg.jpeg",
    "IMG_20260723_083947_218.jpg.jpeg",
]

repo_root = Path(__file__).resolve().parent.parent
columns = st.columns(3)

for index, photo_name in enumerate(photo_names):
    photo_path = repo_root / photo_name
    with columns[index % len(columns)]:
        if photo_path.is_file():
            st.image(str(photo_path), caption=f"Dokumentasi {index + 1}", use_container_width=True)
        else:
            st.warning(f"Foto tidak ditemukan: {photo_name}")
