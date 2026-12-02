"""Fill the translator workbook's `espanol` column for block 1.

Copies output/CMD00_TXB.xlsx to output/test/CMD00_TXB_block1.xlsx and writes
the Spanish strings from work/es_block1.json into the matching rows.  This is
the round trip the translator will use: Excel column in, image out.
"""
import json
import os
import shutil
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'output', 'CMD00_TXB.xlsx')
DST = os.path.join(ROOT, 'output', 'test', 'CMD00_TXB_block1.xlsx')
ES = os.path.join(HERE, 'es_block1.json')

from openpyxl import load_workbook

es = {int(k): v for k, v in json.load(open(ES, encoding='utf-8')).items()}
wb = load_workbook(SRC)
ws = wb['textos']
header = [c.value for c in ws[1]]
i_id = header.index('id') + 1
i_es = header.index('espanol') + 1

filled = 0
for row in range(2, ws.max_row + 1):
    rid = ws.cell(row=row, column=i_id).value
    if rid in es:
        ws.cell(row=row, column=i_es).value = es[rid]
        filled += 1

if filled != len(es):
    raise SystemExit('filled %d rows but JSON has %d keys' % (filled, len(es)))
wb.save(DST)
print('wrote %s (%d rows filled)' % (DST, filled))
