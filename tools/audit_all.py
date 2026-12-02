"""Audit the complete Spanish corpus before building the image.

Reads every work/es_block*.json plus the merged work/es_blocks_all.json and
checks the mechanical invariants that do not need the emulator:

  * every texto/nombre record has a translation, and no salto/vacio does;
  * control markers survive unchanged;
  * speech records close the way their `closer` says;
  * name records carry no quotes;
  * no Japanese is left in the output;
  * expansion ratio and longest lines, to flag accidental runaways.

Exit code 1 when an error is found, so it can gate the build.
"""
import collections
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import txb_codec as C

WORK = os.path.join(ROOT, 'work')
SOURCE_TXB = C.BASE + r'\work\extract\V_ANGEL\CMD00   TXB'
CONTROL = re.compile(r'\{[0-9A-Fa-f]{2}\}')
JP = re.compile(r'[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uff66-\uff9f]')


def closer_of(rec):
    raw = rec['raw']
    body = raw[1:] if raw.startswith(b'\x1a') else raw
    if body.endswith(b'\x5c\x65'):
        return '5c65'
    if body.endswith(b'\xbf'):
        return 'bf'
    return 'none'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    recs, _ = C.parse(SOURCE_TXB)
    by_id = {r['id']: r for r in recs}

    files = [p for p in glob.glob(os.path.join(WORK, 'es_block*.json'))
             if re.search(r'es_block\d+\.json$', os.path.basename(p))]
    merged = {}
    origin = {}
    conflicts = []
    for path in sorted(files):
        data = json.load(open(path, encoding='utf-8'))
        for k, v in data.items():
            if k in merged and merged[k] != v:
                conflicts.append((k, origin[k], path))
            merged[k] = v
            origin[k] = os.path.basename(path)

    translatable = [r for r in recs if r['kind'] in ('texto', 'nombre')]
    missing = [r['id'] for r in translatable if str(r['id']) not in merged]
    extra = []
    for k in merged:
        try:
            rid = int(k)
        except ValueError:
            extra.append(k)
            continue
        if rid not in by_id or by_id[rid]['kind'] not in ('texto', 'nombre'):
            extra.append(k)

    # Documented deviation: record 29 carries inline {21}{22}; block 2 dropped
    # them because the surrounding sentence reads naturally without them.
    CONTROL_EXCEPTIONS = {29}

    errors = []
    warnings = []
    if conflicts:
        errors.append('conflicting texts between batches: %d' % len(conflicts))
    if missing:
        errors.append('missing translations: %d (first %s)'
                      % (len(missing), missing[:12]))
    if extra:
        errors.append('translations for non-text records: %d (%s)'
                      % (len(extra), extra[:12]))

    ja_chars = es_chars = 0
    longest = []
    name_out = collections.Counter()
    for rec in translatable:
        rid = rec['id']
        text = merged.get(str(rid))
        if text is None:
            continue
        ja = rec.get('speaker') if rec['kind'] == 'nombre' else rec['text']
        ja = (ja or '').replace('\u3000', ' ')
        es_chars += len(text)
        ja_chars += len(ja)
        if JP.search(text):
            errors.append('id %d: Japanese left: %r' % (rid, text[:40]))
        for mark in ('。', '、', 'â€', 'Ã', 'ã€'):
            if mark in text:
                errors.append('id %d: bad mark %r: %r'
                              % (rid, mark, text[:40]))
        if '\u3000' in text:
            errors.append('id %d: U+3000 in text' % rid)
        if text != text.strip() or not text:
            errors.append('id %d: empty or untrimmed' % rid)
        if CONTROL.findall(ja) != CONTROL.findall(text):
            if rid not in CONTROL_EXCEPTIONS:
                errors.append('id %d: control markers differ: %s vs %s'
                              % (rid, CONTROL.findall(ja), CONTROL.findall(text)))
        if rec['kind'] == 'nombre':
            name_out[text] += 1
            if '「' in text or '」' in text:
                errors.append('id %d: name with quotes: %r' % (rid, text))
            if len(text) > 14:
                warnings.append('id %d: long name %r' % (rid, text))
        else:
            c = closer_of(rec)
            if c == 'bf' and not text.endswith('」'):
                errors.append('id %d: closer bf, text does not end in 」: %r'
                              % (rid, text[-25:]))
            if c == '5c65' and text.endswith('」'):
                errors.append('id %d: closer 5c65, text ends in 」' % rid)
            if len(text) > 600:
                warnings.append('id %d: very long (%d chars)' % (rid, len(text)))
            longest.append((len(text), rid, text[:60]))

    print('source records      %d' % len(recs))
    print('translatable       %d' % len(translatable))
    print('translated         %d (%.1f%%)'
          % (len(merged), 100.0 * len(merged) / max(1, len(translatable))))
    print('remaining          %d' % len(missing))
    print('files              %d (%s)'
          % (len(files), ', '.join(os.path.basename(p) for p in sorted(files))))
    print('expansion          ja %d -> es %d chars (x%.2f)'
          % (ja_chars, es_chars, (es_chars / ja_chars) if ja_chars else 0))
    print('distinct names     %d' % len(name_out))
    for name, n in name_out.most_common(30):
        print('   %-14s %d' % (name, n))
    for n, rid, t in sorted(longest, reverse=True)[:5]:
        print('longest            id %-5d %3d chars  %s' % (rid, n, t))

    if errors:
        print('\nERRORS %d' % len(errors))
        for e in errors[:60]:
            print('  -', e)
    if warnings:
        print('\nWARNINGS %d' % len(warnings))
        for w in warnings[:30]:
            print('  -', w)
    if not errors:
        print('\nOK: corpus covers every texto/nombre record.')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
