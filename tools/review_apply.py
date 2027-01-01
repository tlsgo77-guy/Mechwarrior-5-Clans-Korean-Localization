"""Turns the reviewers' findings and the new translations (review/findings/*.jsonl) into table rows.

  python tools/review_apply.py [--write]

Reads
  work/review/chunks/rows.jsonl      the work rows (id, kind, table keys, English, Korean)
  work/review/chunks/index.tsv       which package files exist
  translation/upstream/ko-KR.jsonl   upstream table (for the source hashes)
  review/findings/chunk_NNN.jsonl    findings of a reviewer: {"id", "sev", "type", "why", "fix"}
  review/findings/new_NNN.jsonl      rows that had no Korean: {"id", "ko": text} or {"id", "keep": true[, "why"]}
  review/overrides.jsonl             decisions made by hand after reading a finding:
                                     {"id": n, "action": "drop", "why": ...}  do not apply
                                     {"id": n, "action": "use", "ko": ..., "why": ...}  apply this text instead
                                     {"id": n, "action": "accept", "sub": [[a, b], ...], "why": ...}  apply the
                                     text although it was held back, after replacing a by b in it

Writes (only with --write; without it only the summary is printed)
  translation/fixes/review.jsonl     corrections of existing Korean that passed the checks
  translation/new.jsonl              Korean for rows that had none
  review/not_applied.jsonl           findings and new translations that were not applied, with the reason
  review/summary.tsv                 counts per package
  review/rows_index.jsonl            work row id -> table keys (no game text)

A text is applied only when it keeps the placeholders and tags of the English text, is a whole
string and is not marked uncertain.
"""
import collections
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLACEHOLDER = re.compile(r'\{[^{}\r\n]*\}')
TAG = re.compile(r'</?[A-Za-z][A-Za-z0-9_.]*>|</>')
HANGUL = re.compile('[\uac00-\ud7a3]')
TYPES = {'meaning', 'omission', 'addition', 'placeholder', 'untranslated', 'term', 'typo', 'style'}
UNSURE = re.compile(r'불확실')


def read_jsonl(path):
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, encoding='utf-8-sig') as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if line:
                rows.append((n, line))
    return rows


def load(path):
    return [json.loads(line) for _, line in read_jsonl(path)]


def marks(text):
    return sorted(PLACEHOLDER.findall(text)), sorted(TAG.findall(text))


def edge_space(text):
    lead = text[:len(text) - len(text.lstrip())]
    trail = text[len(text.rstrip()):]
    return lead, trail


def fit_to_source(en, fix):
    """Line ends and outer white space as the English text has them."""
    if '\r\n' in en and '\n' not in en.replace('\r\n', ''):
        fix = fix.replace('\r\n', '\n').replace('\n', '\r\n')
    elif '\r' not in en:
        fix = fix.replace('\r\n', '\n')
    lead, trail = edge_space(en)
    if edge_space(fix) != (lead, trail):
        fix = lead + fix.strip() + trail
    return fix


def check(en, old, fix, by_hand=False):
    """Returns the reason a text cannot be used, or ''.
    by_hand: a person read the row; only the checks that protect the display remain."""
    if not isinstance(fix, str) or not fix.strip():
        return 'no replacement text'
    if '(불확실)' in fix:
        return 'replacement text carries the uncertain mark'
    if fix == old:
        return 'replacement equals the current text'
    ep, et = marks(en)
    fp, ft = marks(fix)
    if ep != fp:
        return 'placeholders differ from the English: %s / %s' % (ep, fp)
    if et != ft:
        return 'tags differ from the English: %s / %s' % (et, ft)
    if '\ufffd' in fix or '\0' in fix:
        return 'bad character'
    if by_hand:
        return ''
    if HANGUL.search(old) and not HANGUL.search(fix) and re.search('[A-Za-z]{3}', fix):
        return 'replacement has no Hangul'
    if len(old) >= 40 and len(fix) < 0.45 * len(old) and len(fix) < 0.45 * len(en):
        return 'replacement much shorter than the row (a fragment?)'
    if not old and len(en) >= 60 and len(fix) < 0.2 * len(en):
        return 'translation much shorter than the English (a fragment?)'
    if fix.count('\n') != en.count('\n') and fix.count('\n') != old.count('\n'):
        return 'line breaks differ from the English and from the current text'
    return ''


def main(argv):
    write = '--write' in argv
    chunks_dir = os.path.join(ROOT, 'work', 'review', 'chunks')
    rows = {r['id']: r for r in load(os.path.join(chunks_dir, 'rows.jsonl'))}
    up = {(r['ns'], r['key']): r for r in load(os.path.join(ROOT, 'translation', 'upstream', 'ko-KR.jsonl'))}
    overrides = {o['id']: o for o in load(os.path.join(ROOT, 'review', 'overrides.jsonl'))}

    chunk_ids = {}
    with open(os.path.join(chunks_dir, 'index.tsv'), encoding='utf-8') as f:
        for line in f:
            name = line.split('\t')[0]
            if name.endswith('.jsonl'):
                chunk_ids[name[:-6]] = [json.loads(l)['id'] for l in open(os.path.join(chunks_dir, name), encoding='utf-8') if l.strip()]

    fixes, new, not_applied, summary = [], [], [], []
    missing_files, bad_lines = [], []
    total = collections.Counter()
    for chunk in sorted(chunk_ids):
        ids = set(chunk_ids[chunk])
        is_new = chunk.startswith('new_')
        path = os.path.join(ROOT, 'review', 'findings', chunk + '.jsonl')
        c = collections.Counter(rows=len(ids))
        if not os.path.exists(path):
            missing_files.append(chunk)
            summary.append((chunk, c))
            total.update(c)
            continue
        seen = {}
        for n, line in read_jsonl(path):
            try:
                o = json.loads(line)
                if not isinstance(o, dict) or o.get('id') not in ids:
                    raise ValueError('id not in this package')
            except ValueError as e:
                bad_lines.append('%s line %d: %s' % (chunk, n, e))
                c['bad'] += 1
                continue
            seen[o['id']] = o      # a later line for the same row wins
        if is_new:
            c['no_answer'] = len(ids - set(seen))
        for rid in sorted(seen):
            o, row = seen[rid], rows[rid]
            over = overrides.get(rid)
            if is_new and o.get('keep') and not (over and over['action'] == 'use'):
                c['kept'] += 1
                continue
            c['findings'] += 1
            sev = o.get('sev') if o.get('sev') in ('major', 'minor') else 'minor'
            typ = 'new' if is_new else (o.get('type') if o.get('type') in TYPES else 'other')
            if not is_new:
                c[sev] += 1
            why = str(o.get('why', ''))
            fix = o.get('ko') if is_new else o.get('fix')
            reason = ''
            if over and over['action'] == 'drop':
                reason = 'dropped by hand: ' + over.get('why', '')
            elif over and over['action'] in ('use', 'accept'):
                if over['action'] == 'use':
                    fix = over['ko']
                for a, b in over.get('sub', []):
                    if a not in fix:
                        raise SystemExit('override %d: %r is not in the text' % (rid, a))
                    fix = fix.replace(a, b)
                why = why + ' / by hand: ' + over.get('why', over['action'])
                reason = check(row['en'], row['ko'], fit_to_source(row['en'], fix), by_hand=True)
            elif UNSURE.search(why):
                reason = 'marked uncertain'
            else:
                reason = check(row['en'], row['ko'], fit_to_source(row['en'], fix) if isinstance(fix, str) else fix)
                if not reason and is_new and not HANGUL.search(fix):
                    reason = 'new text has no Hangul (answer "keep" was expected)'
            if reason:
                c['not_applied'] += 1
                not_applied.append({'chunk': chunk, 'id': rid, 'keys': row['keys'], 'sev': sev, 'type': typ,
                                    'reason': reason, 'why': why, 'old': row['ko'], 'fix': fix})
                continue
            c['applied'] += 1
            fix = fit_to_source(row['en'], fix)
            for ns, key in row['keys']:
                u = up[(ns, key)]
                e = {'ns': ns, 'key': key, 'en_hash': u['hash'], 'ko': fix}
                if not is_new:              # a new row had no Korean: its old text is the English, not repeated here
                    e.update(old=u['text'], sev=sev, type=typ)
                if why:
                    e['why'] = why
                e.update(chunk=chunk, id=rid)
                (new if is_new else fixes).append(e)
        summary.append((chunk, c))
        total.update(c)

    print('packages: %d, findings files missing: %d %s' % (len(chunk_ids), len(missing_files), ' '.join(missing_files)))
    print('work rows: %d' % total['rows'])
    print('review findings: %d (major %d, minor %d)' % (total['major'] + total['minor'], total['major'], total['minor']))
    print('  corrections applied -> %d table rows' % len(fixes))
    print('new rows: translated -> %d table rows, kept as they are %d work rows, without an answer %d'
          % (len(new), total['kept'], total['no_answer']))
    print('not applied: %d' % total['not_applied'])
    for reason, n in collections.Counter(re.sub(r':.*', '', x['reason']) for x in not_applied).most_common():
        print('    %5d  %s' % (n, reason))
    print('unreadable lines: %d' % len(bad_lines))
    for b in bad_lines[:20]:
        print('  ' + b)
    if not write:
        return 0

    def dump(path, items):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            for o in items:
                f.write(json.dumps(o, ensure_ascii=False) + '\n')

    fixes.sort(key=lambda o: (o['ns'], o['key']))
    new.sort(key=lambda o: (o['ns'], o['key']))
    dump(os.path.join(ROOT, 'translation', 'fixes', 'review.jsonl'), fixes)
    dump(os.path.join(ROOT, 'translation', 'new.jsonl'), new)
    dump(os.path.join(ROOT, 'review', 'not_applied.jsonl'), not_applied)
    dump(os.path.join(ROOT, 'review', 'rows_index.jsonl'),
         [{'id': i, 'kind': rows[i]['kind'], 'keys': rows[i]['keys']} for i in sorted(rows)])
    cols = ['rows', 'findings', 'major', 'minor', 'applied', 'not_applied', 'kept', 'no_answer', 'bad']
    with open(os.path.join(ROOT, 'review', 'summary.tsv'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('package\t' + '\t'.join(cols) + '\n')
        for chunk, c in summary:
            f.write(chunk + '\t' + '\t'.join(str(c[x]) for x in cols) + '\n')
        f.write('total\t' + '\t'.join(str(total[x]) for x in cols) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
