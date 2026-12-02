"""List characters in the Spanish corpus that the TXB encoder cannot store.

Run before every build.  Prints one line per offending codepoint with the ids
that use it, so the text can be fixed at the source (a character that CP932
does not carry, such as U+00BA `º`, would abort the importer).
"""
import collections
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import txb_codec as C

WORK = os.path.join(ROOT, 'work')
ALL_JSON = os.path.join(WORK, 'es_blocks_all.json')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    chars, _ = C.load_table()
    data = json.load(open(ALL_JSON, encoding='utf-8'))
    bad = collections.defaultdict(list)
    for rid, text in data.items():
        for ch in text:
            try:
                C.encode_text(ch, chars)
            except Exception:
                bad[ch].append(int(rid))
    if not bad:
        print('OK: %d strings, every character encodable' % len(data))
        return
    print('UNENCODABLE characters: %d' % len(bad))
    for ch, ids in sorted(bad.items(), key=lambda kv: -len(kv[1])):
        print('  U+%04X %r  in %d id(s): %s%s'
              % (ord(ch), ch, len(ids), ids[:20],
                 '...' if len(ids) > 20 else ''))
    sys.exit(1)


if __name__ == '__main__':
    main()
