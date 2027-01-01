"""Builds the Korean tables and the release zip from the text files in translation/.

  python tools/build.py [--check] [--dump <table.jsonl>]
      --check   compose and verify, write no table and no zip
      --dump    also write the composed table as text (ns, key, hash, no, text), e.g. under work/

Table = translation/upstream/ko-KR.jsonl (the upstream community table, row order and source hashes kept)
        + translation/new.jsonl           Korean for rows that had none
        + translation/fixes/*.jsonl       corrections, applied in file-name order; a later file wins

Every row of new.jsonl and fixes/ names the source hash it was made for ("en_hash"); a row whose hash
differs from the upstream table, or whose key is not in it, stops the build. When work/en.jsonl exists
(tools/make_en.py), placeholders and tags of every changed row are compared with the English text.

Writes
  src/Localization/Game/ko-KR/Game.locres    the table
  src/Localization/Game/ko-KP/Game.locres    debug table: the same text with "[sheet row number]" in front
  Build/Mechwarrior_5_Clans_Korean_Localization.zip   both tables and src/Paks/z_korean_localization.pak
Both .locres files are read back and compared with what was to be written.
"""
import collections
import glob
import json
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locres  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLACEHOLDER = re.compile(r'\{[^{}\r\n]*\}')
TAG = re.compile(r'</?[A-Za-z][A-Za-z0-9_.]*>|</>')
HANGUL = re.compile('[\uac00-\ud7a3]')
ZIP_NAME = 'Mechwarrior_5_Clans_Korean_Localization.zip'
ZIP_DATE = (2000, 1, 1, 0, 0, 0)       # fixed, so the same input gives the same zip


def load(path):
    with open(path, encoding='utf-8-sig') as f:
        return [json.loads(l) for l in f if l.strip()]


def compose(log=print, skip=()):
    """skip: file names under translation/fixes/ that are left out (a tool that writes one of them)."""
    up = load(os.path.join(ROOT, 'translation', 'upstream', 'ko-KR.jsonl'))
    table = collections.OrderedDict(((r['ns'], r['key']), dict(r)) for r in up)
    files = []
    p = os.path.join(ROOT, 'translation', 'new.jsonl')
    if os.path.exists(p):
        files.append(p)
    files += [f for f in sorted(glob.glob(os.path.join(ROOT, 'translation', 'fixes', '*.jsonl')))
              if os.path.basename(f) not in skip]
    errors = []
    source = {}
    for path in files:
        name = os.path.relpath(path, ROOT).replace('\\', '/')
        n = 0
        for o in load(path):
            k = (o['ns'], o['key'])
            if k not in table:
                errors.append('%s: %s/%s is not in the upstream table' % (name, k[0], k[1]))
                continue
            if o['en_hash'] != table[k]['hash']:
                errors.append('%s: %s/%s was made for another English text' % (name, k[0], k[1]))
                continue
            if not isinstance(o.get('ko'), str) or not o['ko'].strip():
                errors.append('%s: %s/%s has no text' % (name, k[0], k[1]))
                continue
            if table[k]['text'] != o['ko']:
                table[k]['text'] = o['ko']
                source[k] = name
                n += 1
        log('  %-34s %6d rows changed' % (name, n))
    en_path = os.path.join(ROOT, 'work', 'en.jsonl')
    if os.path.exists(en_path):
        en = {(r['ns'], r['key']): r['text'] for r in load(en_path)}
        for k, name in source.items():
            e, t = en[k], table[k]['text']
            if sorted(PLACEHOLDER.findall(e)) != sorted(PLACEHOLDER.findall(t)):
                errors.append('%s: %s/%s placeholders differ from the English' % (name, k[0], k[1]))
            if sorted(TAG.findall(e)) != sorted(TAG.findall(t)):
                errors.append('%s: %s/%s tags differ from the English' % (name, k[0], k[1]))
    else:
        log('  work/en.jsonl not found: placeholders and tags were not compared with the English')
    for k, r in table.items():
        if '\ufffd' in r['text'] or '\0' in r['text']:
            errors.append('%s/%s has a bad character' % k)
    by = collections.Counter(source.values())
    hangul = sum(1 for r in table.values() if HANGUL.search(r['text']))
    log('rows %d: Korean %d, without Hangul %d; changed from upstream %d (%s)'
        % (len(table), hangul, len(table) - hangul, len(source), ', '.join('%s %d' % x for x in sorted(by.items()))))
    return list(table.values()), errors


def write_table(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    locres.write(path, rows)
    version, back = locres.read(path)
    if version != 3 or back != rows:
        raise SystemExit('read-back of %s differs from what was written' % path)


def main(argv):
    rows, errors = compose()
    for e in errors[:40]:
        print('ERROR ' + e)
    if errors:
        print('%d errors, nothing written' % len(errors))
        return 1
    if '--dump' in argv:
        path = argv[argv.index('--dump') + 1]
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
        print('composed table -> %s' % path)
    if '--check' in argv:
        print('check only, no table and no zip written')
        return 0
    kr = [(r['ns'], r['key'], r['hash'], r['text']) for r in rows]
    kp = [(r['ns'], r['key'], r['hash'], '[%d]%s' % (r['no'], r['text'])) for r in rows]
    out_kr = os.path.join(ROOT, 'src', 'Localization', 'Game', 'ko-KR', 'Game.locres')
    out_kp = os.path.join(ROOT, 'src', 'Localization', 'Game', 'ko-KP', 'Game.locres')
    write_table(out_kr, kr)
    write_table(out_kp, kp)
    pak = os.path.join(ROOT, 'src', 'Paks', 'z_korean_localization.pak')
    zpath = os.path.join(ROOT, 'Build', ZIP_NAME)
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for arc, src in (('Localization/Game/ko-KP/Game.locres', out_kp),
                         ('Localization/Game/ko-KR/Game.locres', out_kr),
                         ('Paks/z_korean_localization.pak', pak)):
            info = zipfile.ZipInfo(arc, ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with open(src, 'rb') as f:
                z.writestr(info, f.read(), compresslevel=9)
    with zipfile.ZipFile(zpath) as z:
        if z.testzip() is not None or len(z.namelist()) != 3:
            raise SystemExit('zip check failed')
    for p in (out_kr, out_kp, zpath):
        print('wrote %s (%d bytes)' % (os.path.relpath(p, ROOT), os.path.getsize(p)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
