# -*- coding: utf-8 -*-
"""
KTD Ders Notları — LaTeX kaynaklarından etkileşimli statik web sitesi üretir.

Kullanım:  python3 build.py <kitap_klasoru> <uygulama_klasoru> <cikti_klasoru> [bolum_no ...]

- Ana kitap (kitap/bolumler/bolumNN.tex) ve çözüm kitabı
  (uygulama/bolumler/cozumNN.tex) okunur; LaTeX kaynaklarına dokunulmaz.
- Numaralar ve atıflar kitap/bolumler/*.aux dosyalarından alınır.
- TikZ/pgfplots şekilleri LuaLaTeX ile SVG'ye çevrilir (figs.py).
- Matematik MathJax ile, etkileşimli grafikler JSXGraph ile gösterilir.
"""
import html
import json
import os
import re
import subprocess
import sys
import unicodedata

from texparse import (strip_comments, match_brace, read_group, read_opt,
                      find_env_end, replace_cmd, split_top, skip_ws)
import figs
import widgets

KITAP, UYG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
ONLY = [int(a) for a in sys.argv[4:]] or list(range(1, 9))

MACROS = r"""
\newcommand{\R}{\mathbb{R}}
\newcommand{\pd}[2]{\frac{\partial #1}{\partial #2}}
\newcommand{\pdd}[2]{\frac{\partial^2 #1}{\partial #2^2}}
\newcommand{\pdk}[3]{\frac{\partial^2 #1}{\partial #2\,\partial #3}}
\newcommand{\jak}[2]{\frac{\partial(#1)}{\partial(#2)}}
"""
MJ_MACROS = {
    'R': r'\mathbb{R}',
    'pd': [r'\frac{\partial #1}{\partial #2}', 2],
    'pdd': [r'\frac{\partial^2 #1}{\partial #2^2}', 2],
    'pdk': [r'\frac{\partial^2 #1}{\partial #2\,\partial #3}', 3],
    'jak': [r'\frac{\partial(#1)}{\partial(#2)}', 2],
}

STAR = '★'

# ---------------------------------------------------------------------------
#  Etiketler (aux)
# ---------------------------------------------------------------------------
LABELS = {}      # etiket -> (numara, bölüm_no)
TOC_AUX = {}     # bölüm -> [(düzey, numara, başlık)]
CHAPTER_TITLES = {}


def load_aux():
    for n in range(1, 9):
        p = os.path.join(KITAP, 'bolumler', 'bolum%02d.aux' % n)
        txt = open(p, encoding='utf-8').read()
        for m in re.finditer(r'\\newlabel\{([^}]*)\}\{\{([^}]*)\}', txt):
            LABELS[m.group(1)] = (m.group(2), n)


def page_of(ch):
    return 'bolum%02d.html' % ch


def ref_link(lbl, fmt='{}', cur=None):
    if lbl not in LABELS:
        print('  ! bilinmeyen etiket', lbl, file=sys.stderr)
        return '??'
    num, ch = LABELS[lbl]
    href = ('' if ch == cur else page_of(ch)) + '#' + anchor_id(lbl)
    return r'\href{%s}{%s}' % (href.replace('#', r'\#'), fmt.format(num))


def anchor_id(lbl):
    return re.sub(r'[^A-Za-z0-9_-]', '-', lbl)


# ---------------------------------------------------------------------------
#  pandoc
# ---------------------------------------------------------------------------
def pandoc(tex):
    r = subprocess.run(['pandoc', '-f', 'latex', '-t', 'html5', '--mathjax',
                        '--wrap=none'],
                       input=MACROS + tex, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr, file=sys.stderr)
        raise RuntimeError('pandoc')
    if r.stderr.strip():
        for line in r.stderr.strip().split('\n'):
            if 'Could not' in line or 'Skipped' in line:
                print('  pandoc:', line[:160], file=sys.stderr)
    return r.stdout


def pandoc_inline(tex):
    h = pandoc(tex).strip()
    h = re.sub(r'^<p>', '', h)
    h = re.sub(r'</p>$', '', h)
    return h


# ---------------------------------------------------------------------------
#  Dönüştürücü
# ---------------------------------------------------------------------------
class Conv:
    def __init__(self, ch, kind='kitap'):
        self.ch = ch
        self.kind = kind            # 'kitap' | 'cozum'
        self.tokens = {}
        self.ntok = 0
        self.c_box = 0             # örnek/tanım/teorem ortak sayacı
        self.c_eq = 0
        self.c_fig = 0
        self.c_tab = 0
        self.c_alis = 0
        self.c_sec = 0
        self.c_sub = 0
        self.toc = []              # (düzey, id, numara, başlık_html)
        self.figlist = []
        self.index_terms = []      # (terim, id)
        self.solutions = {}        # alıştırma no -> html
        self.adim = 0

    # -- belirteçler --------------------------------------------------------
    def tok(self, html_, block=True):
        self.ntok += 1
        t = 'KTDTOK%05dX' % self.ntok
        self.tokens[t] = (html_, block)
        return ('\n\n%s\n\n' % t) if block else t

    def detok(self, h):
        # blok belirteçleri: <p>TOK</p>
        for _ in range(6):
            changed = False
            for t, (sn, block) in self.tokens.items():
                if t not in h:
                    continue
                changed = True
                if block:
                    h = h.replace('<p>%s</p>' % t, sn)
                    h = re.sub(r'<p>(\s*)%s(\s*)' % t, lambda m: sn + '<p>', h)
                h = h.replace(t, sn)
            if not changed:
                break
        h = re.sub(r'<p>\s*</p>', '', h)
        return h

    # -- satır içi önişleme ---------------------------------------------------
    def inline_pre(self, s):
        cur = self.ch if self.kind == 'kitap' else None
        s = s.replace(r'\clearpage', '').replace(r'\newpage', '')
        s = re.sub(r'\\needspace\{[^}]*\}', '', s)
        s = re.sub(r'\\(medskip|bigskip|smallskip|noindent|centering|panelaltyazi|hfill|raggedright)(?![a-zA-Z])', ' ', s)
        s = re.sub(r'\\(small|footnotesize|scriptsize|large|normalsize)(?![a-zA-Z])', '', s)
        s = s.replace(r'\zorlukaciklama', STAR + ' Temel \\quad ' + STAR * 2 + ' Orta \\quad ' + STAR * 3 + ' İleri')
        s = s.replace(r'\cozumbitti', r' $\blacktriangleleft$')
        s = s.replace(r'\formulbitti', r'\tag*{$\blacktriangleleft$}')
        s = re.sub(r'\\texorpdfstring\{', r'\\ktdfirst{', s)
        s = replace_cmd(s, 'ktdfirst', 2, lambda a, b: a)
        s = replace_cmd(s, 'ref', 1, lambda l: ref_link(l, '{}', cur))
        s = replace_cmd(s, 'eqref', 1, lambda l: ref_link(l, '({})', cur))
        s = replace_cmd(s, 'dn', 1, lambda l: ref_link(l, '{}', None))
        s = replace_cmd(s, 'dneq', 1, lambda l: ref_link(l, '({})', None))
        s = replace_cmd(s, 'cite', 1, lambda keys: '[' + ', '.join(
            r'\href{kaynakca.html\#%s}{%s}' % (k.strip(), BIB.get(k.strip(), k)) for k in keys.split(',')) + ']')
        s = replace_cmd(s, 'terim', 1, self._terim, opt=True)
        s = replace_cmd(s, 'index', 1, self._index)
        s = replace_cmd(s, 'paragraph', 1, lambda t: '\n\n\\textbf{%s} ' % t)
        s = replace_cmd(s, 'url', 1, lambda u: r'\href{%s}{%s}' % (u, u))
        s = re.sub(r'\\begin\{enumerate\}\[[^\]]*label=\(\\alph\*\)[^\]]*\]', r'\\begin{enumerate}[(a)]', s)
        s = re.sub(r'\\begin\{(itemize|enumerate)\}\[(?!\(a\))[^\]]*\]', r'\\begin{\1}', s)
        s = s.replace('Cevaplar kitabın sonundadır.', 'Her alıştırmanın cevabı ve adım adım çözümü, altındaki düğmelere tıklayınca açılır.')
        return s

    def pin(self, tex):
        return self.detok(pandoc_inline(tex))

    def pre(self, s):
        m = re.search(r'\\tdplotsetmaincoords\{[^}]*\}\{[^}]*\}', s)
        if m:
            figs.TDPLOT = m.group(0)
            s = s.replace(m.group(0), '')
        stash = []
        def keep(m):
            stash.append(m.group(0))
            return 'KTDTIKZ%dX' % (len(stash) - 1)
        s = re.sub(r'\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}', keep, s, flags=re.S)
        s = self.inline_pre(s)
        for i, t in enumerate(stash):
            t = replace_cmd(t, 'ref', 1, lambda l: LABELS.get(l, ('??',))[0])
            t = replace_cmd(t, 'eqref', 1, lambda l: '(%s)' % LABELS.get(l, ('??',))[0])
            s = s.replace('KTDTIKZ%dX' % i, t)
        return s

    def _index(self, key):
        tid = 'terim-%d-%d' % (self.ch, len(self.index_terms) + 1)
        self.index_terms.append((key, tid))
        return self.tok('<span class="capa" id="%s"></span>' % tid, block=False)

    def _terim(self, o, args):
        word = args[0]
        key = o or word
        tid = 'terim-%d-%d' % (self.ch, len(self.index_terms) + 1)
        self.index_terms.append((key, tid))
        return self.tok('<strong class="terim" id="%s">%s</strong>' % (tid, self.pin(word)), block=False)

    # -- blok dönüştürme ------------------------------------------------------
    BOXES = ['ornek', 'tanim', 'teorem', 'yontem', 'uyari', 'notkutusu', 'hatirlatma',
             'hedefler', 'ozet', 'alistirma', 'kaynaklar', 'figure', 'table', 'soru',
             'sonuc', 'kullanilan', 'tikzpicture', 'center',
             'equation', 'equation*', 'align', 'align*', 'gather', 'gather*',
             'multline', 'multline*']

    def convert(self, tex):
        tex = self.blocks(tex)
        h = pandoc(tex)
        return self.detok(h)

    def blocks(self, tex):
        """Üst düzey özel ortamları ve başlıkları belirteçlerle değiştirir."""
        pat = re.compile(r'\\begin\{(' + '|'.join(re.escape(b) for b in self.BOXES) + r')\}'
                         r'|\\(chapter|section|subsection)(\*?)\{|\\adim\{|\\saglama(?![a-zA-Z])|\\kisim\{|\\cozum(?![a-zA-Z])')
        out = []
        pos = 0
        while True:
            m = pat.search(tex, pos)
            if not m:
                out.append(tex[pos:])
                break
            out.append(tex[pos:m.start()])
            if m.group(1):
                name = m.group(1)
                bs = m.end()
                be, ee = find_env_end(tex, name, bs)
                body = tex[bs:be]
                out.append(self.env(name, body))
                pos = ee
            elif m.group(2):
                lvl, star = m.group(2), m.group(3)
                k = match_brace(tex, m.end() - 1)
                title = tex[m.end():k]
                pos = k + 1
                lbl = None
                mm = re.match(r'\s*\\label\{([^}]*)\}', tex[pos:])
                if mm:
                    lbl = mm.group(1)
                    pos += mm.end()
                out.append(self.heading(lvl, star, title, lbl))
            elif m.group(0).startswith(r'\adim'):
                k = match_brace(tex, m.end() - 1)
                t = tex[m.end():k]
                pos = k + 1
                self.adim += 1
                out.append('\n\n' + self.tok('<span class="adim">%d.&nbsp;adım%s.</span> ' % (
                    self.adim, (': ' + self.pin(t)) if t.strip() else ''), block=False) + ' ')
            elif m.group(0).startswith(r'\saglama'):
                pos = m.end()
                out.append('\n\n' + self.tok('<span class="saglama">Sağlama.</span> ', block=False) + ' ')
            elif m.group(0).startswith(r'\kisim'):
                k = match_brace(tex, m.end() - 1)
                pos = k + 1
            elif m.group(0).startswith(r'\cozum'):
                pos = m.end()
        return ''.join(out)

    def heading(self, lvl, star, title, lbl):
        th = self.pin(title)
        if lvl == 'chapter':
            CHAPTER_TITLES[self.ch] = th
            return self.tok('')
        if lvl == 'section':
            if star:
                hid = 'kisim-' + slug(title)
                self.toc.append((2, hid, '', th))
                return self.tok('<h2 id="%s">%s</h2>' % (hid, th))
            self.c_sec += 1
            self.c_sub = 0
            num = '%d.%d' % (self.ch, self.c_sec)
            hid = anchor_id(lbl) if lbl else 'kisim-%s' % num.replace('.', '-')
            if lbl:
                check(lbl, num)
            self.toc.append((2, hid, num, th))
            extra = ''
            if title.strip() == 'Alıştırmalar' and self.ch in KULLANILAN and self.kind == 'kitap':
                extra = ('<details class="kutu kullanilan"><summary class="kutu-baslik">✎ Çözümlerde başvurulan sonuçlar</summary>'
                         '<div class="kutu-govde">%s</div></details>' % KULLANILAN[self.ch])
            return self.tok('<h2 id="%s"><span class="num">%s</span> %s</h2>%s' % (hid, num, th, extra))
        # subsection
        if star:
            hid = 'alt-' + slug(title)
            return self.tok('<h3 id="%s">%s</h3>' % (hid, th))
        self.c_sub += 1
        num = '%d.%d.%d' % (self.ch, self.c_sec, self.c_sub)
        hid = anchor_id(lbl) if lbl else 'kisim-%s' % num.replace('.', '-')
        if lbl:
            check(lbl, num)
        self.toc.append((3, hid, num, th))
        return self.tok('<h3 id="%s"><span class="num">%s</span> %s</h3>' % (hid, num, th))

    # -- ortamlar --------------------------------------------------------------
    def env(self, name, body):
        if name in ('equation', 'equation*', 'align', 'align*', 'gather', 'gather*',
                    'multline', 'multline*'):
            return self.math_env(name, body)
        if name in ('ornek', 'tanim', 'teorem'):
            return self.numbered_box(name, body)
        if name in ('yontem', 'uyari', 'notkutusu', 'hatirlatma', 'hedefler', 'ozet',
                    'sonuc', 'kullanilan'):
            return self.simple_box(name, body)
        if name == 'alistirma':
            return self.alistirma(body)
        if name == 'soru':
            return self.tok('')   # çözüm kitabında soru metni ana kitaptan gelir
        if name == 'kaynaklar':
            return self.kaynaklar(body)
        if name == 'figure':
            return self.figure(body)
        if name == 'table':
            return self.table(body)
        if name == 'tikzpicture':
            code = r'\begin{tikzpicture}' + body + r'\end{tikzpicture}'
            code = replace_cmd(code, 'ref', 1, lambda l: LABELS.get(l, ('??',))[0])
            svg = figs.render(code, '13cm', figs.fmt_for(code))
            return self.tok('<figure class="sekil tek"><img src="%s" alt="Şekil" loading="lazy" data-olcek="%s"></figure>' % (svg, figs.SCALE[svg.rsplit('.', 1)[1]]))
        if name == 'center' and r'\captionof{table}' in body:
            b = body.replace(r'\captionof{table}', r'\caption')
            b = re.sub(r'\\begin\{minipage\}(\[[^]]*\])?\{[^}]*\}', '', b).replace(r'\end{minipage}', '')
            return self.table(b)
        if name == 'center':
            return self.tok('<div class="ortala">%s</div>' % self.convert(body))
        raise ValueError(name)

    def math_env(self, name, body):
        labels = []
        star = name.endswith('*')
        base = name.rstrip('*')
        if base == 'equation':
            lbls = re.findall(r'\\label\{([^}]*)\}', body)
            body = re.sub(r'\\label\{[^}]*\}', '', body)
            if star:
                inner = body
            else:
                self.c_eq += 1
                num = '%d.%d' % (self.ch, self.c_eq)
                for l in lbls:
                    check(l, num)
                    labels.append(l)
                inner = body.rstrip() + r' \tag{%s}' % num
            latex = r'\[' + inner + r'\]'
        else:
            rows = split_top(body)
            newrows = []
            for r in rows:
                lbls = re.findall(r'\\label\{([^}]*)\}', r)
                r2 = re.sub(r'\\label\{[^}]*\}', '', r)
                if star or re.search(r'\\(notag|nonumber)\b', r2) or not r2.strip():
                    newrows.append(r2)
                    continue
                self.c_eq += 1
                num = '%d.%d' % (self.ch, self.c_eq)
                for l in lbls:
                    check(l, num)
                    labels.append(l)
                newrows.append(r2.rstrip() + r' \tag{%s}' % num)
            latex = r'\begin{%s}' % name + '\\\\\n'.join(newrows) + r'\end{%s}' % name
        latex = self.inline_math_fix(latex)
        anchors = ''.join('<span id="%s" class="capa"></span>' % anchor_id(l) for l in labels)
        return self.tok('%s<span class="math display">%s</span>' % (anchors, html.escape(latex, quote=False)),
                        block=False)

    def inline_math_fix(self, latex):
        # \href ifadesi matematik içinde (\text{} içinde atıf) MathJax'te sorun çıkarmasın
        return latex

    def parse_box_head(self, body, nopt=2):
        opts = []
        i = 0
        for _ in range(nopt):
            o, i2 = read_opt(body, i)
            if o is None:
                break
            opts.append(o)
            i = i2
        return opts, body[i:]

    def numbered_box(self, name, body):
        opts, body = self.parse_box_head(body)
        title = opts[0] if opts else ''
        lbl = opts[1] if len(opts) > 1 else None
        self.c_box += 1
        num = '%d.%d' % (self.ch, self.c_box)
        if lbl:
            check(lbl, num)
        bid = anchor_id(lbl) if lbl else '%s-%s' % (name, num.replace('.', '-'))
        ad = {'ornek': 'Örnek', 'tanim': 'Tanım', 'teorem': 'Teorem'}[name]
        th = ''
        if title.strip():
            tt = self.pin((title))
            th = (' – ' + tt) if name == 'ornek' else (' (' + tt + ')')
        head = '<div class="kutu-baslik">%s %s%s</div>' % (ad, num, th)
        if name == 'ornek':
            parts = re.split(r'\\cozum(?![a-zA-Z])', body, maxsplit=1)
            q = self.convert(parts[0])
            if len(parts) > 1:
                sol = self.convert(parts[1])
                inner = q + ('<details class="ornek-cozum"><summary>Çözümü göster</summary>'
                             '<div class="cozum-govde"><span class="cozum-etiket">Çözüm.</span>%s</div></details>' % sol)
            else:
                inner = q
        else:
            inner = self.convert(body)
        return self.tok('<div class="kutu %s" id="%s">%s<div class="kutu-govde">%s</div></div>' % (
            name, bid, head, inner))

    def simple_box(self, name, body):
        default = {'yontem': 'Yöntem', 'uyari': 'Dikkat', 'notkutusu': 'Not',
                   'hatirlatma': 'Ön Bilgi Hatırlatması',
                   'hedefler': 'Bu bölümün sonunda şunları yapabileceksiniz',
                   'ozet': 'Bölüm Özeti', 'sonuc': 'Sonuç',
                   'kullanilan': 'Bu bölümün çözümlerinde başvurulan sonuçlar'}[name]
        opts, body = self.parse_box_head(body, 1) if name not in ('hedefler', 'ozet', 'kullanilan') else ([], body)
        t = opts[0] if opts else ''
        if name == 'yontem':
            title = 'Yöntem' + (': ' + self.pin((t)) if t else '')
        else:
            title = self.pin((t)) if t else default
        icon = {'yontem': '☞ ', 'uyari': '■ ', 'hatirlatma': '✎ '}.get(name, '')
        if name == 'hatirlatma':
            return self.tok('<details class="kutu hatirlatma" open><summary class="kutu-baslik">%s%s</summary>'
                            '<div class="kutu-govde">%s</div></details>' % (icon, title, self.convert(body)))
        return self.tok('<div class="kutu %s"><div class="kutu-baslik">%s%s</div><div class="kutu-govde">%s</div></div>' % (
            name, icon, title, self.convert(body)))

    def alistirma(self, body):
        g, i = read_group(body, 0)
        level = int(g)
        body = body[i:]
        self.c_alis += 1
        num = '%d.%d' % (self.ch, self.c_alis)
        lbls = re.findall(r'\\label\{([^}]*)\}', body)
        for l in lbls:
            check(l, num)
        body = re.sub(r'\\label\{[^}]*\}', '', body)
        cevap = None
        for st, en, o, args in find_cmd_args_list(body, 'cevap', 1):
            cevap = args[0]
            body = body[:st] + body[en:]
            break
        q = self.convert(body)
        aid = anchor_id(lbls[0]) if lbls else 'alistirma-%s' % num.replace('.', '-')
        parts = ['<div class="alistirma" id="%s" data-zorluk="%d">' % (aid, level),
                 '<div class="alis-no">%s <span class="yildiz" title="%s">%s</span></div>' % (
                     num, ['', 'Temel', 'Orta', 'İleri'][level], STAR * level),
                 '<div class="alis-govde">', q]
        if cevap is not None:
            parts.append('<details class="cevap"><summary>Cevap</summary><div>%s</div></details>' % self.convert(cevap))
        sol = SOLUTIONS.get(self.ch, {}).get(self.c_alis)
        if sol:
            parts.append('<details class="tam-cozum"><summary>Adım adım çözüm</summary><div class="cozum-govde">%s</div></details>' % sol)
        parts.append('</div></div>')
        return self.tok(''.join(parts))

    def kaynaklar(self, body):
        items = []
        for kind in ('webkaynak', 'videokaynak'):
            for st, en, o, args in find_cmd_args_list(body, kind, 3):
                items.append((st, kind, args))
        items.sort()
        lis = []
        for _, kind, (t, url, d) in items:
            icon = '▶' if kind == 'videokaynak' else '➤'
            lis.append('<li class="%s"><span class="ikon">%s</span><a href="%s" target="_blank" rel="noopener"><strong>%s</strong></a><br><span class="acik">%s</span><br><span class="url">%s</span></li>' % (
                kind, icon, html.escape(url.strip()), self.pin((t)),
                self.pin((d)), html.escape(url.strip())))
        self.toc.append((2, 'ek-kaynaklar', '', 'Ek Kaynaklar: Web ve Video'))
        return self.tok('<h2 id="ek-kaynaklar">Ek Kaynaklar: Web ve Video</h2><ul class="kaynaklar">%s</ul>' % ''.join(lis))

    # -- şekil ve tablolar --------------------------------------------------------
    def figure(self, body):
        body = re.sub(r'^\s*\[[a-zA-Z!]*\]', '', body)
        # paneller (minipage) ya da tek şekil
        panels = []
        mp = re.compile(r'\\begin\{minipage\}')
        if mp.search(body) and r'\caption' in body.split(r'\begin{minipage}', 1)[1]:
            pos = 0
            while True:
                m = mp.search(body, pos)
                if not m:
                    break
                i = m.end()
                o, i = read_opt(body, i)
                w, i = read_group(body, i)
                be, ee = find_env_end(body, 'minipage', i)
                frac = re.match(r'\s*([0-9.]*)\\linewidth', w)
                width = float(frac.group(1) or 1) * 13.0 if frac else 13.0
                panels.append((body[i:be], width))
                pos = ee
        else:
            panels.append((body, 13.0))
        figs_html, wids = [], []
        for pb, width in panels:
            fh, wh = self.one_figure(pb, width)
            figs_html.append(fh)
            wids.append(wh)
        cls = 'sekil-panel' if len(figs_html) > 1 else ''
        return self.tok('<div class="sekiller %s">%s</div>%s' % (cls, ''.join(figs_html), ''.join(wids)))

    def one_figure(self, body, width_cm):
        caps = list(find_cmd_args_list(body, 'caption', 1, opt=True))
        lbls = re.findall(r'\\label\{([^}]*)\}', body)
        imgs = []
        for m in re.finditer(r'\\begin\{tikzpicture\}', body):
            be, ee = find_env_end(body, 'tikzpicture', m.end())
            code = body[m.start():ee]
            imgs.append(figs.render(code, '%.2fcm' % width_cm, figs.fmt_for(code)))
        cap_html = ''
        fid = ''
        if caps:
            self.c_fig += 1
            num = ('Ç' if self.kind == 'cozum' else '') + '%d.%d' % (self.ch, self.c_fig)
            for l in lbls:
                check(l, num)
            fid = anchor_id(lbls[0]) if lbls else 'sekil-' + num.replace('.', '-')
            short, cap = caps[0][2], caps[0][3][0]
            cap_html = '<figcaption><span class="sekil-no">Şekil %s.</span> %s</figcaption>' % (
                num, self.pin((cap)))
            self.figlist.append((fid, num, self.pin((short or cap))))
        img_html = ''.join('<img src="%s" alt="Şekil" loading="lazy" data-olcek="%s">' % (s, figs.SCALE[s.rsplit('.', 1)[1]]) for s in imgs)
        wid = widgets.after_figure(lbls[0] if lbls else None)
        return '<figure class="sekil" id="%s">%s%s</figure>' % (fid, img_html, cap_html), wid

    def table(self, body):
        body = re.sub(r'^\s*\[[a-zA-Z!]*\]', '', body)
        caps = list(find_cmd_args_list(body, 'caption', 1, opt=True))
        lbls = re.findall(r'\\label\{([^}]*)\}', body)
        self.c_tab += 1
        num = '%d.%d' % (self.ch, self.c_tab)
        for l in lbls:
            check(l, num)
        tid = anchor_id(lbls[0]) if lbls else 'tablo-' + num.replace('.', '-')
        cap = caps[0][3][0] if caps else ''
        rest = body
        for st, en, o, a in reversed(caps):
            rest = rest[:st] + rest[en:]
        rest = re.sub(r'\\label\{[^}]*\}', '', rest)
        rest = re.sub(r'\\begin\{tabularx\}\{[^}]*\}', r'\\begin{tabular}', rest).replace(r'\end{tabularx}', r'\end{tabular}')
        rest = re.sub(r'>\{[^{}]*(\{[^{}]*\}[^{}]*)*\}', '', rest)
        return self.tok('<div class="tablo" id="%s"><div class="tablo-baslik"><span class="sekil-no">Tablo %s.</span> %s</div>%s</div>' % (
            tid, num, self.pin((cap)), self.convert(rest)))


def find_cmd_args_list(s, cmd, n, opt=False):
    from texparse import find_cmd_args
    return list(find_cmd_args(s, cmd, n, opt))


MISMATCH = []


def check(lbl, num):
    if lbl in LABELS and LABELS[lbl][0] != num:
        MISMATCH.append((lbl, LABELS[lbl][0], num))


def slug(t):
    t = unicodedata.normalize('NFKD', t)
    t = ''.join(c for c in t if not unicodedata.combining(c))
    t = t.replace('ı', 'i')
    return re.sub(r'[^a-zA-Z0-9]+', '-', t).strip('-').lower()[:40]


# ---------------------------------------------------------------------------
#  Kaynakça
# ---------------------------------------------------------------------------
BIB = {}


def load_bib():
    t = open(os.path.join(KITAP, 'arkakisim', 'kaynakca.tex'), encoding='utf-8').read()
    keys = re.findall(r'\\bibitem\{([^}]*)\}', t)
    for i, k in enumerate(keys, 1):
        BIB[k] = str(i)
    return t


# ---------------------------------------------------------------------------
#  Çözüm kitabı
# ---------------------------------------------------------------------------
SOLUTIONS = {}
KULLANILAN = {}


def load_solutions(ch):
    src = strip_comments(open(os.path.join(UYG, 'bolumler', 'cozum%02d.tex' % ch), encoding='utf-8').read())
    c = Conv(ch, 'cozum')
    k = 0
    for fm in re.finditer(r'\\begin\{figure\}(.*?)\\end\{figure\}', src, flags=re.S):
        for cm in re.finditer(r'\\caption|\\label\{([^}]*)\}', fm.group(1)):
            if cm.group(0).startswith('\\caption'):
                k += 1
            elif k:
                LABELS[cm.group(1)] = ('Ç%d.%d' % (ch, k), ch)
    src = c.pre(src)
    # kullanılan kutusu
    m = re.search(r'\\begin\{kullanilan\}', src)
    if m:
        be, ee = find_env_end(src, 'kullanilan', m.end())
        KULLANILAN[ch] = c.convert(src[m.end():be])
    starts = [m.start() for m in re.finditer(r'\\begin\{soru\}', src)]
    sols = {}
    for k, st in enumerate(starts):
        be, ee = find_env_end(src, 'soru', src.index('}', st) + 1)
        end = starts[k + 1] if k + 1 < len(starts) else len(src)
        part = src[ee:end]
        part = re.sub(r'\\kisim\{[^}]*\}', '', part)
        c.adim = 0
        sols[k + 1] = c.convert(part)
    SOLUTIONS[ch] = sols
    return len(starts)


# ---------------------------------------------------------------------------
#  Bölüm
# ---------------------------------------------------------------------------
def build_chapter(ch):
    src = strip_comments(open(os.path.join(KITAP, 'bolumler', 'bolum%02d.tex' % ch), encoding='utf-8').read())
    c = Conv(ch)
    src = c.pre(src)
    body = c.convert(src)
    return c, body


if __name__ == '__main__':
    load_aux()
    load_bib()
    import site_tpl
    os.makedirs(OUT, exist_ok=True)
    figs.setup(KITAP, UYG, OUT)
    chapters = {}
    for ch in ONLY:
        n = load_solutions(ch)
        print('Bölüm', ch, ': çözüm', n, file=sys.stderr)
        c, body = build_chapter(ch)
        print('  alıştırma', c.c_alis, 'şekil', c.c_fig, 'tablo', c.c_tab, 'denklem', c.c_eq, file=sys.stderr)
        if n != c.c_alis:
            print('  ! çözüm sayısı alıştırma sayısıyla uyuşmuyor', file=sys.stderr)
        chapters[ch] = (c, body)
    figs.finish()
    for l, a, b in MISMATCH:
        print('  ! numara farkı', l, 'aux', a, 'web', b, file=sys.stderr)
    site_tpl.write_site(OUT, chapters, CHAPTER_TITLES, KULLANILAN, MJ_MACROS, LABELS, KITAP, Conv, load_bib)
