"""
Uretim Cizelgeleme Optimizasyonu - Paralel Makine / Makespan Minimizasyonu
--------------------------------------------------------------------------
Problem (Endustri Muhendisligi klasigi - NP-zor):
    Elimizde M adet paralel ozdes tank (makine) ve N adet parca (is) var.
    Her parca herhangi bir tankta islem gorebilir ve tek bir tanka atanir.
    Amac: en gec biten tankin tamamlanma zamanini (MAKESPAN) minimize etmek.

Bu proje iki yaklasimi karsilastirir:
    1) MILP (Karma Tam Sayili Programlama) ile ENIYI (optimal) cozum  -> PuLP + CBC
    2) LPT (Longest Processing Time) sezgisel yontemi                 -> hizli ama optimal degil

Boylece matematiksel optimizasyonun sezgisel yonteme gore ne kazandirdigi gorulur.

Calistirma:
    python src/cizelgeleme.py
    python src/cizelgeleme.py --tank 4      # tank sayisini degistir
"""

import argparse
import os
import pandas as pd
import matplotlib.pyplot as plt
import pulp

VERI_YOLU = "veri/is_verileri.csv"
CIKTI_KLASORU = "cikti"


def veri_yukle(yol: str) -> pd.DataFrame:
    return pd.read_csv(yol)


# --------------------------------------------------------------------------
# 1) MILP ile eniyi cozum
# --------------------------------------------------------------------------
def milp_cozum(sureler: dict, tank_sayisi: int):
    """
    MILP modeli:
        x[j][m] = 1  eger parca j, tank m'ye atanirsa
        Cmax    >= her tankin toplam yuku
        min Cmax
    """
    parcalar = list(sureler.keys())
    tanklar = list(range(1, tank_sayisi + 1))

    model = pulp.LpProblem("Makespan_Minimizasyonu", pulp.LpMinimize)

    # Karar degiskenleri
    x = pulp.LpVariable.dicts("ata", (parcalar, tanklar), cat="Binary")
    cmax = pulp.LpVariable("Cmax", lowBound=0, cat="Continuous")

    # Amac: makespan'i minimize et
    model += cmax

    # Her parca tam olarak bir tanka atanir
    for j in parcalar:
        model += pulp.lpSum(x[j][m] for m in tanklar) == 1, f"atama_{j}"

    # Cmax her tankin yukunden buyuk/esit olmali
    for m in tanklar:
        model += (
            pulp.lpSum(sureler[j] * x[j][m] for j in parcalar) <= cmax,
            f"yuk_{m}",
        )

    model.solve(pulp.PULP_CBC_CMD(msg=False))

    atama = {m: [] for m in tanklar}
    for j in parcalar:
        for m in tanklar:
            if pulp.value(x[j][m]) is not None and pulp.value(x[j][m]) > 0.5:
                atama[m].append(j)

    return {
        "durum": pulp.LpStatus[model.status],
        "makespan": pulp.value(cmax),
        "atama": atama,
    }


# --------------------------------------------------------------------------
# 2) LPT sezgisel yontemi
# --------------------------------------------------------------------------
def lpt_cozum(sureler: dict, tank_sayisi: int):
    """
    LPT (Longest Processing Time): parcalari sureye gore buyukten kucuge sirala,
    her parcayi o an en az yuklu tanka ata. Hizli ama optimal olmayabilir.
    """
    tanklar = {m: [] for m in range(1, tank_sayisi + 1)}
    yukler = {m: 0 for m in range(1, tank_sayisi + 1)}

    for j in sorted(sureler, key=sureler.get, reverse=True):
        en_az = min(yukler, key=yukler.get)
        tanklar[en_az].append(j)
        yukler[en_az] += sureler[j]

    return {"makespan": max(yukler.values()), "atama": tanklar}


# --------------------------------------------------------------------------
# Gantt semasi
# --------------------------------------------------------------------------
def gantt_ciz(atama: dict, sureler: dict, baslik: str, dosya: str) -> None:
    os.makedirs(CIKTI_KLASORU, exist_ok=True)
    renkler = plt.cm.tab20.colors

    fig, ax = plt.subplots(figsize=(11, 5))
    for m, parcalar in atama.items():
        baslangic = 0
        for idx, j in enumerate(parcalar):
            sure = sureler[j]
            ax.barh(m, sure, left=baslangic, height=0.6,
                    color=renkler[(hash(j) % 20)], edgecolor="white")
            ax.text(baslangic + sure / 2, m, j, ha="center", va="center",
                    fontsize=7, color="white")
            baslangic += sure

    ax.set_yticks(list(atama.keys()))
    ax.set_yticklabels([f"Tank {m}" for m in atama.keys()])
    ax.set_xlabel("Zaman (dk)")
    ax.set_title(baslik)
    ax.grid(axis="x", alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{CIKTI_KLASORU}/{dosya}", dpi=120)
    plt.close()


def atama_yazdir(atama: dict, sureler: dict) -> None:
    for m, parcalar in atama.items():
        toplam = sum(sureler[j] for j in parcalar)
        print(f"  Tank {m}: {parcalar}  -> yuk {toplam} dk")


def main() -> None:
    ayristirici = argparse.ArgumentParser()
    ayristirici.add_argument("--tank", type=int, default=3, help="Tank (makine) sayisi")
    args = ayristirici.parse_args()

    df = veri_yukle(VERI_YOLU)
    sureler = dict(zip(df["parca_id"], df["islem_suresi_dk"]))
    toplam_yuk = sum(sureler.values())

    print("=" * 60)
    print(f"PROBLEM: {len(sureler)} parca, {args.tank} tank")
    print(f"Toplam islem yuku: {toplam_yuk} dk")
    print(f"Teorik alt sinir (yuk/tank): {toplam_yuk / args.tank:.1f} dk")
    print("=" * 60)

    # LPT sezgisel
    print("\n[1] LPT SEZGISEL YONTEM")
    lpt = lpt_cozum(sureler, args.tank)
    atama_yazdir(lpt["atama"], sureler)
    print(f"  >> LPT makespan: {lpt['makespan']} dk")
    gantt_ciz(lpt["atama"], sureler, f"LPT Sezgisel - Makespan: {lpt['makespan']} dk",
              "01_lpt_gantt.png")

    # MILP eniyi
    print("\n[2] MILP ENIYI (OPTIMAL) COZUM")
    milp = milp_cozum(sureler, args.tank)
    print(f"  Cozum durumu: {milp['durum']}")
    atama_yazdir(milp["atama"], sureler)
    print(f"  >> MILP makespan: {milp['makespan']:.0f} dk")
    gantt_ciz(milp["atama"], sureler, f"MILP Optimal - Makespan: {milp['makespan']:.0f} dk",
              "02_milp_gantt.png")

    # Karsilastirma
    iyilesme = lpt["makespan"] - milp["makespan"]
    yuzde = iyilesme / lpt["makespan"] * 100 if lpt["makespan"] else 0
    print("\n" + "=" * 60)
    print("KARSILASTIRMA")
    print("=" * 60)
    print(f"LPT makespan   : {lpt['makespan']} dk")
    print(f"MILP makespan  : {milp['makespan']:.0f} dk")
    print(f"Iyilesme       : {iyilesme:.0f} dk (%{yuzde:.1f})")
    print(f"Gantt semalari '{CIKTI_KLASORU}/' klasorune kaydedildi.")


if __name__ == "__main__":
    main()
