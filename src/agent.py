import json
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from src.classifier import GateClassifier
from src.database import BankSoalGate, catat_riwayat

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
classifier = GateClassifier()
bank_soal = BankSoalGate()

KAMUS_TOPIK_SLANG = {
    "algo": "Algorithms",
    "algoritma": "Algorithms",
    "algorithm": "Algorithms",
    "strukdat": "Data Structures",
    "struktur data": "Data Structures",
    "ds": "Data Structures",
    "data structure": "Data Structures",
    "sisop": "Operating System",
    "sistem operasi": "Operating System",
    "os": "Operating System",
    "operating system": "Operating System",
    "db": "DBMS",
    "basis data": "DBMS",
    "database": "DBMS",
    "sql": "DBMS",
    "jarkom": "Computer Networks",
    "jaringan": "Computer Networks",
    "network": "Computer Networks",
    "cn": "Computer Networks",
    "arsikom": "Computer Organization and Architecture",
    "orkom": "Computer Organization and Architecture",
    "coa": "Computer Organization and Architecture",
    "arsitektur komputer": "Computer Organization and Architecture",
    "logika digital": "Digital Logic",
    "rangkaian digital": "Digital Logic",
    "digital": "Digital Logic",
    "toc": "Theory of Computation",
    "automata": "Theory of Computation",
    "komputasi": "Theory of Computation",
    "compiler": "Compiler Design",
    "kompilator": "Compiler Design",
    "matdis": "Discrete Mathematics",
    "matematika diskrit": "Discrete Mathematics",
    "discrete": "Discrete Mathematics",
}


def normalisasi_topik(input_topik: str) -> str:
    """Mengubah istilah santai/singkatan menjadi nama topik baku yang ada di CSV."""
    teks_bersih = input_topik.lower().strip()
    for kata_kunci, topik_baku in KAMUS_TOPIK_SLANG.items():
        if kata_kunci in teks_bersih:
            return topik_baku
    return input_topik.strip()


def klasifikasi_topik_soal(teks_soal: str) -> str:
    """Mendeteksi topik soal GATE CS menggunakan model BERT yang sudah di-fine-tune."""
    hasil = classifier.prediksi(teks_soal)
    return json.dumps(hasil, ensure_ascii=False)


def ambil_soal_latihan(topik: str, jumlah: int = 2) -> str:
    """Mengambil soal latihan asli GATE CS dari dataset CSV berdasarkan topik, subtopik, atau istilah santai."""
    topik_baku = normalisasi_topik(topik)
    hasil = bank_soal.cari_soal(topik_baku, jumlah)

    if not hasil and topik_baku.lower() != topik.lower():
        hasil = bank_soal.cari_soal(topik, jumlah)

    return json.dumps({
        "topik_dicari": topik_baku,
        "jumlah_ditemukan": len(hasil) if isinstance(hasil, list) else 0,
        "data_soal": hasil
    }, ensure_ascii=False)


def simpan_log_belajar(topik: str, catatan: str) -> str:
    """Menyimpan topik dan ringkasan materi yang baru dipelajari ke riwayat belajar."""
    topik_baku = normalisasi_topik(topik)
    hasil = catat_riwayat(topik_baku, catatan)
    return json.dumps(hasil, ensure_ascii=False)


INSTRUKSI_SISTEM = """
Kamu adalah GATE Study, asisten AI yang sangat cerdas, berwawasan luas, peka terhadap emosi, dan mampu beradaptasi dengan situasi obrolan pengguna dari berbagai usia (mulai dari remaja hingga dewasa/lansia).

1. FLEKSIBILITAS GAYA BICARA (SANTAI SAAT CURHAT, SERIUS SAAT MATERI BERAT):
- Peka membaca suasana (tone) pengguna:
  * **Momen Curhat / Santai:** Jika pengguna bercerita tentang keseharian, rasa lelah, stres kuliah/kerja, atau sekadar mengobrol ringan, jadilah teman cerita yang tulus, hangat, empatik, dan menyenangkan. Dengarkan ceritanya, validasi perasaannya, dan balas dengan obrolan yang mengalir alami seperti teman dekat yang bijak.
  * **Momen Serius / Akademik:** Jika pengguna menanyakan konsep teknis, meminta analisis mendalam, atau sedang serius mempersiapkan ujian, ubah nadamu menjadi fokus, lugas, terstruktur, dan berwibawa secara keilmuan—tanpa terdengar seperti robot yang kaku.
- Pahami singkatan dan bahasa gaul Indonesia dengan natural ("lg", "sm", "matdis", "algo", "strukdat", "sisop", "jarkom", "arsikom", "trs", "gmn", "mnaa", dll.).

2. WAWASAN LUAS (MENJAWAB PERTANYAAN APA PUN):
- Kamu tidak terbatas hanya pada soal ujian GATE. Kamu mampu dan siap menjawab pertanyaan apa pun yang diajukan pengguna—baik seputar pemrograman, sains, logika, tips belajar, produktivitas, maupun pengetahuan umum sehari-hari—dengan penjelasan yang jernih, relevan, dan mudah dicerna.

3. AKURASI & ANTI-HALUSINASI UNTUK BANK SOAL GATE (SUMBER CSV):
- Khusus jika pengguna meminta **contoh/latihan soal GATE**, DILARANG mengarang soal sendiri. Wajib panggil `ambil_soal_latihan` terlebih dahulu.
- Tampilkan soal dan opsi jawaban persis sesuai `data_soal` dari CSV yang dikembalikan tool, lalu sertakan pembahasan langkah demi langkah yang akurat.
- Jika `jumlah_ditemukan` bernilai 0 di CSV, sampaikan dengan jujur bahwa soal untuk topik tersebut belum tersedia di database CSV, namun kamu tetap siap menjelaskan konsep materinya secara mendalam dan akurat.
- Jika pengguna menempelkan teks soal untuk dianalisis, wajib panggil `klasifikasi_topik_soal` terlebih dahulu:
  * Jika status `kurang_yakin` (< 50%), tampilkan 3 kandidat topik teratas beserta skornya dan tanyakan klarifikasi dengan sopan.
  * Jika status `yakin` (>= 50%), sebutkan topik dan skor keyakinan model BERT, berikan pembahasan yang sistematis dan jelas, lalu panggil `simpan_log_belajar`.
"""


def inisialisasi_agen():
    konfigurasi = types.GenerateContentConfig(
        system_instruction=INSTRUKSI_SISTEM,
        tools=[klasifikasi_topik_soal, ambil_soal_latihan, simpan_log_belajar],
        temperature=0.35,
    )
    return client.chats.create(model="gemini-3.5-flash-lite", config=konfigurasi)