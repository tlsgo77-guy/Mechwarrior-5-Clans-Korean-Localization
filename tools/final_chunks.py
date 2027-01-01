"""Cuts the whole composed table into packages for a last reading (review/FINAL.md).

  python tools/final_chunks.py [--tokens 40000]

Reads   the table as tools/build.py composes it (upstream + new.jsonl + fixes/*.jsonl)
        review/rows_index.jsonl     work row id -> table keys (rows with the same English and upstream Korean)
        work/en.jsonl               English reference table
Writes  work/final/fc_NN.jsonl      one line per work row that has Korean: {"id", "en", "ko"[, "key"][, "n"]}
        work/final/index.tsv        file name, row count, estimated tokens
        work/final/table.jsonl      the table that was cut (to compare with later)
        work/final/ref_NN.jsonl     the same rows as {"en", "ko"} pairs, for looking up names and terms
Rows without Hangul (numbers, codes, text left in English) are not included.
The files contain the game's English text, so they stay under work/ (not in git).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402

ROOT = build.ROOT


def main(argv):
    target = int(argv[argv.index('--tokens') + 1]) if '--tokens' in argv else 40000
    rows, errors = build.compose(log=lambda s: None)
    if errors:
        for e in errors[:20]:
            print('ERROR ' + e)
        return 1
    text = {(r['ns'], r['key']): r['text'] for r in rows}
    en = {(r['ns'], r['key']): r['text'] for r in build.load(os.path.join(ROOT, 'work', 'en.jsonl'))}
    items, split = [], 0
    for r in build.load(os.path.join(ROOT, 'review', 'rows_index.jsonl')):
        keys = [tuple(k) for k in r['keys']]
        if len({text[k] for k in keys}) != 1:
            split += 1
            raise SystemExit('work row %d: its table rows no longer have the same text' % r['id'])
        k = keys[0]
        if not build.HANGUL.search(text[k]):
            continue
        it = {'id': r['id'], 'en': en[k], 'ko': text[k]}
        if k[0]:
            it['key'] = k[0] + '/' + k[1]
        if len(keys) > 1:
            it['n'] = len(keys)
        items.append(it)
    out = os.path.join(ROOT, 'work', 'final')
    os.makedirs(out, exist_ok=True)
    for name in os.listdir(out):
        if name.startswith(('fc_', 'ref_')) or name in ('index.tsv', 'table.jsonl'):
            os.remove(os.path.join(out, name))
    with open(os.path.join(out, 'table.jsonl'), 'w', encoding='utf-8', newline='\n') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    pairs = sorted({(it['en'], it['ko']) for it in items})
    per = (len(pairs) + 5) // 6
    for i in range(6):                       # the same table as en/ko pairs, to look names and terms up with Grep
        with open(os.path.join(out, 'ref_%02d.jsonl' % (i + 1)), 'w', encoding='utf-8', newline='\n') as f:
            for e, k in pairs[i * per:(i + 1) * per]:
                f.write(json.dumps({'en': e, 'ko': k}, ensure_ascii=False) + '\n')
    index, cur, size = [], [], 0

    def flush():
        nonlocal cur, size
        if cur:
            name = 'fc_%02d.jsonl' % (len(index) + 1)
            with open(os.path.join(out, name), 'w', encoding='utf-8', newline='\n') as f:
                for it in cur:
                    f.write(json.dumps(it, ensure_ascii=False) + '\n')
            index.append((name, len(cur), int(size)))
            cur, size = [], 0

    for it in sorted(items, key=lambda x: x['id']):
        t = len(it['en']) / 3.6 + len(it['ko']) / 1.3 + 30
        if cur and size + t > target:
            flush()
        cur.append(it)
        size += t
    flush()
    with open(os.path.join(out, 'index.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        for x in index:
            f.write('%s\t%d\t%d\n' % x)
    print('%d work rows with Korean -> %d files' % (len(items), len(index)))
    for x in index:
        print('  %s\t%d\t%d' % x)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
