# -*- coding: utf-8 -*-
"""Sayfa şablonu, içindekiler, ön/arka kısım sayfaları."""
import html
import json
import os
import re
import shutil

import figs
from texparse import strip_comments

KITAP_ADI = 'Kısmi Türevli Denklemler'
ALT = 'Ders Notları · I. ve II. Dönem'
YAZAR = 'Prof. Dr. İ. Onur Kıymaz'
KURUM = 'Kırşehir Ahi Evran Üniversitesi'
BIRIM = 'Fen Edebiyat Fakültesi, Matematik Bölümü'
YIL = '2026'
HERE = os.path.dirname(os.path.abspath(__file__))

KAPAK_TIKZ = r"""\begin{tikzpicture}
  \begin{axis}[view={120}{32},width=15cm,height=12cm,axis lines=none,
      colormap={kapak}{rgb255=(31,78,121) rgb255=(90,150,200) rgb255=(235,240,248) rgb255=(230,160,80)},
      domain=-3:3,y domain=-3:3,samples=40,samples y=40]
    \addplot3[surf,shader=faceted interp,draw=white,line width=0.05pt,opacity=0.95]
      {1.4*exp(-1.2*(x+y-1.2)^2)+exp(-1.2*(x-y+1.0)^2)};
  \end{axis}
\end{tikzpicture}"""


def page(title, body, nav_html, pageid, prevnext=('', ''), extra_head=''):
    prev, nxt = prevnext
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · {KITAP_ADI}</title>
<meta name="claude:search" content="Kısmi Türevli Denklemler ders notlarının etkileşimli web sürümü: bölüm bölüm kayan sayfalar, MathJax ile denklemler, kaydırıcılı ve sürüklenebilir grafikler, tıklayınca açılan örnek ve alıştırma çözümleri. Çevrim içi ders kitabı, KTD, PDE textbook.">
<link rel="stylesheet" href="assets/ktd.css">
<link rel="stylesheet" href="assets/jsxgraph.css">
<script src="assets/mathjax-ayar.js"></script>
<script defer src="assets/mathjax/tex-chtml.js"></script>
<script defer src="assets/jsxgraphcore.js"></script>
<script defer src="assets/etkilesim.js"></script>
<script defer src="assets/ktd.js"></script>
{extra_head}
</head>
<body data-sayfa="{pageid}">
<div id="ilerleme"></div>
<header class="ust">
  <button id="menu-dugme" aria-label="İçindekiler">☰</button>
  <a class="ust-baslik" href="index.html">{KITAP_ADI}</a>
  <span class="ust-alt">{ALT}</span>
  <span class="ust-arac">
    <button id="cozum-ac" title="Sayfadaki bütün çözümleri aç/kapat">Çözümleri aç</button>
  </span>
</header>
<nav id="yan" aria-label="İçindekiler">{nav_html}</nav>
<main id="icerik">
{body}
<nav class="sayfa-gecis">{prev}{nxt}</nav>
<footer class="alt">{YAZAR} · {KURUM} · {YIL}</footer>
</main>
</body>
</html>
"""


def nav(chapters_meta, cur, cur_toc):
    out = ['<div class="yan-ic">']
    out.append('<a class="yan-kapak%s" href="index.html">Kapak ve Önsöz</a>' % (' aktif' if cur == 'index' else ''))
    for donem, rng in (('I. Dönem', range(1, 5)), ('II. Dönem', range(5, 9))):
        out.append('<div class="yan-donem">%s</div><ol class="yan-bolumler">' % donem)
        for ch in rng:
            if ch not in chapters_meta:
                out.append('<li class="hazir-degil"><span class="bno">%d</span> <span>%s</span></li>' % (ch, chapters_meta.get(('t', ch), 'Hazırlanıyor')))
                continue
            t = chapters_meta[ch]
            act = cur == ch
            out.append('<li class="%s"><a href="bolum%02d.html"><span class="bno">%d</span> %s</a>' % ('aktif' if act else '', ch, ch, t))
            if act and cur_toc:
                out.append('<ol class="yan-kisimlar">')
                for lvl, hid, num, th in cur_toc:
                    if lvl > 2:
                        continue
                    out.append('<li><a href="#%s" data-hedef="%s">%s%s</a></li>' % (hid, hid, ('<span class="num">%s</span> ' % num) if num else '', th))
                out.append('</ol>')
            out.append('</li>')
        out.append('</ol>')
    out.append('<div class="yan-donem">Ek</div><ul class="yan-ek">')
    for href, t in (('simgeler.html', 'Simgeler ve Kısaltmalar'), ('kaynakca.html', 'Kaynakça'), ('dizin.html', 'Dizin')):
        out.append('<li class="%s"><a href="%s">%s</a></li>' % ('aktif' if cur == href else '', href, t))
    out.append('</ul></div>')
    return ''.join(out)


TR_ORDER = 'aAbBcCçÇdDeEfFgGğĞhHıIiİjJkKlLmMnNoOöÖpPqQrRsSşŞtTuUüÜvVwWxXyYzZ'


def tr_key(s):
    s = re.sub(r'<[^>]+>', '', s)
    return [TR_ORDER.find(ch) if ch in TR_ORDER else 200 + ord(ch) for ch in s.replace('İ', 'i').replace('I', 'ı').lower()]


def copy_assets(out):
    a = os.path.join(out, 'assets')
    os.makedirs(a, exist_ok=True)
    for f in ('ktd.css', 'ktd.js', 'etkilesim.js'):
        shutil.copy(os.path.join(HERE, 'assets', f), a)
    lib = '/tmp/libs'
    shutil.copy(os.path.join(lib, 'jx/package/distrib/jsxgraphcore.js'), a)
    shutil.copy(os.path.join(lib, 'jx/package/distrib/jsxgraph.css'), a)
    mj = os.path.join(a, 'mathjax')
    if not os.path.exists(mj):
        src = os.path.join(lib, 'mj/package/es5')
        os.makedirs(mj)
        shutil.copy(os.path.join(src, 'tex-chtml.js'), mj)
        shutil.copytree(os.path.join(src, 'input/tex/extensions'), os.path.join(mj, 'input/tex/extensions'))
        shutil.copytree(os.path.join(src, 'output/chtml/fonts/woff-v2'), os.path.join(mj, 'output/chtml/fonts/woff-v2'))
        for f in ('LICENSE',):
            p = os.path.join(lib, 'mj/package', f)
            if os.path.exists(p):
                shutil.copy(p, os.path.join(mj, 'LICENSE.txt'))
    open(os.path.join(a, 'mathjax-ayar.js'), 'w').write(MJ_CONF)


MJ_CONF = None


def write_site(out, chapters, titles, kullanilan, mj_macros, labels, kitap, Conv, load_bib):
    global MJ_CONF
    MJ_CONF = ('window.MathJax = {tex: {inlineMath: [["\\\\(", "\\\\)"]], displayMath: [["\\\\[", "\\\\]"]],'
               ' processEnvironments: true, tags: "none", macros: %s},'
               ' chtml: {fontURL: "assets/mathjax/output/chtml/fonts/woff-v2", scale: 1.0, matchFontHeight: false},'
               ' options: {enableMenu: false, skipHtmlTags: ["script","noscript","style","textarea","pre","code","select","option"]},'
               ' loader: {paths: {mathjax: "assets/mathjax"}},'
               ' startup: {typeset: true}};' % json.dumps(mj_macros))
    copy_assets(out)
    meta = {ch: titles.get(ch, 'Bölüm %d' % ch) for ch in chapters}
    # henüz üretilmemiş bölümlerin adları (yan menü için)
    for ch in range(1, 9):
        if ch not in chapters:
            t = strip_comments(open(os.path.join(kitap, 'bolumler', 'bolum%02d.tex' % ch), encoding='utf-8').read())
            m = re.search(r'\\chapter\{([^}]*)\}', t)
            meta[('t', ch)] = m.group(1) if m else ''
    order = sorted(chapters)
    allterms = []
    for idx, ch in enumerate(order):
        c, body = chapters[ch]
        prev = nxt = ''
        if idx > 0:
            p = order[idx - 1]
            prev = '<a class="onceki" href="bolum%02d.html">← Bölüm %d: %s</a>' % (p, p, meta[p])
        else:
            prev = '<a class="onceki" href="index.html">← Kapak ve Önsöz</a>'
        if idx + 1 < len(order):
            n = order[idx + 1]
            nxt = '<a class="sonraki" href="bolum%02d.html">Bölüm %d: %s →</a>' % (n, n, meta[n])
        donem = 'I. Dönem' if ch <= 4 else 'II. Dönem'
        head = ('<div class="bolum-ust"><div class="bolum-donem">%s · Bölüm %d</div>'
                '<h1 id="bol-%d">%s</h1></div>' % (donem, ch, ch, meta[ch]))
        html_ = page('Bölüm %d: %s' % (ch, re.sub('<[^>]+>', '', meta[ch])), head + body,
                     nav(meta, ch, c.toc), 'bolum%02d' % ch, (prev, nxt))
        open(os.path.join(out, 'bolum%02d.html' % ch), 'w', encoding='utf-8').write(html_)
        for key, tid in c.index_terms:
            allterms.append((key, ch, tid))

    # ---- Kapak ve önsöz
    fc = Conv(0)
    on = strip_comments(open(os.path.join(kitap, 'onkisim', 'onsoz.tex'), encoding='utf-8').read())
    on = on.replace(r'\kitapyazari', YAZAR).replace(r'\kitapyili', YIL)
    on = re.sub(r'\\chapter\{[^}]*\}', '', on)
    on = on.replace('Tüm alıştırmaların cevapları kitabın sonundaki\n        \\emph{Cevap Anahtarı}nda bulunur.',
                    'Bu web sürümünde her alıştırmanın cevabı ve adım adım çözümü, alıştırmanın altında tıklayınca açılır.')
    on = re.sub(r'\\hfill\\begin\{tabular\}\{c\}(.*?)\\end\{tabular\}', lambda m: '\n\n\\begin{flushright}' + m.group(1) + '\\end{flushright}', on, flags=re.S)
    onsoz_html = fc.convert(fc.pre(on))
    kapak_svg = figs.render(KAPAK_TIKZ, '13cm', 'png')
    figs.finish()
    chlist = []
    for donem, rng in (('I. Dönem', range(1, 5)), ('II. Dönem', range(5, 9))):
        chlist.append('<div class="kart-donem"><h3>%s</h3><ol>' % donem)
        for ch in rng:
            if ch in chapters:
                chlist.append('<li><a href="bolum%02d.html"><span class="bno">%d</span>%s</a></li>' % (ch, ch, meta[ch]))
            else:
                chlist.append('<li class="hazir-degil"><span class="bno">%d</span>%s <em>(hazırlanıyor)</em></li>' % (ch, meta[('t', ch)]))
        chlist.append('</ol></div>')
    kapak = f"""
<section class="kapak">
  <div class="kapak-yazi">
    <h1>{KITAP_ADI}</h1>
    <div class="kapak-alt">{ALT}</div>
    <div class="kapak-cizgi"></div>
    <div class="kapak-hedef">Lisans Matematik Öğrencileri İçin</div>
    <div class="kapak-yazar">{YAZAR}<br><span>{KURUM}<br>{BIRIM}</span></div>
  </div>
  <img class="kapak-resim" src="{kapak_svg}" alt="">
</section>
<section class="kartlar">{''.join(chlist)}</section>
<section class="onsoz"><h2 id="onsoz">Önsöz</h2>{onsoz_html}
<div class="kutu notkutusu"><div class="kutu-baslik">Web sürümünü kullanma</div><div class="kutu-govde">
<ul><li>Soldaki içindekiler menüsü bölümler ve kısımlar arasında gezinmeyi sağlar; telefonda ☰ düğmesiyle açılır.</li>
<li>Örneklerin çözümleri, alıştırmaların cevapları ve adım adım çözümleri başlıklarına tıklayınca açılır. Üst çubuktaki <em>Çözümleri aç</em> düğmesi sayfadaki hepsini birden açar.</li>
<li>“Etkileşimli” kutulardaki grafiklerde kaydırıcıları oynatabilir, noktaları sürükleyebilirsiniz. Grafiği kaydırmak için iki parmak (ya da fare), yakınlaştırmak için Shift + fare tekerleği kullanılır.</li>
<li>Denklem, teorem ve şekil numaraları tıklanabilir bağlantılardır ve basılı kitaptakiyle aynıdır.</li></ul></div></div>
</section>"""
    nxt = '<a class="sonraki" href="bolum%02d.html">Bölüm %d: %s →</a>' % (order[0], order[0], meta[order[0]]) if order else ''
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(
        page('Kapak', kapak, nav(meta, 'index', None), 'index', ('', nxt)))

    # ---- Simgeler
    sc = Conv(0)
    s = strip_comments(open(os.path.join(kitap, 'onkisim', 'simgeler.tex'), encoding='utf-8').read())
    s = re.sub(r'\\chapter\{[^}]*\}', '', s)
    s = re.sub(r'\\begin\{tabularx\}\{[^}]*\}', r'\\begin{tabular}', s).replace(r'\end{tabularx}', r'\end{tabular}')
    s = re.sub(r'>\{[^{}]*(\{[^{}]*\}[^{}]*)*\}', '', s)
    s = s.replace(r'\section*{', r'\subsection*{')
    sb = sc.convert(sc.pre(s))
    open(os.path.join(out, 'simgeler.html'), 'w', encoding='utf-8').write(
        page('Simgeler ve Kısaltmalar', '<div class="bolum-ust"><h1>Simgeler ve Kısaltmalar</h1></div><div class="simgeler">%s</div>' % sb,
             nav(meta, 'simgeler.html', None), 'simgeler'))

    # ---- Kaynakça
    t = load_bib()
    items = re.findall(r'\\bibitem\{([^}]*)\}(.*?)(?=\\bibitem|\\end\{thebibliography\})', t, flags=re.S)
    kc = Conv(0)
    lis = ''.join('<li id="%s">%s</li>' % (k, kc.pin(kc.pre(v.strip()))) for k, v in items)
    open(os.path.join(out, 'kaynakca.html'), 'w', encoding='utf-8').write(
        page('Kaynakça', '<div class="bolum-ust"><h1>Kaynakça</h1></div><ol class="kaynakca">%s</ol>' % lis,
             nav(meta, 'kaynakca.html', None), 'kaynakca'))

    # ---- Dizin
    groups = {}
    for key, ch, tid in allterms:
        k = re.sub(r'\s+', ' ', key).strip()
        k = re.sub(r'^[^@!]*@', '', k)          # makeindex sıralama anahtarı
        main, _, sub = k.partition('!')
        lst = groups.setdefault(main, {}).setdefault(sub, [])
        if ch not in [c for c, _ in lst]:
            lst.append((ch, tid))
    keys = sorted(groups, key=tr_key)
    out_d = []
    letter = None

    def lk(lst):
        return ', '.join('<a href="bolum%02d.html#%s">Bölüm %d</a>' % (ch, tid, ch) for ch, tid in lst)
    for k in keys:
        plain = re.sub(r'[\\$]', '', k)
        L = {'i': 'İ', 'ı': 'I'}.get(plain[:1], plain[:1].upper())
        if L != letter:
            if letter is not None:
                out_d.append('</ul>')
            letter = L
            out_d.append('<h3 class="dizin-harf">%s</h3><ul class="dizin">' % html.escape(L))
        subs = groups[k]
        out_d.append('<li><span>%s</span> %s' % (kc.pin(k), lk(subs.get('', []))))
        others = sorted([x for x in subs if x], key=tr_key)
        if others:
            out_d.append('<ul class="dizin-alt">%s</ul>' % ''.join(
                '<li><span>%s</span> %s</li>' % (kc.pin(x), lk(subs[x])) for x in others))
        out_d.append('</li>')
    out_d.append('</ul>')
    open(os.path.join(out, 'dizin.html'), 'w', encoding='utf-8').write(
        page('Dizin', '<div class="bolum-ust"><h1>Dizin</h1></div><div class="dizin-sutun">%s</div>' % ''.join(out_d),
             nav(meta, 'dizin.html', None), 'dizin'))
