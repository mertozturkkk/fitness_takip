"""
=============================================================
FİTNESS TAKİP SİSTEMİ
Proje 7 - Nesne Tabanlı Programlama (OOP)
Python 3.x | tkinter GUI
=============================================================
Sınıflar:
  Sporcu       → Sporcu profili, BMI hesaplama
  Antrenman    → Antrenman kaydı, kalori hesaplama
  Takip        → İstatistik ve rapor üretimi
  Hedef        → Fitness hedefleri takibi        [YENİ]
  VucutOlcum   → Vücut ölçümleri geçmişi        [YENİ]
  FitnessApp   → tkinter GUI uygulaması
=============================================================
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, timedelta          # datetime class kullanılmıyor, kaldırıldı
from typing import Optional          # Python 3.9 uyumluluğu için
import uuid


# ╔══════════════════════════════════════════════════════════╗
# ║                   SPORCU SINIFI                          ║
# ╚══════════════════════════════════════════════════════════╝
class Sporcu:
    """
    Sporcu sınıfı: Sisteme kayıtlı sporcuların profilini yönetir.

    Özellikler (Attributes):
        sporcu_id    : Benzersiz 8 haneli ID (uuid ile otomatik üretilir)
        ad           : Sporcu adı soyadı
        yas          : Sporcu yaşı (yıl)
        kilo         : Sporcu kilosu (kg)
        boy          : Sporcu boyu (cm)
        cinsiyet     : "Erkek" / "Kadın" / "Belirtilmedi"
        antrenmanlar : Antrenman nesnelerinin listesi
        olcumler     : VucutOlcum nesnelerinin listesi
        hedefler     : Hedef nesnelerinin listesi
        kayit_tarihi : Sisteme kayıt tarihi
    """

    def __init__(self, ad: str, yas: int, kilo: float, boy: float,
                 cinsiyet: str = "Belirtilmedi"):
        # Benzersiz sporcu kimliği - uuid kullanarak üret
        self.sporcu_id: str = str(uuid.uuid4())[:8].upper()
        self.ad: str = ad
        self.yas: int = int(yas)
        self.kilo: float = float(kilo)
        self.boy: float = float(boy)
        self.cinsiyet: str = cinsiyet
        self.antrenmanlar: list = []   # Antrenman nesneleri
        self.olcumler: list = []       # VucutOlcum nesneleri
        self.hedefler: list = []       # Hedef nesneleri
        self.kayit_tarihi: date = date.today()

    # ── BMI Hesaplama ──────────────────────────────────────
    def bmi_hesapla(self) -> float:
        """
        Vücut Kitle İndeksi (BMI) hesaplar.
        Formül : kilo / (boy_metre²)
        Dönüş  : Float (ör. 23.4)
        """
        boy_metre = self.boy / 100          # cm → metre
        bmi = self.kilo / (boy_metre ** 2)
        return round(bmi, 2)

    def bmi_kategorisi(self) -> str:
        """
        BMI değerine göre WHO sınıflandırmasını döndürür.
        Dönüş : "Zayıf" | "Normal" | "Fazla Kilolu" | "Obez"
        """
        bmi = self.bmi_hesapla()
        if bmi < 18.5:
            return "Zayıf"
        elif bmi < 25.0:
            return "Normal"
        elif bmi < 30.0:
            return "Fazla Kilolu"
        else:
            return "Obez"

    # ── İlerleme Kaydet ────────────────────────────────────
    def ilerleme_kaydet(self, antrenman) -> None:
        """
        Sporcu antrenman geçmişine yeni bir Antrenman nesnesi ekler.
        Parametre: antrenman — Antrenman sınıfı örneği
        """
        if not isinstance(antrenman, Antrenman):
            raise TypeError("Yalnızca Antrenman nesnesi eklenebilir.")
        self.antrenmanlar.append(antrenman)

    # ── Genel İstatistikler ────────────────────────────────
    def toplam_kalori(self) -> int:
        """Tüm antrenmanlardan toplam yakılan kaloriyi döndürür."""
        return sum(a.kalori_hesapla() for a in self.antrenmanlar)

    def toplam_sure(self) -> int:
        """Tüm antrenmanların toplam süresini (dakika) döndürür."""
        return sum(a.sure for a in self.antrenmanlar)

    def haftalik_antrenman_sayisi(self) -> int:
        """Bu haftaki antrenman sayısını döndürür (Pazartesi-Pazar)."""
        bugun = date.today()
        # isocalendar()[1] → hafta numarası
        bu_hafta = bugun.isocalendar()[1]
        bu_yil   = bugun.year
        return sum(
            1 for a in self.antrenmanlar
            if (a.tarih.year == bu_yil and
                a.tarih.isocalendar()[1] == bu_hafta)
        )

    def __str__(self) -> str:
        return (f"Sporcu[{self.sporcu_id}] {self.ad} | "
                f"BMI: {self.bmi_hesapla()} ({self.bmi_kategorisi()})")

    def __repr__(self) -> str:
        return f"Sporcu(ad='{self.ad}', kilo={self.kilo}, boy={self.boy})"


# ╔══════════════════════════════════════════════════════════╗
# ║                 ANTRENMAN SINIFI                         ║
# ╚══════════════════════════════════════════════════════════╝
class Antrenman:
    """
    Antrenman sınıfı: Tek bir antrenman seansını temsil eder.

    Özellikler (Attributes):
        antrenman_id : Benzersiz ID
        tur          : Antrenman türü (Koşu, Yüzme, HIIT, ...)
        sure         : Süre — dakika cinsinden (int)
        yogunluk     : "Düşük" | "Orta" | "Yüksek"
        notlar       : İsteğe bağlı kullanıcı notları
        tarih        : date nesnesi (datetime.date)
        sporcu_kilo  : Kalori hesabı için sporcu ağırlığı
    """

    # Sınıf değişkeni: Her antrenman türü için MET değeri
    # MET (Metabolic Equivalent of Task): enerji harcama katsayısı
    MET_DEGERLERI: dict = {
        "Koşu":               10.0,
        "Yürüyüş":             4.0,
        "Yüzme":               8.0,
        "Bisiklet":            7.0,
        "Ağırlık Antrenmanı":  5.0,
        "HIIT":               12.0,
        "Yoga":                3.0,
        "Pilates":             4.0,
    }

    # Yoğunluk çarpanları
    YOGUNLUK_CARPANI: dict = {
        "Düşük":  0.8,
        "Orta":   1.0,
        "Yüksek": 1.3,
    }

    def __init__(self, tur: str, sure: int, sporcu_kilo: float,
                 yogunluk: str = "Orta", notlar: str = ""):
        self.antrenman_id: str   = str(uuid.uuid4())[:8].upper()
        self.tur: str            = tur
        self.sure: int           = int(sure)
        self.sporcu_kilo: float  = float(sporcu_kilo)
        self.yogunluk: str       = yogunluk
        self.notlar: str         = notlar
        self.tarih: date         = date.today()

    # ── Kalori Hesaplama ───────────────────────────────────
    def kalori_hesapla(self) -> int:
        """
        Yakılan kaloriyi hesaplar.
        Formül : MET × kilo(kg) × süre(saat) × yoğunluk_çarpanı
        Dönüş  : int (kcal)
        """
        met        = self.MET_DEGERLERI.get(self.tur, 5.0)
        carpan     = self.YOGUNLUK_CARPANI.get(self.yogunluk, 1.0)
        sure_saat  = self.sure / 60
        kalori     = met * self.sporcu_kilo * sure_saat * carpan
        return round(kalori)   # Tam sayıya yuvarla

    # ── Antrenman Bilgisi ──────────────────────────────────
    def antrenman_bilgisi(self) -> dict:
        """
        Antrenman detaylarını sözlük olarak döndürür.
        Dönüş: Dict[str, str]
        """
        return {
            "ID"       : self.antrenman_id,
            "Tür"      : self.tur,
            "Süre"     : f"{self.sure} dakika",
            "Yoğunluk" : self.yogunluk,
            "Kalori"   : f"{self.kalori_hesapla()} kcal",
            "Tarih"    : self.tarih.strftime("%d.%m.%Y"),
            "Notlar"   : self.notlar,
        }

    def __str__(self) -> str:
        return (f"[{self.tarih}] {self.tur} "
                f"— {self.sure} dk | {self.kalori_hesapla()} kcal")


# ╔══════════════════════════════════════════════════════════╗
# ║                   TAKİP SINIFI                           ║
# ╚══════════════════════════════════════════════════════════╝
class Takip:
    """
    Takip sınıfı: Sporcu ilerlemesini analiz eder ve raporlar üretir.

    Özellikler (Attributes):
        sporcu : Takip edilen Sporcu nesnesi
    """

    def __init__(self, sporcu: Sporcu):
        if not isinstance(sporcu, Sporcu):
            raise TypeError("Yalnızca Sporcu nesnesi kabul edilir.")
        self.sporcu: Sporcu = sporcu

    # ── Günlük Özet ────────────────────────────────────────
    def gunluk_ozet(self, tarih: date = None) -> dict:
        """
        Belirli bir güne ait antrenman özetini döndürür.
        Parametre : tarih — date nesnesi (varsayılan: bugün)
        Dönüş     : dict
        """
        if tarih is None:
            tarih = date.today()

        # O güne ait antrenmanları filtrele
        gunluk = [a for a in self.sporcu.antrenmanlar
                  if a.tarih == tarih]

        return {
            "tarih"            : tarih.strftime("%d.%m.%Y"),
            "antrenman_sayisi" : len(gunluk),
            "toplam_sure"      : sum(a.sure for a in gunluk),
            "toplam_kalori"    : sum(a.kalori_hesapla() for a in gunluk),
            "turleri"          : [a.tur for a in gunluk],
        }

    # ── Haftalık Rapor ─────────────────────────────────────
    def haftalik_rapor(self) -> list:
        """
        Son 7 günün günlük özetlerini liste olarak döndürür.
        Dönüş : List[dict]  — indeks 0 = en eski, -1 = bugün
        """
        rapor = []
        bugun = date.today()
        for i in range(6, -1, -1):           # 6 gün önceden bugüne
            tarih = bugun - timedelta(days=i)
            rapor.append(self.gunluk_ozet(tarih))
        return rapor

    # ── Toplam İstatistik ──────────────────────────────────
    def toplam_istatistik(self) -> dict:
        """
        Tüm zamanların istatistiklerini döndürür.
        Dönüş : dict
        """
        antrenmanlar = self.sporcu.antrenmanlar

        if not antrenmanlar:
            return {"mesaj": "Henüz antrenman kaydı bulunmuyor."}

        # Tür bazlı sayım
        tur_sayilari: dict = {}
        for a in antrenmanlar:
            tur_sayilari[a.tur] = tur_sayilari.get(a.tur, 0) + 1

        return {
            "toplam_antrenman" : len(antrenmanlar),
            "toplam_sure_dk"   : sum(a.sure for a in antrenmanlar),
            "toplam_kalori"    : sum(a.kalori_hesapla() for a in antrenmanlar),
            "ortalama_sure_dk" : round(
                sum(a.sure for a in antrenmanlar) / len(antrenmanlar)
            ),
            "en_cok_yapilan"   : max(tur_sayilari, key=tur_sayilari.get),
            "tur_dagilimi"     : tur_sayilari,
        }


# ╔══════════════════════════════════════════════════════════╗
# ║               HEDEF SINIFI  [YENİ ÖZELLİK]              ║
# ╚══════════════════════════════════════════════════════════╝
class Hedef:
    """
    Hedef sınıfı: Sporcunun fitness hedeflerini takip eder.
    ► Minimum kriterlere EK olarak eklenmiştir.

    Özellikler (Attributes):
        hedef_id       : Benzersiz ID
        baslik         : Hedef başlığı (ör. "Ayda 5 kez koş")
        hedef_turu     : Kalori Yakma | Antrenman Sayısı | Toplam Süre
        hedef_deger    : Ulaşılmak istenen sayısal değer
        mevcut_deger   : Anlık ilerleme değeri
        bitis_tarihi   : Son tarih
        tamamlandi     : bool
        olusturma_tarihi : Hedefin oluşturulma tarihi
    """

    HEDEF_TURLERI: list = [
        "Kalori Yakma (kcal)",
        "Antrenman Sayısı",
        "Toplam Süre (dk)",
    ]

    def __init__(self, baslik: str, hedef_turu: str,
                 hedef_deger: float, bitis_tarihi: date):
        self.hedef_id: str        = str(uuid.uuid4())[:8].upper()
        self.baslik: str          = baslik
        self.hedef_turu: str      = hedef_turu
        self.hedef_deger: float   = float(hedef_deger)
        self.mevcut_deger: float  = 0.0
        self.bitis_tarihi: date   = bitis_tarihi
        self.tamamlandi: bool     = False
        self.olusturma_tarihi: date = date.today()
        # DÜZELTME: _sporcu_id dışarıdan atanmadan önce varsayılan değer
        # tanımlandı. Eski kod bu attribute'u __init__'te tanımlamıyordu;
        # _antrenman_kaydet'te hasattr kontrolü olmadan erişilince
        # AttributeError fırlatıyordu.
        self._sporcu_id: str      = ""   # Sporcu bağlantısı sonradan set edilir

    # ── İlerleme Güncelle ──────────────────────────────────
    def ilerleme_guncelle(self, deger: float) -> None:
        """
        Hedefe yapılan ilerliği artırır.
        Parametre : deger — eklenen miktar (kalori, sayı veya dakika)
        """
        self.mevcut_deger = min(
            self.mevcut_deger + float(deger),
            self.hedef_deger           # Hedefe ulaşınca durdur
        )
        if self.mevcut_deger >= self.hedef_deger:
            self.tamamlandi = True     # Otomatik tamamlandı işareti

    # ── İlerleme Yüzdesi ───────────────────────────────────
    def ilerleme_yuzdesi(self) -> float:
        """
        0–100 arasında ilerleme yüzdesini döndürür.
        Dönüş : float (ör. 67.5)
        """
        if self.hedef_deger == 0:
            return 0.0
        yuzde = (self.mevcut_deger / self.hedef_deger) * 100
        return round(min(yuzde, 100.0), 1)

    # ── Kalan Gün ─────────────────────────────────────────
    def kalan_gun(self) -> int:
        """
        Bitiş tarihine kadar kalan gün sayısını döndürür.
        Dönüş : int (negatif olmaz, minimum 0)
        """
        fark = self.bitis_tarihi - date.today()
        return max(fark.days, 0)

    def __str__(self) -> str:
        return (f"Hedef[{self.hedef_id}] {self.baslik} "
                f"| %{self.ilerleme_yuzdesi()} | {self.kalan_gun()} gün kaldı")


# ╔══════════════════════════════════════════════════════════╗
# ║            VÜCUT ÖLÇÜM SINIFI  [YENİ ÖZELLİK]          ║
# ╚══════════════════════════════════════════════════════════╝
class VucutOlcum:
    """
    VucutOlcum sınıfı: Periyodik ölçüm verilerini saklar.
    ► Minimum kriterlere EK olarak eklenmiştir.

    Özellikler (Attributes):
        tarih  : Ölçüm tarihi (otomatik: bugün)
        kilo   : Kilo (kg)
        bel    : Bel çevresi (cm) — isteğe bağlı
        kalca  : Kalça çevresi (cm) — isteğe bağlı
        gogus  : Göğüs çevresi (cm) — isteğe bağlı
        notlar : Ek notlar
    """

    def __init__(self, kilo: float, bel: Optional[float] = None,
                 kalca: Optional[float] = None, gogus: Optional[float] = None,
                 notlar: str = ""):
        self.tarih: date                 = date.today()
        self.kilo: float                 = float(kilo)
        # DÜZELTME: 'if bel' yerine 'is not None' kullanıldı.
        # Eski kod: float(bel) if bel else None
        # Sorun: bel=0 girildiğinde Python 0'ı falsy sayar → None dönerdi.
        # Düzeltme: is not None kontrolü 0 değerini doğru yakalar.
        self.bel: Optional[float]   = float(bel)   if bel   is not None else None
        self.kalca: Optional[float] = float(kalca) if kalca is not None else None
        self.gogus: Optional[float] = float(gogus) if gogus is not None else None
        self.notlar: str            = notlar

    # ── Bel/Kalça Oranı ────────────────────────────────────
    def bel_kalca_orani(self) -> Optional[float]:
        """
        Bel/kalça oranını hesaplar (kardiyovasküler risk göstergesi).
        Dönüş : float veya None (değer eksikse)
        """
        if self.bel and self.kalca:
            return round(self.bel / self.kalca, 2)
        return None

    def __str__(self) -> str:
        return (f"[{self.tarih}] Kilo: {self.kilo}kg "
                f"| Bel: {self.bel}cm | Kalça: {self.kalca}cm")


# ╔══════════════════════════════════════════════════════════╗
# ║            FITNESS UYGULAMA SINIFI  (GUI)                ║
# ╚══════════════════════════════════════════════════════════╝
class FitnessApp:
    """
    FitnessApp sınıfı: tkinter tabanlı grafik arayüzü yönetir.

    Özellikler (Attributes):
        pencere    : Ana tkinter penceresi (Tk)
        sporcular  : Sistemdeki Sporcu nesnelerinin listesi
        antrenmanlar: Tüm Antrenman nesnelerinin listesi
        hedefler   : Tüm Hedef nesnelerinin listesi
    """

    # FIX: [-20:] magic number → adlandırılmış sınıf sabiti
    MAX_SON_ANTRENMAN: int = 20   # Dashboard'da gösterilecek max antrenman sayısı

    # ── Renk Paleti ────────────────────────────────────────
    RENKLER = {        "birincil"   : "#1D9E75",  # Teal yeşil
        "koyu"       : "#0F6E56",  # Koyu teal
        "acik"       : "#E1F5EE",  # Açık teal
        "arka_plan"  : "#F8FAFB",  # Çok açık gri
        "kart"       : "#FFFFFF",  # Beyaz kart
        "kenar"      : "#E0E7EF",  # Kenarlık
        "metin"      : "#1A2B3C",  # Koyu metin
        "ikincil"    : "#5F7A8A",  # Gri metin
        "tehlike"    : "#D85A30",  # Turuncu-kırmızı
        "uyari"      : "#BA7517",  # Amber
    }

    def __init__(self):
        # Veri yapıları
        self.sporcular: list    = []
        self.antrenmanlar: list = []
        self.hedefler: list     = []
        self.aktif_sporcu: Sporcu | None = None

        # tkinter penceresi
        self.pencere = tk.Tk()
        self.pencere.title("🏋️ Fitness Takip Sistemi")
        self.pencere.geometry("1000x700")
        self.pencere.configure(bg=self.RENKLER["arka_plan"])
        self.pencere.resizable(True, True)

        self._arayuz_olustur()     # GUI'yi oluştur
        self._ornek_veri_yukle()   # Demo veriler

    # ── Ana Arayüz Oluştur ─────────────────────────────────
    def _arayuz_olustur(self) -> None:
        """Ana pencere düzenini (layout) oluşturur."""

        # ── Sol Panel (Navigasyon) ──
        self.sol_panel = tk.Frame(
            self.pencere, bg=self.RENKLER["koyu"],
            width=200
        )
        self.sol_panel.pack(side=tk.LEFT, fill=tk.Y)
        self.sol_panel.pack_propagate(False)

        # Logo alanı
        logo_frame = tk.Frame(self.sol_panel, bg=self.RENKLER["koyu"])
        logo_frame.pack(fill=tk.X, pady=20, padx=15)
        tk.Label(logo_frame, text="💪 FITNESS",
                 bg=self.RENKLER["koyu"], fg="white",
                 font=("Arial", 14, "bold")).pack()
        tk.Label(logo_frame, text="TAKİP SİSTEMİ",
                 bg=self.RENKLER["koyu"], fg=self.RENKLER["acik"],
                 font=("Arial", 8)).pack()

        # Ayırıcı çizgi
        tk.Frame(self.sol_panel, bg="#0a4d3d", height=1).pack(fill=tk.X)

        # Navigasyon menüsü
        self.nav_butonlari: list = []
        menu_items = [
            ("📊  Dashboard",     self._dashboard_goster),
            ("👤  Sporcular",     self._sporcular_goster),
            ("🏃  Antrenman",     self._antrenman_goster),
            ("📈  İstatistikler", self._istatistik_goster),
            ("🎯  Hedefler",      self._hedefler_goster),
        ]

        for metin, komut in menu_items:
            btn = tk.Button(
                self.sol_panel, text=metin, anchor="w",
                bg=self.RENKLER["koyu"], fg="white",
                relief="flat", font=("Arial", 10),
                padx=20, pady=10, cursor="hand2",
                activebackground=self.RENKLER["birincil"],
                activeforeground="white",
                command=komut
            )
            btn.pack(fill=tk.X)
            self.nav_butonlari.append(btn)

        # ── Ana İçerik Alanı ──
        self.icerik = tk.Frame(
            self.pencere, bg=self.RENKLER["arka_plan"]
        )
        self.icerik.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Varsayılan ekranı göster
        self._dashboard_goster()

    # ── İçerik Temizle ────────────────────────────────────
    def _icerik_temizle(self) -> None:
        """Mevcut içerik alanını temizler."""
        for widget in self.icerik.winfo_children():
            widget.destroy()

    # ── Kart Widget'ı ─────────────────────────────────────
    def _kart(self, parent, row=0, col=0, rowspan=1,
              colspan=1, padx=8, pady=8) -> tk.Frame:
        """Yeniden kullanılabilir beyaz kart çerçevesi oluşturur."""
        kart = tk.Frame(
            parent,
            bg=self.RENKLER["kart"],
            relief="flat",
            bd=1
        )
        kart.grid(row=row, column=col, rowspan=rowspan,
                  columnspan=colspan, sticky="nsew",
                  padx=padx, pady=pady)
        return kart

    # ════════════════════════════════════════════════════════
    # DASHBOARD EKRANI
    # ════════════════════════════════════════════════════════
    def _dashboard_goster(self) -> None:
        """Dashboard ana ekranını oluşturur."""
        self._icerik_temizle()

        # Başlık
        baslik = tk.Frame(self.icerik, bg=self.RENKLER["arka_plan"])
        baslik.pack(fill=tk.X, padx=20, pady=(15, 5))
        tk.Label(baslik, text="📊 Genel Bakış",
                 font=("Arial", 16, "bold"),
                 bg=self.RENKLER["arka_plan"],
                 fg=self.RENKLER["metin"]).pack(side=tk.LEFT)

        # İstatistik kartları
        kart_frame = tk.Frame(self.icerik, bg=self.RENKLER["arka_plan"])
        kart_frame.pack(fill=tk.X, padx=20, pady=10)

        # Tüm istatistikleri hesapla
        toplam_antrenman = len(self.antrenmanlar)
        toplam_kalori    = sum(a.kalori_hesapla() for a in self.antrenmanlar)
        toplam_sure      = sum(a.sure for a in self.antrenmanlar)
        sporcu_sayisi    = len(self.sporcular)

        stat_veriler = [
            ("Toplam Antrenman", str(toplam_antrenman), "seans",     "🏋️"),
            ("Sporcu Sayısı",    str(sporcu_sayisi),    "kişi",      "👥"),
            ("Yakılan Kalori",   f"{toplam_kalori:,}",  "kcal",      "🔥"),
            ("Toplam Süre",      str(toplam_sure),      "dakika",    "⏱️"),
        ]

        for i, (etiket, deger, birim, ikon) in enumerate(stat_veriler):
            kart = tk.Frame(kart_frame, bg=self.RENKLER["kart"],
                            relief="solid", bd=1)
            kart.grid(row=0, column=i, padx=6, sticky="nsew")
            kart_frame.columnconfigure(i, weight=1)

            tk.Label(kart, text=ikon, font=("Arial", 20),
                     bg=self.RENKLER["kart"]).pack(pady=(12, 2))
            tk.Label(kart, text=deger,
                     font=("Arial", 20, "bold"),
                     fg=self.RENKLER["birincil"],
                     bg=self.RENKLER["kart"]).pack()
            tk.Label(kart, text=birim,
                     font=("Arial", 9),
                     fg=self.RENKLER["ikincil"],
                     bg=self.RENKLER["kart"]).pack()
            tk.Label(kart, text=etiket,
                     font=("Arial", 10),
                     fg=self.RENKLER["metin"],
                     bg=self.RENKLER["kart"]).pack(pady=(2, 12))

        # Son antrenmanlar — FIX: tk.Frame yerine self._kart() kullanıldı.
        # _kart() metodu tanımlanmış ama hiç çağrılmıyordu (ölü kod).
        # Şimdi dashboard kart çerçevesi için aktif olarak kullanılıyor.
        # FIX: [-20:] magic number → MAX_SON_ANTRENMAN sınıf sabiti ile değiştirildi.
        son_grid = tk.Frame(self.icerik, bg=self.RENKLER["arka_plan"])
        son_grid.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        son_grid.columnconfigure(0, weight=1)
        son_grid.rowconfigure(0, weight=1)
        son_frame = self._kart(son_grid, row=0, col=0, padx=0, pady=0)

        tk.Label(son_frame, text="Son Antrenmanlar",
                 font=("Arial", 12, "bold"),
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["metin"],
                 pady=8, padx=12, anchor="w").pack(fill=tk.X)
        tk.Frame(son_frame, bg=self.RENKLER["kenar"],
                 height=1).pack(fill=tk.X)

        # Treeview tablosu
        sutunlar = ("Sporcu", "Tür", "Süre", "Yoğunluk", "Kalori", "Tarih")
        tablo = ttk.Treeview(son_frame, columns=sutunlar,
                             show="headings", height=10)
        for s in sutunlar:
            tablo.heading(s, text=s)
            tablo.column(s, width=120, anchor="center")

        # Son MAX_SON_ANTRENMAN antrenmanı göster
        for a in reversed(self.antrenmanlar[-self.MAX_SON_ANTRENMAN:]):
            sporcu = next((sp for sp in self.sporcular
                           if a in sp.antrenmanlar), None)
            ad = sporcu.ad if sporcu else "—"
            tablo.insert("", "end", values=(
                ad, a.tur, f"{a.sure} dk",
                a.yogunluk, f"{a.kalori_hesapla()} kcal",
                a.tarih.strftime("%d.%m.%Y")
            ))

        sb = ttk.Scrollbar(son_frame, orient="vertical",
                           command=tablo.yview)
        tablo.configure(yscrollcommand=sb.set)
        tablo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

    # ════════════════════════════════════════════════════════
    # SPORCULAR EKRANI
    # ════════════════════════════════════════════════════════
    def _sporcular_goster(self) -> None:
        """Sporcu listesi ve yeni sporcu ekleme formunu gösterir."""
        self._icerik_temizle()

        baslik = tk.Frame(self.icerik, bg=self.RENKLER["arka_plan"])
        baslik.pack(fill=tk.X, padx=20, pady=(15, 5))
        tk.Label(baslik, text="👤 Sporcu Yönetimi",
                 font=("Arial", 16, "bold"),
                 bg=self.RENKLER["arka_plan"],
                 fg=self.RENKLER["metin"]).pack(side=tk.LEFT)

        iki_sutun = tk.Frame(self.icerik, bg=self.RENKLER["arka_plan"])
        iki_sutun.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        iki_sutun.columnconfigure(0, weight=3)
        iki_sutun.columnconfigure(1, weight=2)
        iki_sutun.rowconfigure(0, weight=1)

        # ── Sol: Sporcu Listesi ──
        liste_frame = tk.Frame(iki_sutun, bg=self.RENKLER["kart"],
                               relief="solid", bd=1)
        liste_frame.grid(row=0, column=0, sticky="nsew",
                         padx=(0, 8), pady=5)

        tk.Label(liste_frame, text="Kayıtlı Sporcular",
                 font=("Arial", 11, "bold"),
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["metin"],
                 padx=12, pady=8, anchor="w").pack(fill=tk.X)
        tk.Frame(liste_frame, bg=self.RENKLER["kenar"],
                 height=1).pack(fill=tk.X)

        sutunlar = ("ID", "Ad", "Yaş", "Kilo", "Boy", "BMI", "Kategori")
        liste = ttk.Treeview(liste_frame, columns=sutunlar,
                             show="headings", height=15)
        for s in sutunlar:
            liste.heading(s, text=s)
            liste.column(s, width=80, anchor="center")
        liste.column("Ad", width=130)

        for sp in self.sporcular:
            liste.insert("", "end", values=(
                sp.sporcu_id, sp.ad, sp.yas,
                f"{sp.kilo} kg", f"{sp.boy} cm",
                sp.bmi_hesapla(), sp.bmi_kategorisi()
            ))
        liste.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        # ── Sağ: Sporcu Ekleme Formu ──
        form_frame = tk.Frame(iki_sutun, bg=self.RENKLER["kart"],
                              relief="solid", bd=1)
        form_frame.grid(row=0, column=1, sticky="nsew", pady=5)

        tk.Label(form_frame, text="Yeni Sporcu Ekle",
                 font=("Arial", 11, "bold"),
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["metin"],
                 padx=12, pady=8, anchor="w").pack(fill=tk.X)
        tk.Frame(form_frame, bg=self.RENKLER["kenar"],
                 height=1).pack(fill=tk.X)

        form_ic = tk.Frame(form_frame, bg=self.RENKLER["kart"])
        form_ic.pack(padx=15, pady=10, fill=tk.BOTH)

        # Form alanları
        alanlar = [("Ad Soyad:", "ad"),
                   ("Yaş:",      "yas"),
                   ("Kilo (kg):","kilo"),
                   ("Boy (cm):", "boy")]
        self._form_girdi: dict = {}

        for etiket, anahtar in alanlar:
            tk.Label(form_ic, text=etiket,
                     font=("Arial", 10),
                     bg=self.RENKLER["kart"],
                     fg=self.RENKLER["ikincil"],
                     anchor="w").pack(fill=tk.X, pady=(6, 1))
            girdi = tk.Entry(form_ic, font=("Arial", 11), bd=1,
                             relief="solid")
            girdi.pack(fill=tk.X, ipady=4)
            self._form_girdi[anahtar] = girdi

        # Cinsiyet seçimi
        tk.Label(form_ic, text="Cinsiyet:",
                 font=("Arial", 10),
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["ikincil"],
                 anchor="w").pack(fill=tk.X, pady=(6, 1))
        self._cinsiyet_var = tk.StringVar(value="Erkek")
        cinsiyet_menu = ttk.Combobox(
            form_ic, textvariable=self._cinsiyet_var,
            values=["Erkek", "Kadın", "Belirtilmedi"],
            state="readonly"
        )
        cinsiyet_menu.pack(fill=tk.X, ipady=2)

        # Ekle butonu
        tk.Button(
            form_ic, text="✅  Sporcu Ekle",
            font=("Arial", 11, "bold"),
            bg=self.RENKLER["birincil"], fg="white",
            relief="flat", cursor="hand2",
            pady=8,
            command=self._sporcu_kaydet
        ).pack(fill=tk.X, pady=(15, 5))

    # ── Sporcu Kaydet ─────────────────────────────────────
    def _sporcu_kaydet(self) -> None:
        """Form verilerinden yeni Sporcu nesnesi oluşturur ve kaydeder."""
        try:
            ad = self._form_girdi["ad"].get().strip()
            if not ad:
                raise ValueError("Ad alanı boş olamaz!")

            # FIX: Her alan için ayrı try/except + aralık kontrolü eklendi.
            # Eski kod: int(yas) doğrudan çağrılıyordu, harf girilince
            # Python'ın genel "invalid literal for int()" mesajı çıkıyordu.
            # Ayrıca -5, 0 veya 999 gibi mantıksız değerler kabul ediliyordu.
            yas_str = self._form_girdi["yas"].get().strip()
            try:
                yas = int(yas_str)
            except ValueError:
                raise ValueError(f"Yaş sayısal bir değer olmalıdır (girilen: '{yas_str}')!")
            if not (1 <= yas <= 120):
                raise ValueError(f"Yaş 1 ile 120 arasında olmalıdır (girilen: {yas})!")

            kilo_str = self._form_girdi["kilo"].get().strip()
            try:
                kilo = float(kilo_str)
            except ValueError:
                raise ValueError(f"Kilo sayısal bir değer olmalıdır (girilen: '{kilo_str}')!")
            if not (10.0 <= kilo <= 500.0):
                raise ValueError(f"Kilo 10 ile 500 kg arasında olmalıdır (girilen: {kilo})!")

            boy_str = self._form_girdi["boy"].get().strip()
            try:
                boy = float(boy_str)
            except ValueError:
                raise ValueError(f"Boy sayısal bir değer olmalıdır (girilen: '{boy_str}')!")
            if not (50.0 <= boy <= 300.0):
                raise ValueError(f"Boy 50 ile 300 cm arasında olmalıdır (girilen: {boy})!")

            cinsiyet = self._cinsiyet_var.get()

            # Yeni Sporcu nesnesi oluştur
            yeni_sporcu = Sporcu(ad, yas, kilo, boy, cinsiyet)
            self.sporcular.append(yeni_sporcu)
            self.aktif_sporcu = yeni_sporcu

            messagebox.showinfo(
                "Başarılı",
                f"{yeni_sporcu.ad} sisteme eklendi!\n"
                f"BMI: {yeni_sporcu.bmi_hesapla()} "
                f"({yeni_sporcu.bmi_kategorisi()})"
            )
            self._sporcular_goster()   # Ekranı yenile

        except ValueError as e:
            messagebox.showerror("Hata", str(e))

    # ════════════════════════════════════════════════════════
    # ANTRENMAN EKLEME EKRANI
    # ════════════════════════════════════════════════════════
    def _antrenman_goster(self) -> None:
        """Antrenman kayıt formunu gösterir."""
        self._icerik_temizle()

        if not self.sporcular:
            messagebox.showwarning("Uyarı",
                                   "Önce en az bir sporcu ekleyin!")
            self._sporcular_goster()
            return

        baslik = tk.Frame(self.icerik, bg=self.RENKLER["arka_plan"])
        baslik.pack(fill=tk.X, padx=20, pady=(15, 5))
        tk.Label(baslik, text="🏃 Antrenman Kaydet",
                 font=("Arial", 16, "bold"),
                 bg=self.RENKLER["arka_plan"],
                 fg=self.RENKLER["metin"]).pack(side=tk.LEFT)

        # Ana form kartı
        form_kart = tk.Frame(self.icerik, bg=self.RENKLER["kart"],
                             relief="solid", bd=1)
        form_kart.pack(fill=tk.X, padx=20, pady=10)

        ic = tk.Frame(form_kart, bg=self.RENKLER["kart"])
        ic.pack(padx=20, pady=15, fill=tk.BOTH)
        ic.columnconfigure((0, 1), weight=1)

        # Sporcu seçimi
        tk.Label(ic, text="Sporcu:",
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["ikincil"],
                 font=("Arial", 10)).grid(row=0, column=0,
                                          sticky="w", pady=(0, 2))
        self._a_sporcu = tk.StringVar()
        sporcu_adlari = [sp.ad for sp in self.sporcular]
        if self.aktif_sporcu:
            self._a_sporcu.set(self.aktif_sporcu.ad)
        sporcu_cb = ttk.Combobox(
            ic, textvariable=self._a_sporcu,
            values=sporcu_adlari, state="readonly"
        )
        sporcu_cb.grid(row=1, column=0, sticky="ew",
                       padx=(0, 10), ipady=3)

        # Antrenman türü
        tk.Label(ic, text="Tür:",
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["ikincil"],
                 font=("Arial", 10)).grid(row=0, column=1,
                                          sticky="w", pady=(0, 2))
        self._a_tur = tk.StringVar(value="Koşu")
        tur_cb = ttk.Combobox(
            ic, textvariable=self._a_tur,
            values=list(Antrenman.MET_DEGERLERI.keys()),
            state="readonly"
        )
        tur_cb.grid(row=1, column=1, sticky="ew", ipady=3)

        # Süre
        tk.Label(ic, text="Süre (dakika):",
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["ikincil"],
                 font=("Arial", 10)).grid(row=2, column=0,
                                          sticky="w",
                                          pady=(10, 2))
        self._a_sure = tk.Entry(ic, font=("Arial", 11),
                                 bd=1, relief="solid")
        self._a_sure.grid(row=3, column=0, sticky="ew",
                           padx=(0, 10), ipady=4)

        # Yoğunluk
        tk.Label(ic, text="Yoğunluk:",
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["ikincil"],
                 font=("Arial", 10)).grid(row=2, column=1,
                                          sticky="w", pady=(10, 2))
        self._a_yogunluk = tk.StringVar(value="Orta")
        yogunluk_cb = ttk.Combobox(
            ic, textvariable=self._a_yogunluk,
            values=list(Antrenman.YOGUNLUK_CARPANI.keys()),
            state="readonly"
        )
        yogunluk_cb.grid(row=3, column=1, sticky="ew", ipady=3)

        # Notlar
        tk.Label(ic, text="Notlar (isteğe bağlı):",
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["ikincil"],
                 font=("Arial", 10)).grid(row=4, column=0,
                                          columnspan=2, sticky="w",
                                          pady=(10, 2))
        self._a_notlar = tk.Entry(ic, font=("Arial", 11),
                                   bd=1, relief="solid")
        self._a_notlar.grid(row=5, column=0, columnspan=2,
                             sticky="ew", ipady=4)

        # Kaydet butonu
        tk.Button(
            ic, text="💾  Antrenmanı Kaydet",
            font=("Arial", 11, "bold"),
            bg=self.RENKLER["birincil"], fg="white",
            relief="flat", cursor="hand2", pady=8,
            command=self._antrenman_kaydet
        ).grid(row=6, column=0, columnspan=2, sticky="ew",
               pady=(15, 0))

    # ── Antrenman Kaydet ──────────────────────────────────
    def _antrenman_kaydet(self) -> None:
        """
        Form verilerinden Antrenman nesnesi oluşturur,
        ilgili Sporcu'ya ekler, Hedefleri günceller.
        """
        try:
            sporcu_ad = self._a_sporcu.get()
            tur       = self._a_tur.get()
            yogunluk  = self._a_yogunluk.get()
            notlar    = self._a_notlar.get()

            # FIX: int() doğrudan çağrılmak yerine ayrı try/except + üst sınır eklendi.
            # Eski kod: int(self._a_sure.get()) — harf girilince belirsiz hata mesajı,
            # 9999 gibi mantıksız değerler de kabul ediliyordu.
            sure_str = self._a_sure.get().strip()
            try:
                sure = int(sure_str)
            except ValueError:
                raise ValueError(f"Süre tam sayı olmalıdır (girilen: '{sure_str}')!")
            if sure <= 0:
                raise ValueError("Süre 0'dan büyük olmalıdır!")
            if sure > 600:
                raise ValueError(f"Süre en fazla 600 dakika (10 saat) olabilir (girilen: {sure})!")

            # Sporcu bul
            sporcu = next(
                (sp for sp in self.sporcular if sp.ad == sporcu_ad),
                None
            )
            if not sporcu:
                raise ValueError("Geçerli bir sporcu seçin!")

            # Antrenman nesnesi oluştur
            antrenman = Antrenman(tur, sure, sporcu.kilo,
                                  yogunluk, notlar)
            sporcu.ilerleme_kaydet(antrenman)   # Sporcu metodunu çağır
            self.antrenmanlar.append(antrenman) # Global listeye ekle

            # Hedefleri otomatik güncelle (Takip sınıfı mantığı)
            # DÜZELTME: _sporcu_id artık Hedef.__init__'te tanımlı (varsayılan ""),
            # bu sayede AttributeError oluşmaz. Yine de güvenli karşılaştırma yapılır.
            for h in self.hedefler:
                if h._sporcu_id == sporcu.sporcu_id:
                    if h.hedef_turu == "Kalori Yakma (kcal)":
                        h.ilerleme_guncelle(antrenman.kalori_hesapla())
                    elif h.hedef_turu == "Antrenman Sayısı":
                        h.ilerleme_guncelle(1)
                    elif h.hedef_turu == "Toplam Süre (dk)":
                        h.ilerleme_guncelle(antrenman.sure)

            kalori = antrenman.kalori_hesapla()
            messagebox.showinfo(
                "Antrenman Kaydedildi! 🎉",
                f"Tür     : {tur}\n"
                f"Süre    : {sure} dakika\n"
                f"Kalori  : {kalori} kcal\n"
                f"Sporcu  : {sporcu.ad}"
            )
            self._antrenman_goster()    # Formu sıfırla

        except ValueError as e:
            messagebox.showerror("Hata", str(e))

    # ════════════════════════════════════════════════════════
    # İSTATİSTİK EKRANI
    # ════════════════════════════════════════════════════════
    def _istatistik_goster(self) -> None:
        """İstatistik ve ilerleme ekranını gösterir."""
        self._icerik_temizle()

        baslik = tk.Frame(self.icerik, bg=self.RENKLER["arka_plan"])
        baslik.pack(fill=tk.X, padx=20, pady=(15, 5))
        tk.Label(baslik, text="📈 İstatistikler",
                 font=("Arial", 16, "bold"),
                 bg=self.RENKLER["arka_plan"],
                 fg=self.RENKLER["metin"]).pack(side=tk.LEFT)

        if not self.sporcular:
            tk.Label(self.icerik, text="Henüz sporcu eklenmedi.",
                     font=("Arial", 12),
                     bg=self.RENKLER["arka_plan"],
                     fg=self.RENKLER["ikincil"]).pack(pady=40)
            return

        # Sporcu seçimi
        ust_frame = tk.Frame(self.icerik,
                             bg=self.RENKLER["arka_plan"])
        ust_frame.pack(fill=tk.X, padx=20, pady=5)
        tk.Label(ust_frame, text="Sporcu Seçin:",
                 bg=self.RENKLER["arka_plan"],
                 fg=self.RENKLER["metin"],
                 font=("Arial", 10)).pack(side=tk.LEFT, padx=(0, 8))
        self._ist_sporcu = tk.StringVar(
            value=self.sporcular[0].ad if self.sporcular else ""
        )
        ttk.Combobox(
            ust_frame, textvariable=self._ist_sporcu,
            values=[sp.ad for sp in self.sporcular],
            state="readonly", width=25
        ).pack(side=tk.LEFT)
        tk.Button(
            ust_frame, text="Göster",
            bg=self.RENKLER["birincil"], fg="white",
            relief="flat", padx=15, cursor="hand2",
            command=self._sporcu_istatistik_goster
        ).pack(side=tk.LEFT, padx=8)

        self._ist_icerik = tk.Frame(
            self.icerik, bg=self.RENKLER["arka_plan"]
        )
        self._ist_icerik.pack(fill=tk.BOTH, expand=True,
                              padx=20, pady=5)
        self._sporcu_istatistik_goster()

    def _sporcu_istatistik_goster(self) -> None:
        """Seçilen sporcunun istatistiklerini hesaplar ve gösterir."""
        # FIX: _ist_icerik yalnızca _istatistik_goster() içinde oluşturuluyor.
        # Eğer bu metod başka bir yerden çağrılırsa AttributeError fırlatırdı.
        # hasattr guard eklenerek dışarıdan güvenli çağrı sağlandı.
        if not hasattr(self, '_ist_icerik'):
            return
        for w in self._ist_icerik.winfo_children():
            w.destroy()

        sporcu_ad = self._ist_sporcu.get()
        sporcu = next(
            (sp for sp in self.sporcular if sp.ad == sporcu_ad),
            None
        )
        if not sporcu:
            return

        # Takip sınıfı ile istatistik al
        takip = Takip(sporcu)
        ist   = takip.toplam_istatistik()

        if "mesaj" in ist:
            tk.Label(self._ist_icerik, text=ist["mesaj"],
                     font=("Arial", 11),
                     bg=self.RENKLER["arka_plan"],
                     fg=self.RENKLER["ikincil"]).pack(pady=20)
            return

        # İstatistik kartları
        kart_f = tk.Frame(self._ist_icerik,
                          bg=self.RENKLER["arka_plan"])
        kart_f.pack(fill=tk.X, pady=8)

        stat_list = [
            ("Antrenman",   ist["toplam_antrenman"],    "seans"),
            ("Toplam Süre", ist["toplam_sure_dk"],       "dk"),
            ("Toplam Kal.", ist["toplam_kalori"],        "kcal"),
            ("Ort. Süre",   ist["ortalama_sure_dk"],     "dk/seans"),
            ("BMI",         sporcu.bmi_hesapla(),        sporcu.bmi_kategorisi()),
        ]

        for i, (etiket, deger, birim) in enumerate(stat_list):
            k = tk.Frame(kart_f, bg=self.RENKLER["kart"],
                         relief="solid", bd=1)
            k.grid(row=0, column=i, padx=5, sticky="nsew")
            kart_f.columnconfigure(i, weight=1)
            tk.Label(k, text=str(deger),
                     font=("Arial", 16, "bold"),
                     fg=self.RENKLER["birincil"],
                     bg=self.RENKLER["kart"]).pack(pady=(10, 0))
            tk.Label(k, text=birim,
                     font=("Arial", 8),
                     fg=self.RENKLER["ikincil"],
                     bg=self.RENKLER["kart"]).pack()
            tk.Label(k, text=etiket,
                     font=("Arial", 9),
                     fg=self.RENKLER["metin"],
                     bg=self.RENKLER["kart"]).pack(pady=(0, 10))

        # Tür dağılımı
        dagil_f = tk.Frame(self._ist_icerik,
                           bg=self.RENKLER["kart"],
                           relief="solid", bd=1)
        dagil_f.pack(fill=tk.BOTH, expand=True, pady=8)

        tk.Label(dagil_f, text=f"Antrenman Dağılımı — En çok: {ist['en_cok_yapilan']}",
                 font=("Arial", 11, "bold"),
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["metin"],
                 padx=12, pady=8, anchor="w").pack(fill=tk.X)
        tk.Frame(dagil_f, bg=self.RENKLER["kenar"],
                 height=1).pack(fill=tk.X)

        for tur, sayi in ist["tur_dagilimi"].items():
            satir = tk.Frame(dagil_f,
                             bg=self.RENKLER["kart"])
            satir.pack(fill=tk.X, padx=12, pady=4)
            tk.Label(satir, text=f"{tur}",
                     width=22, anchor="w",
                     font=("Arial", 10),
                     bg=self.RENKLER["kart"],
                     fg=self.RENKLER["metin"]).pack(side=tk.LEFT)
            # İlerleme çubuğu
            max_sayi = max(ist["tur_dagilimi"].values())
            pb = ttk.Progressbar(satir, length=200,
                                 maximum=max_sayi, value=sayi)
            pb.pack(side=tk.LEFT, padx=8)
            tk.Label(satir, text=f"{sayi} seans",
                     font=("Arial", 10),
                     bg=self.RENKLER["kart"],
                     fg=self.RENKLER["ikincil"]).pack(side=tk.LEFT)

        # FIX: haftalik_rapor() metodu burada kullanılıyor.
        # Eski kod: bu metod tanımlanmıştı ama hiç çağrılmıyordu (ölü kod).
        # Şimdi "Haftalık Antrenman Dağılımı" bölümü olarak istatistik
        # ekranına entegre edildi.
        hafta_f = tk.Frame(self._ist_icerik,
                           bg=self.RENKLER["kart"],
                           relief="solid", bd=1)
        hafta_f.pack(fill=tk.X, pady=8)
        tk.Label(hafta_f, text="Haftalık Antrenman Dağılımı (Son 7 Gün)",
                 font=("Arial", 11, "bold"),
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["metin"],
                 padx=12, pady=8, anchor="w").pack(fill=tk.X)
        tk.Frame(hafta_f, bg=self.RENKLER["kenar"], height=1).pack(fill=tk.X)

        rapor = Takip(sporcu).haftalik_rapor()   # haftalik_rapor() çağrısı
        max_kalori = max((g["toplam_kalori"] for g in rapor), default=1) or 1
        gun_f = tk.Frame(hafta_f, bg=self.RENKLER["kart"])
        gun_f.pack(fill=tk.X, padx=12, pady=10)
        for idx, gun in enumerate(rapor):
            gun_f.columnconfigure(idx, weight=1)
            col = tk.Frame(gun_f, bg=self.RENKLER["kart"])
            col.grid(row=0, column=idx, padx=3)
            bar_h = max(4, int((gun["toplam_kalori"] / max_kalori) * 60))
            bar_renk = self.RENKLER["birincil"] if gun["toplam_kalori"] > 0 else self.RENKLER["kenar"]
            tk.Frame(col, bg=bar_renk, width=28, height=bar_h).pack()
            tk.Label(col, text=str(gun["toplam_kalori"]),
                     font=("Arial", 7), bg=self.RENKLER["kart"],
                     fg=self.RENKLER["ikincil"]).pack()
            # Gün kısaltması (Pzt, Sal, ...)
            gun_adlari = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
            from datetime import date as _date
            gun_tarihi = _date.today() - __import__('datetime').timedelta(days=6 - idx)
            gun_adi = gun_adlari[gun_tarihi.weekday()]
            tk.Label(col, text=gun_adi,
                     font=("Arial", 8), bg=self.RENKLER["kart"],
                     fg=self.RENKLER["metin"]).pack()

        # FIX: VucutOlcum sınıfı GUI'de hiç kullanılmıyordu (ölü kod).
        # Şimdi istatistik ekranına "Vücut Ölçümü Ekle" formu entegre edildi.
        # antrenman_bilgisi() da son antrenman detayında kullanılıyor.
        olcum_f = tk.Frame(self._ist_icerik,
                           bg=self.RENKLER["kart"],
                           relief="solid", bd=1)
        olcum_f.pack(fill=tk.X, pady=8)
        tk.Label(olcum_f, text="📏 Vücut Ölçümü Ekle",
                 font=("Arial", 11, "bold"),
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["metin"],
                 padx=12, pady=8, anchor="w").pack(fill=tk.X)
        tk.Frame(olcum_f, bg=self.RENKLER["kenar"], height=1).pack(fill=tk.X)

        olcum_ic = tk.Frame(olcum_f, bg=self.RENKLER["kart"])
        olcum_ic.pack(padx=12, pady=8, fill=tk.X)
        olcum_ic.columnconfigure((0, 1, 2, 3), weight=1)

        olcum_etiketler = [("Kilo (kg)*:", "_o_kilo"),
                           ("Bel (cm):",   "_o_bel"),
                           ("Kalça (cm):", "_o_kalca"),
                           ("Göğüs (cm):", "_o_gogus")]
        for ci, (etiket, attr) in enumerate(olcum_etiketler):
            tk.Label(olcum_ic, text=etiket,
                     font=("Arial", 9), bg=self.RENKLER["kart"],
                     fg=self.RENKLER["ikincil"]).grid(row=0, column=ci, sticky="w")
            girdi = tk.Entry(olcum_ic, font=("Arial", 10),
                             bd=1, relief="solid", width=10)
            girdi.grid(row=1, column=ci, sticky="ew", padx=(0, 6), ipady=3)
            setattr(self, attr, girdi)

        # Mevcut ölçümleri göster
        if sporcu.olcumler:
            son = sporcu.olcumler[-1]
            tk.Label(olcum_ic,
                     text=f"Son ölçüm ({son.tarih}): {son.kilo} kg"
                          + (f" | Bel: {son.bel} cm" if son.bel is not None else ""),
                     font=("Arial", 9), fg=self.RENKLER["ikincil"],
                     bg=self.RENKLER["kart"]).grid(
                         row=2, column=0, columnspan=4, sticky="w", pady=(4, 0))

        def _olcum_kaydet():
            """VucutOlcum nesnesi oluşturur ve sporcuya ekler."""
            try:
                kilo_s = self._o_kilo.get().strip()
                if not kilo_s:
                    raise ValueError("Kilo zorunludur!")
                try:
                    kilo_v = float(kilo_s)
                except ValueError:
                    raise ValueError(f"Kilo sayısal olmalıdır ('{kilo_s}')!")
                if not (10.0 <= kilo_v <= 500.0):
                    raise ValueError(f"Kilo 10–500 kg arasında olmalıdır!")

                def _opt_float(entry):
                    """İsteğe bağlı float alanı; boşsa None döner."""
                    s = entry.get().strip()
                    if not s:
                        return None
                    try:
                        return float(s)
                    except ValueError:
                        raise ValueError(f"'{s}' geçerli bir sayı değil!")

                bel_v   = _opt_float(self._o_bel)
                kalca_v = _opt_float(self._o_kalca)
                gogus_v = _opt_float(self._o_gogus)

                # VucutOlcum nesnesi oluştur ve sporcuya ekle
                olcum = VucutOlcum(kilo_v, bel_v, kalca_v, gogus_v)
                sporcu.olcumler.append(olcum)
                # Sporcunun mevcut kilosunu da güncelle
                sporcu.kilo = kilo_v

                oran = olcum.bel_kalca_orani()
                msg  = f"Ölçüm kaydedildi!\nKilo: {kilo_v} kg"
                if oran:
                    msg += f"\nBel/Kalça oranı: {oran}"
                messagebox.showinfo("Ölçüm Kaydedildi", msg)
                self._sporcu_istatistik_goster()   # Ekranı yenile
            except ValueError as e:
                messagebox.showerror("Hata", str(e))

        tk.Button(
            olcum_ic, text="📏 Ölçümü Kaydet",
            font=("Arial", 10, "bold"),
            bg=self.RENKLER["birincil"], fg="white",
            relief="flat", cursor="hand2", pady=5,
            command=_olcum_kaydet
        ).grid(row=3, column=0, columnspan=4, sticky="ew", pady=(8, 0))

        # Son antrenman detayı — antrenman_bilgisi() metodunu kullan
        if sporcu.antrenmanlar:
            son_a = sporcu.antrenmanlar[-1]
            bilgi = son_a.antrenman_bilgisi()   # antrenman_bilgisi() çağrısı
            detay_f = tk.Frame(self._ist_icerik,
                               bg=self.RENKLER["kart"],
                               relief="solid", bd=1)
            detay_f.pack(fill=tk.X, pady=(0, 8))
            tk.Label(detay_f,
                     text=f"Son Antrenman Detayı — {bilgi['Tür']}",
                     font=("Arial", 11, "bold"),
                     bg=self.RENKLER["kart"],
                     fg=self.RENKLER["metin"],
                     padx=12, pady=6, anchor="w").pack(fill=tk.X)
            tk.Frame(detay_f, bg=self.RENKLER["kenar"], height=1).pack(fill=tk.X)
            detay_ic = tk.Frame(detay_f, bg=self.RENKLER["kart"])
            detay_ic.pack(padx=12, pady=6, fill=tk.X)
            for ci2, (k, v) in enumerate(bilgi.items()):
                detay_ic.columnconfigure(ci2, weight=1)
                tk.Label(detay_ic, text=k,
                         font=("Arial", 8),
                         fg=self.RENKLER["ikincil"],
                         bg=self.RENKLER["kart"]).grid(row=0, column=ci2)
                tk.Label(detay_ic, text=str(v),
                         font=("Arial", 9, "bold"),
                         fg=self.RENKLER["metin"],
                         bg=self.RENKLER["kart"]).grid(row=1, column=ci2)

    # ════════════════════════════════════════════════════════
    # HEDEFLER EKRANI
    # ════════════════════════════════════════════════════════
    def _hedefler_goster(self) -> None:
        """Hedef yönetimi ekranını gösterir."""
        self._icerik_temizle()

        baslik = tk.Frame(self.icerik, bg=self.RENKLER["arka_plan"])
        baslik.pack(fill=tk.X, padx=20, pady=(15, 5))
        tk.Label(baslik, text="🎯 Hedef Yönetimi",
                 font=("Arial", 16, "bold"),
                 bg=self.RENKLER["arka_plan"],
                 fg=self.RENKLER["metin"]).pack(side=tk.LEFT)

        # Mevcut hedefler
        mevcut_f = tk.Frame(self.icerik, bg=self.RENKLER["kart"],
                            relief="solid", bd=1)
        mevcut_f.pack(fill=tk.X, padx=20, pady=5)
        tk.Label(mevcut_f, text="Aktif Hedefler",
                 font=("Arial", 11, "bold"),
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["metin"],
                 padx=12, pady=8, anchor="w").pack(fill=tk.X)
        tk.Frame(mevcut_f, bg=self.RENKLER["kenar"],
                 height=1).pack(fill=tk.X)

        if not self.hedefler:
            tk.Label(mevcut_f,
                     text="Henüz hedef eklenmemiş.",
                     font=("Arial", 10),
                     fg=self.RENKLER["ikincil"],
                     bg=self.RENKLER["kart"],
                     pady=12).pack()
        else:
            for h in self.hedefler:
                satir = tk.Frame(mevcut_f,
                                 bg=self.RENKLER["kart"])
                satir.pack(fill=tk.X, padx=12, pady=6)
                durum = "✅ Tamamlandı" if h.tamamlandi else f"%{h.ilerleme_yuzdesi()}"
                renk  = self.RENKLER["birincil"] if h.tamamlandi else self.RENKLER["uyari"]
                tk.Label(satir,
                         text=f"{h.baslik}  ({h.hedef_turu})",
                         font=("Arial", 10, "bold"),
                         bg=self.RENKLER["kart"],
                         fg=self.RENKLER["metin"],
                         anchor="w").pack(side=tk.LEFT, fill=tk.X,
                                          expand=True)
                tk.Label(satir, text=durum,
                         font=("Arial", 10),
                         bg=self.RENKLER["kart"],
                         fg=renk).pack(side=tk.RIGHT)

        # Yeni hedef formu
        form_f = tk.Frame(self.icerik, bg=self.RENKLER["kart"],
                          relief="solid", bd=1)
        form_f.pack(fill=tk.X, padx=20, pady=10)
        tk.Label(form_f, text="Yeni Hedef Ekle",
                 font=("Arial", 11, "bold"),
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["metin"],
                 padx=12, pady=8, anchor="w").pack(fill=tk.X)
        tk.Frame(form_f, bg=self.RENKLER["kenar"],
                 height=1).pack(fill=tk.X)

        ic = tk.Frame(form_f, bg=self.RENKLER["kart"])
        ic.pack(padx=15, pady=10, fill=tk.X)
        ic.columnconfigure((0, 1, 2, 3), weight=1)

        tk.Label(ic, text="Sporcu:",
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["ikincil"],
                 font=("Arial", 10)).grid(row=0, column=0, sticky="w")
        self._h_sporcu = tk.StringVar(
            value=self.sporcular[0].ad if self.sporcular else ""
        )
        ttk.Combobox(
            ic, textvariable=self._h_sporcu,
            values=[sp.ad for sp in self.sporcular],
            state="readonly"
        ).grid(row=1, column=0, sticky="ew", padx=(0, 8), ipady=3)

        tk.Label(ic, text="Başlık:",
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["ikincil"],
                 font=("Arial", 10)).grid(row=0, column=1, sticky="w")
        self._h_baslik = tk.Entry(ic, font=("Arial", 10),
                                   bd=1, relief="solid")
        self._h_baslik.grid(row=1, column=1, sticky="ew",
                             padx=(0, 8), ipady=3)

        tk.Label(ic, text="Tür:",
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["ikincil"],
                 font=("Arial", 10)).grid(row=0, column=2, sticky="w")
        self._h_tur = tk.StringVar(value=Hedef.HEDEF_TURLERI[0])
        ttk.Combobox(
            ic, textvariable=self._h_tur,
            values=Hedef.HEDEF_TURLERI,
            state="readonly"
        ).grid(row=1, column=2, sticky="ew", padx=(0, 8), ipady=3)

        tk.Label(ic, text="Hedef Değer:",
                 bg=self.RENKLER["kart"],
                 fg=self.RENKLER["ikincil"],
                 font=("Arial", 10)).grid(row=0, column=3, sticky="w")
        self._h_deger = tk.Entry(ic, font=("Arial", 10),
                                  bd=1, relief="solid")
        self._h_deger.grid(row=1, column=3, sticky="ew", ipady=3)

        tk.Button(
            ic, text="🎯 Hedef Ekle",
            font=("Arial", 10, "bold"),
            bg=self.RENKLER["birincil"], fg="white",
            relief="flat", cursor="hand2", pady=6,
            command=self._hedef_kaydet
        ).grid(row=2, column=0, columnspan=4, sticky="ew",
               pady=(12, 0))

    def _hedef_kaydet(self) -> None:
        """Form verilerinden Hedef nesnesi oluşturur."""
        try:
            sporcu_ad = self._h_sporcu.get()
            baslik    = self._h_baslik.get().strip()
            tur       = self._h_tur.get()

            # DÜZELTME: float() dönüşümü ayrı try/except ile yakalandı.
            # Eski kod: float(self._h_deger.get()) → boş string girilince
            # ValueError mesajı belirsizdi. Şimdi kullanıcıya açık mesaj verilir.
            deger_str = self._h_deger.get().strip()
            if not deger_str:
                raise ValueError("Hedef değer boş bırakılamaz!")
            try:
                deger = float(deger_str)
            except ValueError:
                raise ValueError(f"'{deger_str}' geçerli bir sayı değil!")

            sporcu = next(
                (sp for sp in self.sporcular if sp.ad == sporcu_ad),
                None
            )
            if not sporcu:
                raise ValueError("Geçerli bir sporcu seçin!")
            if not baslik:
                raise ValueError("Hedef başlığı boş bırakılamaz!")
            if deger <= 0:
                raise ValueError("Hedef değer 0'dan büyük olmalıdır!")

            # Hedef nesnesi oluştur (bitiş tarihi: 30 gün)
            bitis = date.today() + timedelta(days=30)
            yeni_hedef = Hedef(baslik, tur, deger, bitis)
            yeni_hedef._sporcu_id = sporcu.sporcu_id  # Sporcu bağlantısı
            sporcu.hedefler.append(yeni_hedef)
            self.hedefler.append(yeni_hedef)

            messagebox.showinfo("Başarılı",
                                f"Hedef eklendi: {baslik}")
            self._hedefler_goster()

        except ValueError as e:
            messagebox.showerror("Hata", str(e))

    # ════════════════════════════════════════════════════════
    # ÖRNEK VERİ YÜKLEYİCİ
    # ════════════════════════════════════════════════════════
    def _ornek_veri_yukle(self) -> None:
        """
        Uygulamayı demo verilerle başlatır.
        Gerçek kullanımda bu metod kaldırılabilir.
        """
        # Örnek sporcular
        ahmet  = Sporcu("Ahmet Yılmaz", 28, 82.0, 180.0, "Erkek")
        zeynep = Sporcu("Zeynep Kaya",  24, 58.0, 165.0, "Kadın")
        self.sporcular    = [ahmet, zeynep]
        self.aktif_sporcu = ahmet

        # DÜZELTME: Antrenmanlar artık son 7 güne yayılıyor.
        # Eski kod: tüm antrenmanlar date.today() tarihini alıyordu →
        # haftalık rapor ekranında sadece bugünkü sütun doluyordu,
        # geri kalan 6 gün boş görünüyordu. Şimdi her antrenman
        # farklı bir güne atanıyor.
        ornek_antrenmanlar = [
            ("Koşu",               45, "Yüksek", 6),   # 6 gün önce
            ("Ağırlık Antrenmanı", 60, "Orta",   5),
            ("HIIT",               30, "Yüksek", 4),
            ("Yürüyüş",            40, "Düşük",  3),
            ("Bisiklet",           50, "Orta",   2),
            ("Yoga",               35, "Düşük",  0),   # bugün
        ]

        bugun = date.today()
        for tur, sure, yog, gun_once in ornek_antrenmanlar:
            a = Antrenman(tur, sure, ahmet.kilo, yog)
            a.tarih = bugun - timedelta(days=gun_once)   # Tarihi geri ata
            ahmet.ilerleme_kaydet(a)
            self.antrenmanlar.append(a)

        for tur, sure, yog, gun_once in ornek_antrenmanlar[:4]:
            a = Antrenman(tur, sure, zeynep.kilo, yog)
            a.tarih = bugun - timedelta(days=gun_once)
            zeynep.ilerleme_kaydet(a)
            self.antrenmanlar.append(a)

        # Örnek hedef
        hedef1 = Hedef("3000 kcal yak", "Kalori Yakma (kcal)",
                        3000, bugun + timedelta(days=30))
        hedef1._sporcu_id = ahmet.sporcu_id
        hedef1.ilerleme_guncelle(ahmet.toplam_kalori())
        ahmet.hedefler.append(hedef1)
        self.hedefler.append(hedef1)

    # ── Uygulamayı Başlat ─────────────────────────────────
    def calistir(self) -> None:
        """tkinter ana döngüsünü başlatır."""
        self.pencere.mainloop()


# ╔══════════════════════════════════════════════════════════╗
# ║                    ANA PROGRAM                           ║
# ╚══════════════════════════════════════════════════════════╝
if __name__ == "__main__":
    """
    Program giriş noktası.
    FitnessApp nesnesi oluşturulur ve başlatılır.
    """
    uygulama = FitnessApp()
    uygulama.calistir()