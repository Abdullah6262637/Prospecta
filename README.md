# Prospecta - Football Scouting Simulator

Prospecta, Kotlin ve Jetpack Compose kullanılarak sıfırdan geliştirilmiş, yeni nesil ve sürükleyici bir futbol gözlemcilik (scouting) simülatörüdür. Bu oyunda klasik menajerlik veya teknik direktörlük rolünün dışına çıkarak, futbol dünyasının perde arkasındaki en kritik role—yani yetenek avcılığına (scouting)—adım atarsınız.

Profesyonel bir gözlemci olarak ülkeleri gezecek, genç yetenekleri ("wonderkids") keşfedecek, kendi ekibinizi yönetecek, ayrıntılı raporlar yazacak ve bu raporları elit kulüplere satarak scouting imparatorluğunuzu kuracaksınız.

---

## 🗺️ İçindekiler / Table of Contents
1. [Öne Çıkan Oynanış Özellikleri (Gameplay Features)](#-öne-çıkan-oynanış-özellikleri-gameplay-features)
2. [Teknik Mimari (Technical Architecture)](#%EF%B8%8F-teknik-mimari-technical-architecture)
3. [Kayıt/Yükleme Sistemi (Save/Load Persistence)](#%EF%B8%8F-kayıtyükleme-sistemi-saveload-persistence)
4. [Ekonomi ve İflas Kuralları (Economy & Bankruptcy)](#-ekonomi-ve-iflas-kuralları-economy--bankruptcy)
5. [Arayüz Tasarımı & Estetik (UI & Design Aesthetics)](#-arayüz-tasarımı--estetik-ui--design-aesthetics)
6. [Animasyonlar & Ses Motoru (Animations & Audio)](#-animasyonlar--ses-motoru-animations--audio)
7. [Kurulum ve Derleme Kılavuzu (Prerequisites & Build)](#-kurulum-ve-derleme-kılavuzu-prerequisites--build)
8. [Proje Yapısı (Project Structure)](#-proje-yapısı-project-structure)
9. [Lisans (License)](#-lisans-license)

---

## ⚽ Öne Çıkan Oynanış Özellikleri (Gameplay Features)

### 1. Karakter Yaratma ve Ajans Kurulumu
Oyuna başlarken gözlemcinizin uzmanlık alanını ve kişisel detaylarını belirlersiniz:
* **Gözlemci Profili**: İsim, ajans adı ve gözlemcinin uyruğu (Türkiye, Brezilya, Arjantin, Fransa, İngiltere).
* **Uzmanlık Seçimi (Specializations)**: Seçtiğiniz uzmanlık dalı başlangıç bütçenizi, maksimum enerjinizi ve itibarınızı kalıcı olarak etkiler:
  * **TEKNİK (Technical)**: +€10.000 ekstra bütçe ve +5 başlangıç itibarı sağlar.
  * **FİZİKSEL (Physical)**: +20 Maksimum Enerji (toplam 120/120 limit) ve +€5.000 ekstra bütçe sağlar.
  * **TAKTİK (Tactical)**: +10 Başlangıç itibarı (toplam 20 ün) sağlar.

### 2. Küresel Seyahat ve Dünya Haritası
Yetenek havuzunuzu genişletmek amacıyla farklı scouting bölgelerine seyahat edin:
* Brezilya, Arjantin, Fransa, İngiltere ve Türkiye arasında aktif scouting turları düzenleyin.
* Her bölgenin uzaklığına ve zorluğuna göre değişen seyahat maliyeti (Bütçe) ve Enerji tüketimi (`destination.energyCost`) uygulanır.
* Seyahat edildiğinde, ilgili ülkeye kayıtlı 80'e yakın genç yetenek scouting veritabanında otomatik olarak keşfedilir.

### 3. Geste Gözlem Listesi (Watchlist) Özelliği
* **Akıllı Arama ve Filtreleme**: Oyuncuları isimlerine göre arayın veya mevkilere göre filtreleyin (`SAN` - Santrfor, `MDO` - Ön Libero, `STP` - Stoper, `SLA` - Sol Açık, `OOS` - Ofansif Orta Saha).
* **Gözlem Listesi (Watchlist)**: Oyuncu detay ekranındaki yıldız butonuna basarak oyuncuları favori listenize ekleyebilirsiniz. Favori oyuncular arama listesinde ve ana ekrandaki "Takip Listesi" panelinde özel yıldız rozetleriyle gösterilir.
* **Tarihsel İstatistikler**: Oyuncuların önceki sezonlarda çıktığı maç sayıları, attığı goller, yaptığı asistler ve kart bilgileri detay kartında yer alır.

### 4. Ekip Yönetimi (Staff Management)
Ekibinizi genişletmek, veritabanındaki oyuncular hakkında daha fazla veriyi gün yüzüne çıkarır:
* **OVR Scout**: Oyuncuların net Yetenek (OVR) ve Potansiyel (POT) puanlarını açar.
* **Veri Analisti (Stats Analyst)**: Oyuncunun tüm teknik, fiziksel ve zihinsel detay puanlarını ve yetenek profil şemasını (Radar Grafik) gösterir.
* **Ajans Temsilcisi (Network Rep)**: Temsilci ajans bilgilerini ve rakip kulüplerin oyuncu üzerindeki transfer ilgisini fısıldar.

---

## 🛠️ Teknik Mimari (Technical Architecture)

* **UI Framework**: Modern Jetpack Compose ve Material 3 bileşenleri.
* **Mimari Yapı**: MVVM (Model-View-ViewModel) deseni. Tüm arayüz güncellemeleri ve durum geçişleri `StateFlow` bindings ile tamamen reaktiftir.
* **Asenkron Veri Akışı**: 15.000'den fazla benzersiz oyuncunun veritabanı simülasyonu, arayüzü kilitlememek adına `Dispatchers.Default` kullanılarak arka planda asenkron olarak üretilir.
* **Debounced Arama**: Oyuncu arama çubuğundaki klavye girdileri 300 ms debounced gecikmeyle işlenerek gereksiz arayüz render yükü önlenir.

---

## 💾 Kayıt/Yükleme Sistemi (Save/Load Persistence)

Oyun, oyuncunun hiçbir ilerlemesini kaybetmemesi için gelişmiş bir otomatik kayıt ve yükleme mimarisine sahiptir:
* **JSON Serileştirme (`SaveGameData`)**: `kotlinx-serialization` yardımıyla profil bilgileri, aktif gün indeksi, seyahat edilen ülkeler, işe alınan personeller, hazırlanan scout raporları ve favori oyuncu ID'leri JSON formatında paketlenir.
* **Otomatik Kayıt (Auto-Save)**: Karakter oluşturulduğunda, seyahat edildiğinde, gün ilerletildiğinde, personel işe alındığında/çıkarıldığında veya yeni bir rapor taslağı oluşturulduğunda oyun durumu `filesDir/save_career.json` dosyasına otomatik olarak kaydedilir.
* **Otomatik Yükleme (Load)**: Uygulama açılırken splash animasyonu esnasında arka planda kayıtlı kariyer dosyası taranır ve durum otomatik olarak geri yüklenir. Oyuncu listesinin arka planda asenkron üretilmesini bekleyen senkronizasyon döngüsü sayesinde veri çakışmaları tamamen engellenmiştir.

---

## 💸 Ekonomi ve İflas Kuralları (Economy & Bankruptcy)

* **Günlük Giderler**: Her gün ilerletildiğinde sabit scouting ajansı ofis gideri (€250) ve işe alınan personellerin günlük maaşları bütçenizden düşülür.
* **Gelirler**: Rapor başı €15.000 prim kazanılır ve rapor mevkisi eşleşirse XP kazanılır.
* **İflas Durumu (Bankruptcy)**: Gün sonu bütçeniz €0 veya altına düştüğünde kulübünüz resmen iflas eder:
  * İflas durumunda haber bandında `"İFLAS DURUMU"` uyarısı belirir.
  * Ana ekrandaki "DEVAM ET" (Günü İlerlet) butonu kırmızı renge bürünür, `"İFLAS DURUMU"` yazarak devre dışı kalır ve tıklanamaz hale gelir.
  * İflastan kurtulmak için tek seçenek Ayarlar sekmesine gidip **"Kariyeri Sıfırla"** butonunu kullanmaktır.

---

## 🎨 Arayüz Tasarımı & Estetik (UI & Design Aesthetics)

Prospecta, AAA Premium mobil oyun hissiyatı uyandırmak amacıyla özel bir karanlık mod ve renk paletiyle tasarlanmıştır:
* **Renk Paleti**:
  * `DeepPitchGray` (`#16181E`): Ana arayüz ve koyu zemin rengi.
  * `MutedGold` (`#C9A24B`): Seçkin arayüz detayları ve altın rozetler.
  * `AccentYellow` (`#FFD23F`): Yüksek kontrastlı butonlar ve aktif işlem renkleri.
  * `AccentRed` (`#E63946`): Hata, sıfırlama ve iflas uyarı renkleri.
* **Cam Arayüz (Glassmorphism)**: Tüm veri panelleri hafif şeffaf, arkası buzlu cam görünümünde (`GlassCard`) ve ince kenarlıklı lüks sınır çizgileriyle tasarlanmıştır.
* **Yetenek Profil Şeması (Radar Chart)**: Oyuncuların teknik, fiziksel ve zihinsel kapasitelerini anlık çizen vektörel bir radar grafik bileşeni içerir.

---

## 🎵 Animasyonlar & Ses Motoru (Animations & Audio)

* **Giriş (Splash) Animasyonu**: Logo siyah arka plan üzerinde 1.8 saniyede yavaşça belirir, 1.2 saniye sabit kalır ve 1.5 saniyede yavaşça kaybolarak ana ekrana yumuşak bir geçiş sağlar.
* **Sayfa Geçişleri (Step Transitions)**: Karakter oluşturma ekranındaki aşamalar arası geçişler, yön bilgisine göre sola veya sağa kayarak (`AnimatedContent`) görsel bir akış sunar.
* **Kariyer Yüklenme Ekranı**: Kariyer başlatıldığında arka plan müziği yavaşça kısılır, siyah bir yükleme perdesi belirir ve dairesel altın progress çemberiyle `"Kariyeriniz Yükleniyor..."` yazısı belirir.
* **Ses Senkronizasyonu (Mute / Unmute)**: Ayarlar sekmesindeki "Oyun İçi Sesler" kapatıldığında `MainActivity`'deki medya oynatıcısına sinyal gönderilerek müzik yavaşça kapatılır. Müzik kapalıyken uygulama arka plana gidip geri gelse dahi (`onResume` aşamasında) müzik kendiliğinden çalmaya başlamaz, sessizlik korunur.

---

## 💻 Kurulum ve Derleme Kılavuzu (Prerequisites & Build)

### Gereksinimler
* Android SDK (API Seviyesi 24+)
* Java Development Kit (JDK 17)
* Gradle (Proje klasöründe pre-packaged olarak yer almaktadır)

### Debug APK Derleme (Windows PowerShell)
Lokal JDK yolunu Gradle'a tanıtıp APK çıktısı almak için aşağıdaki komutu çalıştırabilirsiniz:
```powershell
$env:JAVA_HOME=".\jdk17\jdk-17.0.19+10"; .\gradlew assembleDebug
```
Derlenen APK dosyası şu dizinde üretilecektir:
`.\app\build\outputs\apk\debug\app-debug.apk`

### Birim Testlerini Çalıştırma
```powershell
$env:JAVA_HOME=".\jdk17\jdk-17.0.19+10"; .\gradlew test
```

---

## 📁 Proje Yapısı (Project Structure)

```text
Prospecta/
├── app/
│   ├── src/
│   │   ├── main/
│   │   │   ├── AndroidManifest.xml
│   │   │   ├── java/com/example/prospecta/
│   │   │   │   ├── MainActivity.kt         # Medya Oynatıcı, Yaşam Döngüsü ve Mute Kontrolleri
│   │   │   │   ├── Navigation.kt           # Nav3 Yönlendirme Şablonu
│   │   │   │   ├── theme/                  # Renkler, Temalar ve Tipografi
│   │   │   │   │   ├── Color.kt
│   │   │   │   │   ├── Theme.kt
│   │   │   │   │   └── Type.kt
│   │   │   │   └── ui/
│   │   │   │       ├── components/         # Radar Chart, Glass Card, İlerleme Çubuğu Bileşenleri
│   │   │   │       │   └── Components.kt
│   │   │   │       └── main/
│   │   │   │           ├── MainScreen.kt   # Ana İskelet, Kenar Çubuğu ve Bildirim Akışı
│   │   │   │           └── screens/        # Oyun Sekmeleri (Home, Settings, Scouting, Staff...)
│   │   │   └── res/                        # Lisanssız Müzik Kayıtları ve Arayüz Görselleri
└── build.gradle.kts                        # Gradle Yapılandırması
```

---

## 📄 Lisans (License)

Bu proje **MIT Lisansı** altında lisanslanmıştır. Detaylar için [LICENSE](LICENSE) dosyasına göz atabilirsiniz.
