import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
import textwrap

# ==========================================
# 1. KONFIGURASI HALAMAN & CSS RESPONSIF
# ==========================================
st.set_page_config(
    page_title="CBT MI Ashsholahiyah Cilamaya",
    page_icon="🏫",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 2rem !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
        max-width: 100% !important;
    }
    .main-header {
        text-align: center;
        color: #0d5c3b;
        font-weight: 800;
        font-size: 2rem;
        margin-bottom: 2px;
    }
    .sub-header {
        text-align: center;
        color: #1e3a8a;
        font-size: 0.95rem;
        margin-bottom: 15px;
    }
    .soal-teks {
        font-size: 1.2rem !important;
        font-weight: 600 !important;
        line-height: 1.5;
        padding: 18px;
        background: #fafaf9;
        border: 1px solid #e7e5e4;
        border-radius: 10px;
        margin-bottom: 15px;
        color: #1e293b;
    }
    .stRadio label p {
        font-size: 1.1rem !important;
        font-weight: 500 !important;
        color: #0f172a !important;
    }
    .kartu-container {
        border: 2px solid #1e293b;
        border-radius: 12px;
        padding: 15px;
        background: #ffffff;
        width: 100%;
        max-width: 380px;
        margin: 10px auto;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .profil-box {
        background: #ffffff;
        border: 2px solid #cbd5e1;
        border-radius: 10px;
        padding: 12px;
        margin-bottom: 15px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .sidebar-widget {
        background: linear-gradient(135deg, #f0fdf4 0%, #e0f2fe 100%);
        border: 1px solid #bbf7d0;
        border-radius: 10px;
        padding: 12px;
        margin-top: 20px;
        font-size: 0.88rem;
    }
    .stat-card {
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        border-radius: 8px;
        padding: 12px;
        text-align: center;
    }
    .admin-photo {
        border-radius: 12px;
        box-shadow: 0 4px 10px rgba(15, 23, 42, 0.12);
        margin-bottom: 8px;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. KONEKSI GOOGLE SHEETS API & HELPER
# ==========================================
@st.cache_resource(ttl=60)
def init_gsheets():
    scope = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]
    creds_dict = dict(st.secrets["gsheets"])

    if "private_key" in creds_dict:
        pk = str(creds_dict["private_key"])
        pk = pk.replace("\\n", "\n")
        if "BEGIN PRIVATE KEY" in pk and "END PRIVATE KEY" in pk:
            key_body = pk.split("-----BEGIN PRIVATE KEY-----")[1].split("-----END PRIVATE KEY-----")[0]
            key_body = "".join(key_body.split())
            formatted_body = "\n".join(textwrap.wrap(key_body, 64))
            pk = f"-----BEGIN PRIVATE KEY-----\n{formatted_body}\n-----END PRIVATE KEY-----"
        creds_dict["private_key"] = pk

    creds = Credentials.from_service_account_info(creds_dict, scopes=scope)
    return gspread.authorize(creds)

db_connected = False
db_error_msg = ""
sh = None

try:
    gc = init_gsheets()
    sheet_title = st.secrets["gsheets"].get("sheet_name", "cbt-mi-ashsholahiyah")
    sh = gc.open(sheet_title)
    db_connected = True
except Exception as e:
    db_connected = False
    db_error_msg = str(e)

def read_sheet(worksheet_name):
    if not db_connected or sh is None:
        return pd.DataFrame()
    try:
        ws = sh.worksheet(worksheet_name)
        data = ws.get_all_records()
        return pd.DataFrame(data)
    except Exception:
        return pd.DataFrame()

def write_sheet(worksheet_name, row_data):
    if db_connected and sh is not None:
        try:
            ws = sh.worksheet(worksheet_name)
            ws.append_row(row_data)
            st.cache_data.clear()
            return True, ""
        except Exception as e:
            return False, str(e)
    return False, "Database belum terhubung"

def update_sheet_row(worksheet_name, row_number, row_data):
    if db_connected and sh is not None:
        try:
            ws = sh.worksheet(worksheet_name)
            cell_range = f"A{row_number}:K{row_number}"
            ws.update(cell_range, [row_data])
            st.cache_data.clear()
            return True, ""
        except Exception as e:
            return False, str(e)
    return False, "Database belum terhubung"

def delete_sheet_row(worksheet_name, row_number):
    if db_connected and sh is not None:
        try:
            ws = sh.worksheet(worksheet_name)
            ws.delete_rows(row_number)
            st.cache_data.clear()
            return True, ""
        except Exception as e:
            return False, str(e)
    return False, "Database belum terhubung"

def append_bulk_sheet(worksheet_name, df_to_append):
    if db_connected and sh is not None:
        try:
            ws = sh.worksheet(worksheet_name)
            existing_headers = ws.row_values(1)
            if existing_headers:
                for col in existing_headers:
                    if col not in df_to_append.columns:
                        df_to_append[col] = ""
                df_to_append = df_to_append[existing_headers]

            df_to_append = df_to_append.fillna("")
            values = df_to_append.values.tolist()
            ws.append_rows(values)
            st.cache_data.clear()
            return True, ""
        except Exception as e:
            return False, str(e)
    return False, "Database belum terhubung"

# ==========================================
# 3. SESSION STATE INISIALISASI
# ==========================================
if "user_siswa" not in st.session_state:
    st.session_state.user_siswa = None
if "user_guru" not in st.session_state:
    st.session_state.user_guru = None
if "user_admin" not in st.session_state:
    st.session_state.user_admin = False
if "sedang_ujian" not in st.session_state:
    st.session_state.sedang_ujian = False
if "jawaban_siswa" not in st.session_state:
    st.session_state.jawaban_siswa = {}

# ==========================================
# 4. SIDEBAR MENU & WIDGET WAKTU
# ==========================================
st.sidebar.title("📌 Menu Navigasi")
portal = st.sidebar.radio("Pilih Akses Portal:", ["Portal Siswa", "Ruang Guru Kelas", "Ruang Admin Master"])

st.sidebar.markdown("---")
with st.sidebar.container():
    tgl_str = datetime.now().strftime('%d %B %Y')
    jam_str = datetime.now().strftime('%H:%M:%S')
    st.sidebar.markdown(f"""
        <div class='sidebar-widget'>
            <p style='margin: 0; font-weight: bold; color: #0d5c3b;'>🕒 WIDGET SERVER</p>
            <p style='margin: 4px 0 2px 0;'>📅 <b>Hari/Tgl:</b> {tgl_str}</p>
            <p style='margin: 2px 0 4px 0;'>⏰ <b>Waktu:</b> {jam_str} WIB</p>
        </div>
    """, unsafe_allow_html=True)

    if db_connected:
        st.sidebar.success("🟢 Google Sheets Terhubung")
    else:
        st.sidebar.error("🔴 Koneksi Terputus")

# ==========================================
# 5. HEADER & DATA PILIHAN
# ==========================================
st.markdown("<div class='main-header'>CBT MI ASHSHOLAHIYAH CILAMAYA</div>", unsafe_allow_html=True)
st.markdown("<div class='sub-header'>Sistem Ujian Online & Bank Soal Kurikulum Merdeka</div>", unsafe_allow_html=True)

LIST_MAPEL = [
    "Akidah Akhlak", "Al-Quran Hadits", "Fiqih", "SKI",
    "Pendidikan Pancasila", "Bahasa Indonesia", "IPAS", "Matematika",
    "PJOK", "SBdP", "Bahasa Arab", "Bahasa Sunda", "Bahasa Inggris", "Koding dan Kecerdasan Artifisial (KKA)"
]

LIST_KATEGORI = ["Latihan", "Ulangan Tengah Semester (UTS)", "Ulangan Semester (UAS)"]

BANK_SOAL_COLS = [
    "Kelas", "Mapel", "Nama_Materi", "Kategori_Ujian",
    "Tipe_Soal", "Teks_Soal", "Opsi_A", "Opsi_B",
    "Opsi_C", "Opsi_D", "Kunci"
]

ADMIN_PHOTOS = [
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
    ("Foto Profil Admin", "WIN_20261125_10_54_36_Pro.jpg"),
    ("Logo MI Ashsholahiyah", "LOGO MI.jpg"),
    ("Logo Kementerian Agama", "Kementerian_Agama_new_logo.png"),
]

def render_admin_gallery():
    st.markdown("### 🖼️ Galeri Foto Dokumentasi")
    st.caption("Foto dokumentasi dan logo MI Ashsholahiyah.")

    photo_cols = st.columns(3)
    for index, (caption, photo_name) in enumerate(ADMIN_PHOTOS):
        with photo_cols[index % 3]:
            st.image(
                photo_name,
                caption=caption,
                use_container_width=True,
            )

# ==========================================
# 6. LOGIN PORTAL
# ==========================================
def authenticate_sheet_user(worksheet_name, username_column, password_column, username, password):
    """Cocokkan akun terhadap kolom kredensial pada worksheet yang dikonfigurasi."""
    if not db_connected or sh is None:
        return None, "Google Sheets belum terhubung. Periksa konfigurasi [gsheets]."

    try:
        records = sh.worksheet(worksheet_name).get_all_records()
    except Exception as exc:
        return None, f"Tidak dapat membaca worksheet '{worksheet_name}': {exc}"

    if not records:
        return None, f"Worksheet '{worksheet_name}' belum memiliki data akun."

    first_record = records[0]
    actual_columns = {str(column).strip().casefold(): column for column in first_record.keys()}
    username_key = actual_columns.get(username_column.strip().casefold())
    password_key = actual_columns.get(password_column.strip().casefold())
    if username_key is None or password_key is None:
        return None, (
            f"Kolom login tidak ditemukan di worksheet '{worksheet_name}'. "
            f"Diperlukan kolom '{username_column}' dan '{password_column}'."
        )

    for record in records:
        stored_username = str(record.get(username_key, "")).strip()
        stored_password = str(record.get(password_key, "")).strip()
        if stored_username.casefold() == username.strip().casefold() and stored_password == password:
            return record, ""
    return None, "Nama pengguna/NIS atau kata sandi salah."


def render_sheet_login(portal_title, state_key, username_label, worksheet_name, username_column, password_column):
    current_user = st.session_state.get(state_key)
    if current_user:
        display_name = current_user.get("Nama") or current_user.get("nama") or current_user.get(username_column) or username_label
        st.success(f"Berhasil masuk sebagai {display_name}.")
        with st.expander("Informasi akun"):
            for key, value in current_user.items():
                if str(key).strip().casefold() not in {"password", "kata sandi"} and value not in (None, ""):
                    st.write(f"**{key}:** {value}")
        if st.button("Keluar", key=f"logout_{state_key}"):
            st.session_state[state_key] = None
            st.rerun()
        return

    st.subheader(f"🔐 Masuk — {portal_title}")
    with st.form(key=f"login_form_{state_key}"):
        username = st.text_input(username_label)
        password = st.text_input("Kata sandi", type="password")
        submitted = st.form_submit_button("Masuk", type="primary", use_container_width=True)

    if submitted:
        if not username.strip() or not password:
            st.warning("Isi nama pengguna dan kata sandi terlebih dahulu.")
            return
        record, error = authenticate_sheet_user(
            worksheet_name, username_column, password_column, username, password
        )
        if record is None:
            st.error(error)
            return
        st.session_state[state_key] = record
        st.rerun()


if portal == "Portal Siswa":
    auth_config = st.secrets.get("auth", {})
    render_sheet_login(
        portal_title="Portal Siswa",
        state_key="user_siswa",
        username_label="NIS",
        worksheet_name=auth_config.get("student_worksheet", "Siswa"),
        username_column=auth_config.get("student_username_column", "NIS"),
        password_column=auth_config.get("student_password_column", "Password"),
    )
elif portal == "Ruang Guru Kelas":
    auth_config = st.secrets.get("auth", {})
    render_sheet_login(
        portal_title="Ruang Guru Kelas",
        state_key="user_guru",
        username_label="Username Guru",
        worksheet_name=auth_config.get("teacher_worksheet", "Guru"),
        username_column=auth_config.get("teacher_username_column", "Username"),
        password_column=auth_config.get("teacher_password_column", "Password"),
    )
else:
    st.subheader("🔐 Masuk — Ruang Admin Master")
    if st.session_state.user_admin:
        st.success("Berhasil masuk sebagai Admin Master.")
        render_admin_gallery()
        if st.button("Keluar", key="logout_admin"):
            st.session_state.user_admin = False
            st.rerun()
    else:
        with st.form("login_form_admin"):
            admin_password_input = st.text_input("Kata sandi Admin", type="password")
            admin_submitted = st.form_submit_button("Masuk", type="primary", use_container_width=True)

        if admin_submitted:
            admin_config = st.secrets.get("admin", {})
            configured_password = admin_config.get("password", "")
            if not configured_password:
                st.error("Kata sandi admin belum dikonfigurasi. Tambahkan [admin] password di Streamlit Secrets.")
            elif admin_password_input == configured_password:
                st.session_state.user_admin = True
                st.rerun()
            else:
                st.error("Kata sandi admin salah.")
