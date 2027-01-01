"""Minimal .xlsx reader (no third-party modules): dumps every sheet to a jsonl file.

  python -I xlsx_dump.py <book.xlsx> <out-dir>

Each output line: {"r": row number, "c": {column letter: cell text}}
Formula cells give their cached value.
"""
import json
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
RNS = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'


def shared_strings(z):
    out = []
    with z.open('xl/sharedStrings.xml') as f:
        for _, el in ET.iterparse(f):
            if el.tag == NS + 'si':
                out.append(''.join(t.text or '' for t in el.iter(NS + 't')
                                   if True))
                el.clear()
    return out


def sheets(z):
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    target = {r.get('Id'): r.get('Target') for r in rels}
    for s in wb.iter(NS + 'sheet'):
        yield s.get('name'), s.get('state'), 'xl/' + target[s.get(RNS + 'id')].lstrip('/').replace('xl/', '')


def rows(z, path, strings):
    with z.open(path) as f:
        for _, el in ET.iterparse(f):
            if el.tag != NS + 'row':
                continue
            cells = {}
            for c in el.iter(NS + 'c'):
                col = re.match(r'[A-Z]+', c.get('r')).group(0)
                t = c.get('t')
                v = c.find(NS + 'v')
                if t == 's' and v is not None:
                    val = strings[int(v.text)]
                elif t == 'inlineStr':
                    val = ''.join(x.text or '' for x in c.iter(NS + 't'))
                else:
                    val = v.text if v is not None else ''
                if val not in ('', None):
                    cells[col] = val
            if cells:
                yield int(el.get('r')), cells
            el.clear()


def main():
    book, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    z = zipfile.ZipFile(book)
    strings = shared_strings(z)
    for i, (name, state, path) in enumerate(sheets(z), 1):
        n = 0
        with open(os.path.join(out, 'sheet%02d.jsonl' % i), 'w', encoding='utf-8') as f:
            for r, cells in rows(z, path, strings):
                f.write(json.dumps({'r': r, 'c': cells}, ensure_ascii=False) + '\n')
                n += 1
        print('%02d %-40s %-8s %s rows %d' % (i, name, state, path, n))


if __name__ == '__main__':
    main()
