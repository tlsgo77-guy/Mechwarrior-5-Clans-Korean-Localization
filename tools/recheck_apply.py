"""Turns the second reading (review/recheck/rc_*.jsonl) into table corrections.

  python tools/recheck_apply.py [--write]

A second set of readers read every row the first pass changed (see review/RECHECK.md) and wrote
one line per row they did not agree with:
  {"id": n, "verdict": "replace", "ko": <whole new text>, "why": ...}   use this text instead
  {"id": n, "verdict": "revert", "why": ...}                            the text before the correction was right
  {"id": n, "verdict": "unsure", "why": ...}                            a decision is needed

Reads
  review/recheck/rc_*.jsonl        the findings (summary lines are skipped)
  review/recheck/decisions.jsonl   what was decided by hand after reading them:
      {"id": n, "action": "skip", "why": ...}             the finding is not applied
      {"id": n, "ko": ..., "why": ...}                    apply this text for the row
      {"id": n, "sub": [[a, b], ...], "why": ...}         apply the reader's text after replacing a by b
      {"ns": ..., "key": ..., "ko": ..., "why": ...}      a table row that has no finding of its own
  review/rows_index.jsonl          work row id -> table keys
  review/overrides.jsonl           a "revert" must be a "drop" line there (review_apply.py then leaves the row alone)
  work/en.jsonl                    English reference table
  translation/upstream/ko-KR.jsonl, translation/new.jsonl, translation/fixes/review.jsonl   the text before this step

Writes (with --write)
  translation/fixes/review2.jsonl  applied after review.jsonl and before terms.jsonl (file name order)

Every "revert" and "unsure" line needs a decision; the tool stops when one has none.
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from review_apply import ROOT, check, fit_to_source, load   # noqa: E402


def main(argv):
    en = {(r['ns'], r['key']): r for r in load(os.path.join(ROOT, 'work', 'en.jsonl'))}
    index = {r['id']: [tuple(k) for k in r['keys']] for r in load(os.path.join(ROOT, 'review', 'rows_index.jsonl'))}
    current = {(r['ns'], r['key']): r['text'] for r in load(os.path.join(ROOT, 'translation', 'upstream', 'ko-KR.jsonl'))}
    for name in ('new.jsonl', 'fixes/review.jsonl'):
        for o in load(os.path.join(ROOT, 'translation', name)):
            current[(o['ns'], o['key'])] = o['ko']
    dropped = {o['id'] for o in load(os.path.join(ROOT, 'review', 'overrides.jsonl')) if o['action'] == 'drop'}
    decisions, extra = {}, []
    for o in load(os.path.join(ROOT, 'review', 'recheck', 'decisions.jsonl')):
        if 'id' in o:
            decisions[o['id']] = o
        else:
            extra.append(o)

    out, problems = {}, []
    count = dict(replace=0, revert=0, skipped=0, same=0, extra=0, by_hand=0)

    def add(k, ko, why, rid):
        if k not in en:
            problems.append('%s: key %s/%s is not in the table' % (rid, k[0], k[1]))
            return
        old = current.get(k, '')
        ko = fit_to_source(en[k]['text'], ko)
        if ko == old:
            count['same'] += 1
            return
        reason = check(en[k]['text'], old, ko, by_hand=True)
        if reason:
            problems.append('%s: %s' % (rid, reason))
            return
        out[k] = {'ns': k[0], 'key': k[1], 'en_hash': en[k]['hash'], 'ko': ko, 'old': old,
                  'type': 'recheck', 'why': why, 'chunk': 'recheck', 'id': rid}

    seen = set()
    for path in sorted(glob.glob(os.path.join(ROOT, 'review', 'recheck', 'rc_*.jsonl'))):
        for o in load(path):
            if 'verdict' not in o:
                continue                     # the summary line of the file
            rid, verdict = o['id'], o['verdict']
            d = decisions.get(rid)
            seen.add(rid)
            if rid not in index:
                problems.append('%s: unknown work row id (%s)' % (rid, os.path.basename(path)))
                continue
            if d and d.get('action') == 'skip':
                count['skipped'] += 1
                continue
            if d and 'ko' in d:
                count['by_hand'] += 1
                for k in index[rid]:
                    add(k, d['ko'], (o.get('why', '') + ' / by hand: ' + d.get('why', '')).strip(' /'), rid)
                continue
            if verdict == 'unsure':
                problems.append('%s: unsure, needs a line in decisions.jsonl' % rid)
                continue
            if verdict == 'revert':
                if rid not in dropped:
                    problems.append('%s: revert, needs a drop line in review/overrides.jsonl or a decision' % rid)
                count['revert'] += 1
                continue
            ko = o.get('ko')
            if not isinstance(ko, str):
                problems.append('%s: replace without a text' % rid)
                continue
            for a, b in (d or {}).get('sub', []):
                if a not in ko:
                    problems.append('%s: %r is not in the text' % (rid, a))
                ko = ko.replace(a, b)
            count['replace'] += 1
            for k in index[rid]:
                add(k, ko, o.get('why', ''), rid)
    for rid, d in decisions.items():
        if rid not in seen and 'ko' in d:
            count['by_hand'] += 1
            for k in index[rid]:
                add(k, d['ko'], 'by hand: ' + d.get('why', ''), rid)
    for o in extra:
        count['extra'] += 1
        add((o['ns'], o['key']), o['ko'], o.get('why', ''), 0)

    print('second reading: replace %d, revert %d (dropped in overrides.jsonl), text set by hand %d, skipped by hand %d, extra rows %d'
          % (count['replace'], count['revert'], count['by_hand'], count['skipped'], count['extra']))
    print('table rows written: %d (already equal to the current text: %d)' % (len(out), count['same']))
    if problems:
        print('PROBLEMS (%d), nothing was written:' % len(problems))
        for p in problems:
            print('  ' + p)
        return 1
    if '--write' in argv:
        path = os.path.join(ROOT, 'translation', 'fixes', 'review2.jsonl')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            for k in sorted(out):
                f.write(json.dumps(out[k], ensure_ascii=False) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
