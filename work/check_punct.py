"""Which Spanish punctuation marks exist in Shift-JIS (CP932)?"""
import sys

sys.stdout.reconfigure(encoding='utf-8')

for ch in '«»“”–—…·°『』「」〜～“”':
    try:
        b = ch.encode('cp932')
        print('%r U+%04X cp932 %s len %d' % (ch, ord(ch), b.hex().upper(), len(b)))
    except UnicodeEncodeError:
        print('%r U+%04X NOT ENCODABLE' % (ch, ord(ch)))
