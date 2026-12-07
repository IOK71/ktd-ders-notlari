#!/usr/bin/env python3
"""Ders notlarının (../kitap) derlenmiş aux dosyalarındaki \\newlabel satırlarını
ana-etiketler.aux dosyasında toplar. Ana kitap yeniden derlendikten sonra çalıştırın:
    python3 ana-etiketler.py [ana_kitap_klasoru]"""
import sys, glob, os
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kitap')
files = [os.path.join(src, 'ktd.aux')] + sorted(glob.glob(os.path.join(src, 'bolumler', 'bolum*.aux')))
out = ['\\relax']
for f in files:
    for line in open(f, encoding='utf-8'):
        if line.startswith('\\newlabel{') and not line.startswith('\\newlabel{tcb@'):
            out.append(line.rstrip('\n'))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ana-etiketler.aux'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(len(out) - 1, 'etiket yazıldı')
