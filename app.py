import os
import json
import streamlit as st
from src.agent import inisialisasi_agen

st.set_page_config(
    page_title="GATE Study",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    @import url('https://googleapis.com');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .stApp {
        background-color: #FFFFFF;
        color: #1E1E1E;
    }


    .block-container {
        max-width: 860px;
        padding-top: 3.5rem;
        padding-bottom: 6rem;
    }

    section[data-testid="stSidebar"] {
        background-color: #F3F1EC;
        border-right: 1px solid #E5E1D8;
    }

    .brand-sidebar {
        font-family: 'Lora', serif;
        font-size: 1.5rem;
        font-weight: 600;
        color: #1A1A1A;
        margin-bottom: 0.9rem;
    }

    section[data-testid="stSidebar"] div.stButton > button {
        width: 100%;
        text-align: center;
        background-color: #FFFFFF;
        border: 1px solid #DCD7CC;
        border-radius: 10px;
        padding: 0.48rem 0.85rem;
        min-height: 38px !important;
        color: #2B2A27;
        font-size: 0.88rem;
        font-weight: 500;
        box-shadow: none;
    }

    section[data-testid="stSidebar"] div.stButton > button:hover {
        background-color: #FAF8F5;
        border-color: #A8A193;
    }

    .sapaan-kecil {
        font-size: 0.82rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        color: #6B6860;
        text-transform: uppercase;
        margin-bottom: 0.5rem;
    }

    .judul-utama {
        font-family: 'Lora', serif;
        font-size: 3rem;
        font-weight: 600;
        line-height: 1.18;
        color: #1A1A1A;
        margin-bottom: 1rem;
    }

    .subjudul-utama {
        font-size: 1.08rem;
        line-height: 1.65;
        color: #4A4843;
        margin-bottom: 2.2rem;
    }

    .main div.stButton > button,
    section[data-testid="stMain"] div.stButton > button {
        width: 100%;
        text-align: left;
        background-color: #FFFFFF;
        border: 1px solid #E5E1D8;
        border-radius: 14px;
        padding: 1.1rem 1.25rem;
        color: #1E1E1E;
        transition: all 0.2s ease;
        box-shadow: 0 1px 3px rgba(0,0,0,0.03);
        height: auto;
        min-height: 82px;
    }

    .main div.stButton > button p,
    section[data-testid="stMain"] div.stButton > button p {
        font-size: 0.95rem;
        line-height: 1.45;
        margin: 0;
        white-space: normal !important;
        word-wrap: break-word !important;
    }

    .main div.stButton > button:hover,
    section[data-testid="stMain"] div.stButton > button:hover {
        border-color: #B8B2A6;
        background-color: #FDFCFA;
        box-shadow: 0 4px 12px rgba(0,0,0,0.06);
    }
</style>
""", unsafe_allow_html=True)

if "sesi_chat" not in st.session_state:
    st.session_state.sesi_chat = inisialisasi_agen()

if "riwayat_chat" not in st.session_state:
    st.session_state.riwayat_chat = []

if "prompt_pilihan" not in st.session_state:
    st.session_state.prompt_pilihan = None


def muat_log_riwayat():
    jalur_log = os.path.join("data", "riwayat_belajar.json")
    if os.path.exists(jalur_log):
        try:
            with open(jalur_log, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []


# ================= SIDEBAR =================
with st.sidebar:
    st.markdown('<div class="brand-sidebar">🎓 GATE Study</div>', unsafe_allow_html=True)

    if st.button("＋ Percakapan baru", use_container_width=True):
        st.session_state.sesi_chat = inisialisasi_agen()
        st.session_state.riwayat_chat = []
        st.session_state.prompt_pilihan = None
        st.rerun()

    st.markdown("---")
    st.caption("RIWAYAT TOPIK DIPELAJARI")

    logs = muat_log_riwayat()
    if logs:
        for item in reversed(logs[-6:]):
            topik = item.get("topik", "Topik Umum")
            st.markdown(f"• **{topik}**")
    else:
        st.caption("Percakapanmu akan muncul di sini.")

    st.markdown("---")
    if st.button("Hapus semua riwayat", use_container_width=True):
        st.session_state.sesi_chat = inisialisasi_agen()
        st.session_state.riwayat_chat = []
        jalur_log = os.path.join("data", "riwayat_belajar.json")
        if os.path.exists(jalur_log):
            os.remove(jalur_log)
        st.rerun()

    st.caption("Asisten ramah untuk membantu memahami soal, konsep dasar, hingga latihan ujian Computer Science.")


# ================= AREA UTAMA =================
if not st.session_state.riwayat_chat and not st.session_state.prompt_pilihan:
    st.markdown('<div class="sapaan-kecil">HALO, SELAMAT DATANG DI GATE STUDY</div>', unsafe_allow_html=True)
    st.markdown('<div class="judul-utama">Mau belajar materi apa hari ini?</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="subjudul-utama">GATE Study membantu kamu membedah soal Computer Science, '
        'memahami konsep dari dasar dengan bahasa yang mudah dicerna, hingga berlatih soal ujian. '
        'Pilih topik di bawah atau tulis pertanyaanmu sendiri.</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2, gap="medium")
    with col1:
        if st.button("**Klasifikasi & bahas soal**\n\nTempel teks soal untuk deteksi topik dan pembahasan"):
            st.session_state.prompt_pilihan = (
                "Tolong deteksi topik dan jelaskan langkah penyelesaian soal ini dengan bahasa yang mudah dipahami:\n\n"
                "Which data structure is best suited for implementing recursion?"
            )
            st.rerun()

        if st.button("**Latihan soal Algoritma**\n\nMinta contoh soal beserta pembahasan langkah demi langkah"):
            st.session_state.prompt_pilihan = "Berikan saya 2 latihan soal tentang Algorithms beserta pembahasannya."
            st.rerun()

    with col2:
        if st.button("**Latihan soal Sistem Operasi**\n\nPelajari konsep proses, memori, dan penjadwalan"):
            st.session_state.prompt_pilihan = "Berikan saya 2 latihan soal tentang Operating System beserta penjelasannya."
            st.rerun()

        if st.button("**Tanya konsep dasar CS**\n\nPenjelasan santai dari nol tanpa istilah rumit"):
            st.session_state.prompt_pilihan = "Jelaskan perbedaan Stack dan Queue dengan perumpamaan sehari-hari yang mudah dipahami."
            st.rerun()

for pesan in st.session_state.riwayat_chat:
    with st.chat_message(pesan["role"]):
        st.markdown(pesan["content"])

input_user = st.chat_input("Tanyakan sesuatu, pakai bahasa santai atau tempel soal...")

prompt_aktif = None
if st.session_state.prompt_pilihan:
    prompt_aktif = st.session_state.prompt_pilihan
    st.session_state.prompt_pilihan = None
elif input_user:
    prompt_aktif = input_user

if prompt_aktif:
    st.session_state.riwayat_chat.append({"role": "user", "content": prompt_aktif})
    with st.chat_message("user"):
        st.markdown(prompt_aktif)

    with st.chat_message("assistant"):
        with st.spinner("Sebentar ya, lagi nyiapin jawaban buat kamu..."):
            try:
                respon = st.session_state.sesi_chat.send_message(prompt_aktif)
                teks_lengkap = respon.text.strip() if respon.text else ""

                # Jika respon pertama kosong karena habis eksekusi tool, minta model merangkum hasilnya
                if not teks_lengkap:
                    respon_lanjutan = st.session_state.sesi_chat.send_message(
                        "Tolong sampaikan hasil dari data yang baru saja kamu periksa kepada pengguna dengan ramah dan jelas."
                    )
                    teks_lengkap = respon_lanjutan.text.strip() if respon_lanjutan.text else (
                        "Maaf ya, koneksinya sempat tersendat. Coba kirim ulang atau tempel soalnya di sini, aku siap bantu!"
                    )

                st.markdown(teks_lengkap)
                st.session_state.riwayat_chat.append({
                    "role": "assistant",
                    "content": teks_lengkap
                })
            except Exception as e:
                st.error(f"Terjadi kendala saat memproses jawaban: {e}")
