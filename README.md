# Otonom Sistemleri

Harran Üniversitesi bünyesinde robotik, otonom araçlar ve İHA üzerine çalışan mühendislik topluluğu için statik web sitesi.

## Sayfalar

| Dosya | İçerik |
| --- | --- |
| `index.html` | Giriş sahnesi, öne çıkanlar, duyurular |
| `haberler.html` | Haber ve duyurular, süzgeç ve arama |
| `haber.html?id=…` | Yayın detayı |
| `yayin-ekle.html` | Haber/duyuru ekleme, öne çıkarma ve silme |
| `uye-ol.html` | Üye kayıt formu |

## Çalıştırma

Derleme adımı yok. Klasörü herhangi bir statik sunucuyla açmak yeterli:

```
python3 -m http.server 8000
```

## Notlar

- Logo (`assets/img/logo.svg`) referans görselden SVG yollarıyla çizildi; yazı tipine bağlı değil.
  Amblem ölçülen kenarlardan geometrik olarak kuruldu, harfler düz kenar ve yuvarlak köşelerle yeniden çizildi.
  Koyu zemin için `logo-acik.svg`, üst menü için `logo-kisa-acik.svg` (Harran satırı yok), yalnızca amblem için `amblem.svg`.
- Sunucu tarafı yok: yayınlar ve üyeler tarayıcının `localStorage` alanında tutulur, yani her ziyaretçi
  yalnızca kendi eklediklerini görür. Gerçek kullanım için bir arka uç (API + veritabanı) bağlanmalı.
- Tasarım logonun geometrisinden çıkıyor: giriş sahnesi amblemin büyütülmüş hali, öne çıkan görseller ve duyurular
  kubbe penceresinde, butonlar şeritler gibi eğik, alt bölüm altın şeritli bir çatı. Renkler logodan:
  kâğıt `#F6F5F1`, lacivert `#012447`, altın `#CD993A`.
- Hareketler `assets/css/motion.css` içinde. Sistemde "hareketi azalt" açıksa hiçbiri çalışmaz.

## Fotoğraflar

`assets/img/haber/` içindeki fotoğraflar Unsplash lisansıyla kullanılmıştır (unsplash.com): photo-1561144257, photo-1555255707, photo-1508614589041, photo-1581091226825.
