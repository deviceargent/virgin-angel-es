import json

d = json.load(open('work/src/batch_01.json', encoding='utf-8'))
out = []
for r in d['records']:
    sp = r.get('embedded_speaker_es') or r.get('after_name_es') or ''
    out.append('%d|%s|%s|%s|%s' % (r['id'], r['kind'], r.get('closer', ''), sp, r['ja']))
open('work/src/_dbg01.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('ok', len(out))
