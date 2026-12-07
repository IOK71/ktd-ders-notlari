# Kısmi Türevli Denklemler — Ders Notları (I. ve II. Dönem)

Prof. Dr. İ. Onur Kıymaz · Kırşehir Ahi Evran Üniversitesi, Fen Edebiyat Fakültesi, Matematik Bölümü

**Site:** https://iok71.github.io/ktd-ders-notlari/

Bu depo, ders notlarının LaTeX kaynaklarını ve onlardan etkileşimli web sitesini üreten
araçları içerir. Site **kendiliğinden** üretilir: `kaynak/` klasöründe bir dosya
değiştiğinde GitHub siteyi yeniden üretip yayınlar (yaklaşık 10–15 dakika).

## Bir şeyi düzeltmek ya da değiştirmek

**Yöntem 1: GitHub'da doğrudan düzenleme (küçük değişiklikler için)**
1. `kaynak/kitap/bolumler/` klasörüne girin ve bölüm dosyasını açın (ör. `bolum06.tex`).
   Çözümler için `kaynak/uygulama/bolumler/cozum06.tex`.
2. Sağ üstteki kalem simgesine (**Edit**) basın, değişikliği yapın.
3. Yeşil **Commit changes…** düğmesine, açılan pencerede yine **Commit changes**'e basın.

**Yöntem 2: Bilgisayarınızda düzenlediğiniz dosyayı yüklemek**
1. İlgili klasöre girin (ör. `kaynak/kitap/bolumler/`).
2. Sağ üstte **Add file → Upload files** seçin, dosyanızı (aynı adla) sürükleyip bırakın.
3. **Commit changes** deyin. Aynı adlı dosya yenisiyle değişir.

## Yayının durumunu görmek
Üstteki **Actions** sekmesinde en son çalışma görünür:
sarı daire = sürüyor, yeşil tik = yayınlandı, kırmızı çarpı = hata (LaTeX'te bir yazım
hatası olabilir; kırmızı satıra tıklayınca hangi adımda durduğu görünür). Hata olursa
site bozulmaz; önceki sürüm yayında kalır.

## Klasörler
- `kaynak/kitap/` : ana kitabın LaTeX kaynakları (ayrıntı: `kaynak/kitap/BENIOKU.md`)
- `kaynak/uygulama/` : Çözümlü Alıştırmalar kitabının kaynakları
- `araclar/` : LaTeX → web dönüştürücüsü (`build.py`); etkileşimli grafikler `assets/etkilesim.js` ve `widgets.py`
- `.github/workflows/yayinla.yml` : otomatik üretim ve yayın

Not: Etkileşimli grafiklerin açıklamalarında bazı örnek/şekil numaraları elle yazılıdır
(`araclar/widgets.py`, `araclar/assets/etkilesim.js`). Kitapta numaralar kayarsa bunlar da güncellenmelidir.
