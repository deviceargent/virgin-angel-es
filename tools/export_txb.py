"""Export CMD00.TXB to Excel (+ plain text + position map) for translation.

Outputs:
  output/CMD00_TXB.xlsx   sheet "textos"   : one row per record
                          sheet "resumen"  : counts, budget rules
  output/script_ja.txt    readable Japanese script
  work/txb_map.json       id -> byte offset / length / kind (importer input)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import txb_codec as C

BASE = C.BASE
TXB = BASE + r"\work\extract\V_ANGEL\CMD00   TXB"
OUT = BASE + r"\output"
WORK = BASE + r"\work"

sys.stdout.reconfigure(encoding='utf-8')
os.makedirs(OUT, exist_ok=True)

recs, meta = C.parse(TXB)
chars, _ = C.load_table()

# ---- report on bytes we could not classify --------------------------------
unknown = [r for r in recs if r['unknown']]
print('records with unclassified bytes:', len(unknown))
for r in unknown[:6]:
    print('  id=%d %s raw=%s text=%s' % (r['id'], r['unknown'],
                                         r['raw'][:40].hex(' '), r['text'][:60]))

# ---- plain text -----------------------------------------------------------
with open(OUT + r"\script_ja.txt", 'w', encoding='utf-8') as fh:
    for r in recs:
        if r['kind'] == 'salto':
            fh.write('\n---- pagina ----\n')
        elif r['kind'] == 'nombre':
            fh.write('\n[%s]\n' % r['speaker'])
        elif r['kind'] == 'vacio':
            continue
        else:
            fh.write('%s\n' % r['text'])
print('wrote output/script_ja.txt')

# ---- position map ---------------------------------------------------------
with open(WORK + r"\txb_map.json", 'w', encoding='utf-8') as fh:
    json.dump(dict(source=TXB, magic=meta['magic'], xor=0xFF,
                   table_offset=C.TABLE_OFF, records=[
                       dict(id=r['id'], offset=r['offset'], length=r['length'],
                            kind=r['kind']) for r in recs]),
              fh, ensure_ascii=False, indent=1)
print('wrote work/txb_map.json')

# ---- Excel ----------------------------------------------------------------
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

CELLS_PER_LINE = 34           # measured in-game (evidence/PAGE-MODEL.md)
PAGE_LINES = 4                # measured in-game
MIN_FIRST_LINE = 6            # importer never merges less than this with a name

wb = Workbook()
ws = wb.active
ws.title = 'textos'

headers = ['id', 'offset', 'bytes', 'chars', 'max_es_chars', 'max_es_bytes',
           'tipo', 'hablante', 'japones', 'espanol', 'codigos', 'notas']
ws.append(headers)
for c in ws[1]:
    c.font = Font(bold=True, color='FFFFFF')
    c.fill = PatternFill('solid', fgColor='305496')
    c.alignment = Alignment(vertical='center', wrap_text=True)

fill_salto = PatternFill('solid', fgColor='D9D9D9')
fill_nombre = PatternFill('solid', fgColor='FFF2CC')
fill_vacio = PatternFill('solid', fgColor='F2F2F2')


def special_codes(rec):
    """List the control/effect bytes present, so translators keep them."""
    found = []
    for i, b in enumerate(rec):
        if b == 0x1A and i == 0:
            found.append('1A(prefijo)')
        elif b in (0x21, 0x22):
            found.append('%02X' % b)
        elif b == 0x23:
            found.append('23..25(linea)')
        elif b == 0x24:
            if '23..25(linea)' not in found:
                found.append('%02X' % b)
        elif b in (0x20,):
            found.append('20(espacio)')
        elif b == 0x12:
            found.append('12(salto)')
        elif b == 0x13:
            found.append('13(nombre)')
        elif b == 0x5C and i + 1 < len(rec) and rec[i + 1] == 0x65:
            found.append('\\e(fin)')
    return ' '.join(found)


def budget(i, r):
    """Cells available on the line this record starts on (importer rule)."""
    if r['kind'] in ('salto', 'vacio'):
        return 0
    if r['kind'] == 'nombre':
        return CELLS_PER_LINE
    prev = recs[i - 1] if i else None
    if prev is not None and prev['kind'] == 'nombre':
        lim = CELLS_PER_LINE - (len(prev['speaker'] or '') + 1)
        return lim if lim >= MIN_FIRST_LINE else CELLS_PER_LINE
    return CELLS_PER_LINE


def note(i, r, lim):
    if r['kind'] == 'salto':
        return 'cierra la pagina (maximo 4 lineas)'
    if r['kind'] == 'vacio':
        return 'linea en blanco'
    if r['kind'] == 'nombre':
        return ('se dibuja NOMBRE「 y no avanza; el texto siguiente puede '
                'seguir en esta linea')
    prev = recs[i - 1] if i else None
    if prev is not None and prev['kind'] == 'nombre' and lim < CELLS_PER_LINE:
        return ('comparte linea con el nombre: %d celdas; si no cabe, el '
                'importador crea otra linea' % lim)
    return ('linea de %d celdas; el texto largo se parte en varios registros '
            '(max %d lineas por pagina)' % (CELLS_PER_LINE, PAGE_LINES))


for i, r in enumerate(recs):
    lim = budget(i, r)
    ws.append([r['id'], '0x%06X' % r['offset'], r['length'], len(r['text']),
               lim if lim else '', (lim * 2) if lim else '',
               r['kind'], r['speaker'] or '', r['text'], '',
               special_codes(r['raw']), note(i, r, lim)])
    row = ws.max_row
    if r['kind'] == 'salto':
        for cell in ws[row]:
            cell.fill = fill_salto
    elif r['kind'] == 'nombre':
        for cell in ws[row]:
            cell.fill = fill_nombre
    elif r['kind'] == 'vacio':
        for cell in ws[row]:
            cell.fill = fill_vacio

widths = [7, 10, 7, 7, 13, 13, 9, 12, 68, 60, 22, 60]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = 'A2'
ws.auto_filter.ref = 'A1:L%d' % ws.max_row
ws.column_dimensions['J'].width = 60

rs = wb.create_sheet('resumen')
counts = {}
for r in recs:
    counts[r['kind']] = counts.get(r['kind'], 0) + 1
rows = [
    ('fichero', 'CMD00.TXB (V_ANGEL)'),
    ('tamano', os.path.getsize(TXB)),
    ('sha256', __import__('hashlib').sha256(open(TXB, 'rb').read()).hexdigest().upper()),
    ('magic', meta['magic']),
    ('cifrado', 'XOR 0xFF en todo el fichero salvo los 4 bytes de cabecera'),
    ('registros totales', len(recs)),
    ('  texto', counts.get('texto', 0)),
    ('  nombre (0x13)', counts.get('nombre', 0)),
    ('  salto de pagina (0x12 solo)', counts.get('salto', 0)),
    ('  vacios', counts.get('vacio', 0)),
    ('bytes de texto', sum(r['length'] for r in recs)),
    ('columnas', 'escribe SOLO en la columna espanol; deja vacias las filas que no traduzcas'),
    ('codigos 1 byte', '90 slots: 0xA0-0xDF -> tabla[0..63], 0x41-0x5A -> tabla[64..89]'),
    ('tabla de caracteres', 'work/M_unpacked.bin + 0x%X (90 pares SJIS)' % C.TABLE_OFF),
    ('2 bytes', 'SJIS directo, glifo de la ROM de kanji PC-98 (INT 18h AH=14h)'),
    ('linea', '34 celdas de 16 px; el motor NO ajusta el texto, el importador lo parte'),
    ('pagina', '4 lineas; el registro 0x12 (salto) cierra la pagina; los registros se '
               'leen en orden y el importador puede insertar los que hagan falta'),
    ('fin de bloque', "el original usa 5C 65; en un registro reescrito puede dibujar "
                      "'¥e' de medio ancho. El slot 0xBF dibuja '」' correctamente y es "
                      "lo que emite el importador por defecto"),
    ('comillas', 'usar “ ” (U+201C/201D); « » – — · no existen en CP932'),
    ('direccionamiento', 'por indice de registro (rutina 0x58E0 compara contra [0x17C2]); '
                         'cada registro tiene puntero lejano propio en la tabla +0x72C'),
    ('regla de tamano', 'verificado en runtime: un registro puede crecer y el motor '
                        'reindexa; el importador amplia la cadena FAT si hace falta'),
    ('limitacion de acentos', 'resuelto con fuente propia FREECG98_ES.BMP (JIS ku 85, '
                              'ten 1-16): a e i o u, n-tilde, u-dieresis, mayusculas y '
                              '¿ ¡; requiere DOSBox-X con pc-98 anex86 font'),
    ('fuente', 'output/font/FREECG98_ES.BMP (16 glifos; el resto de la fuente intacta)'),
]
for k, v in rows:
    rs.append([k, v])
for c in rs['A']:
    c.font = Font(bold=True)
for c in rs['B']:
    c.alignment = Alignment(wrap_text=True, vertical='top')
rs.column_dimensions['A'].width = 26
rs.column_dimensions['B'].width = 95

wb.save(OUT + r"\CMD00_TXB.xlsx")
print('wrote output/CMD00_TXB.xlsx rows=%d' % (ws.max_row - 1))
print('table:', ''.join(chars))

