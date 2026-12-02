import sys
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
for name in sys.argv[1:]:
    im = Image.open(name).convert('L')
    w, h = im.size
    # text box interior roughly x 55..600, y 315..430 (640x400 capture)
    rows = []
    for y in range(310, min(440, h)):
        ink = sum(1 for x in range(55, min(605, w)) if im.getpixel((x, y)) > 90)
        rows.append((y, ink))
    bands = []
    cur = None
    for y, ink in rows:
        if ink > 3:
            if cur is None:
                cur = [y, y, ink]
            else:
                cur[1] = y
                cur[2] = max(cur[2], ink)
        else:
            if cur:
                bands.append(tuple(cur))
                cur = None
    if cur:
        bands.append(tuple(cur))
    print(name, 'bands (y0,y1,maxink):', bands)
