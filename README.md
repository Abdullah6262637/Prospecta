# Harita üstünde tarih

Kodla üretilen, İngilizce anlatımlı animasyonlu harita videoları. İlk seri: Osmanlı tarihi.

- `engine/build_base.py`: gerçek yükseklik verisinden kabartma zemin (`base` ve `core`)
- `engine/borders.py`, `build_borders.py`: yıl yıl sınırlar
- `engine/voice.py`: seslendirme ve zamanlama, `music.py`: özgün müzik ve efektler, `srt.py`: altyazı
- `engine/render.py`: kamera, sınır büyümesi, oklar, kartlar
- `engine/cut_art.py`: yeşil fonlu çizim tablolarını saydam parçalara böler
- `episodes/01-ottomans/`: `script.py` (metin), `scenes.py` (kamera ve olaylar), `art/` (portreler, birlikler, sahneler), `sources.md` (kaynaklar)

Metin değişince sırayla `voice.py`, `music.py`, `render.py` çalıştırılır; sahneler sese göre kendiliğinden kayar.
Ham veri depoda tutulmaz: `MAPDATA` ve `MAPTILES` ortam değişkenleri veri klasörlerini gösterir.
