import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
repl = [
    ('work/es_block14.json', 'work/src/es_block14.tsv',
     '“Historial de ajuste del fármaco corporal: KUSANAGI Ken”',
     '“Historial de ajuste de la biodroga: KUSANAGI Ken”'),
    ('work/es_block5.json', 'work/src/es_block5.tsv',
     'Con semejante pandilla, y aun así plantamos cara al crimen organizado',
     'Con semejante pandilla, y aun así plantamos cara al terrorismo y a la biodroga'),
]
for jp, tp, old, new in repl:
    for p in (jp, tp):
        t = open(p, encoding='utf-8').read()
        if old not in t:
            print('NOT FOUND', p)
            continue
        open(p, 'w', encoding='utf-8', newline='').write(t.replace(old, new))
        print('fixed', p)
