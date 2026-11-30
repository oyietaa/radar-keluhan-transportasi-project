import json
from datetime import datetime
from pathlib import Path
from difflib import get_close_matches
from bot.engine import ChatbotEngine, preprocess
from config import RETENSI_BULAN, RETENSI_MAKS

BASE = Path(__file__).resolve().parent.parent
TEMA = json.loads((Path(__file__).parent / "tema_bot.json").read_text(encoding="utf-8"))

TOLERANSI_ASING = 0  # jumlah kata asing yang masih diizinkan; 0 = ketat
INTENT_NETRAL = {"salam", "perpisahan", "terima_kasih", "identitas"}
KATA_INTI = {
    "ulasan", "keluhan", "dikomplain", "sentimen", "tema", "rating", "bintang", "skor",
    "data", "dataset", "aplikasi", "regresi", "mae", "r2", "model", "cluster", "clustering",
    "pipeline", "persen", "positif", "negatif", "netral", "puas", "kecewa", "dashboard",
    "telegram", "analisis", "pembaruan", "diperbarui", "scraper", "scraping", "akurat",
    "kelemahan", "batasan", "keterbatasan", "retensi",
}
# Kata tanya dan kata umum yang wajar dipakai pada pertanyaan seputar analisis ulasan
KATA_UMUM = {
    "berapa", "bagaimana", "kapan", "kenapa", "mengapa", "siapa", "mana", "apakah", "paling",
    "banyak", "sedikit", "sering", "semua", "saja", "lebih", "sudah", "belum", "tidak", "bukan",
    "hasil", "jumlah", "total", "terakhir", "terbesar", "utama", "dominan", "proporsi",
    "komposisi", "gambaran", "jelaskan", "sebutkan", "arti", "artinya", "maksud", "singkatan",
    "istilah", "cara", "kerja", "bekerja", "sumber", "asal", "berasal", "diambil", "disimpan",
    "dihapus", "jadwal", "setiap", "hari", "bulan", "kali", "berhasil", "gagal", "sukses",
    "bagus", "jelek", "buruk", "baik", "kekurangan", "kelebihan", "dipercaya", "pengguna",
    "penumpang", "komplain", "dikeluhkan", "mengeluh", "masalah", "kai", "access", "play",
    "store", "google", "github", "actions", "otomatis", "nilai", "rata", "baris", "kolom",
    "angka", "grafik", "tabel", "halaman", "bot", "kamu", "anda", "ya", "dong", "juga",
    "sampai", "kapan", "dijalankan", "dipakai", "dianalisis", "dimuat", "terlalu", "sangat",
    "bilang", "orang", "soal", "tentang", "mengenai", "jenis", "macam", "nomor", "satu", "dua",
    "tiga", "pertama", "masuk", "jadi", "secara", "tanggal", "waktu", "jam", "kecil", "besar",
    "tinggi", "rendah", "mendekati", "nol", "bernada", "bernilai", "nada", "sebagian", "seluruh",
    "mayoritas", "terbanyak", "terendah", "tertinggi", "contoh", "daftar", "ringkasan",
    "metode", "algoritma", "fitur", "variabel", "prediksi", "estimasi", "kesalahan", "layak",
    "dimaksud", "langkah", "alur", "membatasi", "lama", "setelah", "sekali",
    "umum", "seperti", "hal", "disampaikan", "dikumpulkan", "ditulis", "dikatakan",
}

def _kosakata():
    kata = set(KATA_INTI) | set(KATA_UMUM)
    for intent in TEMA["intents"]:
        for pola in intent["patterns"]:
            kata.update(preprocess(pola))
    return kata

KOSAKATA = _kosakata()

def kata_asing(pesan):
    hasil = []
    for w in preprocess(pesan):
        if w.isdigit() or w in KOSAKATA:
            continue
        if get_close_matches(w, KOSAKATA, n=1, cutoff=0.9):  # salah ketik kecil dimaafkan
            continue
        hasil.append(w)
    return hasil

class MesinTerjaga(ChatbotEngine):
    """Menolak pertanyaan di luar topik: tanpa kata kunci topik, atau memuat kata asing."""
    def periksa(self, pesan):
        tag, skor = super().classify(pesan)
        if tag in INTENT_NETRAL:
            return tag, skor, "", []
        asing = kata_asing(pesan)
        if tag is None:
            return None, skor, ("asing" if asing else "skor"), asing
        if not set(preprocess(pesan)) & KATA_INTI:
            return None, skor, "topik", asing
        if len(asing) > TOLERANSI_ASING:
            return None, skor, "asing", asing
        return tag, skor, "", []

    def classify(self, pesan):
        tag, skor, _, _ = self.periksa(pesan)
        return tag, skor

ENGINE = MesinTerjaga(TEMA)
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

def _baca(*bagian):
    return json.loads(Path(BASE, *bagian).read_text(encoding="utf-8"))

def _angka(x, desimal=0):
    s = f"{x:,.{desimal}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")

def _waktu(teks):
    try:
        d = datetime.fromisoformat(teks)
    except (TypeError, ValueError):
        return str(teks)
    return f"{d.day} {BULAN[d.month - 1]} {d.year} pukul {d:%H.%M} WIB"

def h_sentimen():
    r = _baca("ringkasan.json")
    p = r["persen_sentimen"]
    return (f"Dari {_angka(r['total_ulasan'])} ulasan (prediksi model): positif "
            f"{_angka(p['positif'], 1)}%, netral {_angka(p['netral'], 1)}%, "
            f"negatif {_angka(p['negatif'], 1)}%.")

def h_tema():
    r = _baca("ringkasan.json")
    urut = sorted(r["jumlah_per_tema"].items(), key=lambda x: -x[1])
    teks = f"Tema terbesar: {urut[0][0]} ({_angka(urut[0][1])} ulasan)"
    if len(urut) > 1:
        teks += f", disusul {urut[1][0]} ({_angka(urut[1][1])} ulasan)"
    return teks + f". Ada juga {_angka(r['ulasan_singkat'])} ulasan singkat yang tidak ikut clustering."

def h_rating():
    return f"Rata-rata rating {_angka(_baca('ringkasan.json')['rata_rata_rating'], 2)} dari 5."

def h_jumlah():
    return f"Ada {_angka(_baca('ringkasan.json')['total_ulasan'])} ulasan yang dianalisis."

def h_status():
    try:
        log = _baca("log_pipeline.json")[-1]
    except (FileNotFoundError, IndexError):
        r = _baca("ringkasan.json")
        return f"Belum ada catatan pipeline otomatis. Data terakhir dihitung pada {_waktu(r['diperbarui'])}."
    teks = f"Pembaruan terakhir {_waktu(log['waktu'])}: {log['status']}, {log['baru']} ulasan baru."
    if log["status"] == "gagal" and log.get("pesan"):
        teks += f" Penyebab: {log['pesan']}"
    return teks

def h_mae():
    m = _baca("models", "metrik.json")
    return (f"MAE adalah rata-rata selisih mutlak tebakan dan nilai asli 'membantu'. MAE model "
            f"{_angka(m['regresi_mae'], 2)}, sedangkan selalu menebak 0 memberi "
            f"{_angka(m['mae_tebak_nol'], 2)}.")

def h_r2():
    m = _baca("models", "metrik.json")
    return (f"R2 menunjukkan seberapa baik model menjelaskan data. Nilai model "
            f"{_angka(m['regresi_r2'], 3)}. Nilai mendekati 0 berarti tidak lebih baik daripada "
            f"menebak rata-rata, dan nilai negatif berarti lebih buruk dari rata-rata.")

def h_regresi():
    m = _baca("models", "metrik.json")
    banding = ("tidak lebih baik daripada" if m["regresi_mae"] >= m["mae_tebak_nol"]
               else "lebih baik daripada")
    return (f"Model regresi (jumlah kata dan rating) {banding} menebak 0 untuk semua ulasan: "
            f"MAE {_angka(m['regresi_mae'], 2)} melawan {_angka(m['mae_tebak_nol'], 2)}, "
            f"R2 {_angka(m['regresi_r2'], 3)}. {_angka(m['persen_membantu_nol'], 1)}% ulasan memang "
            f"tidak punya 'membantu', dan faktor lain di luar dua fitur itu kemungkinan lebih berpengaruh.")

def h_masa_simpan():
    return (f"Data disimpan paling lama {RETENSI_BULAN} bulan atau paling banyak "
            f"{_angka(RETENSI_MAKS)} ulasan, mana yang tercapai lebih dulu. Ulasan yang lebih lama "
            f"dihapus otomatis oleh pipeline, dan berkas mentah yang lebih dari 60 hari juga dihapus.")

def h_daftar_tema():
    r = _baca("ringkasan.json")
    urut = sorted(r["jumlah_per_tema"].items(), key=lambda x: -x[1])
    daftar = "; ".join(f"{n} ({_angka(j)})" for n, j in urut)
    return (f"Tema yang ditemukan: {daftar}. Ulasan yang lebih pendek dari 4 kata "
            f"({_angka(r['ulasan_singkat'])} ulasan) tidak dikelompokkan.")

DINAMIS = {"sentimen": h_sentimen, "tema": h_tema, "rating": h_rating,
           "jumlah_data": h_jumlah, "status_pipeline": h_status,
           "arti_mae": h_mae, "arti_r2": h_r2, "hasil_regresi": h_regresi,
           "masa_simpan": h_masa_simpan, "daftar_tema": h_daftar_tema}

DASAR_TOLAK = ("Saya hanya menjawab seputar hasil analisis ulasan Access by KAI: sentimen, "
               "tema keluhan, rating, regresi, serta sumber dan pembaruan data.")

def jawab(pesan):
    hasil = ENGINE.reply(pesan)
    hasil["alasan"], hasil["asing"] = "", []
    if hasil["intent"] is None:
        _, _, alasan, asing = ENGINE.periksa(pesan)
        hasil["alasan"], hasil["asing"] = alasan, asing
        if asing:
            kata = ", ".join(f"“{k}”" for k in asing[:3])
            hasil["reply"] = (f"Kata {kata} tidak saya kenali dalam konteks analisis ulasan, "
                              f"jadi pertanyaan ini saya anggap di luar topik. {DASAR_TOLAK}")
        elif alasan == "topik":
            hasil["reply"] = f"Pertanyaan itu tidak menyebut hal seputar ulasan. {DASAR_TOLAK}"
        return hasil
    fungsi = DINAMIS.get(hasil["intent"])
    if fungsi is not None:
        try:
            hasil["reply"] = fungsi()
        except FileNotFoundError:
            hasil["reply"] = "Data ringkasan belum tersedia. Jalankan pipeline terlebih dahulu."
    return hasil