"""Cuts the upstream Korean table into work packages (English source next to the Korean).

  python tools/review_chunks.py [--emit review|new|all] [--hints <table.jsonl>] [--tokens 42000]

Reads   work/en.jsonl                       English reference (tools/make_en.py)
        translation/upstream/ko-KR.jsonl    upstream Korean table
Writes, all in work/review/chunks:
  rows.jsonl          every work row: id, kind, table keys it stands for, en, ko
  chunk_NNN.jsonl     rows that have Korean, to be checked: {"id", "en", "ko"[, "key"][, "n"]}
  new_NNN.jsonl       rows without Korean (English left as it is, or empty), to be translated or
                      kept: {"id", "en"[, "key"][, "n"][, "seen"]}
  index.tsv           file name, row count, estimated tokens

kind: "review" = the Korean text has Hangul; "new" = it has none but the English has words;
"skip" = nothing to translate (numbers, symbols, placeholders only).
Rows with the same English and the same Korean are one work row ("n" = how many table entries).
"seen" (only with --hints): Korean that another row of the given table has for the same English.
With --hints the tool also writes work/review/ref/ref_NN.jsonl: every English/Korean pair of that
table ({"en", "ko"}, sorted by the English), for the translators to search.
The files contain the game's English text, so they stay under work/ (not in git).
"""
import collections
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HANGUL = re.compile('[\uac00-\ud7a3]')
GUID = re.compile('^[0-9A-F]{32}$')
NOT_WORDS = re.compile(r'\{[^{}\r\n]*\}|</?[A-Za-z][A-Za-z0-9_.]*>|</>|https?://\S+|\S+\.(?:com|net|org)/\S*')


def load(path):
    return [json.loads(l) for l in open(path, encoding='utf-8') if l.strip()]


def has_words(en):
    return bool(re.search('[A-Za-z]{2}', NOT_WORDS.sub('', en)))


def build_rows():
    en = {(r['ns'], r['key']): r['text'] for r in load(os.path.join(ROOT, 'work', 'en.jsonl'))}
    groups = collections.OrderedDict()
    for r in load(os.path.join(ROOT, 'translation', 'upstream', 'ko-KR.jsonl')):
        k = (r['ns'], r['key'])
        if HANGUL.search(r['text']):
            g = ('review', en[k], r['text'])
        elif has_words(en[k]):
            g = ('new', en[k], '')
        else:
            g = ('skip', en[k], '')
        groups.setdefault(g, []).append(k)

    def sort_key(item):
        (kind, etext, _), keys = item
        named = sorted(k for k in keys if not GUID.match(k[1]))
        order = {'review': 0, 'new': 1, 'skip': 2}[kind]
        if named:
            return (order, 0, named[0][0], named[0][1])
        return (order, 1, etext.strip().lower(), '')

    rows = []
    for i, ((kind, etext, text), keys) in enumerate(sorted(groups.items(), key=sort_key), 1):
        named = sorted(k for k in keys if not GUID.match(k[1]))
        rows.append({'id': i, 'kind': kind, 'keys': [list(k) for k in sorted(keys)],
                     'hint': (named[0][0] + '/' + named[0][1]) if named else '', 'en': etext, 'ko': text})
    return rows


def main(argv):
    emit = argv[argv.index('--emit') + 1] if '--emit' in argv else 'all'
    target = int(argv[argv.index('--tokens') + 1]) if '--tokens' in argv else 42000
    out = os.path.join(ROOT, 'work', 'review', 'chunks')
    os.makedirs(out, exist_ok=True)
    rows = build_rows()
    with open(os.path.join(out, 'rows.jsonl'), 'w', encoding='utf-8', newline='\n') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    seen = collections.defaultdict(collections.Counter)
    if '--hints' in argv:
        en = {(r['ns'], r['key']): r['text'] for r in load(os.path.join(ROOT, 'work', 'en.jsonl'))}
        for r in load(argv[argv.index('--hints') + 1]):
            if HANGUL.search(r['text']):
                seen[en[(r['ns'], r['key'])].strip().lower()][r['text'].strip()] += 1

        ref_dir = os.path.join(ROOT, 'work', 'review', 'ref')
        os.makedirs(ref_dir, exist_ok=True)
        for name in os.listdir(ref_dir):
            os.remove(os.path.join(ref_dir, name))
        pairs = sorted({(en[(r['ns'], r['key'])], r['text']) for r in load(argv[argv.index('--hints') + 1])
                        if HANGUL.search(r['text'])}, key=lambda p: (p[0].strip().lower(), p[1]))
        for i in range(0, len(pairs), 2500):
            with open(os.path.join(ref_dir, 'ref_%02d.jsonl' % (i // 2500 + 1)), 'w', encoding='utf-8', newline='\n') as f:
                for e, k in pairs[i:i + 2500]:
                    f.write(json.dumps({'en': e, 'ko': k}, ensure_ascii=False) + '\n')

    index_path = os.path.join(out, 'index.tsv')
    index = {}
    if os.path.exists(index_path):
        for line in open(index_path, encoding='utf-8'):
            name, cnt, size = line.rstrip('\n').split('\t')
            index[name] = (int(cnt), int(size))

    def write_files(prefix, subset, cost, limit, max_rows):
        for name in [n for n in index if n.startswith(prefix + '_')]:
            os.remove(os.path.join(out, name))
            del index[name]
        files, cur, size = 0, [], 0

        def flush():
            nonlocal files, cur, size
            if not cur:
                return
            files += 1
            name = '%s_%03d.jsonl' % (prefix, files)
            with open(os.path.join(out, name), 'w', encoding='utf-8', newline='\n') as f:
                for r in cur:
                    o = {'id': r['id'], 'en': r['en']}
                    if prefix == 'chunk':
                        o['ko'] = r['ko']
                    if r['hint']:
                        o['key'] = r['hint']
                    if len(r['keys']) > 1:
                        o['n'] = len(r['keys'])
                    if prefix == 'new':
                        s = seen.get(r['en'].strip().lower())
                        if s:
                            o['seen'] = [t for t, _ in s.most_common(2)]
                    f.write(json.dumps(o, ensure_ascii=False) + '\n')
            index[name] = (len(cur), int(size))
            cur, size = [], 0

        for r in subset:
            t = cost(r)
            if cur and (size + t > limit or len(cur) >= max_rows):
                flush()
            cur.append(r)
            size += t
        flush()
        return files

    made = []
    if emit in ('review', 'all'):
        n = write_files('chunk', [r for r in rows if r['kind'] == 'review'],
                        lambda r: len(r['en']) / 3.6 + len(r['ko']) / 1.3 + 22, target, 10 ** 9)
        made.append('%d chunk files' % n)
    if emit in ('new', 'all'):
        n = write_files('new', [r for r in rows if r['kind'] == 'new'],
                        lambda r: len(r['en']) / 3.6 * 3 + 40, target * 0.45, 320)
        made.append('%d new files' % n)
    with open(index_path, 'w', encoding='utf-8', newline='\n') as f:
        for name in sorted(index):
            f.write('%s\t%d\t%d\n' % (name, index[name][0], index[name][1]))
    c = collections.Counter(r['kind'] for r in rows)
    k = collections.Counter()
    for r in rows:
        k[r['kind']] += len(r['keys'])
    print('work rows: review %d (%d table rows), new %d (%d), skip %d (%d); wrote %s'
          % (c['review'], k['review'], c['new'], k['new'], c['skip'], k['skip'], ', '.join(made)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
