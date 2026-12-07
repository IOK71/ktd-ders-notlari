# -*- coding: utf-8 -*-
"""Şekillerin altına eklenen etkileşimli grafikler (JSXGraph).
Her girdi: şekil etiketi -> (pencere adı, başlık, açıklama)."""

WIDGETS = {
    # Bölüm 1
    'fig:tasinim': ('tasinim', 'Etkileşimli: taşınım denklemi',
                    '\\(u_t+c\\,u_x=0\\) denkleminin çözümü \\(u=f(x-ct)\\): zamanı oynatın, hızı değiştirin.'),
    # Bölüm 2
    'fig:sabitkar': ('sabitkar', 'Etkileşimli: karakteristik doğrular',
                     'Kırmızı \\(P\\) noktasını sürükleyin. \\(2u_x+3u_y=0\\) denkleminin çözümü, \\(P\\)\'den geçen karakteristik boyunca sabittir; değeri, doğrunun \\(x\\) eksenini kestiği noktadaki başlangıç verisidir.'),
    'fig:sabityuzey': ('sabityuzey', 'Etkileşimli: çözüm yüzeyi (döndürülebilir)',
                       'Yüzeyi fareyle ya da parmakla sürükleyerek döndürün; kaydırıcı ile bir karakteristiği seçin.'),
    'fig:cauchydonel': ('cauchydonel', 'Etkileşimli: karakteristiklerin ördüğü yüzey',
                        'Yüzeyi döndürün; kaydırıcı ile karakteristik çemberi değiştirin.'),
    # Bölüm 3
    'fig:zarf2b': ('zarf2b', 'Etkileşimli: bir eğri ailesinin zarfı',
                   'Çemberi \\(a\\) parametresiyle kaydırın; her konumda zarfa teğet olduğu noktalar işaretlidir.'),
    # Bölüm 5
    'fig:tipbolge': ('tipbolge', 'Etkileşimli: noktaya göre denklem tipi',
                     '\\(P\\) noktasını sürükleyin; diskriminant ve denklemin o noktadaki tipi anında hesaplanır.'),
    'fig:karhiperbol': ('karhiperbol', 'Etkileşimli: karakteristik eğriler',
                        'Bir noktadan geçen iki karakteristik eğri ailesinin üyelerini görün.'),
    # Bölüm 7
    'fig:isiprofil': ('isiprofil', 'Etkileşimli: ısı denkleminde sıcaklık profili',
                      'Başlangıç sıcaklığını seçin, zamanı oynatın; terim sayısı \\(N\\) ve iletkenlik \\(k\\) ile oynayın.'),
    'fig:sonme': ('sonme', 'Etkileşimli: \\(u(x,t)\\) yüzeyi (döndürülebilir)',
                  'Örnek 7.4\'ün çözümünü konum ve zamana göre yüzey olarak görün; sürükleyerek döndürün.'),
    # Bölüm 8
    'fig:laplaceyuzey': ('laplaceyuzey', 'Etkileşimli: dikdörtgende Laplace denklemi (döndürülebilir)',
                         'Üst kenardaki sınır verisini seçin, terim sayısını değiştirin, yüzeyi döndürün.'),
    'fig:poissoncekirdek': ('poissoncekirdek', 'Etkileşimli: Poisson çekirdeği',
                            'Noktanın merkeze uzaklığını değiştirin: sınıra yaklaştıkça ağırlık tek bir noktada toplanır.'),
    # Bölüm 6 — Dalga denklemi
    'fig:yayilma': ('dalembert', 'Etkileşimli: D\'Alembert çözümü',
                    'Zaman kaydırıcısını oynatın: başlangıç şekli iki eş yarıya ayrılır, '
                    'yarılar \\(c\\) hızıyla sağa ve sola gider. Başlangıç şeklini ve hızı değiştirebilirsiniz.'),
    'fig:karucgen': ('karucgen', 'Etkileşimli: karakteristik üçgen',
                     'Kırmızı noktayı sürükleyin. \\(u(x_0,t_0)\\) yalnız alttaki kırmızı aralıktaki '
                     'başlangıç verilerine bağlıdır. \\(c\\) büyüdükçe üçgen genişler.'),
    'fig:tekgenisletme': ('tekgenisletme', 'Etkileşimli: tek genişletme ile sonlu tel',
                          'Mavi eğri \\([0,1]\\) telinin \\(t\\) anındaki biçimidir; gri eğri tek ve 2 periyotlu '
                          'genişletmeden D\'Alembert formülüyle hesaplanır. Uçlar hep sabit kalır.'),
    'fig:modsalinim': ('modlar', 'Etkileşimli: normal modlar ve Fourier serisi',
                       'Tek bir modun salınımını izleyin ya da ortadan çekilmiş telin çözümünü '
                       '\\(N\\) terimli Fourier serisiyle oluşturun.'),
}


def after_figure(label):
    if label not in WIDGETS:
        return ''
    name, title, desc = WIDGETS[label]
    return ('<div class="etkilesim" data-widget="%s"><div class="etk-baslik">%s</div>'
            '<p class="etk-aciklama">%s</p><div class="etk-alan"></div></div>' % (name, title, desc))
