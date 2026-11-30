import glob
import os
import pandas as pd
from config import CLEAN_CSV

BATAS_UTC = "mentah_2026-11-28_1423.csv"  # berkas terakhir yang dibuat sebelum workflow memakai WIB
nama = os.path.basename
raw = sorted(glob.glob("data/raw/mentah_*.csv"))
laptop = [f for f in raw if nama(f).startswith(("mentah_2026-11-19", "mentah_2026-11-20"))]
cloud_utc = [f for f in raw if f not in laptop and nama(f) <= BATAS_UTC]

lebih_baru = [nama(f) for f in raw if nama(f) > BATAS_UTC]
if lebih_baru:
    print("PERHATIAN: ada berkas mentah setelah batas, periksa dulu:", lebih_baru)

ada_di_laptop = set(pd.concat([pd.read_csv(f, usecols=["reviewId"]) for f in laptop])["reviewId"])
awan = pd.concat([pd.read_csv(f, usecols=["reviewId", "at"]) for f in cloud_utc]).drop_duplicates("reviewId")
peta = dict(zip(awan["reviewId"], pd.to_datetime(awan["at"]) + pd.Timedelta(hours=7)))

d = pd.read_csv(CLEAN_CSV, parse_dates=["at"])
ubah = ~d["reviewId"].isin(ada_di_laptop) & d["reviewId"].isin(peta)
d.loc[ubah, "at"] = d.loc[ubah, "reviewId"].map(peta)
d.to_csv(CLEAN_CSV, index=False)
print(int(ubah.sum()), "ulasan dikoreksi dari UTC ke WIB (dari total", len(d), "baris)")
print("Ulasan terbaru sekarang:", d["at"].max())