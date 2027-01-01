"""Writes the upstream Korean table as text, from the two .locres files of the upstream repository.

  python tools/import_upstream.py <ko-KR Game.locres> <ko-KP Game.locres>

Output: translation/upstream/ko-KR.jsonl, one row per line, in the order of the file:
  {"ns": namespace, "key": key, "hash": source hash, "no": row number of the translation sheet, "text": Korean}

"no" comes from the debug table (ko-KP), whose rows are the same text with "[no]" in front.
Run this only on the upstream files (git show <upstream commit>:src/Localization/...), not on files
that tools/build.py wrote.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import locres  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    _, kr = locres.read(argv[1])
    _, kp = locres.read(argv[2])
    if len(kr) != len(kp):
        raise SystemExit('the two tables differ in length')
    out = os.path.join(ROOT, 'translation', 'upstream', 'ko-KR.jsonl')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        for (ns, key, h, text), (ns2, key2, h2, text2) in zip(kr, kp):
            m = re.match(r'\[(\d+)\]', text2)
            if (ns, key, h) != (ns2, key2, h2) or not m or text2[m.end():] != text:
                raise SystemExit('debug table differs at %s/%s' % (ns, key))
            f.write(json.dumps({'ns': ns, 'key': key, 'hash': h, 'no': int(m.group(1)), 'text': text},
                               ensure_ascii=False) + '\n')
    print('%d rows -> %s' % (len(kr), out))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
