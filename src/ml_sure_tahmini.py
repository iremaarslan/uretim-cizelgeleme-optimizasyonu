"""
Makine Ogrenmesi: Islem Suresi Tahmini + Optimizasyona Besleme
--------------------------------------------------------------
Gercek hayatta yeni bir parca icin tank islem suresi her zaman onceden bilinmez.
Bu script, parca ozelliklerinden (tip, agirlik) islem suresini TAHMIN eden bir
makine ogrenmesi modeli kurar; ardindan bu tahmini sureleri cizelgeleme
optimizasyonuna besleyerek "ML + Optimizasyon" hattini gosterir.

Akis:
    1) GradientBoosting regresor ile islem suresi tahmini (MAE, R2)
    2) Tahmini surelerle MILP cizelgeleme -> plan olustur
    3) Bu plani GERCEK surelerle degerlendir ve gercek-sure optimaliyle karsilastir

Calistirma:
    python src/ml_sure_tahmini.py
"""

import os
import sys
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import cross_val_predict
from sklearn.metrics import mean_absolute_error, r2_score

# Ayni klasordeki cizelgeleme modulunden MILP cozucusunu al
sys.path.insert(0, os.path.dirname(__file__))
from cizelgeleme import milp_cozum  # noqa: E402

VERI_YOLU = "veri/is_verileri.csv"
TANK_SAYISI = 3


def makespan_hesapla(atama: dict, gercek_sureler: dict) -> float:
    """Verilen atamanin GERCEK surelere gore makespan'ini hesaplar."""
    return max(sum(gercek_sureler[j] for j in parcalar) for parcalar in atama.values())


def main():
    df = pd.read_csv(VERI_YOLU)

    # --- 1) ML: islem suresi tahmini ---
    X = pd.get_dummies(df[["parca_tipi", "agirlik_kg"]], columns=["parca_tipi"])
    y = df["islem_suresi_dk"]

    model = GradientBoostingRegressor(random_state=42)
    # Kucuk veri: capraz dogrulama ile tahmin (her parca test disinde tahmin edilir)
    tahmin = cross_val_predict(model, X, y, cv=5)

    mae = mean_absolute_error(y, tahmin)
    r2 = r2_score(y, tahmin)
    print("=" * 60)
    print("ISLEM SURESI TAHMIN MODELI (GradientBoosting, 5-kat CV)")
    print("=" * 60)
    print(f"Ortalama Mutlak Hata (MAE): {mae:.1f} dk")
    print(f"R^2 skoru                 : {r2:.2f}")
    print(f"(Gercek sure ort: {y.mean():.1f} dk -> hata orani ~%{mae/y.mean()*100:.0f})\n")

    df["tahmini_sure"] = tahmin.round().astype(int)

    # --- 2) Tahmini surelerle cizelgele ---
    gercek_sureler = dict(zip(df["parca_id"], df["islem_suresi_dk"]))
    tahmini_sureler = dict(zip(df["parca_id"], df["tahmini_sure"]))

    plan_tahmin = milp_cozum(tahmini_sureler, TANK_SAYISI)
    plan_gercek = milp_cozum(gercek_sureler, TANK_SAYISI)

    # --- 3) Karsilastirma: tahmine dayali plan gercekte ne kadar iyi? ---
    ms_tahmin_plani_gercekte = makespan_hesapla(plan_tahmin["atama"], gercek_sureler)
    ms_gercek_optimal = plan_gercek["makespan"]

    print("=" * 60)
    print("ML TAHMINI -> OPTIMIZASYON SONUCU")
    print("=" * 60)
    print(f"Tahmini surelerle kurulan planin GERCEK makespan'i : {ms_tahmin_plani_gercekte:.0f} dk")
    print(f"Gercek sureler bilinseydi (ideal) makespan         : {ms_gercek_optimal:.0f} dk")
    fark = ms_tahmin_plani_gercekte - ms_gercek_optimal
    print(f"Fark (ML tahmininden kaynaklanan kayip)            : {fark:.0f} dk "
          f"(%{fark/ms_gercek_optimal*100:.1f})")
    print("\n=> Sonuc: Islem sureleri onceden bilinmese bile, ML tahminleriyle "
          "kurulan\n   cizelge makul bir sonuc veriyor. Aradaki fark tamamen "
          "tahmin hatasindan\n   kaynaklanir; daha fazla veri/ozellik ile fark azaltilabilir.")


if __name__ == "__main__":
    main()
