# -*- coding: utf-8 -*-
"""TikZ/pgfplots şekillerini LuaLaTeX + pdftocairo ile SVG'ye çevirir."""
import hashlib
import os
import re
import shutil
import subprocess
import sys

PENDING = []          # (ad, kod, genişlik)
OUTDIR = None
PREAMBLE = None
TDPLOT = ''
DPI = 200
# ekranda gösterim çarpanı: SVG için 1.3, PNG için aynı fiziksel boyutu verecek oran
SCALE = {'svg': 1.3, 'png': round(1.3 * 96 / DPI, 4)}


def fmt_for(code):
    """3B yüzeyler ve gölgeli çizimler SVG'de çok büyük ve bozuk çıkar: PNG kullan."""
    return 'png' if re.search(r'addplot3|\\shade|shader|tdplot|surf\b|\bmesh\b', code) else 'svg'
CACHE = os.path.expanduser('~/ktd-sekil-onbellek')


def setup(kitap, uyg, out):
    global OUTDIR, PREAMBLE
    OUTDIR = os.path.join(out, 'sekiller')
    shutil.rmtree(OUTDIR, ignore_errors=True)
    os.makedirs(OUTDIR, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    sty = open(os.path.join(kitap, 'ktd-stil.sty'), encoding='utf-8').read().split('\n')
    keep = []
    take = False
    for line in sty:
        if re.match(r'\\RequirePackage(\[[^]]*\])?\{(babel|amsmath,amssymb,mathtools|fontspec|unicode-math|xcolor|pifont)\}', line) \
                or line.startswith(r'\set') or line.startswith(r'\definecolor'):
            keep.append(line)
        if line.startswith(r'\RequirePackage{tikz}'):
            take = True
        if take:
            keep.append(line)
            if line.startswith('}'):
                take = False
        if line.startswith(r'\newcommand{\R}') or line.startswith(r'\newcommand{\pd') or line.startswith(r'\newcommand{\jak'):
            keep.append(line)
    PREAMBLE = ('\\documentclass[tikz,border=2pt]{standalone}\n' + '\n'.join(keep) +
                '\n\\usepackage{tikz-3dplot}\n\\linespread{1.0}\n')


def render(code, width, fmt='svg'):
    h = hashlib.sha1((code + width).encode()).hexdigest()[:12]
    name = 'sekil-%s.%s' % (h, fmt)
    PENDING.append((name, code, width))
    return 'sekiller/' + name


def _compile(items, tag):
    d = os.path.join('/tmp/ktdfig', tag)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    body = []
    for name, code, width in items:
        pre = TDPLOT if 'tdplot_main_coords' in code else ''
        body.append('\\setlength{\\linewidth}{%s}\\setlength{\\textwidth}{%s}%s\n%s\n' % (width, width, pre, code))
    tex = PREAMBLE + '\\begin{document}\n' + '\n'.join(body) + '\\end{document}\n'
    open(os.path.join(d, 'f.tex'), 'w', encoding='utf-8').write(tex)
    r = subprocess.run(['lualatex', '-interaction=nonstopmode', '-halt-on-error', 'f.tex'],
                       cwd=d, capture_output=True, text=True)
    pdf = os.path.join(d, 'f.pdf')
    if r.returncode != 0 or not os.path.exists(pdf):
        return None, r.stdout[-3000:]
    n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
    if n != len(items):
        return None, 'sayfa sayısı %d != %d' % (n, len(items))
    for i, (name, code, width) in enumerate(items, 1):
        out = os.path.join(CACHE, name)
        if name.endswith('.png'):
            subprocess.run(['pdftocairo', '-png', '-r', str(DPI), '-transp', '-singlefile', '-f', str(i), '-l', str(i), pdf, out[:-4]], check=True)
        else:
            subprocess.run(['pdftocairo', '-svg', '-f', str(i), '-l', str(i), pdf, out], check=True)
    return True, ''


def finish():
    todo = []
    seen = set()
    for name, code, width in PENDING:
        if name in seen:
            continue
        seen.add(name)
        if not os.path.exists(os.path.join(CACHE, name)):
            todo.append((name, code, width))
    print('Şekiller: %d toplam, %d derlenecek' % (len(seen), len(todo)), file=sys.stderr)
    if todo:
        ok, log = _compile(todo, 'toplu')
        if not ok:
            print('  toplu derleme başarısız, tek tek deneniyor', file=sys.stderr)
            for it in todo:
                ok, log = _compile([it], it[0])
                if not ok:
                    print('  ! şekil derlenemedi', it[0], log[-1500:], file=sys.stderr)
    for name in seen:
        src = os.path.join(CACHE, name)
        if os.path.exists(src):
            shutil.copy(src, os.path.join(OUTDIR, name))
