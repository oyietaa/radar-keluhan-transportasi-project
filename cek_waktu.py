import glob
import os
import pandas as pd
from config import CLEAN_CSV

berkas = sorted(glob.glob("data/raw/mentah_*.csv"))
print("Jumlah berkas mentah:", len(berkas))

# --- Pemeriksaan 1: apakah cap waktu ulasan bercampur WIB dan UTC? ---
# Berkas 20 Nov dibuat di laptop; berkas 22 Nov 06.15 dibuat di GitHub (saat itu masih UTC).
A = "data/raw/mentah_2026-11-20_1910.csv"
B = "data/raw/mentah_2026-11-22_0615.csv"
print("\n[1] Perbandingan cap waktu ulasan yang sama di laptop dan di GitHub")
if os.path.exists(A) and os.path.exists(B):
    a, b = pd.read_csv(A), pd.read_csv(B)
    m = a.merge(b, on="reviewId", suffixes=("_laptop", "_cloud"))
    selisih = pd.to_datetime(m["at_laptop"]) - pd.to_datetime(m["at_cloud"])
    print("    Ulasan yang sama di dua pengambilan:", len(m))
    print("    Selisih cap waktu (laptop dikurangi cloud), lima nilai teratas:")
    print(selisih.value_counts().head(5).to_string())
else:
    print("    Berkas pembanding tidak ditemukan. Cek nama berkas di folder data/raw.")

# --- Pemeriksaan 2: mengapa ulasan terbaru di data berhenti lebih awal? ---
bersih = pd.read_csv(CLEAN_CSV, parse_dates=["at"])
print("\n[2] Enam pengambilan terakhir: waktu pengambilan (dari nama berkas) dan ulasan terbaru di dalamnya")
for f in berkas[-6:]:
    nama = os.path.basename(f)[len("mentah_"):-4]
    try:
        waktu = pd.to_datetime(nama, format="%Y-%m-%d_%H%M")
    except ValueError:
        continue
    d = pd.read_csv(f, parse_dates=["at"])
    jam = (waktu - d["at"].max()).total_seconds() / 3600
    print(f"    {nama}: ulasan terbaru {d['at'].max()} | usia saat diambil {jam:.1f} jam | {len(d)} ulasan")

terbaru = berkas[-1]
mentah = pd.read_csv(terbaru, parse_dates=["at"])
print("\n    Berkas mentah terbaru:", terbaru)
print("    Ulasan terbaru di mentah:", mentah["at"].max())
print("    Ulasan terbaru di data bersih:", bersih["at"].max())
hilang = mentah[~mentah["reviewId"].isin(bersih["reviewId"])]
print("    Ulasan mentah yang tidak ada di data bersih:", len(hilang))
if len(hilang):
    print("    Yang terbaru di antara itu:", hilang["at"].max())