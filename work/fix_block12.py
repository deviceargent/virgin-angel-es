import sys

sys.stdout.reconfigure(encoding='utf-8')
old = 'YUKI「¡Ah! ¡No! ¡No puede! ¡Es demasiado vergüenza……… mff」'
new = 'YUKI「¡Ah! ¡No! ¡No puedes! ¡Qué vergüenza……… mff!」'
for p in ('work/es_block12.json', 'work/src/es_block12.tsv'):
    t = open(p, encoding='utf-8').read()
    assert old in t, p
    open(p, 'w', encoding='utf-8', newline='').write(t.replace(old, new))
    print('fixed', p)
