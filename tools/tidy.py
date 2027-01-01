"""Last step before the build: white space of the Korean text as the English text has it.

  python tools/tidy.py [--write]

Takes the table as tools/build.py composes it without translation/fixes/tidy.jsonl and, for every row
that has Korean, makes these changes (nothing else is touched; a row left in English gets only `edge`):
  edge    spaces and line breaks at the start and the end as in the English text
          (the upstream sheet trimmed its cells, the game text often ends in a space)
  eol     line ends (CRLF or LF) as in the English text
  zwsp    zero-width characters removed (U+200B, U+200C, U+200D, U+FEFF) unless the English has them
  spaces  runs of spaces inside the text made one space, unless the English has such a run too
Writes translation/fixes/tidy.jsonl (applied last: file-name order). Run it again after any change to
the other files; without --write it only says whether the file is up to date.
Needs work/en.jsonl (tools/make_en.py).
"""
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402
from review_apply import fit_to_source  # noqa: E402

ROOT = build.ROOT
NAME = 'tidy.jsonl'
ZW = re.compile('[\u200b\u200c\u200d\ufeff]')
RUN = re.compile(r'(?<=\S) {2,}(?=\S)')


def tidy(en, ko):
    what = []
    t = ko
    if ZW.search(t) and not ZW.search(en):
        t = ZW.sub('', t)
        what.append('zwsp')
    if RUN.search(t) and not RUN.search(en):
        t = RUN.sub(' ', t)
        what.append('spaces')
    u = fit_to_source(en, t)
    if u != t:
        if u.strip() != t.strip():
            what.append('eol')
        if (u[:len(u) - len(u.lstrip())], u[len(u.rstrip()):]) != (t[:len(t) - len(t.lstrip())], t[len(t.rstrip()):]):
            what.append('edge')
        t = u
    return t, what


def main(argv):
    rows, errors = build.compose(log=lambda s: None, skip=(NAME,))
    if errors:
        for e in errors[:20]:
            print('ERROR ' + e)
        return 1
    en = {(r['ns'], r['key']): r['text'] for r in build.load(os.path.join(ROOT, 'work', 'en.jsonl'))}
    out, count = [], collections.Counter()
    for r in rows:
        e = en[(r['ns'], r['key'])]
        if not build.HANGUL.search(r['text']):
            # a row left in English: only the outer white space the sheet trimmed comes back
            t, what = (e, ['edge']) if r['text'] != e and r['text'].strip() == e.strip() else (r['text'], [])
        else:
            t, what = tidy(e, r['text'])
        if t != r['text']:
            if not t.strip():
                raise SystemExit('%s/%s would become empty' % (r['ns'], r['key']))
            out.append({'ns': r['ns'], 'key': r['key'], 'en_hash': r['hash'], 'ko': t, 'old': r['text'], 'what': what})
            count.update(what)
    text = ''.join(json.dumps(o, ensure_ascii=False) + '\n' for o in out)
    path = os.path.join(ROOT, 'translation', 'fixes', NAME)
    print('%d rows (%s)' % (len(out), ', '.join('%s %d' % x for x in sorted(count.items()))))
    if '--write' in argv:
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        print('wrote translation/fixes/' + NAME)
        return 0
    cur = open(path, encoding='utf-8', newline='').read() if os.path.exists(path) else None
    print('translation/fixes/%s is %s' % (NAME, 'up to date' if cur == text else 'NOT up to date (run with --write)'))
    return 0 if cur == text else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
