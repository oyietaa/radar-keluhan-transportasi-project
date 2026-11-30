from bot.jawab import ENGINE

def test_klasifikasi_inti():
    assert ENGINE.classify("keluhan apa yang paling banyak")[0] == "tema"
    assert ENGINE.classify("berapa persen ulasan negatif")[0] == "sentimen"
    assert ENGINE.classify("kapan data terakhir diperbarui")[0] == "status_pipeline"

def test_di_luar_topik_ditolak():
    assert ENGINE.classify("siapa presiden indonesia")[0] is None

from bot.jawab import _angka

def test_format_angka_indonesia():
    assert _angka(2987) == "2.987"
    assert _angka(52.1, 1) == "52,1"

def test_intent_baru_dikenali():
    assert ENGINE.classify("daftar tema")[0] == "daftar_tema"
    assert ENGINE.classify("kebijakan retensi data")[0] == "masa_simpan"

def test_kata_umum_tanpa_topik_ditolak():
    assert ENGINE.classify("apa makanan yang paling banyak muncul")[0] is None
    assert ENGINE.classify("keluhan apa yang paling banyak")[0] == "tema"

from bot import jawab as J

def test_pertanyaan_campuran_di_luar_topik_ditolak():
    for q in ["apa makanan yang paling banyak muncul di ulasan",
              "berapa persen baterai hp saya", "apa model laptop terbaik"]:
        assert J.ENGINE.classify(q)[0] is None

def test_kata_asing_disebut_dalam_jawaban():
    h = J.jawab("apa makanan yang paling banyak muncul di ulasan")
    assert h["intent"] is None and "makanan" in h["reply"]