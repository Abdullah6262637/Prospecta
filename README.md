# Otonom Sistemleri

Robotik, otonom araçlar ve İHA üzerine çalışan bir mühendislik topluluğu için statik web sitesi.

## Sayfalar

| Dosya | İçerik |
| --- | --- |
| `index.html` | Giriş, rakamlar, öne çıkanlar, duyuru panosu, son haberler |
| `haberler.html` | Tüm haber ve duyurular, tür süzgeci ve arama |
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
  Koyu zemin için `logo-acik.svg`, yalnızca amblem için `amblem.svg` var.
- Sunucu tarafı yok: yayınlar ve üyeler tarayıcının `localStorage` alanında tutulur, yani her ziyaretçi
  yalnızca kendi eklediklerini görür. Gerçek kullanım için bir arka uç (API + veritabanı) bağlanmalı.
- Tasarım kararları: animasyon ve geçiş yok, gradyan yok, yuvarlak köşe yok, renk paleti logodan
  (kâğıt `#F4F4F2`, lacivert `#06101A`, çelik gri `#63676C`).
