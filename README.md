# 🏭 Üretim Çizelgeleme Optimizasyonu — Makespan Minimizasyonu (MILP)

> **Seviye:** 🔴 Zor
> **Alan:** Yöneylem Araştırması · Optimizasyon · Üretim Çizelgeleme
> **Araçlar:** Python · **PuLP (MILP)** · CBC çözücü · pandas · matplotlib

Yüzey işlem tesisinde farklı parçaların paralel tanklara dağıtılması problemini
**Karma Tam Sayılı Programlama (MILP)** ile çözen ileri seviye bir yöneylem
araştırması projesidir. Amaç, tüm parçalar tamamlandığında geçen toplam süreyi
(**makespan**) minimize etmektir — bu, klasik ve **NP-zor** bir problemdir.

> 💡 Bu proje, TUSAŞ bitirme projesindeki kurguyla doğrudan örtüşür: "kapasite
> planlama ve çizelgeleme kısıtlarını dikkate alarak, parça-askı dizilimlerini ve
> tanklardaki işlem sıralarını optimize eden matematiksel modeller" ve "birim
> zamandaki parça geçiş sayısını maksimize eden akış kurgusu". CV'deki **CPLEX**
> yetkinliğinin açık kaynak (PuLP/CBC) karşılığıdır.

---

## 🎯 Neyi Gösteriyor?

- Gerçek bir **MILP modeli** kurma (karar değişkenleri, amaç, kısıtlar)
- Endüstri standardı **PuLP** kütüphanesi + **CBC** çözücü kullanımı
- **Optimizasyon vs. sezgisel yöntem** karşılaştırması (MILP vs. LPT)
- **Gantt şeması** ile çizelgenin görselleştirilmesi
- Komut satırı parametresiyle esneklik (`--tank`)

## 🧮 Matematiksel Model

**Karar değişkenleri**
- `x[j][m] ∈ {0,1}` — parça *j*, tank *m*'ye atanırsa 1
- `Cmax ≥ 0` — makespan (en geç biten tankın süresi)

**Amaç**
```
min  Cmax
```

**Kısıtlar**
```
(1)  Σ_m x[j][m] = 1          her parça tam olarak bir tanka atanır
(2)  Σ_j p_j · x[j][m] ≤ Cmax  her tankın yükü makespan'i aşamaz
```

`p_j` = parça *j*'nin işlem süresi (dk).

## 🆚 İki Yaklaşım

| Yöntem | Açıklama | Sonuç |
|--------|----------|-------|
| **LPT** (Longest Processing Time) | Parçaları büyükten küçüğe sırala, her birini en boş tanka ata. Hızlı sezgisel. | Makespan **479 dk** |
| **MILP** (PuLP + CBC) | Problemi matematiksel olarak eniyi çöz. | Makespan **469 dk** (optimal) |

> Örnek çalıştırmada MILP, teorik alt sınıra (468,7 dk) ulaşarak sezgisel
> yönteme göre çizelgeyi **10 dk (~%2)** iyileştirdi. Daha dengesiz veri
> setlerinde bu fark çok daha büyük olabilir.

## 🗂️ Klasör Yapısı

```
04-uretim-cizelgeleme-optimizasyonu/
├── veri/
│   └── is_verileri.csv          # Sentetik parça + tip + ağırlık + işlem süresi
├── src/
│   ├── veri_uret.py             # Sentetik iş verisi üretir
│   ├── cizelgeleme.py           # MILP + LPT + Gantt karşılaştırması
│   └── ml_sure_tahmini.py       # 🤖 Süre tahmini (ML) → optimizasyona besleme
├── optimizasyon_defteri.ipynb   # 📓 İnteraktif Jupyter defteri (çıktılar gömülü)
├── cikti/                       # Gantt şemaları (script üretir)
├── requirements.txt
└── README.md
```

## 🚀 Nasıl Çalıştırılır?

```bash
pip install -r requirements.txt
python src/veri_uret.py               # (isteğe bağlı) veriyi yeniden üret
python src/cizelgeleme.py             # 3 tank ile çöz (varsayılan)
python src/cizelgeleme.py --tank 4    # tank sayısını değiştir
python src/ml_sure_tahmini.py         # 🤖 ML süre tahmini → optimizasyon
jupyter notebook optimizasyon_defteri.ipynb   # interaktif defter (isteğe bağlı)
```

Çıktı: `cikti/01_lpt_gantt.png` ve `cikti/02_milp_gantt.png` (Gantt şemaları).

## 🤖 İleri: Makine Öğrenmesi + Optimizasyon Hattı

Gerçek hayatta yeni bir parçanın tank işlem süresi her zaman önceden bilinmez.
`src/ml_sure_tahmini.py` şu hattı kurar:

1. **Tahmin:** Parça özelliklerinden (tip, ağırlık) işlem süresini bir
   **GradientBoosting** regresörüyle tahmin et (MAE ~7,5 dk · R² ~0,82).
2. **Optimize et:** Tahmini sürelerle MILP çizelgesi kur.
3. **Değerlendir:** Bu planı gerçek sürelerle ölçüp ideal (gerçek süreli) çözümle
   karşılaştır.

> Sonuç: İşlem süreleri önceden bilinmese bile, ML tahminleriyle kurulan çizelge
> ideale makul ölçüde yakın sonuç veriyor. Bu, **veri bilimi + yöneylem araştırması**
> birlikteliğinin güçlü bir örneğidir.

---

### 🔧 Geliştirme Fikirleri
- Sıraya bağlı **hazırlık süreleri** (sequence-dependent setup times) ekle
- Parçaların **teslim tarihleri**ni ekleyip toplam gecikmeyi (tardiness) minimize et
- Tankların **farklı hızlarda** olduğu (unrelated parallel machines) sürümü modelle
- Büyük örnekler için **OR-Tools CP-SAT** çözücüsüne geçiş yap
