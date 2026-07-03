"""
Sentetik is (job) verisi ureticisi - Cizelgeleme icin.
------------------------------------------------------
TUSAS bitirme projesine benzer bir kurgu: yuzey islem tesisinde farkli parcalar
(is) farkli tanklarda (paralel makine) islem gorur. Her parcanin bir islem
suresi vardir. Amac, tum parcalar tamamlandiginda gecen toplam sureyi (makespan)
minimize edecek sekilde parcalari tanklara dagitmaktir.

Veri tamamen sentetiktir. Sabit tohum ile tekrar uretilebilir.

Calistirma:
    python src/veri_uret.py
"""

import numpy as np
import pandas as pd

rng = np.random.default_rng(101)

PARCA_SAYISI = 18

# Her parca tipinin tipik bir taban islem suresi vardir (dk).
# Bu iliski sayesinde bir makine ogrenmesi modeli, parca ozelliklerinden
# islem suresini tahmin etmeyi ogrenebilir (bkz. src/ml_sure_tahmini.py).
tip_taban_sure = {
    "Govde": 90,
    "Kanat": 75,
    "Baglanti": 35,
    "Panel": 55,
    "Braket": 30,
}
parca_tipleri = list(tip_taban_sure.keys())

kayitlar = []
for i in range(1, PARCA_SAYISI + 1):
    tip = rng.choice(parca_tipleri)
    agirlik = round(float(rng.uniform(2, 40)), 1)  # kg

    # Islem suresi = tip tabani + agirlik etkisi + gurultu
    sure = tip_taban_sure[tip] + agirlik * 0.8 + rng.normal(0, 6)
    sure = int(max(20, sure))

    kayitlar.append(
        {
            "parca_id": f"P{i:02d}",
            "parca_tipi": tip,
            "agirlik_kg": agirlik,
            "islem_suresi_dk": sure,
        }
    )

df = pd.DataFrame(kayitlar)
cikti_yolu = "veri/is_verileri.csv"
df.to_csv(cikti_yolu, index=False, encoding="utf-8-sig")
print(f"{len(df)} parca uretildi -> {cikti_yolu}")
print(f"Toplam islem yuku: {df['islem_suresi_dk'].sum()} dk")
print(df.head(10))
