import sys

sys.stdout.reconfigure(encoding='utf-8')
old = 'un body drug y asesinada'
new = 'una biodroga y asesinada'
for p in ('work/es_block10.json', 'work/src/es_block10.tsv'):
    t = open(p, encoding='utf-8').read()
    assert old in t, p
    open(p, 'w', encoding='utf-8', newline='').write(t.replace(old, new))
    print('fixed', p)
