# 💪 Fitness Takip Sistemi

**Nesne Tabanlı Programlama (OOP) | Python 3.x | tkinter GUI**

Proje 7 — Üniversite Bitirme Ödevi kapsamında geliştirilmiş, birden fazla sporcu için antrenman kaydı, kalori takibi, BMI hesaplama, hedef yönetimi ve vücut ölçümü özelliklerine sahip masaüstü fitness uygulaması.

---

## 📋 İçindekiler

- [Özellikler](#-özellikler)
- [Sınıf Yapısı](#-sınıf-yapısı-oop-tasarımı)
- [Kurulum](#-kurulum)
- [Kullanım](#-kullanım)
- [Ekranlar](#-ekranlar)
- [Teknik Detaylar](#-teknik-detaylar)
- [Proje Yapısı](#-proje-yapısı)

---

## ✨ Özellikler

| Özellik | Açıklama |
|---|---|
| 👤 Sporcu Yönetimi | Birden fazla sporcu profili, BMI hesaplama (WHO sınıflandırması) |
| 🏃 Antrenman Kaydı | 8 antrenman türü, MET tabanlı kalori hesaplama, yoğunluk çarpanı |
| 📊 Dashboard | Anlık istatistikler, son antrenmanlar tablosu |
| 📈 İstatistikler | Tür dağılımı, haftalık bar grafik, son antrenman detayı |
| 🎯 Hedef Takibi | Kalori / antrenman sayısı / süre hedefleri, otomatik ilerleme güncellemesi |
| 📏 Vücut Ölçümü | Kilo, bel, kalça, göğüs ölçümü geçmişi, bel/kalça oranı hesaplama |

---

## 🏗 Sınıf Yapısı (OOP Tasarımı)

```
fitness_takip.py
│
├── Sporcu          ← Sporcu profili ve profil metodları
│   ├── bmi_hesapla()
│   ├── bmi_kategorisi()
│   ├── ilerleme_kaydet()
│   ├── toplam_kalori()
│   ├── toplam_sure()
│   └── haftalik_antrenman_sayisi()
│
├── Antrenman       ← Tek seans antrenman verisi
│   ├── MET_DEGERLERI  (sınıf sabiti)
│   ├── YOGUNLUK_CARPANI  (sınıf sabiti)
│   ├── kalori_hesapla()
│   └── antrenman_bilgisi()
│
├── Takip           ← İstatistik ve rapor motoru
│   ├── gunluk_ozet()
│   ├── haftalik_rapor()
│   └── toplam_istatistik()
│
├── Hedef  [EK ÖZELLİK]  ← Fitness hedef takibi
│   ├── ilerleme_guncelle()
│   ├── ilerleme_yuzdesi()
│   └── kalan_gun()
│
├── VucutOlcum  [EK ÖZELLİK]  ← Periyodik ölçüm geçmişi
│   └── bel_kalca_orani()
│
└── FitnessApp      ← tkinter GUI katmanı
    ├── _dashboard_goster()
    ├── _sporcular_goster()
    ├── _antrenman_goster()
    ├── _istatistik_goster()
    └── _hedefler_goster()
```

### Kalori Hesaplama Formülü

```
Kalori (kcal) = MET × kilo (kg) × süre (saat) × yoğunluk_çarpanı
```

| Antrenman Türü | MET Değeri |
|---|---|
| HIIT | 12.0 |
| Koşu | 10.0 |
| Yüzme | 8.0 |
| Bisiklet | 7.0 |
| Ağırlık Antrenmanı | 5.0 |
| Yürüyüş / Pilates | 4.0 |
| Yoga | 3.0 |

| Yoğunluk | Çarpan |
|---|---|
| Yüksek | ×1.3 |
| Orta | ×1.0 |
| Düşük | ×0.8 |

---

## 🚀 Kurulum

### Gereksinimler

- Python 3.9 veya üzeri
- tkinter (Python standart kütüphanesiyle birlikte gelir)

### Bağımlılık Kurulumu

Bu proje yalnızca Python standart kütüphanesi kullanır; `pip install` gerekmez.

```bash
# Python sürümünü kontrol et
python --version   # 3.9+ olmalı

# tkinter kurulu mu kontrol et
python -c "import tkinter; print('tkinter OK')"
```

> **Linux kullanıcıları için:** tkinter bazı dağıtımlarda ayrı kurulum gerektirir.
> ```bash
> # Ubuntu / Debian
> sudo apt-get install python3-tk
>
> # Fedora
> sudo dnf install python3-tkinter
> ```

### Projeyi Çalıştırma

```bash
# Repoyu klonla
git clone https://github.com/KULLANICI_ADI/fitness-takip-sistemi.git
cd fitness-takip-sistemi

# Uygulamayı başlat
python fitness_takip.py
```

---

## 🖥 Kullanım

### 1. Sporcu Ekleme
1. Sol menüden **👤 Sporcular** sekmesine girin.
2. Sağdaki forma ad, yaş, kilo, boy ve cinsiyet bilgilerini girin.
3. **✅ Sporcu Ekle** butonuna tıklayın.
4. BMI değeri ve kategorisi otomatik hesaplanarak gösterilir.

**Geçerli aralıklar:** Yaş 1–120 | Kilo 10–500 kg | Boy 50–300 cm

### 2. Antrenman Kaydetme
1. **🏃 Antrenman** sekmesine geçin.
2. Sporcu seçin, antrenman türü, süre (1–600 dk) ve yoğunluk belirleyin.
3. **💾 Antrenmanı Kaydet** butonuna basın.
4. Yakılan kalori anında hesaplanır; tanımlı hedefler otomatik güncellenir.

### 3. İstatistikleri Görüntüleme
1. **📈 İstatistikler** sekmesine girin.
2. Sporcu seçip **Göster** butonuna tıklayın.
3. Antrenman dağılımı, haftalık bar grafik ve son antrenman detayı görüntülenir.
4. Aynı ekranda **📏 Vücut Ölçümü Ekle** formuyla yeni ölçüm kaydedebilirsiniz.

### 4. Hedef Belirleme
1. **🎯 Hedefler** sekmesine girin.
2. Sporcu, başlık, hedef türü (Kalori / Antrenman Sayısı / Toplam Süre) ve hedef değeri girin.
3. **🎯 Hedef Ekle** butonuna basın.
4. Hedefler antrenman kaydedildikçe otomatik güncellenir; tamamlanan hedefler ✅ olarak işaretlenir.

---

## 🖼 Ekranlar

| Ekran | İçerik |
|---|---|
| 📊 Dashboard | Toplam antrenman / sporcu / kalori / süre kartları + son antrenmanlar tablosu |
| 👤 Sporcular | Kayıtlı sporcu listesi (ID, BMI, kategori) + yeni sporcu formu |
| 🏃 Antrenman | Antrenman türü / süre / yoğunluk formu, anlık kalori önizlemesi |
| 📈 İstatistikler | Özet kartlar, tür dağılımı, haftalık bar grafik, vücut ölçümü formu |
| 🎯 Hedefler | Aktif hedefler + ilerleme göstergesi + yeni hedef formu |

---

## 🔧 Teknik Detaylar

### Kullanılan Teknolojiler

| Teknoloji | Amaç |
|---|---|
| Python 3.9+ | Ana dil |
| tkinter | Grafik kullanıcı arayüzü |
| ttk (Themed Tk) | Gelişmiş widget'lar (Combobox, Treeview, Progressbar) |
| uuid | Benzersiz ID üretimi |
| datetime | Tarih işlemleri |
| typing.Optional | Python 3.9 uyumlu tip ipuçları |

### OOP Prensipleri

- **Encapsulation:** Her sınıf kendi verilerini ve metodlarını kapsüller. `Sporcu`, `Antrenman`, `Takip` birbirinden bağımsız çalışır.
- **Single Responsibility:** Her sınıfın tek bir sorumluluğu vardır. `Takip` yalnızca istatistik üretir, `FitnessApp` yalnızca GUI yönetir.
- **Composition:** `Sporcu` nesnesi içinde `Antrenman`, `VucutOlcum` ve `Hedef` listelerini barındırır.
- **Class Variables:** `MET_DEGERLERI` ve `YOGUNLUK_CARPANI` tüm `Antrenman` örneklerinde ortak kullanılan sınıf sabitleridir.

### Veri Yapıları

```python
# Her sporcu kendi verilerini liste olarak tutar
sporcu.antrenmanlar : list[Antrenman]    # Antrenman geçmişi
sporcu.olcumler     : list[VucutOlcum]  # Ölçüm geçmişi
sporcu.hedefler     : list[Hedef]       # Kişisel hedefler

# MET ve yoğunluk verileri dict ile yönetilir
Antrenman.MET_DEGERLERI     : dict[str, float]
Antrenman.YOGUNLUK_CARPANI  : dict[str, float]
```

### Validasyon Kuralları

| Alan | Kural |
|---|---|
| Sporcu yaşı | 1 – 120 |
| Sporcu kilosu | 10 – 500 kg |
| Sporcu boyu | 50 – 300 cm |
| Antrenman süresi | 1 – 600 dakika |
| Hedef değeri | 0'dan büyük sayısal değer |
| Vücut ölçümü kilosu | 10 – 500 kg |

---

## 📁 Proje Yapısı

```
fitness-takip-sistemi/
│
├── fitness_takip.py   ← Tüm kaynak kod (tek dosya)
└── README.md          ← Bu dosya
```

---

## 👥 Grup Bilgisi

| | |
|---|---|
| **Ders** | Nesne Tabanlı Programlama |
| **Proje No** | Proje 7 — Fitness Takip Sistemi |
| **Dil** | Python 3.x |
| **Arayüz** | tkinter (Grafik) |

---

## 📄 Lisans

Bu proje eğitim amaçlı geliştirilmiştir.
