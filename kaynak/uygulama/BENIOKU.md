# KTD Çözümlü Alıştırmalar (uygulama kitabı)

Ana kitabın (../kitap) 125 bölüm sonu alıştırmasının adım adım çözümleri.
Her çözüm iki kez denetlendi: çözülürken sympy ile ve ardından bağımsız hakem okumasıyla.

## Derleme
LuaLaTeX + latexmk (latexmkrc hazır). Bu kitapta dizin yoktur.

- Tam kitap: `latexmk ktd-cozumler.tex`
- Dönemler: `latexmk ktd-cozumler-donem1.tex` (Bölüm 1–4) ve `ktd-cozumler-donem2.tex` (Bölüm 5–8)
- Bölümler: `latexmk ktd-cozumler-bolumNN.tex` (NN = 01…08)

Dönem ve bölüm dosyaları düz metindir (kapak, önsöz, içindekiler yok). Tam kitapta içindekiler, ana kitaba ve denklemlere yapılan atıflar ile kaynakça atıfları tıklanabilir bağlantılardır (hyperref, ktd-stil.sty).

Ana kitaba yapılan atıflar (`\dn{etiket}`, `\dneq{etiket}`) `ana-etiketler.aux` dosyasından okunur.
Ana kitabın numaraları değişirse önce ana kitabı derleyin, sonra `python3 ana-etiketler.py <ana-kitap-klasörü>` ile bu dosyayı yenileyin.

## Dosyalar
- `uyg-ek.sty`: kitaba özgü komutlar. Başlıca olanlar: `soru` ortamı, `\adim`, `\saglama`, `sonuc` kutusu, `\kisim`, `kullanilan` kutusu.
- `ktd-stil.sty`: ana kitapla ortak stil dosyası.
- `bolumler/cozum01–08.tex`: çözümler.
- `onkisim/`: kapak ve önsöz.
- `arkakisim/`: kaynakça.
- `pdf/`: derlenmiş PDF'ler.
- `cevap-anahtari-bulgulari.md`: ana kitabın cevap anahtarı için öneriler.

## Yazım kuralları
Ana kitabın kurallarıyla aynıdır.
Atıftan sonra gelen ek, numaranın okunuşuna göre yazılır (7.1'deki, 8.10'dan, 6.17'de).
