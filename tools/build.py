#!/usr/bin/env python3
"""Build catalog + search index for the ezine reader. Usage: build.py [raw_dir] [out_dir]
raw_dir contains: 29a/, MATRiX/ and tmpout/. Default: ../raw"""
import os, re, sys, json, zipfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '../raw'))
RAW = os.path.join(ROOT, '29a')
OUT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '../data'))
os.makedirs(OUT, exist_ok=True)
MATRIX = os.path.join(ROOT, 'MATRiX')
TMPOUT = os.path.join(ROOT, 'tmpout')
XINE = os.path.join(ROOT, 'xine')
VLAD = os.path.join(ROOT, 'vlad')
HEX40 = os.path.join(ROOT, '40hex')
PHRACK = os.path.join(ROOT, 'phrack')
RRLF = os.path.join(ROOT, 'rrlf')
EOF_Z = os.path.join(ROOT, 'eof')
VALHALLA = os.path.join(ROOT, 'valhalla')
NUKE = os.path.join(ROOT, 'nuke')
SLAM = os.path.join(ROOT, 'slam')
IR = os.path.join(ROOT, 'ir')
CRYPT = os.path.join(ROOT, 'crypt')
DDT = os.path.join(ROOT, 'ddt-1')
LOD = os.path.join(ROOT, 'lod')
CDC = os.path.join(ROOT, 'cdc')
MINO = os.path.join(ROOT, 'mino')
IV = os.path.join(ROOT, 'iv')
THC = os.path.join(ROOT, 'thc')
AMIGVIR = os.path.join(ROOT, 'amigvir')
CODEBRK = os.path.join(ROOT, 'codebrk')
MOONBUG = os.path.join(ROOT, 'moonbug')
VXTASY1 = os.path.join(ROOT, 'vxtasy1')
NOMERCY = os.path.join(ROOT, 'nomercy')
LZ0 = os.path.join(ROOT, 'lz0')
ASTERIX = os.path.join(ROOT, 'asterix')
B8 = os.path.join(ROOT, 'b8')
CODERZ = os.path.join(ROOT, 'coderz')
PVW = os.path.join(ROOT, 'pvw')
CVC = os.path.join(ROOT, 'cvc')
VBB = os.path.join(ROOT, 'vbb')
HEXFILE = os.path.join(ROOT, 'hexfile')
SOK = os.path.join(ROOT, 'sok')
DVL = os.path.join(ROOT, 'dvl')
DARKCODES = os.path.join(ROOT, 'darkcodes')
MITOSIS = os.path.join(ROOT, 'mitosis')
BCVGE = os.path.join(ROOT, 'bcvge')
NIGHTFALL = os.path.join(ROOT, 'nightfall')
DIABOLIC = os.path.join(ROOT, 'diabolic')
DOJO = os.path.join(ROOT, 'dojo')
NEMESIS = os.path.join(ROOT, 'nemesis')
CRH = os.path.join(ROOT, 'crh')
PHZINE = os.path.join(ROOT, 'phzine')
ZF = os.path.join(ROOT, 'zf')
CHAOS = os.path.join(ROOT, 'chaos')
TPVO = os.path.join(ROOT, 'tpvo')
TNO = os.path.join(ROOT, 'tno')
RING0 = os.path.join(ROOT, 'ring0-1')
APP = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

TEXT_EXT = {'txt','doc','diz','asm','inc','c','h','bat','cpp','pas','htm','html','nfo','ini','ans','cmd','vbs','js','pl','php','sh','mac','def','lst','mak','rc','s','bas','reg','cfg','ion','1st','inf','scr','hlp_','md','py','rs','go','java','nix','xml','css','yml','yaml','toml','json','svg'}
def is_text(path, data=None):
    ext = path.rsplit('.',1)[-1].lower() if '.' in os.path.basename(path) else ''
    if ext in TEXT_EXT: return True
    if ext in {'exe','com','zip','rar','dll','mp3','bmp','raw','dat','idx','sys','ovl','bin','gif','jpg','png','mod','xm','s3m','ico','lha','arj','ace','7z','cab','vxd','ocx','scr_'}: return False
    if data is None:
        try:
            with open(path,'rb') as f: data = f.read(4096)
        except OSError: return False
    if not data: return False
    if b'\0' in data or data[:2] == b'MZ' or data[:2] == b'PK': return False
    bad = sum(1 for b in data if b < 9 or (13 < b < 32 and b != 27))
    return bad / len(data) < 0.05

def dec(b):
    try: return b.decode('utf-8') if any(x > 127 for x in b) else b.decode('ascii')
    except UnicodeDecodeError: return b.decode('cp437')

def read_text(p):
    with open(p,'rb') as f: return dec(f.read()).replace('\r\n','\n').replace('\r','\n')

def clean_title(t):
    return re.sub(r'\s+',' ',t).strip(' -_=*~#;.>:|/\\\xc4\xcd')

def guess_title(path):
    for l in read_text(path).split('\n')[:25]:
        s = re.sub(r'[^\w\s\.\'\(\)\-,/&!?:+#]', ' ', l)
        s = clean_title(s)
        if len(s) >= 4 and re.search(r'[A-Za-z]{3}', s): return s[:80]
    return os.path.basename(path)

def parse_idx(path):
    """-> list of (section, [(title, author)])"""
    secs, cur = [], None
    for l in read_text(path).split('\n'):
        if not l.strip(): continue
        if not l.startswith((' ','\t')) and l.rstrip().endswith(':'):
            cur = (l.strip().rstrip(':').strip(), []); secs.append(cur); continue
        if cur is None or l.startswith(' ' * 10): continue
        m = re.match(r'^(29A[#-][\w.]+)\s*(?:-\s+|\t+)(.*)$', l)
        if m: l = m.group(2)
        parts = re.split(r'\t+|\s{2,}', l.strip(), maxsplit=1)
        cur[1].append((clean_title(parts[0]), parts[1].strip() if len(parts) > 1 else ''))
    return secs

EXTRA_DIRS = (
    ('MATRiX/', MATRIX), ('tmpout/', TMPOUT), ('xine/', XINE), ('vlad/', VLAD),
    ('40hex/', HEX40), ('phrack/', PHRACK), ('rrlf/', RRLF), ('eof/', EOF_Z),
    ('valhalla/', VALHALLA), ('nuke/', NUKE), ('slam/', SLAM), ('ir/', IR),
    ('crypt/', CRYPT), ('ddt-1/', DDT), ('lod/', LOD), ('cdc/', CDC),
    ('mino/', MINO), ('iv/', IV), ('thc/', THC), ('amigvir/', AMIGVIR),
    ('codebrk/', CODEBRK), ('moonbug/', MOONBUG), ('vxtasy1/', VXTASY1),
    ('nomercy/', NOMERCY), ('lz0/', LZ0), ('asterix/', ASTERIX), ('b8/', B8),
    ('coderz/', CODERZ), ('pvw/', PVW), ('cvc/', CVC), ('vbb/', VBB),
    ('hexfile/', HEXFILE), ('sok/', SOK), ('dvl/', DVL), ('darkcodes/', DARKCODES),
    ('mitosis/', MITOSIS), ('bcvge/', BCVGE), ('nightfall/', NIGHTFALL),
    ('diabolic/', DIABOLIC), ('dojo/', DOJO),
    ('nemesis/', NEMESIS), ('crh/', CRH), ('phzine/', PHZINE), ('zf/', ZF),
    ('chaos/', CHAOS), ('tpvo/', TPVO), ('tno/', TNO), ('ring0-1/', RING0),
)
def rel(p):
    for prefix, base in EXTRA_DIRS:
        if p == base or p.startswith(base + os.sep): return prefix + os.path.relpath(p, base).replace(os.sep, '/')
    return '29a/' + os.path.relpath(p, RAW).replace(os.sep, '/')
def absp(r):
    for prefix, base in EXTRA_DIRS:
        if r.startswith(prefix): return os.path.join(base, r[len(prefix):])
    return os.path.join(RAW, r[4:])

import html as _html
from html.parser import HTMLParser
class _Strip(HTMLParser):
    BLOCK = {'p','div','br','tr','li','h1','h2','h3','h4','h5','h6','pre','table','hr','title'}
    def __init__(s): super().__init__(convert_charrefs=True); s.o=[]; s.skip=0; s.pre=0
    def handle_starttag(s, t, a):
        if t in ('script','style'): s.skip += 1
        if t == 'pre': s.pre += 1
        if t in s.BLOCK: s.o.append('\n')
    def handle_endtag(s, t):
        if t in ('script','style'): s.skip = max(0, s.skip-1)
        if t == 'pre': s.pre = max(0, s.pre-1)
        if t in s.BLOCK: s.o.append('\n')
    def handle_data(s, d):
        if s.skip: return
        s.o.append(d if s.pre else re.sub(r'\s+', ' ', d))
def html_to_text(raw):
    p = _Strip(); p.feed(raw); t = ''.join(p.o).replace('\xa0',' ')
    t = re.sub(r'[ \t]*\n[ \t]*', '\n', t)
    return re.sub(r'\n{3,}', '\n\n', t).strip()
def read_html(path):
    b = open(path,'rb').read()
    try: s = b.decode('utf-8')
    except UnicodeDecodeError: s = b.decode('cp1252', 'replace')
    return html_to_text(s)
def search_text(path):
    t = read_html(path) if path.lower().endswith(('.htm','.html')) else read_text(path)
    # compact repeated spaces/blank lines and long ASCII rule lines to keep search chunks small
    t = re.sub(r'[ \t]{2,}', ' ', t)
    t = re.sub(r'\n{3,}', '\n\n', t)
    return t.strip()

def walk_files(d):
    out = []
    for r, ds, fs in os.walk(d):
        ds.sort()
        for f in sorted(fs): out.append(os.path.join(r, f))
    return out

def sorted_leaf(d):
    """leaf entries of a directory, sorted by name (files; dirs count as one entry)"""
    if not os.path.isdir(d): return []
    return sorted(os.listdir(d), key=lambda s: s.lower())

issues, search = [], []
ISSUES = [('1','29a-1',1996,'1996'),('2','29a-2',1997,'1997'),('3','29a-3',1998,'1998'),('4','29a-4',1999,'1999'),
          ('4s','29a-4s/29a4s',1999,'1999'),('5','29a-5',2000,'2000'),('6','29a-6',2001,'2001'),('7','29a-7',2002,'2002'),('8','29a-8',2005,'2005')]
for iid, folder, _, year in ISSUES:
    base = os.path.join(RAW, folder)
    if not os.path.isdir(base): continue
    files = walk_files(base)
    diz = next((f for f in files if re.fullmatch(r'file[-_]?id_?\.diz', os.path.basename(f).lower()) and os.path.dirname(f)==base), None)
    idx = next((f for f in files if f.lower().endswith('.idx') and os.path.dirname(f)==base), None)
    idxsecs = parse_idx(idx) if idx else []
    titles = {}  # section -> [(t,a)]
    for name, items in idxsecs: titles.setdefault(name.lower(), []).extend(items)
    sections = []

    def add_section(key, name, paths, tl):
        items = []
        use_idx = len(tl) == len(paths)
        nums = [re.search(r'\.(\d+)$', os.path.basename(p)) for p in paths]
        bynum = None
        if not use_idx and tl and all(nums):
            ns = [int(m.group(1)) for m in nums]
            if len(set(ns)) == len(ns) and max(ns) <= len(tl): bynum = ns
        if bynum:
            tl = [tl[n-1] for n in bynum]; use_idx = True
        for i, p in enumerate(paths):
            if os.path.isdir(p):
                fl = [f for f in walk_files(p)]
                main = next((f for f in fl if is_text(f) and re.search(r'readme|\.txt$|\.diz$',os.path.basename(f),re.I)), None)
                t = tl[i][0] if use_idx else os.path.basename(p)
                items.append({'t': t, 'a': tl[i][1] if use_idx else '', 'p': rel(p), 'k': 'dir', 'n': len(fl), 'main': rel(main) if main else None})
            else:
                k = 'text' if is_text(p) else 'bin'
                t = tl[i][0] if use_idx else (guess_title(p) if k == 'text' else os.path.basename(p))
                items.append({'t': t, 'a': tl[i][1] if use_idx else '', 'p': rel(p), 'k': k, 'size': os.path.getsize(p), 'ok': use_idx})
        if items: sections.append({'key': key, 'name': name, 'items': items})
        return use_idx

    if os.path.isdir(os.path.join(base,'Editorial')) or os.path.isdir(os.path.join(base,'Articles')):
        for key, folder_name in (('editorial','Editorial'),('articles','Articles'),('utilities','Utilities')):
            d = os.path.join(base, folder_name)
            paths = [os.path.join(d, n) for n in sorted_leaf(d)]
            tl = titles.get(key) or titles.get('utilities & tools') if key=='utilities' else titles.get(key, [])
            add_section(key, folder_name, paths, tl or [])
        # viruses: group subfolders
        vd = os.path.join(base,'Viruses')
        if os.path.isdir(vd):
            for sub in sorted_leaf(vd):
                sp = os.path.join(vd, sub)
                if os.path.isdir(sp):
                    entries = [os.path.join(sp,n) for n in sorted_leaf(sp)]
                    add_section('viruses:'+sub, 'Viruses / '+sub, entries, [])
            direct = [os.path.join(vd,n) for n in sorted_leaf(vd) if not os.path.isdir(os.path.join(vd,n))]
            if direct: add_section('viruses', 'Viruses', direct, [])
    else:
        # old issues: chunks 29A#N.S_K
        chunk = [f for f in files if re.search(r'29A#\d\.\d_\w$', f)]
        names = {'1':'Editorial','2':'Articles','3':'Utilities','4':'Windows','5':'Viruses','6':'Viruses'}
        groups = {}
        for f in chunk: groups.setdefault(re.search(r'\.(\d)_', f).group(1), []).append(f)
        idxi = {'1':'editorial','2':'articles','3':'utilities'}
        tlists = []
        for name, items in idxsecs: tlists.append(items)
        for s in sorted(groups):
            paths = sorted(groups[s], key=lambda x: os.path.basename(x))
            tl = tlists[int(s)-1] if idxsecs and int(s)-1 < len(tlists) else []
            nm = idxsecs[int(s)-1][0] if idxsecs and int(s)-1 < len(idxsecs) else names.get(s, 'Section '+s)
            add_section(idxi.get(s, 'section'+s), nm, paths, tl)
        sec_extra = os.path.join(base,'FILES')
    flat = []
    for f in files:
        flat.append([rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'])
    diz_txt = '\n'.join(l.expandtabs(8).rstrip() for l in read_text(diz).split('\n')).strip('\n') if diz else ''
    info = {'id': iid, 'ezine': '29a', 'name': '29A #' + iid.replace('s','') + (' (special)' if iid.endswith('s') else ''), 'year': year, 'folder': '29a/' + folder, 'diz': diz_txt, 'sections': sections, 'fileCount': len(files)}
    issues.append(info)
    json.dump(flat, open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
    # search corpus: text items in editorial/articles/utilities/others except big
    for sec in sections:
        if iid == '4s' or sec['key'] not in ('editorial','articles','utilities'): continue
        for it in sec['items']:
            paths = [it['p']] if it['k'] != 'dir' else [x for x in [it.get('main')] if x]
            for pp in paths:
                full = absp(pp)
                if is_text(full) and os.path.getsize(full) < 400000:
                    search.append({'i': iid, 's': sec['key'], 'p': pp, 't': it['t'], 'x': search_text(full)})

# ---------------- MATRiX ----------------
LET = {
 'M':[" __  __ ","|  \\/  |","| |\\/| |","| |  | |","|_|  |_|"],
 'A':["    _    ","   / \\   ","  / _ \\  "," / ___ \\ ","/_/   \\_\\"],
 'T':[" _____ ","|_   _|","  | |  ","  | |  ","  |_|  "],
 'R':[" ____  ","|  _ \\ ","| |_) |","|  _ < ","|_| \\_\\"],
 'i':[" _ ","(_)","| |","| |","|_|"],
 'X':["__  __","\\ \\/ /"," \\  / "," /  \\ ","/_/\\_\\"],
}
def matrix_banner(n, year):
    rows = [''.join(LET[c][r] for c in 'MATRiX') for r in range(5)]
    return '\n'.join(rows) + f'\n\n  [ e-zine issue #{n} - {year} ]'

def ci_resolve(base, relp):
    cur = base
    for seg in re.split(r'[\\/]+', relp.strip()):
        if not seg or seg == '.': continue
        if not os.path.isdir(cur): return None
        hit = next((n for n in os.listdir(cur) if n.lower() == seg.lower()), None)
        if hit is None: return None
        cur = os.path.join(cur, hit)
    return cur

def mk_item(path, title, author=''):
    if os.path.isdir(path):
        fl = walk_files(path)
        main = next((f for f in fl if is_text(f) and re.search(r'readme|\.txt$|\.diz$|\.htm', os.path.basename(f), re.I)), None)
        return {'t': title or os.path.basename(path), 'a': author, 'p': rel(path), 'k': 'dir', 'n': len(fl), 'main': rel(main) if main else None}
    k = 'text' if is_text(path) else 'bin'
    return {'t': title or os.path.basename(path), 'a': author, 'p': rel(path), 'k': k, 'size': os.path.getsize(path), 'ok': True}

def parse_matrix_xml(path, base):
    raw = open(path,'rb').read().decode('cp1252','replace')
    stack, top = [], []
    for m in re.finditer(r'<(/?)(item|title|author|file)>\s*([^<]*)', raw, re.I):
        close, tag, txt = m.group(1), m.group(2).lower(), m.group(3).strip()
        if tag == 'item':
            if close:
                if not stack: continue
                it = stack.pop()
                (stack[-1]['kids'] if stack else top).append(it)
            else: stack.append({'title':'','author':'','file':'','kids':[]})
        elif not close and stack:
            stack[-1][tag] = _html.unescape(txt)
    secs = []
    def leaves(it):
        if it['file']: yield it
        for k in it['kids']: yield from leaves(k)
    for sec in top:
        items = []
        for lf in leaves(sec):
            fp = ci_resolve(base, lf['file'])
            if fp: items.append(mk_item(fp, clean_title(lf['title']) or lf['file'], lf['author'].strip()))
        if items:
            nm = sec['title'].strip()
            key = {'editorial':'editorial','articles':'articles','tools':'utilities','interviews':'interviews','interview':'interviews'}.get(nm.lower(), 'viruses' if re.match(r'vir', nm, re.I) else re.sub(r'\W+','_',nm.lower()))
            secs.append({'key': key, 'name': nm, 'items': items})
    return secs

def parse_matrix_html(base):
    secs = []
    for page, key, name in (('intro.htm','editorial','Editorial'),('articles.htm','articles','Articles'),('tools.htm','utilities','Tools'),('viruses.htm','viruses','Viruses'),('Interview.htm','interviews','Interviews')):
        pp = ci_resolve(base, page)
        if not pp: continue
        raw = open(pp,'rb').read().decode('cp1252','replace')
        items, seen = [], set()
        if key == 'editorial':
            items.append(mk_item(pp, 'Intro / Editorial', 'MATRiX'))
        else:
            for m in re.finditer(r'<a\s+[^>]*href="([^"#]+)"[^>]*>(.*?)</a>', raw, re.I | re.S):
                href, txt = m.group(1), clean_title(_html.unescape(re.sub(r'<[^>]+>', ' ', m.group(2))))
                if href.lower().startswith(('http','mailto')) or not txt: continue
                fp = ci_resolve(base, href)
                if not fp or fp in seen: continue
                seen.add(fp)
                title, author = txt, ''
                mm = re.match(r'^(.*?)\s+by\s+(.+)$', txt, re.I | re.S)
                if mm: title, author = mm.group(1), mm.group(2)
                items.append(mk_item(fp, re.sub(r'\s+',' ',title), re.sub(r'\s+',' ',author)))
        if items: secs.append({'key': key, 'name': name, 'items': items})
    return secs

if os.path.isdir(MATRIX):
    for n, (iid, base, year, mode) in enumerate([('m1', os.path.join(MATRIX,'mtx'), '1999', 'html'), ('m2', os.path.join(MATRIX,'mtx2'), '2000', 'xml'), ('m3', os.path.join(MATRIX,'mtx3'), '2001', 'xml')], 1):
        if not os.path.isdir(base): continue
        files = walk_files(base)
        if mode == 'html': sections = parse_matrix_html(base)
        else:
            xml = next((f for f in files if f.lower().endswith('.xml') and os.path.dirname(f) == base), None)
            sections = parse_matrix_xml(xml, base) if xml else []
        info = {'id': iid, 'ezine': 'matrix', 'name': f'MATRiX #{n}', 'year': year, 'folder': rel(base), 'diz': matrix_banner(n, year), 'sections': sections, 'fileCount': len(files)}
        issues.append(info)
        json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        for sec in sections:
            if sec['key'] not in ('editorial','articles','utilities','interviews'): continue
            for it in sec['items']:
                for pp in ([it['p']] if it['k'] != 'dir' else [x for x in [it.get('main')] if x]):
                    full = absp(pp)
                    if is_text(full) and os.path.getsize(full) < 400000:
                        search.append({'i': iid, 's': sec['key'], 'p': pp, 't': it['t'], 'x': search_text(full)})

# ---------------- tmp.0ut ----------------
TMPOUT_ART = [
    " _                        ___        _   ",
    "| |_ _ __ ___  _ __      / _ \\ _   _| |_ ",
    "| __| '_ ` _ \\| '_ \\    | | | | | | | __|",
    "| |_| | | | | | |_) | _ | |_| | |_| | |_ ",
    " \\__|_| |_| |_| .__/ (_) \\___/ \\__,_|\\__|",
    "              |_|                        ",
]
def tmpout_banner(vol, date_str):
    return '\n'.join(TMPOUT_ART) + f'\n\n  [ volume #{vol} - {date_str} ]'

def find_tmpout_translations(base, target):
    """Find translated versions in sibling 2-letter lang dirs (e.g. 1/fr/1.html, 1/fr/10.html for 1/10/index.html)."""
    rel_t = os.path.relpath(target, base).replace(os.sep, '/')
    if re.fullmatch(r'\d+/index\.html', rel_t):
        cand_name = rel_t.split('/')[0] + '.html'
    else:
        cand_name = os.path.basename(target)
    tr = {}
    for entry in sorted(os.listdir(base)):
        if not re.fullmatch(r'[a-z]{2}', entry): continue
        fp = os.path.join(base, entry, cand_name)
        if os.path.isfile(fp):
            tr[entry] = rel(fp)
    return tr

def parse_tmpout_index(base, vol):
    idx_path = os.path.join(base, 'index.html')
    if not os.path.isfile(idx_path): return []
    raw = open(idx_path, 'rb').read().decode('utf-8', 'replace')
    m = re.search(r'<pre[^>]*>(.*?)</pre>', raw, re.I | re.S)
    body = m.group(1) if m else raw
    entries = []  # ordered list of dicts {href, title, author}
    by_href = {}
    for line in body.splitlines():
        am = re.search(r'<a\s+[^>]*href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', line, re.I | re.S)
        if not am: continue
        href = am.group(1).strip()
        if href.startswith(('http://','https://','mailto:')): continue
        # skip translation dir links like de/, es/, fr/, etc.
        if re.fullmatch(r'[a-z]{2}/', href): continue
        if href.startswith('./'): href = href[2:]
        plain = _html.unescape(re.sub(r'<[^>]+>', '', line))
        # strip box-drawing / block chars used for borders
        inner = clean_title(_html.unescape(re.sub(r'<[^>]+>', '', am.group(2))))
        if vol == 4:
            # e.g. "┌││┐ 03 herm1t .... Pride and Prejudice: Revisiting 03 ┌││┐"
            if href == 'art.html':
                title, author = 'ANSI / ASCII Art', 'tmp.0ut'
            else:
                # remove leading/trailing box chars and repeated item numbers
                seg = re.sub(r'^[\s┌│└┐┘┤├┬┴┼]+', '', plain)
                seg = re.sub(r'[\s┌│└┐┘┤├┬┴┼]+$', '', seg)
                seg = re.sub(r'^\d+\s+', '', seg)
                seg = re.sub(r'\s+\d+$', '', seg)
                parts = re.split(r'\.{2,}', seg)
                if len(parts) >= 2:
                    left, right = clean_title(parts[0]), clean_title(' '.join(parts[1:]))
                    author, title = (left, right) if left else ('', right)
                else:
                    author, title = '', inner
        elif vol == 3:
            # e.g. "Intro ~ t0 │" (author may be outside <a>)
            seg = re.sub(r'[\s│█▀▄─└┌┐┘┤├┬┴┼]+$', '', plain).strip()
            mm = re.search(r'~\s*([^~│]+)$', seg)
            author = clean_title(mm.group(1)) if mm else ''
            title = clean_title(re.sub(r'\s*~.*$', '', inner))
        elif vol == 5:
            # e.g. "03 <a href='./3.html'>Inside and Outside a 57-Byte</a>......h4x.cz ┈│─│┈│"
            after_a = _html.unescape(re.sub(r'<[^>]+>', '', line[am.end():]))
            after_a = re.sub(r'[│┊┈└┌┼─┴╰╯┌┐┘┤├┬┴┼]+', ' ', after_a).strip()
            am_au = re.search(r'\.{2,}\s*(.+)$', after_a)
            author = clean_title(am_au.group(1)) if am_au else ''
            title = inner
        else:
            # vol 1 & 2: strip box art before/after TOC content, split on leader dots
            tok = re.search(r'(?:\[\d+\]|\d+\.\d+)\s+(.*)', plain)
            if tok:
                seg = tok.group(1)
            else:
                # continuation line: strip leading box chars like "│ │▀ "
                seg = re.sub(r'^[\s│█▀▄─└┌┐┘┤├┬┴┼]+', '', plain)
            seg = re.sub(r'[\s│█▀▄─└┌┐┘┤├┬┴┼]+$', '', seg).strip()
            parts = re.split(r'\.{2,}', seg)
            if len(parts) >= 2:
                title, author = clean_title(parts[0]), clean_title(parts[-1])
            else:
                title, author = clean_title(seg), ''
        if href in by_href:
            e = by_href[href]
            if title and title not in e['title']:
                e['title'] = (e['title'] + ' ' + title).strip()
            if author and not e['author']:
                e['author'] = author
        else:
            e = {'href': href, 'title': title, 'author': author}
            by_href[href] = e
            entries.append(e)

    editorial, interviews, articles = [], [], []
    for e in entries:
        href = e['href']
        target = os.path.join(base, href)
        if os.path.isdir(target):
            idx = os.path.join(target, 'index.html')
            if os.path.isfile(idx):
                target = idx
            else:
                continue
        if not os.path.isfile(target):
            continue
        title = e['title'] or os.path.basename(target)
        author = e['author']
        it = mk_item(target, title, author)
        tr = find_tmpout_translations(base, target)
        if tr: it['tr'] = tr
        tl = title.lower().strip()
        if re.fullmatch(r'intro(duction)?', tl):
            editorial.append(it)
        elif 'interview' in tl:
            interviews.append(it)
        else:
            articles.append(it)
    secs = []
    if editorial: secs.append({'key': 'editorial', 'name': 'Editorial', 'items': editorial})
    if interviews: secs.append({'key': 'interviews', 'name': 'Interviews', 'items': interviews})
    if articles: secs.append({'key': 'articles', 'name': 'Articles', 'items': articles})
    return secs

TMPOUT_ISSUES = [
    ('t1', 1, '2021', '2021-04'),
    ('t2', 2, '2022', '2022-02'),
    ('t3', 3, '2023', '2023-11'),
    ('t4', 4, '2025', '2025-03'),
    ('t5', 5, '2026', '2026-08'),
]
if os.path.isdir(TMPOUT):
    for iid, vol, year, date_str in TMPOUT_ISSUES:
        base = os.path.join(TMPOUT, str(vol))
        if not os.path.isdir(base): continue
        files = walk_files(base)
        sections = parse_tmpout_index(base, vol)
        info = {'id': iid, 'ezine': 'tmpout', 'name': f'tmp.0ut #{vol}', 'year': year, 'folder': rel(base), 'diz': tmpout_banner(vol, date_str), 'sections': sections, 'fileCount': len(files)}
        issues.append(info)
        json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        for sec in sections:
            for it in sec['items']:
                for pp in ([it['p']] if it['k'] != 'dir' else [x for x in [it.get('main')] if x]):
                    full = absp(pp)
                    if is_text(full) and os.path.getsize(full) < 400000:
                        search.append({'i': iid, 's': sec['key'], 'p': pp, 't': it['t'], 'x': search_text(full)})

# ---------------- iKX Xine ----------------
XINE_ART = [
    "__  __ _             ",
    "\\ \\/ /(_)_ __   ___  ",
    " \\  / | | '_ \\ / _ \\ ",
    " /  \\ | | | | |  __/ ",
    "/_/\\_\\|_|_| |_|\\___| ",
]
def read_diz(base, fallback):
    p = next((os.path.join(base, n) for n in os.listdir(base) if n.lower() == 'file_id.diz'), None) if os.path.isdir(base) else None
    if p:
        return '\n'.join(l.expandtabs(8).rstrip() for l in read_text(p).split('\n')).strip('\n')
    return fallback

def parse_xine_issue(base, n):
    toc = {}
    p0 = ci_resolve(base, f'XINE-{n}.000')
    if p0:
        for line in read_text(p0).splitlines():
            m = re.match(rf'^\s*(XINE-{n}\.[0-9A-Za-z]{{3}})\s*(?:-\s*|\t+)(.*)$', line, re.I)
            if not m: continue
            fn, rest = m.group(1).upper(), m.group(2).strip()
            # XINE-5 uses: XINE-5.001\tGroup\t\tTitle
            parts = re.split(r'\t+', rest)
            title = clean_title(parts[-1] if len(parts) > 1 else rest)
            if title: toc[fn] = title
    files = sorted(
        (os.path.join(base, f) for f in os.listdir(base) if re.fullmatch(rf'XINE-{n}\.[0-9A-Za-z]{{3}}', f, re.I)),
        key=lambda x: os.path.basename(x).lower()
    )
    editorial, interviews, articles, viruses = [], [], [], []
    for fp in files:
        bn = os.path.basename(fp).upper()
        title = toc.get(bn) or guess_title(fp)
        it = mk_item(fp, title)
        tl = title.lower()
        num_part = bn.split('.')[-1]
        if num_part in ('000','001','002','003','004') or re.search(r'\b(editorial|disclaimer|greets)\b', tl):
            editorial.append(it)
        elif 'interview' in tl:
            interviews.append(it)
        elif re.match(r'^virus\b', tl) or (n >= 3 and num_part.isdigit() and int(num_part) >= 200):
            viruses.append(it)
        else:
            articles.append(it)
    secs = []
    if editorial: secs.append({'key': 'editorial', 'name': 'Editorial', 'items': editorial})
    if interviews: secs.append({'key': 'interviews', 'name': 'Interviews', 'items': interviews})
    if articles: secs.append({'key': 'articles', 'name': 'Articles', 'items': articles})
    if viruses: secs.append({'key': 'viruses', 'name': 'Viruses', 'items': viruses})
    return secs

XINE_ISSUES = [('x1', 1, '1996'), ('x2', 2, '1997'), ('x3', 3, '1998'), ('x4', 4, '1999'), ('x5', 5, '2000')]
if os.path.isdir(XINE):
    for iid, n, year in XINE_ISSUES:
        base = os.path.join(XINE, f'xine-{n}')
        if not os.path.isdir(base): continue
        files = walk_files(base)
        sections = parse_xine_issue(base, n)
        diz = read_diz(base, '\n'.join(XINE_ART) + f'\n\n  [ iKX Xine issue #{n} - {year} ]')
        info = {'id': iid, 'ezine': 'xine', 'name': f'Xine #{n}', 'year': year, 'folder': rel(base), 'diz': diz, 'sections': sections, 'fileCount': len(files)}
        issues.append(info)
        json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        for sec in sections:
            if sec['key'] not in ('editorial','articles','interviews'): continue
            for it in sec['items']:
                full = absp(it['p'])
                if is_text(full) and os.path.getsize(full) < 400000:
                    search.append({'i': iid, 's': sec['key'], 'p': it['p'], 't': it['t'], 'x': search_text(full)})

# ---------------- VLAD ----------------
VLAD_ART = [
    "__     ___        _    ____  ",
    "\\ \\   / / |      / \\  |  _ \\ ",
    " \\ \\ / /| |     / _ \\ | | | |",
    "  \\ V / | |___ / ___ \\| |_| |",
    "   \\_/  |_____/_/   \\_\\____/ ",
]
def parse_vlad_issue(base):
    titles = {}
    ap = ci_resolve(base, 'ARTLIST.MAG')
    if ap:
        for line in read_text(ap).splitlines():
            m = re.match(r'^\s*(ARTICLE\.\d+_\d+)\s*[-:]\s*(.*)$', line, re.I)
            if m: titles[m.group(1).upper()] = clean_title(m.group(2))
    groups = {}
    for f in sorted(os.listdir(base), key=lambda s: s.lower()):
        m = re.match(r'^ARTICLE\.(\d+)_\d+$', f, re.I)
        if not m: continue
        groups.setdefault(m.group(1), []).append(os.path.join(base, f))
    sec_meta = {'1': ('editorial', 'Editorial'), '2': ('articles', 'Articles'), '3': ('articles', 'Articles'), '4': ('viruses', 'Viruses'), '5': ('utilities', 'Debug Scripts / Utilities')}
    secs, by_key = [], {}
    for k in sorted(groups):
        key, name = sec_meta.get(k, ('articles', f'Section {k}'))
        items = []
        for fp in groups[k]:
            bn = os.path.basename(fp).upper()
            title = titles.get(bn) or guess_title(fp)
            items.append(mk_item(fp, title))
        if items:
            if key in by_key: by_key[key]['items'].extend(items)
            else:
                sec = {'key': key, 'name': name, 'items': items}
                by_key[key] = sec; secs.append(sec)
    return secs

VLAD_ISSUES = [('v2', 2, '1994'), ('v3', 3, '1995'), ('v4', 4, '1995'), ('v5', 5, '1995'), ('v6', 6, '1996'), ('v7', 7, '1996')]
if os.path.isdir(VLAD):
    for iid, n, year in VLAD_ISSUES:
        base = os.path.join(VLAD, f'vlad-{n}')
        if not os.path.isdir(base): continue
        files = walk_files(base)
        sections = parse_vlad_issue(base)
        diz = read_diz(base, '\n'.join(VLAD_ART) + f'\n\n  [ VLAD magazine #{n} - {year} ]')
        info = {'id': iid, 'ezine': 'vlad', 'name': f'VLAD #{n}', 'year': year, 'folder': rel(base), 'diz': diz, 'sections': sections, 'fileCount': len(files)}
        issues.append(info)
        json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        for sec in sections:
            if sec['key'] not in ('editorial','articles','utilities'): continue
            for it in sec['items']:
                full = absp(it['p'])
                if is_text(full) and os.path.getsize(full) < 400000:
                    search.append({'i': iid, 's': sec['key'], 'p': it['p'], 't': it['t'], 'x': search_text(full)})

# ---------------- 40Hex ----------------
HEX40_ART = [
    " _  _    ___  _   _           ",
    "| || |  / _ \\| | | | _____  __",
    "| || |_| | | | |_| |/ _ \\ \\/ /",
    "|__   _| |_| |  _  |  __/>  < ",
    "   |_|  \\___/|_| |_|\\___/_/\\_\\",
]
def parse_40hex_issue(base, n):
    toc = {}
    p0 = ci_resolve(base, f'40HEX-{n}.000')
    if p0:
        for line in read_text(p0).splitlines():
            m = re.match(rf'^\s*(40hex-{n}\.[0-9a-z]{{3}})\s+(.+)$', line, re.I)
            if m: toc[m.group(1).upper()] = clean_title(m.group(2))
    files = sorted(
        (os.path.join(base, f) for f in os.listdir(base) if re.fullmatch(rf'40hex-{n}\.[0-9a-z]{{3}}', f, re.I)),
        key=lambda x: os.path.basename(x).lower()
    )
    editorial, articles = [], []
    for fp in files:
        bn = os.path.basename(fp).upper()
        title = toc.get(bn) or guess_title(fp)
        it = mk_item(fp, title)
        if bn.endswith('.000'): editorial.append(it)
        else: articles.append(it)
    secs = []
    if editorial: secs.append({'key': 'editorial', 'name': 'Editorial', 'items': editorial})
    if articles: secs.append({'key': 'articles', 'name': 'Articles', 'items': articles})
    return secs

HEX40_YEARS = {1:'1991',2:'1991',3:'1991',4:'1991',5:'1992',6:'1992',7:'1992',8:'1992',9:'1992',10:'1993',11:'1993',12:'1993',13:'1994',14:'1995'}
if os.path.isdir(HEX40):
    for n in range(1, 15):
        iid = f'h{n}'
        year = HEX40_YEARS[n]
        base = os.path.join(HEX40, f'40hex-{n:02d}')
        if not os.path.isdir(base): continue
        files = walk_files(base)
        sections = parse_40hex_issue(base, n)
        diz = '\n'.join(HEX40_ART) + f'\n\n  [ PHALCON/SKISM 40Hex #{n} - {year} ]'
        info = {'id': iid, 'ezine': '40hex', 'name': f'40Hex #{n}', 'year': year, 'folder': rel(base), 'diz': diz, 'sections': sections, 'fileCount': len(files)}
        issues.append(info)
        json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        for sec in sections:
            for it in sec['items']:
                full = absp(it['p'])
                if is_text(full) and os.path.getsize(full) < 400000:
                    search.append({'i': iid, 's': sec['key'], 'p': it['p'], 't': it['t'], 'x': search_text(full)})

# ---------------- Phrack ----------------
PHRACK_ART = [
    " ____  _                    _    ",
    "|  _ \\| |__  _ __ __ _  ___| | __",
    "| |_) | '_ \\| '__/ _` |/ __| |/ /",
    "|  __/| | | | | | (_| | (__|   < ",
    "|_|   |_| |_|_|  \\__,_|\\___|_|\\_\\",
]
def phrack_banner(n, year):
    return '\n'.join(PHRACK_ART) + f'\n\n  [ ==Phrack Inc.== issue #{n} - {year} ]'

def phrack_meta(path, fallback):
    """Extract (title, author) from a Phrack article header."""
    lines = read_text(path).splitlines()[:30]
    # Phrack 57-60 style: |=---=[ Title ]=---=| and |=---=[ Author ]=---=|
    boxed = []
    for l in lines:
        bm = re.search(r'=\[\s*(.*?)\s*\]=', l)
        if bm: boxed.append(re.sub(r'\s+', ' ', bm.group(1)).strip(' -_=*~#|'))
    if boxed:
        return boxed[0][:90], (boxed[1][:60] if len(boxed) > 1 else '')
    title, author = '', ''
    skip = re.compile(r'^(==?\s*phrack|oO\s+phrack|phrack\s+(?:inc|magazine|\d)|volume\s+|issue\s+\d|file\s+\d|phile\s+|x{4,}|_{4,}|-{4,}|={4,}|~{4,}|p\s+h\s+r\s+a\s+c\s+k|bugtraq,|bring you|january|february|march|april|may|june|july|august|september|october|november|december)', re.I)
    for l in lines:
        s = re.sub(r'\s+', ' ', l).strip(' -_=*~#;.|\xc4\xcd')
        if not s or len(s) < 3 or skip.search(s): continue
        if not title and re.search(r'[A-Za-z]{3}', s):
            title = s[:90]; continue
        if title and not author:
            am = re.match(r'^by\s+(.+)$', s, re.I)
            if am: author = re.sub(r'\s+', ' ', am.group(1)).strip()[:60]; break
    return title or fallback, author

def phrack_year(path, n):
    txt = read_text(path)[:2000]
    m = re.search(r'\b(198[5-9]|199\d|200[0-5])\b', txt)
    if m: return m.group(1)
    # approximate fallback from Phrack publication timeline
    if n <= 15: return '1986'
    if n <= 19: return '1988'
    if n <= 30: return '1989'
    if n <= 32: return '1990'
    if n <= 41: return '1992'
    if n <= 47: return '1994'
    if n <= 50: return '1997'
    if n <= 56: return '1999'
    return '2001'

if os.path.isdir(PHRACK):
    entries = []
    for name in os.listdir(PHRACK):
        m = re.search(r'(\d+)$', name)
        if not m: continue
        entries.append((int(m.group(1)), name, os.path.join(PHRACK, name)))
    for n, name, full in sorted(entries, key=lambda x: x[0]):
        iid = f'p{n}'
        if os.path.isdir(full):
            files = walk_files(full)
            if not files: continue
            year = phrack_year(files[0], n)
            folder = rel(full)
            editorial, articles = [], []
            for fp in files:
                bn = os.path.basename(fp)
                if len(files) == 1:
                    editorial.append(mk_item(fp, f'Phrack #{n} (full issue)', 'Phrack Inc.'))
                else:
                    t, a = phrack_meta(fp, bn)
                    it = mk_item(fp, t, a)
                    if re.search(r'(?:^|[-_x])0?1(?:\.txt)?$', bn, re.I) or re.search(r'\bindex\b', t, re.I):
                        editorial.append(it)
                    else:
                        articles.append(it)
            secs = []
            if editorial: secs.append({'key': 'editorial', 'name': 'Editorial', 'items': editorial})
            if articles: secs.append({'key': 'articles', 'name': 'Articles', 'items': articles})
            flat = [[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files]
        else:
            year = phrack_year(full, n)
            folder = 'phrack'
            it = mk_item(full, f'Phrack #{n} (full issue)', 'Phrack Inc.')
            secs = [{'key': 'articles', 'name': 'Issue', 'items': [it]}]
            flat = [[rel(full), os.path.getsize(full), 't']]
        info = {'id': iid, 'ezine': 'phrack', 'name': f'Phrack #{n}', 'year': year, 'folder': folder, 'diz': phrack_banner(n, year), 'sections': secs, 'fileCount': len(flat)}
        issues.append(info)
        json.dump(flat, open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        for sec in secs:
            for it in sec['items']:
                fp = absp(it['p'])
                if is_text(fp) and os.path.getsize(fp) < 400000:
                    search.append({'i': iid, 's': sec['key'], 'p': it['p'], 't': it['t'], 'x': search_text(fp)})

# ---------------- Folder-based zines: rRlf, EOF, Valhalla ----------------
def html_title(path):
    try:
        raw = open(path, 'rb').read(16384).decode('utf-8', 'replace')
    except OSError:
        return ''
    m = re.search(r'<title[^>]*>(.*?)</title>', raw, re.I | re.S)
    if m:
        t = clean_title(_html.unescape(re.sub(r'<[^>]+>', ' ', m.group(1))))
        if t and len(t) >= 2 and not re.fullmatch(r'(index|untitled|document|new page.*)', t, re.I):
            return t[:90]
    m2 = re.search(r'<h[12][^>]*>(.*?)</h[12]>', raw, re.I | re.S)
    if m2:
        t = clean_title(_html.unescape(re.sub(r'<[^>]+>', ' ', m2.group(1))))
        if t and len(t) >= 2: return t[:90]
    return ''

def smart_title(path):
    lo = path.lower()
    if lo.endswith(('.html', '.htm')):
        t = html_title(path)
        if t: return t
    return os.path.splitext(os.path.basename(path))[0].replace('_', ' ')

def scan_section_dirs(base, mapping):
    """mapping: list of (key, name, [candidate_dir_names])"""
    secs, used = [], set()
    for key, name, cands in mapping:
        items = []
        for dn in cands:
            dp = ci_resolve(base, dn)
            if not dp or not os.path.isdir(dp) or dp in used: continue
            used.add(dp)
            for entry in sorted_leaf(dp):
                fp = os.path.join(dp, entry)
                if os.path.isdir(fp):
                    items.append(mk_item(fp, entry.replace('_', ' ')))
                elif is_text(fp) and not entry.lower().endswith('.css'):
                    items.append(mk_item(fp, smart_title(fp)))
        if items:
            secs.append({'key': key, 'name': name, 'items': items})
    return secs

def index_issue_search(iid, secs):
    for sec in secs:
        if sec['key'] not in ('editorial','articles','interviews','utilities'): continue
        for it in sec['items']:
            for pp in ([it['p']] if it['k'] != 'dir' else [x for x in [it.get('main')] if x]):
                full = absp(pp)
                if is_text(full) and os.path.getsize(full) < 400000:
                    search.append({'i': iid, 's': sec['key'], 'p': pp, 't': it['t'], 'x': search_text(full)})

# --- rRlf ---
RRLF_ART = [
    "      ____  _  __ ",
    " _ __|  _ \\| |/ _|",
    "| '__| |_) | | |_ ",
    "| |  |  _ <| |  _|",
    "|_|  |_| \\_\\_|_|  ",
]
RRLF_ISSUES = [('r1',1,'2002'),('r2',2,'2002'),('r3',3,'2003'),('r4',4,'2003'),('r5',5,'2004'),('r6',6,'2005'),('r7',7,'2006')]
if os.path.isdir(RRLF):
    for iid, n, year in RRLF_ISSUES:
        base = os.path.join(RRLF, f'rrlf{n}')
        if not os.path.isdir(base): continue
        files = walk_files(base)
        if n <= 4:
            htmls = sorted(
                (os.path.join(base, f) for f in os.listdir(base) if re.fullmatch(r'(?:rRlf\.)?\d+\.html?', f, re.I)),
                key=lambda x: os.path.basename(x).lower()
            )
            items = [mk_item(p, smart_title(p)) for p in htmls]
            secs = [{'key': 'articles', 'name': 'Articles', 'items': items}] if items else []
        else:
            secs = scan_section_dirs(base, [
                ('editorial', 'Editorial', ['editorial']),
                ('articles', 'Articles', ['articles', 'tutorials']),
                ('utilities', 'Utilities', ['utilities']),
                ('viruses', 'Viruses & Sources', ['viruses', 'sources']),
            ])
        diz = read_diz(base, '\n'.join(RRLF_ART) + f'\n\n  [ rRlf ezine #{n} - {year} ]')
        issues.append({'id': iid, 'ezine': 'rrlf', 'name': f'rRlf #{n}', 'year': year, 'folder': rel(base), 'diz': diz, 'sections': secs, 'fileCount': len(files)})
        json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        index_issue_search(iid, secs)

# --- EOF ---
EOF_ART = [
    " _____ ___  _____ ",
    "| ____/ _ \\|  ___|",
    "|  _|| | | | |_   ",
    "| |__| |_| |  _|  ",
    "|_____\\___/|_|    ",
]
EOF_ISSUES = [('e1',1,'2007'),('e2',2,'2008'),('e3',3,'2010')]
if os.path.isdir(EOF_Z):
    for iid, n, year in EOF_ISSUES:
        base = os.path.join(EOF_Z, f'eof{n}')
        if not os.path.isdir(base): continue
        files = walk_files(base)
        secs = scan_section_dirs(base, [
            ('editorial', 'Editorial', ['Editorial']),
            ('interviews', 'Interviews', ['Interview', 'Interviews']),
            ('articles', 'Articles', ['Articles']),
            ('viruses', 'Sources & Codes', ['Sources', 'Codes']),
        ])
        diz = read_diz(base, '\n'.join(EOF_ART) + f'\n\n  [ EOF project #{n} - {year} ]')
        issues.append({'id': iid, 'ezine': 'eof', 'name': f'EOF #{n}', 'year': year, 'folder': rel(base), 'diz': diz, 'sections': secs, 'fileCount': len(files)})
        json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        index_issue_search(iid, secs)

# --- Valhalla ---
VH_ART = [
    "__     __    _ _           _ _       ",
    "\\ \\   / /_ _| | |__   __ _| | | __ _ ",
    " \\ \\ / / _` | | '_ \\ / _` | | |/ _` |",
    "  \\ V / (_| | | | | | (_| | | | (_| |",
    "   \\_/ \\__,_|_|_| |_|\\__,_|_|_|\\__,_|",
]
VH_ISSUES = [('vh1',1,'2011'),('vh2',2,'2012'),('vh3',3,'2012'),('vh4',4,'2013')]
if os.path.isdir(VALHALLA):
    for iid, n, year in VH_ISSUES:
        base = os.path.join(VALHALLA, f'valhalla{n}')
        if not os.path.isdir(base): continue
        files = walk_files(base)
        secs = scan_section_dirs(base, [
            ('editorial', 'Editorial', ['editorial', 'editional']),
            ('interviews', 'Interviews', ['interviews', 'interview']),
            ('articles', 'Articles', ['articles']),
            ('viruses', 'Sources & Viruses', ['sources', 'codes', 'viruses']),
        ])
        diz = read_diz(base, '\n'.join(VH_ART) + f'\n\n  [ Valhalla #{n} - {year} ]')
        issues.append({'id': iid, 'ezine': 'valhalla', 'name': f'Valhalla #{n}', 'year': year, 'folder': rel(base), 'diz': diz, 'sections': secs, 'fileCount': len(files)})
        json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        index_issue_search(iid, secs)

# --- NuKE InfoJournal ---
NUKE_ART = [
    " _   _       _  _______ ",
    "| \\ | |_   _| |/ / ____|",
    "|  \\| | | | | ' /|  _|  ",
    "| |\\  | |_| | . \\| |___ ",
    "|_| \\_|\\__,_|_|\\_\\_____|",
]
NUKE_ISSUES = [('nk5',5,'1993'),('nk6',6,'1993'),('nk7',7,'1993'),('nk8',8,'1994')]
if os.path.isdir(NUKE):
    for iid, n, year in NUKE_ISSUES:
        base = os.path.join(NUKE, f'nuke{n}')
        if not os.path.isdir(base): continue
        files = walk_files(base)
        txts = sorted((f for f in files if os.path.dirname(f) == base and is_text(f) and os.path.basename(f).upper() not in ('FILE_ID.DIZ','README.1ST')), key=lambda x: os.path.basename(x).lower())
        editorial, articles = [], []
        for fp in txts:
            it = mk_item(fp, guess_title(fp))
            if os.path.basename(fp).upper().endswith('.000'): editorial.append(it)
            else: articles.append(it)
        secs = []
        if editorial: secs.append({'key':'editorial','name':'Editorial','items':editorial})
        if articles: secs.append({'key':'articles','name':'Articles','items':articles})
        diz = read_diz(base, '\n'.join(NUKE_ART) + f'\n\n  [ NuKE InfoJournal #{n} - {year} ]')
        issues.append({'id': iid, 'ezine': 'nuke', 'name': f'NuKE #{n}', 'year': year, 'folder': rel(base), 'diz': diz, 'sections': secs, 'fileCount': len(files)})
        json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        index_issue_search(iid, secs)

# --- SLAM ---
SLAM_ART = [
    " ____  _        _    __  __ ",
    "/ ___|| |      / \\  |  \\/  |",
    "\\___ \\| |     / _ \\ | |\\/| |",
    " ___) | |___ / ___ \\| |  | |",
    "|____/|_____/_/   \\_\\_|  |_|",
]
SLAM_ISSUES = [('sl1',1,'1996'),('sl2',2,'1997'),('sl4',4,'1998')]
if os.path.isdir(SLAM):
    for iid, n, year in SLAM_ISSUES:
        base = os.path.join(SLAM, f'slam{n}')
        if not os.path.isdir(base): continue
        files = walk_files(base)
        txts = sorted((f for f in files if os.path.dirname(f) == base and re.fullmatch(r'slam\.\d{3}', os.path.basename(f), re.I)), key=lambda x: os.path.basename(x).lower())
        editorial, articles = [], []
        for fp in txts:
            it = mk_item(fp, guess_title(fp))
            if os.path.basename(fp).upper().endswith('.000'): editorial.append(it)
            else: articles.append(it)
        secs = []
        if editorial: secs.append({'key':'editorial','name':'Editorial','items':editorial})
        if articles: secs.append({'key':'articles','name':'Articles','items':articles})
        diz = read_diz(base, '\n'.join(SLAM_ART) + f'\n\n  [ SLAM magazine #{n} - {year} ]')
        issues.append({'id': iid, 'ezine': 'slam', 'name': f'SLAM #{n}', 'year': year, 'folder': rel(base), 'diz': diz, 'sections': secs, 'fileCount': len(files)})
        json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        index_issue_search(iid, secs)

# --- Immortal Riot / Genesis (IR) ---
IR_ART = [
    " ___ ____  ",
    "|_ _|  _ \\ ",
    " | || |_) |",
    " | ||  _ < ",
    "|___|_| \\_\\",
]
IR_ISSUES = [('ir1',1,'1993'),('ir2',2,'1993'),('ir3',3,'1994'),('ir4',4,'1994'),('ir5',5,'1994'),('ir6',6,'1995'),('ir7',7,'1996'),('ir8',8,'1997')]
if os.path.isdir(IR):
    for iid, n, year in IR_ISSUES:
        base = os.path.join(IR, f'ir{n}')
        if not os.path.isdir(base): continue
        files = walk_files(base)
        txts = sorted((f for f in files if os.path.dirname(f) == base and is_text(f) and os.path.basename(f).upper() not in ('FILE_ID.DIZ','README.1ST')), key=lambda x: os.path.basename(x).lower())
        articles = [mk_item(fp, guess_title(fp)) for fp in txts]
        secs = [{'key':'articles','name':'Articles','items':articles}] if articles else []
        diz = read_diz(base, '\n'.join(IR_ART) + f'\n\n  [ Insane Reality #{n} - {year} ]')
        issues.append({'id': iid, 'ezine': 'ir', 'name': f'IR #{n}', 'year': year, 'folder': rel(base), 'diz': diz, 'sections': secs, 'fileCount': len(files)})
        json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        index_issue_search(iid, secs)

# --- Crypt Newsletter ---
CRYPT_ART = [
    "  ____                  _   ",
    " / ___|_ __ _   _ _ __ | |_ ",
    "| |   | '__| | | | '_ \\| __|",
    "| |___| |  | |_| | |_) | |_ ",
    " \\____|_|   \\__, | .__/ \\__|",
    "            |___/|_|        ",
]
if os.path.isdir(CRYPT):
    centries = []
    for name in os.listdir(CRYPT):
        m = re.match(r'^crypt(\d+)(?:\.(?:txt|html?))?$', name, re.I)
        if not m: continue
        centries.append((int(m.group(1)), name, os.path.join(CRYPT, name)))
    for n, name, full in sorted(centries, key=lambda x: x[0]):
        iid = f'cr{n}'
        if os.path.isdir(full):
            files = walk_files(full)
            if not files: continue
            txts = sorted((f for f in files if is_text(f) and os.path.basename(f).upper() not in ('FILE_ID.DIZ','README.1ST')), key=lambda x: os.path.basename(x).lower())
            items = [mk_item(fp, smart_title(fp)) for fp in txts]
            secs = [{'key':'articles','name':'Articles','items':items}] if items else []
            flat = [[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files]
            folder = rel(full)
        else:
            if not is_text(full): continue
            secs = [{'key':'articles','name':'Issue','items':[mk_item(full, f'Crypt Newsletter #{n}')]}]
            flat = [[rel(full), os.path.getsize(full), 't']]
            folder = 'crypt'
        if not secs: continue
        year = '1992' if n <= 10 else ('1993' if n <= 19 else ('1994' if n <= 28 else ('1995' if n <= 35 else ('1996' if n <= 40 else '1997'))))
        diz = '\n'.join(CRYPT_ART) + f'\n\n  [ Crypt Newsletter #{n} - {year} ]'
        issues.append({'id': iid, 'ezine': 'crypt', 'name': f'Crypt #{n}', 'year': year, 'folder': folder, 'diz': diz, 'sections': secs, 'fileCount': len(flat)})
        json.dump(flat, open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        index_issue_search(iid, secs)

# --- DDT #1 ---
DDT_ART = [
    " ____  ____ _____ ",
    "|  _ \\|  _ \\_   _|",
    "| | | | | | || |  ",
    "| |_| | |_| || |  ",
    "|____/|____/ |_|  ",
]
if os.path.isdir(DDT):
    files = walk_files(DDT)
    groups = {}
    for fp in files:
        m = re.match(r'^DDT#1\.(\d)_', os.path.basename(fp), re.I)
        if m: groups.setdefault(m.group(1), []).append(fp)
    sec_map = {'1':('editorial','Editorial'),'2':('articles','Articles'),'3':('utilities','Utilities'),'4':('viruses','Viruses')}
    secs = []
    for k in sorted(groups):
        key, name = sec_map.get(k, ('articles', f'Section {k}'))
        items = [mk_item(fp, guess_title(fp)) for fp in sorted(groups[k], key=lambda x: os.path.basename(x).lower())]
        if items: secs.append({'key':key,'name':name,'items':items})
    diz = read_diz(DDT, '\n'.join(DDT_ART) + '\n\n  [ DDT issue #1 - 1998 ]')
    issues.append({'id': 'ddt1', 'ezine': 'ddt', 'name': 'DDT #1', 'year': '1998', 'folder': rel(DDT), 'diz': diz, 'sections': secs, 'fileCount': len(files)})
    json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, 'files-ddt1.json'),'w'), separators=(',',':'))
    index_issue_search('ddt1', secs)

# --- LOD/H Technical Journal ---
LOD_ART = [
    " _     ___  ____    ___ _   ",
    "| |   / _ \\|  _ \\  / / | |  ",
    "| |  | | | | | | |/ /| |_| |",
    "| |__| |_| | |_| / / |  _  |",
    "|_____\\___/|____/_/  |_| |_|",
]
LOD_ISSUES = [('lod1',1,'1987'),('lod2',2,'1987'),('lod3',3,'1988'),('lod4',4,'1990'),('lod5',5,'1993')]
if os.path.isdir(LOD):
    for iid, n, year in LOD_ISSUES:
        fp = os.path.join(LOD, f'lod-{n}.txt')
        if not os.path.isfile(fp): continue
        secs = [{'key':'articles','name':'Issue','items':[mk_item(fp, f'LOD/H Technical Journal #{n} (full issue)', 'Legion of Doom')]}]
        diz = '\n'.join(LOD_ART) + f'\n\n  [ LOD/H Technical Journal #{n} - {year} ]'
        issues.append({'id': iid, 'ezine': 'lod', 'name': f'LOD/H #{n}', 'year': year, 'folder': 'lod', 'diz': diz, 'sections': secs, 'fileCount': 1})
        json.dump([[rel(fp), os.path.getsize(fp), 't']], open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        index_issue_search(iid, secs)

# --- Cult of the Dead Cow (cDc) ---
CDC_ART = [
    "       ____        ",
    "  ___ |  _ \\  ___  ",
    " / __|| | | |/ __| ",
    "| (__ | |_| | (__  ",
    " \\___||____/ \\___| ",
]
if os.path.isdir(CDC):
    titles_p = os.path.join(CDC, '_titles.json')
    cdc_titles = json.load(open(titles_p, encoding='utf-8')) if os.path.isfile(titles_p) else {}
    buckets = {'1': [], '2': [], '3': [], '4': [], 'misc': []}
    for fn in sorted(os.listdir(CDC), key=lambda s: s.lower()):
        if fn == '_titles.json': continue
        fp = os.path.join(CDC, fn)
        if not os.path.isfile(fp) or not is_text(fp): continue
        t = cdc_titles.get(fn) or guess_title(fp)
        it = mk_item(fp, t[:95])
        m = re.match(r'^cDc-0*(\d+)', fn, re.I)
        if m:
            num = int(m.group(1))
            if num <= 100: buckets['1'].append((num, it))
            elif num <= 200: buckets['2'].append((num, it))
            elif num <= 300: buckets['3'].append((num, it))
            else: buckets['4'].append((num, it))
        else:
            buckets['misc'].append((0, it))
    b_meta = [
        ('1', 'cdc1', 'cDc #001–100', '1986'),
        ('2', 'cdc2', 'cDc #101–200', '1989'),
        ('3', 'cdc3', 'cDc #201–300', '1992'),
        ('4', 'cdc4', 'cDc #301+', '1995'),
        ('misc', 'cdcm', 'cDc Extras', '1990'),
    ]
    for bk, iid, name, year in b_meta:
        rows = sorted(buckets[bk], key=lambda x: x[0]) if bk != 'misc' else buckets[bk]
        items = [x[1] for x in rows]
        if not items: continue
        secs = [{'key':'articles','name':'Philes','items':items}]
        flat = [[it['p'], it['size'], 't'] for it in items]
        diz = '\n'.join(CDC_ART) + f'\n\n  [ Cult of the Dead Cow - {name} ]'
        issues.append({'id': iid, 'ezine': 'cdc', 'name': name, 'year': year, 'folder': 'cdc', 'diz': diz, 'sections': secs, 'fileCount': len(flat)})
        json.dump(flat, open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        index_issue_search(iid, secs)

# --- Generic helper for simple text/folder ezines ---
def add_simple_ezine(root_dir, ez_id, ez_prefix, ez_name, art_lines, default_year, name_fn=None, year_fn=None):
    if not os.path.isdir(root_dir): return
    natkey = lambda s: [int(x) if x.isdigit() else x.lower() for x in re.split(r'(\d+)', s)]
    for entry in sorted(os.listdir(root_dir), key=natkey):
        full = os.path.join(root_dir, entry)
        if os.path.isdir(full):
            files = walk_files(full)
            if not files: continue
            txts = sorted((f for f in files if is_text(f) and os.path.basename(f).upper() not in ('FILE_ID.DIZ','README.1ST')), key=lambda x: x.lower())
            items = [mk_item(fp, smart_title(fp)) for fp in txts]
            if not items: continue
            secs = [{'key':'articles','name':'Articles','items':items}]
            flat = [[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files]
            folder = rel(full)
            diz_base = full
        elif os.path.isfile(full) and is_text(full):
            secs = [{'key':'articles','name':'Issue','items':[mk_item(full, smart_title(full))]}]
            flat = [[rel(full), os.path.getsize(full), 't']]
            folder = os.path.basename(root_dir)
            diz_base = None
        else:
            continue
        slug = re.sub(r'[^a-z0-9]+', '', entry.lower())
        iid = f'{ez_prefix}-{slug}'
        name = name_fn(entry) if name_fn else f'{ez_name} {entry}'
        year = year_fn(entry) if year_fn else default_year
        diz = read_diz(diz_base, '\n'.join(art_lines) + f'\n\n  [ {name} - {year} ]') if diz_base else '\n'.join(art_lines) + f'\n\n  [ {name} - {year} ]'
        issues.append({'id': iid, 'ezine': ez_id, 'name': name, 'year': year, 'folder': folder, 'diz': diz, 'sections': secs, 'fileCount': len(flat)})
        json.dump(flat, open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        index_issue_search(iid, secs)

MINO_ART = [
    " __  __ _             ",
    "|  \\/  (_)_ __   ___  ",
    "| |\\/| | | '_ \\ / _ \\ ",
    "| |  | | | | | | (_) |",
    "|_|  |_|_|_| |_|\\___/ ",
]
add_simple_ezine(MINO, 'mino', 'mn', 'Minotauro', MINO_ART, '1994',
                 lambda e: f'Minotauro {e.replace("minotauro.", "#")}')

IV_ART = [
    " ___       __          _           _ ",
    "|_ _|_ __ / _| ___  __| |_ ___  __| |",
    " | || '_ \\ |_ / _ \\/ _| __/ _ \\/ _` |",
    " | || | | |  _|  __/ (_| ||  __/ (_| |",
    "|___|_| |_|_|  \\___|\\___\\__\\___|\\__,_|",
]
add_simple_ezine(IV, 'iv', 'iv', 'IV', IV_ART, '1995',
                 lambda e: f'IV {e.replace("iv_", "#")}')

THC_ART = [
    " _____ _   _  ____ ",
    "|_   _| | | |/ ___|",
    "  | | | |_| | |    ",
    "  | | |  _  | |___ ",
    "  |_| |_| |_|\\____|",
]
add_simple_ezine(THC, 'thc', 'thc', 'THC', THC_ART, '1995',
                 lambda e: f'THC #{e.replace("thc", "")}',
                 lambda e: {'thc1':'1995','thc2':'1996','thc3':'1997','thc4':'1999'}.get(e.lower(), '1995'))

AMIG_ART = [
    "    _             _             ",
    "   / \\   _ __ ___ (_) __ _  __ _ ",
    "  / _ \\ | '_ ` _ \\| |/ _` |/ _` |",
    " / ___ \\| | | | | | | (_| | (_| |",
    "/_/   \\_\\_| |_| |_|_|\\__, |\\__,_|",
    "                     |___/       ",
]
add_simple_ezine(AMIGVIR, 'amigvir', 'av', 'AmigaVir', AMIG_ART, '1992',
                 lambda e: f'AmigaVir #{re.sub(r"[^0-9]", "", e) or e}')

CODEBRK_ART = [
    "  ____          _      ____            _    ",
    " / ___|___   __| | ___| __ ) _ __ ___ | | __",
    "| |   / _ \\ / _` |/ _ \\  _ \\| '__/ _ \\| |/ /",
    "| |__| (_) | (_| |  __/ |_) | | |  __/|   < ",
    " \\____\\___/ \\__,_|\\___|____/|_|  \\___||_|\\_\\",
]
add_simple_ezine(CODEBRK, 'codebrk', 'cb', 'CodeBreakers', CODEBRK_ART, '1998',
                 lambda e: f'CodeBreakers {e.replace("codbrk", "#")}',
                 lambda e: '1997' if '1' in e else ('1998' if ('2' in e or '3' in e or '4' in e) else '1999'))

MOONBUG_ART = [
    " __  __                   ____              ",
    "|  \\/  | ___   ___  _ __ | __ ) _   _  __ _ ",
    "| |\\/| |/ _ \\ / _ \\| '_ \\|  _ \\| | | |/ _` |",
    "| |  | | (_) | (_) | | | | |_) | |_| | (_| |",
    "|_|  |_|\\___/ \\___/|_| |_|____/ \\__,_|\\__, |",
    "                                      |___/ ",
]
add_simple_ezine(MOONBUG, 'moonbug', 'mb', 'Moonbug', MOONBUG_ART, '1998',
                 lambda e: f'Moonbug #{re.sub(r"[^0-9]", "", e) or e}',
                 lambda e: '1997' if re.search(r'(?<!\d)[1-4]$', e) else ('1998' if re.search(r'(?<!\d)[5-8]$', e) else '1999'))

VXT_ART = [
    "__     ____  ___                   ",
    "\\ \\   / /\\ \\/ / |_ __ _ ___ _   _  ",
    " \\ \\ / /  \\  /| __/ _` / __| | | | ",
    "  \\ V /   /  \\| || (_| \\__ \\ |_| | ",
    "   \\_/   /_/\\_\\\\__\\__,_|___/\\__, | ",
    "                            |___/  ",
]
if os.path.isdir(VXTASY1):
    files = walk_files(VXTASY1)
    txts = sorted((f for f in files if os.path.dirname(f) == VXTASY1 and re.match(r'^VXTASY#1\.\d{3}$', os.path.basename(f), re.I)), key=lambda x: os.path.basename(x).lower())
    groups = {}
    for fp in txts:
        g = os.path.basename(fp).split('.')[1][0]
        groups.setdefault(g, []).append(fp)
    sec_map = {'0':('editorial','Editorial'),'1':('articles','Articles'),'2':('articles','Articles'),'3':('utilities','Utilities'),'4':('viruses','Viruses'),'5':('viruses','Viruses')}
    secs, by_key = [], {}
    for k in sorted(groups):
        key, name = sec_map.get(k, ('articles', f'Section {k}'))
        items = [mk_item(fp, guess_title(fp)) for fp in groups[k]]
        if key in by_key: by_key[key]['items'].extend(items)
        else:
            sec = {'key':key,'name':name,'items':items}
            by_key[key] = sec; secs.append(sec)
    diz = read_diz(VXTASY1, '\n'.join(VXT_ART) + '\n\n  [ VX-tasy #1 by Lord Julus - 1999 ]')
    issues.append({'id': 'vxt1', 'ezine': 'vxtasy', 'name': 'VX-tasy #1', 'year': '1999', 'folder': rel(VXTASY1), 'diz': diz, 'sections': secs, 'fileCount': len(files)})
    json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, 'files-vxt1.json'),'w'), separators=(',',':'))
    index_issue_search('vxt1', secs)

NM_ART = [
    " _   _       __  __                     ",
    "| \\ | | ___ |  \\/  | ___ _ __ ___ _   _ ",
    "|  \\| |/ _ \\| |\\/| |/ _ \\ '__/ __| | | |",
    "| |\\  | (_) | |  | |  __/ | | (__| |_| |",
    "|_| \\_|\\___/|_|  |_|\\___|_|  \\___|\\__, |",
    "                                  |___/ ",
]
add_simple_ezine(NOMERCY, 'nomercy', 'nm', 'NoMercy', NM_ART, '1998',
                 lambda e: f'NoMercy #{re.sub(r"[^0-9]", "", e) or e}')

LZ0_ART = [
    " _     _           _____          ___  ",
    "| |   (_)_ __   __/__  / ___ _ __ / _ \\ ",
    "| |   | | '_ \\ / _ \\/ / / _ \\ '__| | | |",
    "| |___| | | | |  __/ /_|  __/ |  | |_| |",
    "|_____|_|_| |_|\\___/____\\___|_|   \\___/ ",
]
def lz0_title_from_header(path, fallback):
    lines = read_text(path).splitlines()[:25]
    # Phreaky Macro Primer series (LineZer0 #2, ezine128-143)
    full_head = '\n'.join(lines)
    if re.search(r'phreaky macro primer', full_head, re.I):
        for l in lines:
            cm = re.search(r'=-=\[\s*([^]]+?)\s*\]=', l)
            if cm and 'linezer0' not in cm.group(1).lower():
                return f'Phreaky Macro Primer: {cm.group(1).strip()}'
    for l in lines:
        s = re.sub(r'[=\-<>/\\~+*\[\]\xb0\xba\xdf\xfe\xfc\xfa\xb1\xb2\xb3\xdb]+', ' ', l)
        s = re.sub(r'\s+', ' ', s).strip(' .:;,|_')
        if not s or len(s) < 4: continue
        if re.search(r'(linezer0\s+network|crashercrasher|^by\s+|members of linezer0)', s, re.I): continue
        if re.search(r'[A-Za-z]{3}', s):
            return s[:85]
    return fallback

LZ0_2_OVERRIDES = {
    'ezine000': ('Introduction to LineZer0 Network Zine issue #2', ''),
    'ezine005': ('Current members of the LineZer0 Network', ''),
    'ezine121': ('32-bit Assembler Patch (Borland)', ''),
    'ezine122': ('DOS Assembly Patch (source)', ''),
    'ezine129': ('Phreaky Macro Primer: Introduction', 'jackie / Metaphase'),
    'ezine300': ('Haiku (I-Worm)', 'Mister Sandman'),
    'ezine301': ('Taxifolia!', ''),
    'ezine303': ('IRoK v1.1', 'Raid / SLAM'),
    'ezine312': ('Invol.A (Involuntary.A)', ''),
    'ezine313': ('Dementia.4229 (disasm)', 'Darkman / 29A'),
    'ezine314': ('Ply.5143 (disasm)', 'Darkman / 29A'),
    'ezine315': ('NMSG.214 (disasm)', 'Darkman / 29A'),
    'ezine316': ('Walrus.482 (disasm)', 'Darkman / 29A'),
}

if os.path.isdir(LZ0):
    for n, iid, yr in ((1, 'lz0-lz01', '1999'), (2, 'lz0-lz02', '1999')):
        base = os.path.join(LZ0, f'lz0-{n}')
        if not os.path.isdir(base): continue
        # parse official TOC from ezine001.txt if present
        toc = {}
        p1 = ci_resolve(base, 'ezine001.txt')
        if p1:
            for line in read_text(p1).splitlines():
                m = re.match(r'^\s*(ezine\d{3})\.{2,}\s*(.+?)\s*$', line, re.I)
                if m: toc[m.group(1).lower()] = m.group(2).strip()
        files = walk_files(base)
        txts = sorted((f for f in files if is_text(f) and os.path.basename(f).upper() not in ('FILE_ID.DIZ','README.1ST')), key=lambda x: os.path.basename(x).lower())
        editorial, articles = [], []
        for fp in txts:
            bn = os.path.basename(fp)
            stem = os.path.splitext(bn)[0].lower()
            mnum = re.fullmatch(r'ezine(\d{3})', stem)
            if mnum:
                num = mnum.group(1)
                author = ''
                if n == 2 and stem in LZ0_2_OVERRIDES:
                    raw_t, author = LZ0_2_OVERRIDES[stem]
                else:
                    raw_t = toc.get(stem) or lz0_title_from_header(fp, bn)
                    if raw_t.startswith('Phreaky Macro Primer:'):
                        author = 'jackie / Metaphase'
                title = f'Article #{num} — {raw_t}'
                it = mk_item(fp, title, author)
                if num.startswith('0'): editorial.append(it)
                else: articles.append(it)
            else:
                editorial.append(mk_item(fp, smart_title(fp)))
        secs = []
        if editorial: secs.append({'key':'editorial','name':'Editorial','items':editorial})
        if articles: secs.append({'key':'articles','name':'Articles','items':articles})
        diz = read_diz(base, '\n'.join(LZ0_ART) + f'\n\n  [ LineZer0 #{n} - {yr} ]')
        issues.append({'id': iid, 'ezine': 'lz0', 'name': f'LineZer0 #{n}', 'year': yr, 'folder': rel(base), 'diz': diz, 'sections': secs, 'fileCount': len(files)})
        json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
        index_issue_search(iid, secs)

def simple_banner(name):
    return f"╔══════════════════════════╗\n║  {name:<22s}  ║\n╚══════════════════════════╝"

for root_d, ez_id, pref, title, yr in (
    (ASTERIX, 'asterix', 'ast', 'Asterix', '1998'),
    (B8,      'b8',      'b8',  'B8',      '1999'),
    (CODERZ,  'coderz',  'cz',  'Coderz',  '1999'),
    (PVW,     'pvw',     'pvw', 'PVW',     '1996'),
    (CVC,     'cvc',     'cvc', 'CVC',     '1997'),
    (VBB,     'vbb',     'vbb', 'VBB',     '1997'),
    (HEXFILE, 'hexfile', 'hf',  'HexFiles','1997'),
    (SOK,     'sok',     'sok', 'SoK',     '1998'),
):
    add_simple_ezine(root_d, ez_id, pref, title, simple_banner(title).splitlines(), yr,
                     lambda e, t=title: f'{t} #{re.sub(r"[^0-9]", "", e) or e}')

for root_d, ez_id, pref, title, yr in (
    (DVL,       'dvl',       'dvl', 'DVL',       '2003'),
    (DARKCODES, 'darkcodes', 'dc',  'Darkcodes', '2009'),
    (MITOSIS,   'mitosis',   'mit', 'Mitosis',   '2003'),
    (BCVGE,     'bcvge',     'bcv', 'BCVGE',     '2004'),
    (NIGHTFALL, 'nightfall', 'nf',  'Nightfall', '2006'),
):
    add_simple_ezine(root_d, ez_id, pref, title, simple_banner(title).splitlines(), yr,
                     lambda e, t=title: f'{t} #{re.sub(r"[^0-9]", "", e) or e}')

for root_d, ez_id, pref, title, yr in (
    (DIABOLIC, 'diabolic', 'dia',  'Diabolic', '2004'),
    (DOJO,     'dojo',     'dojo', 'Dojo',     '2001'),
):
    add_simple_ezine(root_d, ez_id, pref, title, simple_banner(title).splitlines(), yr,
                     lambda e, t=title: f'{t} #{re.sub(r"[^0-9]", "", e) or e}')

def add_single_dir_ezine(root_dir, ez_id, iid, name, yr):
    if not os.path.isdir(root_dir): return
    files = walk_files(root_dir)
    if not files: return
    txts = sorted((f for f in files if is_text(f) and os.path.basename(f).upper() not in ('FILE_ID.DIZ','README.1ST')), key=lambda x: x.lower())
    items = [mk_item(fp, guess_title(fp)) for fp in txts]
    if not items: return
    secs = [{'key':'articles','name':'Articles','items':items}]
    diz = read_diz(root_dir, simple_banner(name) + f'\n\n  [ {name} - {yr} ]')
    issues.append({'id': iid, 'ezine': ez_id, 'name': name, 'year': yr, 'folder': rel(root_dir), 'diz': diz, 'sections': secs, 'fileCount': len(files)})
    json.dump([[rel(f), os.path.getsize(f), 't' if is_text(f) else 'b'] for f in files], open(os.path.join(OUT, f'files-{iid}.json'),'w'), separators=(',',':'))
    index_issue_search(iid, secs)

add_single_dir_ezine(NEMESIS, 'nemesis', 'nem1', 'Nemesis #1', '1997')
add_single_dir_ezine(RING0, 'ring0', 'r01', 'Ring0 #1', '1999')

for root_d, ez_id, pref, title, yr in (
    (CRH,    'crh',    'crh', 'CRH',    '1998'),
    (PHZINE, 'phzine', 'phz', 'Phzine', '2003'),
    (ZF,     'zf',     'zf',  'ZF',     '2004'),
    (CHAOS,  'chaos',  'chs', 'Chaos',  '2001'),
    (TPVO,   'tpvo',   'tpv', 'TPVO',   '1996'),
    (TNO,    'tno',    'tno', 'TNO',    '1999'),
):
    add_simple_ezine(root_d, ez_id, pref, title, simple_banner(title).splitlines(), yr,
                     lambda e, t=title: f'{t} #{re.sub(r"[^0-9]", "", e) or e}')

ezines = [
    {'id':'29a','name':'29A'},
    {'id':'matrix','name':'MATRiX'},
    {'id':'xine','name':'iKX Xine'},
    {'id':'vlad','name':'VLAD'},
    {'id':'40hex','name':'40Hex'},
    {'id':'crypt','name':'Crypt Newsletter'},
    {'id':'nuke','name':'NuKE'},
    {'id':'slam','name':'SLAM'},
    {'id':'ir','name':'Insane Reality'},
    {'id':'mino','name':'Minotauro'},
    {'id':'iv','name':'Infected Voice'},
    {'id':'thc','name':'THC'},
    {'id':'amigvir','name':'AmigaVir'},
    {'id':'tpvo','name':'TPVO'},
    {'id':'codebrk','name':'CodeBreakers'},
    {'id':'moonbug','name':'Moonbug'},
    {'id':'vxtasy','name':'VX-tasy'},
    {'id':'nomercy','name':'NoMercy'},
    {'id':'lz0','name':'LineZer0'},
    {'id':'asterix','name':'Asterix'},
    {'id':'b8','name':'B8'},
    {'id':'coderz','name':'Coderz'},
    {'id':'pvw','name':'PVW'},
    {'id':'cvc','name':'CVC'},
    {'id':'vbb','name':'VBB'},
    {'id':'hexfile','name':'HexFiles'},
    {'id':'sok','name':'Source of Kaos'},
    {'id':'nemesis','name':'Nemesis'},
    {'id':'crh','name':'CRH'},
    {'id':'tno','name':'TNO'},
    {'id':'ring0','name':'Ring0'},
    {'id':'ddt','name':'DDT'},
    {'id':'lod','name':'LOD/H'},
    {'id':'cdc','name':'Cult of the Dead Cow'},
    {'id':'phrack','name':'Phrack'},
    {'id':'rrlf','name':'rRlf'},
    {'id':'dvl','name':'DVL'},
    {'id':'mitosis','name':'Mitosis'},
    {'id':'bcvge','name':'BCVGE'},
    {'id':'nightfall','name':'Nightfall'},
    {'id':'diabolic','name':'Diabolic'},
    {'id':'dojo','name':'Dojo'},
    {'id':'chaos','name':'Chaos'},
    {'id':'phzine','name':'Phzine'},
    {'id':'zf','name':'ZF'},
    {'id':'darkcodes','name':'Darkcodes'},
    {'id':'eof','name':'EOF'},
    {'id':'valhalla','name':'Valhalla'},
    {'id':'tmpout','name':'tmp.0ut'},
]
ezines.sort(key=lambda e: [int(x) if x.isdigit() else x.lower() for x in re.split(r'(\d+)', e['name'])])
json.dump({'ezines': ezines, 'issues': issues}, open(os.path.join(OUT,'catalog.json'),'w'), separators=(',',':'), ensure_ascii=False)
issue_ez = {iss['id']: iss['ezine'] for iss in issues}
search_by_ez = {ez['id']: [] for ez in ezines}
for doc in search:
    search_by_ez.setdefault(issue_ez.get(doc['i'], '29a'), []).append(doc)
old_search = os.path.join(OUT, 'search.json')
if os.path.exists(old_search): os.remove(old_search)
total_bytes = 0
for ez_id, docs in search_by_ez.items():
    p = os.path.join(OUT, f'search-{ez_id}.json')
    json.dump(docs, open(p, 'w'), separators=(',',':'), ensure_ascii=False)
    sz = os.path.getsize(p); total_bytes += sz
    print(f'search-{ez_id}: {len(docs)} docs, {sz} bytes')
for i in issues:
    print(i['id'], i['fileCount'], [(s['key'], len(s['items']), sum(1 for x in s['items'] if x.get('ok'))) for s in i['sections'] if not s['key'].startswith('viruses:')])
print('search total docs', len(search), 'bytes', total_bytes)
