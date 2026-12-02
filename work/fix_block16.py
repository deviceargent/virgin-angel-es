import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
for p in ('work/es_block16.json', 'work/src/es_block16.tsv'):
    t = open(p, encoding='utf-8').read()
    n1 = t.count('。')
    n2 = t.count('la coño')
    t = t.replace('。', '.').replace('la coño', 'el coño')
    open(p, 'w', encoding='utf-8', newline='').write(t)
    print(p, 'periods', n1, 'gender', n2)
