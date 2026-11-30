import csv
import bot.jawab as j

BERKAS = ["evaluasi_bot.csv", "evaluasi_bot_b.csv", "evaluasi_bot_c.csv",
          "evaluasi_bot_d.csv", "evaluasi_bot_e.csv"]

def muat(berkas):
    with open(berkas, encoding="utf-8") as f:
        return [(r["kalimat"], r["intent"]) for r in csv.DictReader(f)]

def tebak(k):
    return j.ENGINE.classify(k)[0] or "fallback"

print("toleransi 99 = tanpa pemeriksaan kata asing; 0 = ketat")
for b in BERKAS:
    try:
        data = muat(b)
    except FileNotFoundError:
        continue
    dalam = [(k, h) for k, h in data if h != "fallback"]
    luar = [(k, h) for k, h in data if h == "fallback"]
    print(f"\n{b}: {len(dalam)} dalam topik, {len(luar)} luar topik")
    for tol in (99, 1, 0):
        j.TOLERANSI_ASING = tol
        d = sum(tebak(k) == h for k, h in dalam)
        l = sum(tebak(k) == "fallback" for k, _ in luar)
        print(f"  toleransi {tol:>2}: dalam topik benar {d}/{len(dalam)} | luar topik ditolak {l}/{len(luar)}")
    j.TOLERANSI_ASING = 0
    for k, h in dalam:
        _, _, alasan, asing = j.ENGINE.periksa(k)
        if alasan == "asing":
            print(f"    ditolak karena kata asing {asing}: {k}")