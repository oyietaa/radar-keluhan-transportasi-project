import html
import json
import streamlit as st
import tampilan as t
from bot.jawab import ENGINE, _waktu, jawab
from config import BASE, RETENSI_BULAN, RETENSI_MAKS

t.siapkan("Tanya Bot", "💬")

CSS_BOT = """
.rb-user{display:flex;justify-content:flex-end;margin:.9rem 0 .4rem}
.rb-user div{background:#2F6FD6;color:#FFFFFF;padding:.6rem 1rem;border-radius:18px 18px 4px 18px;max-width:78%;line-height:1.45}
.rb-jawab{border-left:4px solid #7A8798;padding:.15rem 0 .15rem 1rem;margin:.3rem 0 .8rem;max-width:46rem;line-height:1.55}
.rb-sumber{font-size:.8rem;color:#4A5B73;margin-top:.45rem}
.rb-baru{animation:rb-muncul .35s ease-out}
@keyframes rb-muncul{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){.rb-baru{animation:none}}
.rb-mini{margin:.7rem 0 .2rem}
.rb-batang{display:flex;height:14px;border-radius:7px;overflow:hidden;background:#DCE3EC}
.rb-batang span{display:block;height:100%}
.rb-legenda{display:flex;gap:1rem;flex-wrap:wrap;font-size:.85rem;margin-top:.4rem}
.rb-titik{display:inline-block;width:.65rem;height:.65rem;border-radius:50%;margin-right:.3rem}
.rb-baris{display:grid;grid-template-columns:minmax(8rem,12rem) 1fr 3.2rem;gap:.6rem;align-items:center;font-size:.85rem;margin:.3rem 0}
.rb-baris-s{display:grid;grid-template-columns:6.2rem 1fr 2.6rem;gap:.5rem;align-items:center;font-size:.8rem;margin:.3rem 0}
.rb-baris b,.rb-baris-s b{text-align:right;font-variant-numeric:tabular-nums}
.rb-rel{background:#DCE3EC;height:10px;border-radius:5px;position:relative}
.rb-rel i{display:block;height:100%;border-radius:5px}
.rb-rel .rb-batas{position:absolute;top:-3px;bottom:-3px;width:2px;background:#1B2A41}
.rb-angka{font-size:2rem;font-weight:800;line-height:1.1;font-variant-numeric:tabular-nums}
.rb-pil{display:inline-block;padding:.15rem .7rem;border-radius:999px;font-size:.85rem;font-weight:600;margin-right:.4rem}
.rb-bintang{color:#E3A008;font-size:1.3rem;letter-spacing:.1em}
.rb-sepi{color:#4A5B73}
.block-container,[data-testid="stMainBlockContainer"]{padding-top:2.2rem !important}
.st-key-rb_baru{display:flex;justify-content:flex-end}
"""
st.markdown("<style>" + CSS_BOT + "</style>", unsafe_allow_html=True)

W = t.WARNA
SUMBER = {
    "sentimen": "ringkasan.json", "tema": "ringkasan.json", "daftar_tema": "ringkasan.json",
    "rating": "ringkasan.json", "jumlah_data": "ringkasan.json",
    "status_pipeline": "log_pipeline.json", "arti_mae": "models/metrik.json",
    "arti_r2": "models/metrik.json", "hasil_regresi": "models/metrik.json",
    "masa_simpan": "config.py",
}
KELOMPOK = {
    "Hasil analisis": ["Berapa persen ulasan negatif?", "Keluhan apa yang paling banyak?",
                       "Sebutkan semua tema keluhan", "Rata-rata rating berapa?"],
    "Cara kerja": ["Data ini dari mana?", "Bagaimana pipeline bekerja?",
                   "Kapan data terakhir diperbarui?"],
    "Istilah dan batasan": ["R2 itu apa?", "MAE itu apa?", "Apa keterbatasan analisis ini?"],
}
LANJUT = {
    "sentimen": ["Keluhan apa yang paling banyak?", "Apa keterbatasan analisis ini?"],
    "tema": ["Sebutkan semua tema keluhan", "Berapa persen ulasan negatif?"],
    "daftar_tema": ["Keluhan apa yang paling banyak?", "Rata-rata rating berapa?"],
    "rating": ["Berapa persen ulasan negatif?", "Berapa jumlah ulasan?"],
    "jumlah_data": ["Data ini dari mana?", "Data disimpan berapa lama?"],
    "status_pipeline": ["Bagaimana pipeline bekerja?", "Setiap berapa hari data diambil?"],
    "arti_mae": ["R2 itu apa?", "Apakah regresinya bagus?"],
    "arti_r2": ["MAE itu apa?", "Apakah regresinya bagus?"],
    "hasil_regresi": ["R2 itu apa?", "Apa keterbatasan analisis ini?"],
    "sumber_data": ["Bagaimana pipeline bekerja?", "Data disimpan berapa lama?"],
    "cara_pipeline": ["Setiap berapa hari data diambil?", "Kapan data terakhir diperbarui?"],
    "jadwal_pipeline": ["Kapan data terakhir diperbarui?", "Data disimpan berapa lama?"],
    "masa_simpan": ["Data ini dari mana?", "Berapa jumlah ulasan?"],
    "keterbatasan": ["Apakah regresinya bagus?", "Sebutkan semua tema keluhan"],
}
CONTOH_TOLAK = ["Berapa persen ulasan negatif?", "Keluhan apa yang paling banyak?", "R2 itu apa?"]

s = st.session_state
if "rb_riwayat" not in s:
    s.rb_riwayat = []

def baca(*bagian):
    return json.loads((BASE.joinpath(*bagian)).read_text(encoding="utf-8"))

def kirim(teks):
    teks = teks.strip()[:500]
    if not teks:
        return
    h = jawab(teks)
    for m in s.rb_riwayat:
        m["baru"] = False
    s.rb_riwayat.append({"peran": "user", "teks": teks})
    s.rb_riwayat.append({"peran": "bot", "teks": h["reply"], "tag": h["intent"], "baru": True})
    s.rb_terakhir = {"pesan": teks, "kandidat": ENGINE.explain(teks),
                    "ambang": ENGINE.threshold, "intent": h["intent"],
                    "alasan": h.get("alasan", ""), "asing": h.get("asing", [])}

def mulai_baru():
    s.rb_riwayat = []
    s.pop("rb_terakhir", None)

def kartu(tag):
    """Visual mini untuk jawaban dari data. Mengembalikan (html, warna_garis)."""
    if tag == "sentimen":
        p = baca("ringkasan.json")["persen_sentimen"]
        isi = "".join(f"<span style='width:{p[k]}%;background:{t.WARNA_SENTIMEN[k]}'></span>"
                      for k in t.URUTAN_SENTIMEN)
        leg = "".join(f"<span><span class='rb-titik' style='background:{t.WARNA_SENTIMEN[k]}'></span>"
                      f"{k} {t.angka(p[k], 1)}%</span>" for k in t.URUTAN_SENTIMEN)
        return (f"<div class='rb-mini'><div class='rb-batang'>{isi}</div>"
                f"<div class='rb-legenda'>{leg}</div></div>"), W["rel"]
    if tag in ("tema", "daftar_tema"):
        jt = baca("ringkasan.json")["jumlah_per_tema"]
        maks = max(jt.values()) or 1
        baris = "".join(
            f"<div class='rb-baris'><span>{html.escape(n)}</span><div class='rb-rel'>"
            f"<i style='width:{j / maks * 100:.0f}%;background:{t.WARNA_TEMA.get(n, W['abu'])}'></i>"
            f"</div><b>{t.angka(j)}</b></div>" for n, j in sorted(jt.items(), key=lambda x: -x[1]))
        return f"<div class='rb-mini'>{baris}</div>", W["rel"]
    if tag == "rating":
        v = baca("ringkasan.json")["rata_rata_rating"]
        penuh = int(round(v))
        return (f"<div class='rb-mini'><span class='rb-bintang'>{'★' * penuh}{'☆' * (5 - penuh)}"
                f"</span> <b>{t.angka(v, 2)}</b> dari 5</div>"), W["rel"]
    if tag == "jumlah_data":
        n = baca("ringkasan.json")["total_ulasan"]
        return (f"<div class='rb-mini'><div class='rb-angka'>{t.angka(n)}</div>"
                f"ulasan dalam analisis</div>"), W["rel"]
    if tag == "status_pipeline":
        log = baca("log_pipeline.json")[-1]
        ok = log["status"] == "berhasil"
        warna = W["hijau"] if ok else W["merah"]
        return (f"<div class='rb-mini'><span class='rb-pil' style='background:{warna};color:#FFFFFF'>"
                f"{html.escape(log['status'])}</span>{log['baru']} ulasan baru</div>"), warna
    if tag in ("arti_mae", "hasil_regresi"):
        m = baca("models", "metrik.json")
        item = [("Model", m["regresi_mae"], W["merah"]), ("Tebak 0", m["mae_tebak_nol"], W["hijau"]),
                ("Tebak rata-rata", m["mae_tebak_rata2"], W["abu"])]
        maks = max(v for _, v, _ in item) or 1
        baris = "".join(
            f"<div class='rb-baris'><span>{n}</span><div class='rb-rel'><i style='width:"
            f"{v / maks * 100:.0f}%;background:{w}'></i></div><b>{t.angka(v, 2)}</b></div>"
            for n, v, w in item)
        return (f"<div class='rb-mini'>{baris}<div class='rb-sumber'>Kesalahan rata-rata "
                f"(MAE): semakin pendek batang, semakin baik.</div></div>"), W["rel"]
    if tag == "masa_simpan":
        return (f"<div class='rb-mini'><span class='rb-pil' style='background:#DCE4EE'>{RETENSI_BULAN} bulan</span>"
                f"<span class='rb-pil' style='background:#DCE4EE'>{t.angka(RETENSI_MAKS)} ulasan</span></div>"), W["rel"]
    return "", W["rel"]

def tampil_user(m):
    st.markdown(f"<div class='rb-user'><div>{html.escape(m['teks'])}</div></div>",
                unsafe_allow_html=True)

def tampil_bot(m):
    tag = m.get("tag")
    teks = html.escape(m["teks"]).replace("\n", "<br>")
    mini, warna = "", W["abu"]
    if tag is None:
        warna = W["kuning"]
    elif tag in SUMBER:
        try:
            mini, warna = kartu(tag)
        except (FileNotFoundError, KeyError, IndexError, ValueError):
            mini, warna = "", W["rel"]
    sumber = f"<div class='rb-sumber'>Sumber: {SUMBER[tag]}</div>" if tag in SUMBER else ""
    kelas = "rb-jawab rb-baru" if m.get("baru") else "rb-jawab"
    st.markdown(f"<div class='{kelas}' style='border-left-color:{warna}'><div>{teks}</div>"
                f"{mini}{sumber}</div>", unsafe_allow_html=True)

def pembuka():
    st.markdown("Pilih satu pertanyaan di bawah, atau ketik sendiri di kolom paling bawah.")
    kolom = st.columns(len(KELOMPOK))
    for kol, (nama, daftar) in zip(kolom, KELOMPOK.items()):
        with kol:
            st.markdown(f"**{nama}**")
            for q in daftar:
                st.button(q, key=f"p_{q}", on_click=kirim, args=(q,))

def lanjutan():
    terakhir = s.rb_riwayat[-1]
    tag = terakhir.get("tag")
    saran = LANJUT.get(tag) or (CONTOH_TOLAK if tag is None else [])
    if not saran:
        return
    st.caption("Pertanyaan yang bisa dicoba berikutnya" if tag else
               "Bot belum memahami pertanyaan itu. Coba salah satu ini:")
    try:
        baris = st.container(horizontal=True, gap="small")
        tempat = [baris] * len(saran)
    except TypeError:
        # Streamlit lama tanpa wadah horizontal: lebar kolom disesuaikan dengan panjang teks
        bobot = [len(q) + 6 for q in saran]
        tempat = st.columns(bobot + [max(6, 80 - sum(bobot))])[:len(saran)]
    for i, (wadah, q) in enumerate(zip(tempat, saran)):
        with wadah:
            st.button(q, key=f"l_{len(s.rb_riwayat)}_{i}", on_click=kirim, args=(q,))

def panel_kanan():
    st.markdown("**Data yang dibaca bot**")
    try:
        r = baca("ringkasan.json")
        st.markdown(f"<div class='rb-sepi'>{t.angka(r['total_ulasan'])} ulasan<br>"
                    f"diperbarui {_waktu(r['diperbarui'])}</div>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.caption("Berkas ringkasan.json belum ada. Jalankan pipeline terlebih dahulu.")
    st.divider()
    st.markdown("**Cara bot memutuskan**")
    z = s.get("rb_terakhir")
    if not z:
        st.caption("Ajukan satu pertanyaan. Di sini terlihat seberapa mirip pertanyaanmu "
                   "dengan pola yang dikenal bot.")
        return
    st.caption(f"Pertanyaan: “{z['pesan'][:80]}”")
    baris = ""
    for c in z["kandidat"]:
        lolos = c["score"] >= z["ambang"]
        warna = W["hijau"] if lolos else W["abu"]
        baris += (f"<div class='rb-baris-s'><span>{html.escape(c['intent'])}</span><div class='rb-rel'>"
                  f"<i style='width:{c['score'] * 100:.0f}%;background:{warna}'></i>"
                  f"<span class='rb-batas' style='left:{z['ambang'] * 100:.0f}%'></span></div>"
                  f"<b>{t.angka(c['score'], 2)}</b></div>")
    st.markdown(baris, unsafe_allow_html=True)
    st.caption(f"Garis hitam adalah ambang {t.angka(z['ambang'], 2)}. Skor di bawah garis ditolak.")
    if z["intent"] is not None:
        hasil = f"intent **{z['intent']}** dipilih."
    elif z.get("asing"):
        hasil = ("ditolak. Kata " + ", ".join(f"“{k}”" for k in z["asing"][:3]) +
                 " tidak dikenal bot, jadi pertanyaan dianggap di luar topik.")
    elif z.get("alasan") == "topik":
        hasil = "ditolak. Pertanyaan tidak memuat kata kunci seputar ulasan."
    else:
        hasil = "ditolak, skor di bawah ambang."
    st.markdown("Hasil: " + hasil)

kepala_kiri, kepala_kanan = st.columns([4, 1], vertical_alignment="center")
with kepala_kiri:
    st.title("Tanya RadarBot")
with kepala_kanan:
    if s.rb_riwayat:
        st.button("Percakapan baru", on_click=mulai_baru, key="rb_baru",
                  icon=":material/restart_alt:")
st.markdown("<p class='rb-sepi'>Jawaban dibaca dari hasil analisis di dashboard ini, "
            "bukan dikarang.</p>", unsafe_allow_html=True)

kiri, kanan = st.columns([1.9, 1], gap="large")
with kiri:
    if not s.rb_riwayat:
        pembuka()
    else:
        for m in s.rb_riwayat:
            (tampil_user if m["peran"] == "user" else tampil_bot)(m)
        lanjutan()
with kanan:
    panel_kanan()

pesan = st.chat_input("Tanya soal hasil analisis...")
if pesan:
    kirim(pesan)
    st.rerun()