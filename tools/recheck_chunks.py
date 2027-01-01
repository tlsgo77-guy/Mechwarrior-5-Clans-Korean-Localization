"""Cuts everything the first pass changed into packages for a second reading.

  python tools/recheck_chunks.py [--tokens 36000]

Reads   translation/fixes/review.jsonl   corrections of existing Korean
        translation/new.jsonl            Korean for rows that had none
        work/review/chunks/rows.jsonl    the work rows (English)
Writes  work/recheck/rc_NN.jsonl         one line per changed work row:
          correction:      {"id", "en", "old", "new", "why"[, "key"]}
          new translation: {"id", "en", "new"[, "key"]}
        work/recheck/index.tsv           file name, row count, estimated tokens
The files contain the game's English text, so they stay under work/ (not in git).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from review_apply import ROOT, load   # noqa: E402


def main(argv):
    target = int(argv[argv.index('--tokens') + 1]) if '--tokens' in argv else 36000
    rows = {r['id']: r for r in load(os.path.join(ROOT, 'work', 'review', 'chunks', 'rows.jsonl'))}
    items = {}
    for name in ('fixes/review.jsonl', 'new.jsonl'):
        for o in load(os.path.join(ROOT, 'translation', name)):
            r = rows[o['id']]
            it = {'id': o['id'], 'en': r['en']}
            if r['kind'] == 'review':
                it['old'] = r['ko']
            it['new'] = o['ko']
            if r['kind'] == 'review' and o.get('why'):
                it['why'] = o['why']
            if r['hint']:
                it['key'] = r['hint']
            items[o['id']] = it
    out = os.path.join(ROOT, 'work', 'recheck')
    os.makedirs(out, exist_ok=True)
    for name in os.listdir(out):
        if name.startswith('rc_') or name == 'index.tsv':
            os.remove(os.path.join(out, name))
    index, cur, size = [], [], 0

    def flush():
        nonlocal cur, size
        if not cur:
            return
        name = 'rc_%02d.jsonl' % (len(index) + 1)
        with open(os.path.join(out, name), 'w', encoding='utf-8', newline='\n') as f:
            for it in cur:
                f.write(json.dumps(it, ensure_ascii=False) + '\n')
        index.append((name, len(cur), int(size)))
        cur, size = [], 0

    for rid in sorted(items):
        it = items[rid]
        t = len(it['en']) / 3.6 + (len(it.get('old', '')) + len(it['new']) + len(it.get('why', ''))) / 1.3 + 30
        if cur and size + t > target:
            flush()
        cur.append(it)
        size += t
    flush()
    with open(os.path.join(out, 'index.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        for name, cnt, sz in index:
            f.write('%s\t%d\t%d\n' % (name, cnt, sz))
    kinds = [rows[i]['kind'] for i in items]
    print('%d work rows (corrections %d, new translations %d) -> %d files'
          % (len(items), kinds.count('review'), kinds.count('new'), len(index)))
    for name, cnt, sz in index:
        print('  %s\t%d\t%d' % (name, cnt, sz))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
