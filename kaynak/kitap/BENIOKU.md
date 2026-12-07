# KTD Ders Notları — LaTeX kaynakları

## Derleme
Gerekenler: TeX Live (2023+), LuaLaTeX, latexmk, upmendex (TeX Live ile gelir).

    latexmk ktd.tex        # ktd.pdf üretir (latexmkrc: LuaLaTeX + Türkçe dizin)
    latexmk -C             # ara dosyaları temizler

## Bölüm ve dönem dosyaları (öğrenci sitesi için ayrı PDF)
Her biri tek başına derlenir ve DÜZ METİNDİR: kapak, içindekiler, listeler,
kaynakça ve dizin yoktur; yalnız ilgili bölüm(ler) ve o bölümlerin cevap
anahtarı bulunur (Onur'un isteği, 7 Ara 2026):

    latexmk ktd-bolum01.tex   ...   latexmk ktd-bolum08.tex
    latexmk ktd-donem1.tex    # I. Dönem: Bölüm 1-4
    latexmk ktd-donem2.tex    # II. Dönem: Bölüm 5-8

Bölüm numaraları tüm kitaptakiyle aynıdır. Başka bölümlere yapılan atıfların
(ör. "Teorem 1.17") numarası ktd.aux'tan okunur: önce `latexmk ktd.tex` ile tüm
kitabı bir kez derleyin. (Bu yüzden derleme günlüğünde "multiply defined"
uyarıları çıkar; zararsızdır.) Ana klasörde yalnız `latexmk` yazılırsa tüm
kitap derlenir. Derlenmiş bölüm/dönem PDF'leri `pdf/` klasöründedir; tam kitap
`KTD_Ders_Notlari_taslak.pdf`.

## Tıklanabilir bağlantılar
`ktd-stil.sty` hyperref'i colorlinks ile yükler: kitap içi atıflar (teorem,
denklem, şekil) ve URL'ler mavi, kaynakça atıfları (\cite) yeşil; içindekiler
ve şekil/tablo listeleri siyah görünür ama tıklanabilir. PDF yer imleri
numaralıdır.

Overleaf'te: Menü > Compiler = LuaLaTeX. (Overleaf dizini makeindex ile üretir;
Türkçe harf sıralaması için yerelde upmendex önerilir.)

## Dosya yapısı
    ktd.tex               Ana dosya (kitap bilgileri, bölüm listesi)
    ktd-bolumNN.tex       Tek bölümlük ana dosyalar (8 adet)
    ktd-donem1/2.tex      Dönemlik ana dosyalar
    ktd-stil.sty          Tüm görünüm: sayfa boyutu 17x24 cm, twoside, renkler, kutular
    onkisim/              Kapak, önsöz, simgeler ve kısaltmalar
    bolumler/bolumNN.tex  Her bölüm ayrı dosya; donem1/2.tex kısım sayfaları
    arkakisim/            Cevap anahtarı (otomatik), kaynakça
    ktd-dizin.ist         Türkçe dizin sıralama stili (upmendex)

## Bölüm yazarken kullanılan ortamlar
    \begin{tanim}[Başlık][etiket] ... \end{tanim}
    \begin{teorem}[Başlık][etiket] ... \end{teorem}
    \begin{ornek}[Başlık][etiket] ... \cozum ... \cozumbitti \end{ornek}
    \begin{yontem}[Başlık] ... \end{yontem}
    \begin{uyari} / \begin{notkutusu}[Başlık] / \begin{hatirlatma} / \begin{hedefler} / \begin{ozet}
    \begin{alistirma}{2} Soru... \cevap{Cevap...} \end{alistirma}   % 1,2,3 = zorluk
    \begin{kaynaklar} \videokaynak{Başlık}{URL}{Açıklama} \webkaynak{...}{...}{...} \end{kaynaklar}
    \terim{kelime}   % kalın yazar ve dizine ekler

Etiketi kutunun içine \label ile DEĞİL, ikinci isteğe bağlı argümanla verin.
Numaraya eklenen Türkçe ekler (ör. Örnek~\ref{..}'deki) elle yazılır; numaralar
değişirse ekleri kontrol edin.

## Ek komutlar (Bölüm 2 ile eklendi)
- `\formulbitti`: çözüm ortalanmış bir formülle bitiyorsa `\[ ... \formulbitti \]` (üçgen formül satırının sağına gelir). Metinle bitiyorsa `\cozumbitti`.
- `\panelaltyazi`: yan yana iki panelli şekillerde minipage başına yazılır (dar alt yazıda kelime aralıkları açılmasın).

## Web sürümü için not
Etkileşimli web sürümü bu klasördeki kaynaklardan (bolumler/bolumNN.tex,
arkakisim/cevaplar.tex ve ../uygulama/bolumler/cozumNN.tex) üretilecek.
Şekiller TikZ/pgfplots kodu olarak bölüm dosyalarının içindedir; çözümler
alıştırma numarasıyla (ör. 3.14) eşleşir. Kaynaklar 7 Ara 2026 son kontrolden
geçmiş hâlidir.
