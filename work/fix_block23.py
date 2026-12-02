import sys

sys.stdout.reconfigure(encoding='utf-8')
pairs = [
    ('¡Te siente bien, ¿no? ¡Dímelo claro!', '¿Te gusta, verdad? ¡Dímelo claro!'),
    ('***Ending No. 1***', '***Final Núm. 1***'),
    ('***Ending No. 2***', '***Final Núm. 2***'),
    ('***Ending No. 3***', '***Final Núm. 3***'),
    ('***Ending No. 4***', '***Final Núm. 4***'),
]
for p in ('work/es_block23.json', 'work/src/es_block23.tsv'):
    t = open(p, encoding='utf-8').read()
    for old, new in pairs:
        if old in t:
            t = t.replace(old, new)
    open(p, 'w', encoding='utf-8', newline='').write(t)
    print('updated', p)
