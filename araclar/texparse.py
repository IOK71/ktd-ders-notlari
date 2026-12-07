# -*- coding: utf-8 -*-
"""LaTeX kaynak metni için küçük ayrıştırma yardımcıları."""
import re


def strip_comments(tex):
    out = []
    for line in tex.split('\n'):
        i = 0
        cut = None
        while i < len(line):
            c = line[i]
            if c == '\\':
                i += 2
                continue
            if c == '%':
                cut = i
                break
            i += 1
        if cut is not None:
            line = line[:cut]
            out.append(line + '\x00')  # yorum satır sonu: satırı birleştir
        else:
            out.append(line)
    s = '\n'.join(out)
    # LaTeX'te % satır sonunu yutar; ancak tamamen yorum olan satırlar boş satır sayılmaz
    s = re.sub(r'\x00\n[ \t]*', '', s)
    s = s.replace('\x00', '')
    return s


def match_brace(s, i, open_='{', close='}'):
    """s[i] == open_ ise eşleşen kapanışın indeksini döndürür."""
    assert s[i] == open_, (s[i:i + 40], open_)
    depth = 0
    j = i
    while j < len(s):
        c = s[j]
        if c == '\\':
            j += 2
            continue
        if c == open_:
            depth += 1
        elif c == close:
            depth -= 1
            if depth == 0:
                return j
        j += 1
    raise ValueError('eşleşmeyen parantez: ' + s[i:i + 60])


def skip_ws(s, i):
    while i < len(s) and s[i] in ' \t\n':
        i += 1
    return i


def read_group(s, i):
    """i'den itibaren (boşlukları atlayarak) {..} grubunu okur. (içerik, son+1)"""
    j = skip_ws(s, i)
    if j < len(s) and s[j] == '{':
        k = match_brace(s, j)
        return s[j + 1:k], k + 1
    return None, i


def read_opt(s, i):
    """[..] isteğe bağlı argümanı (iç içe {} ve [] destekli)."""
    j = i
    while j < len(s) and s[j] in ' \t':
        j += 1
    if j < len(s) and s[j] == '[':
        depth = 0
        k = j
        while k < len(s):
            c = s[k]
            if c == '\\':
                k += 2
                continue
            if c == '{':
                k = match_brace(s, k) + 1
                continue
            if c == '[':
                depth += 1
            elif c == ']':
                depth -= 1
                if depth == 0:
                    return s[j + 1:k], k + 1
            k += 1
    return None, i


def find_env_end(s, name, body_start):
    """\\begin{name} gövdesinin başından itibaren eşleşen \\end{name} konumu."""
    pat = re.compile(r'\\(begin|end)\{' + re.escape(name) + r'\}')
    depth = 1
    for m in pat.finditer(s, body_start):
        if m.group(1) == 'begin':
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                return m.start(), m.end()
    raise ValueError('kapanmayan ortam ' + name)


def find_cmd_args(s, cmd, nargs, opt=False):
    """Yields (start, end, optarg, [args]) for each \\cmd occurrence."""
    pat = re.compile(r'\\' + re.escape(cmd) + r'(?![a-zA-Z])')
    pos = 0
    while True:
        m = pat.search(s, pos)
        if not m:
            return
        i = m.end()
        o = None
        if opt:
            o, i = read_opt(s, i)
        args = []
        ok = True
        for _ in range(nargs):
            a, i2 = read_group(s, i)
            if a is None:
                ok = False
                break
            args.append(a)
            i = i2
        if ok:
            yield m.start(), i, o, args
        pos = m.end()


def replace_cmd(s, cmd, nargs, fn, opt=False):
    out = []
    last = 0
    for st, en, o, args in list(find_cmd_args(s, cmd, nargs, opt)):
        if st < last:
            continue
        out.append(s[last:st])
        out.append(fn(o, args) if opt else fn(*args))
        last = en
    out.append(s[last:])
    return ''.join(out)


def split_top(s, sep=r'\\'):
    """Satırları üst düzeyde (iç ortam/grup dışında) \\\\ ile böler."""
    parts = []
    depth = 0
    envdepth = 0
    cur = 0
    i = 0
    while i < len(s):
        if s.startswith('\\begin{', i):
            envdepth += 1
            i += 7
            continue
        if s.startswith('\\end{', i):
            envdepth -= 1
            i += 5
            continue
        if s.startswith('\\\\', i):
            if depth == 0 and envdepth == 0:
                parts.append(s[cur:i])
                i += 2
                # \\[3pt] gibi aralık
                if i < len(s) and s[i] == '[':
                    k = s.index(']', i)
                    i = k + 1
                cur = i
                continue
            i += 2
            continue
        c = s[i]
        if c == '\\':
            i += 2
            continue
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
        i += 1
    parts.append(s[cur:])
    return parts
