"""Builds the English reference table (work/en.jsonl) for the upstream Korean table.

  python tools/make_en.py <sheet dump dir>

The upstream repository holds no English text; the game is the source. Without the game, the English
comes from the upstream translators' public sheet (dumped with tools/xlsx_dump.py). Every row is checked
against the source hash stored in the upstream .locres: the hash is the CRC32 the engine computes over
the English string, so a match proves the sheet text is the string the translation was made for.

For each row the candidates are tried in this order: the sheet's English column, the sheet's raw export
tab, the Korean table's own text (untranslated rows hold the English), then the same with "<cf>" turned
into CR LF and outer spaces added or removed (the sheet stores line ends as "<cf>" and trims cells).

Output rows: {"ns", "key", "hash", "text"[, "unverified": true]}; unverified = no candidate matched the hash,
the sheet text is used as it is.
The output is the game's text and stays under work/ (not in git).
"""
import json
import os
import struct
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def source_hash(s):
    """FCrc::StrCrc32 over UTF-16 code units, each fed as four bytes."""
    b = s.encode('utf-16-le')
    units = struct.unpack('<%dH' % (len(b) // 2), b)
    return zlib.crc32(b''.join(struct.pack('<I', u) for u in units)) & 0xFFFFFFFF


def split_key(k):
    return tuple(k.split('::', 1)) if '::' in k else ('', k)


def read_sheet(path, key_col, text_col, skip_header):
    out = {}
    with open(path, encoding='utf-8') as f:
        for n, line in enumerate(f):
            if skip_header and n == 0:
                continue
            c = json.loads(line)['c']
            if key_col in c:
                out[split_key(c[key_col])] = c.get(text_col, '')
    return out


def variants(s):
    for b in (s, s.replace('<cf>', '\r\n').replace('<lf>', '\n').replace('<cr>', '\r')):
        yield b
        for lead in ('', ' '):
            for trail in ('', ' ', '  '):
                yield lead + b.strip(' ') + trail
                yield lead + b + trail
        yield b.replace('\r\n', '\n')
        yield b.replace('\r\n', '\n').replace('\n', '\r\n')


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    main_tab = read_sheet(os.path.join(argv[1], 'sheet04.jsonl'), 'B', 'D', True)
    raw_tab = read_sheet(os.path.join(argv[1], 'sheet13.jsonl'), 'A', 'B', False)
    rows = [json.loads(l) for l in open(os.path.join(ROOT, 'translation', 'upstream', 'ko-KR.jsonl'), encoding='utf-8')]
    out = os.path.join(ROOT, 'work', 'en.jsonl')
    exact = varied = unverified = missing = 0
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        for r in rows:
            k = (r['ns'], r['key'])
            cands = [c for c in (main_tab.get(k), raw_tab.get(k), r['text']) if c is not None]
            text = None
            for c in cands:
                if source_hash(c) == r['hash']:
                    text = c
                    exact += 1
                    break
            if text is None:
                for c in cands:
                    text = next((v for v in variants(c) if source_hash(v) == r['hash']), None)
                    if text is not None:
                        varied += 1
                        break
            o = {'ns': k[0], 'key': k[1], 'hash': r['hash']}
            if text is None:
                if k not in main_tab:
                    missing += 1
                text = main_tab.get(k, r['text']).replace('<cf>', '\r\n')
                o['unverified'] = True
                unverified += 1
            o['text'] = text
            f.write(json.dumps(o, ensure_ascii=False) + '\n')
    print('%d rows: hash matched as is %d, after line-end/space variants %d, unverified %d (not in the sheet %d)'
          % (len(rows), exact, varied, unverified, missing))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
