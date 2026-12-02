import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
es = json.load(open('work/es_blocks_all.json', encoding='utf-8'))
issues = []
for k, t in es.items():
    rid = int(k)
    if t.count('“') != t.count('”'):
        issues.append(('quote', rid, t))
    if t.count('「') != t.count('」'):
        issues.append(('corner', rid, t))
    if '¿' in t and '?' not in t:
        issues.append(('open-question', rid, t))
    if '¡' in t and '!' not in t:
        issues.append(('open-exclaim', rid, t))
    if '?' in t and '¿' not in t:
        issues.append(('close-question', rid, t))
    if '!' in t and '¡' not in t:
        issues.append(('close-exclaim', rid, t))
    if '..' in t.replace('...', ''):
        issues.append(('dot-pair', rid, t))
    if ',,' in t or '  ' in t.replace('   ', ' '):
        pass
print('balance issues', len(issues))
for kind, rid, t in issues[:60]:
    print('%-15s id %-5d %s' % (kind, rid, t[:90]))
