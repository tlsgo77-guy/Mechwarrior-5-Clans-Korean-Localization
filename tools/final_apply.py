"""Turns the last reading of the whole table (review/final/fc_*.jsonl) into table corrections.

  python tools/final_apply.py [--write]

A third set of readers read every row that has Korean (see review/FINAL.md) and wrote one line per
row they found a problem in:
  {"id": n, "verdict": "replace", "sev": "major"|"minor", "ko": <whole new text>, "why": ...}
  {"id": n, "verdict": "unsure", "sev": ..., "why": ...}

Reads
  review/final/fc_*.jsonl         the findings (summary lines are skipped)
  review/final/decisions.jsonl    what was decided by hand after reading them:
      {"id": n, "action": "skip", "why": ...}             the finding is not applied
      {"id": n, "ko": ..., "why": ...}                    apply this text for the row (also for a row without a finding)
      {"id": n, "sub": [[a, b], ...], "why": ...}         apply the reader's text after replacing a by b
      {"ns": ..., "key": ..., "ko": ..., "why": ...}      one table row
  review/rows_index.jsonl         work row id -> table keys
  work/en.jsonl                   English reference table
  the table as tools/build.py composes it without review3.jsonl, terms.jsonl and tidy.jsonl

Writes (with --write)
  translation/fixes/review3.jsonl     applied after review2.jsonl and before terms.jsonl (file name order)
  review/final/not_applied.jsonl      findings that were not applied, with the reason

An "unsure" line without a decision changes nothing and is listed in not_applied.jsonl.
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402
from review_apply import ROOT, check, fit_to_source, load   # noqa: E402

OUT = 'review3.jsonl'


def main(argv):
    en = {(r['ns'], r['key']): r for r in load(os.path.join(ROOT, 'work', 'en.jsonl'))}
    index = {r['id']: [tuple(k) for k in r['keys']] for r in load(os.path.join(ROOT, 'review', 'rows_index.jsonl'))}
    rows, errors = build.compose(log=lambda s: None, skip=(OUT, 'terms.jsonl', 'tidy.jsonl'))
    if errors:
        for e in errors[:20]:
            print('ERROR ' + e)
        return 1
    current = {(r['ns'], r['key']): r['text'] for r in rows}
    decisions, extra = {}, []
    for o in load(os.path.join(ROOT, 'review', 'final', 'decisions.jsonl')):
        if 'id' in o:
            if o['id'] in decisions:
                raise SystemExit('decisions.jsonl: id %d twice' % o['id'])
            decisions[o['id']] = o
        else:
            extra.append(o)

    out, problems, left = {}, [], []
    count = dict(replace=0, unsure=0, skipped=0, same=0, extra=0, by_hand=0, major=0, minor=0, lines=0)

    def add(k, ko, why, rid, sev, by_hand):
        if k not in en:
            problems.append('%s: key %s/%s is not in the table' % (rid, k[0], k[1]))
            return ''
        old = current[k]
        ko = fit_to_source(en[k]['text'], ko)
        if ko == old:
            count['same'] += 1
            return ''
        reason = check(en[k]['text'], old, ko, by_hand=by_hand)
        if reason:
            if by_hand:
                problems.append('%s: %s' % (rid, reason))
            return reason
        out[k] = {'ns': k[0], 'key': k[1], 'en_hash': en[k]['hash'], 'ko': ko, 'old': old,
                  'type': 'final', 'sev': sev, 'why': why, 'chunk': 'final', 'id': rid}
        return ''

    seen = set()
    for path in sorted(glob.glob(os.path.join(ROOT, 'review', 'final', 'fc_*.jsonl'))):
        for o in load(path):
            if 'verdict' not in o:
                continue                     # the summary line of the file
            rid, verdict, sev = o['id'], o['verdict'], o.get('sev', 'minor')
            count['lines'] += 1
            count[sev if sev in ('major', 'minor') else 'minor'] += 1
            if rid in seen:
                problems.append('%s: two findings for one row (%s)' % (rid, os.path.basename(path)))
                continue
            seen.add(rid)
            if rid not in index:
                problems.append('%s: unknown work row id (%s)' % (rid, os.path.basename(path)))
                continue
            d = decisions.get(rid)
            if d and d.get('action') == 'skip':
                count['skipped'] += 1
                left.append({'id': rid, 'sev': sev, 'verdict': verdict, 'reason': 'skipped by hand: ' + d.get('why', ''),
                             'why': o.get('why', ''), 'ko': o.get('ko')})
                continue
            if d and 'ko' in d:
                count['by_hand'] += 1
                for k in index[rid]:
                    add(k, d['ko'], (o.get('why', '') + ' / by hand: ' + d.get('why', '')).strip(' /'), rid, sev, True)
                continue
            if verdict == 'unsure':
                count['unsure'] += 1
                left.append({'id': rid, 'sev': sev, 'verdict': verdict, 'reason': 'unsure, no decision', 'why': o.get('why', '')})
                continue
            ko = o.get('ko')
            if verdict != 'replace' or not isinstance(ko, str):
                problems.append('%s: verdict %r without a text' % (rid, verdict))
                continue
            for a, b in (d or {}).get('sub', []):
                if a not in ko:
                    problems.append('%s: %r is not in the text' % (rid, a))
                ko = ko.replace(a, b)
            count['replace'] += 1
            reasons = {add(k, ko, o.get('why', ''), rid, sev, bool(d)) for k in index[rid]} - {''}
            if reasons:
                left.append({'id': rid, 'sev': sev, 'verdict': verdict, 'reason': '; '.join(sorted(reasons)),
                             'why': o.get('why', ''), 'ko': ko})
    for rid, d in decisions.items():
        if rid not in seen and 'ko' in d:
            count['by_hand'] += 1
            for k in index[rid]:
                add(k, d['ko'], 'by hand: ' + d.get('why', ''), rid, 'minor', True)
    for o in extra:
        count['extra'] += 1
        add((o['ns'], o['key']), o['ko'], o.get('why', ''), 0, 'minor', True)

    print('last reading: %d findings (major %d, minor %d): replace %d, unsure without a decision %d, '
          'text set by hand %d, skipped by hand %d, extra rows %d'
          % (count['lines'], count['major'], count['minor'], count['replace'], count['unsure'],
             count['by_hand'], count['skipped'], count['extra']))
    print('table rows written: %d (already equal to the current text: %d), findings not applied: %d'
          % (len(out), count['same'], len(left)))
    if problems:
        print('PROBLEMS (%d), nothing was written:' % len(problems))
        for p in problems:
            print('  ' + p)
        return 1
    if '--write' in argv:
        with open(os.path.join(ROOT, 'translation', 'fixes', OUT), 'w', encoding='utf-8', newline='\n') as f:
            for k in sorted(out):
                f.write(json.dumps(out[k], ensure_ascii=False) + '\n')
        with open(os.path.join(ROOT, 'review', 'final', 'not_applied.jsonl'), 'w', encoding='utf-8', newline='\n') as f:
            for o in left:
                f.write(json.dumps(o, ensure_ascii=False) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
