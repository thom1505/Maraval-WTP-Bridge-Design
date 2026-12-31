"""Separate the Layout2 vector characters. Only this step needs PyMuPDF.
The reading of the typeset numbers was manual. This is not survey point recovery.
"""
import csv
import hashlib
import math
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parent
EXPECTED = 'b7fa061b30d43befb7efa6dafb91a6bcf0be766ae4b7a040b1d3821cfc2a1ff5'
# In PDF path order. Preserve the printed decimal precision.
READINGS = (
    '18.957 18.731 18.521 18.216 17.532 17.589 17.608 17.663 17.554 17.447 '
    '17.529 16.071 15.803 15.358 16.04 18.20 19.20 19.95 19.978 20.295 '
    '21.04 21.95 23.322 24.034 23.241'
).split()
EXTRA = {6: 'bridge overlap A', 11: 'bridge overlap B', 17: 'gate A', 18: 'gate B'}


def strokes(pdf):
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError('Check the Layout2 revision before applying its path order.')
    groups = []
    last = None
    with fitz.open(pdf) as doc:
        page = doc[0]
        for d in page.get_drawings():
            if d['color'] != (1., 0., 1.):
                continue
            box = d['rect'] * page.rotation_matrix
            if box.x0 > 900:  # exclude the legend
                continue
            mid = ((box.x0+box.x1)/2, (box.y0+box.y1)/2)
            if last is None or math.dist(mid,last) > 10:
                groups.append([])
            last = mid
            if any(k[0] != 'l' for k in d['items']):
                raise ValueError('Unexpected vector path')
            glyph = [(a * page.rotation_matrix, b * page.rotation_matrix)
                     for _, a, b in d['items']]
            groups[-1].append(glyph)
    if [len(g) for g in groups] != list(map(len,READINGS)):
        raise ValueError('Transcription and path groups disagree.')
    return groups


def bounds(points):
    x, y = zip(*points)
    return min(x), min(y), max(x), max(y)


def main():
    groups = strokes(ROOT.parent/'R31/Layout2_Survey_Drawing.pdf')
    with (ROOT.parent/'R30/label_observations.csv').open() as f:
        previous = {int(d['label_id']): d for d in csv.DictReader(f)}
    if set(previous) != set(range(25)) - set(EXTRA):
        raise ValueError('The original comparison set changed.')
    art = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 560" role="img">',
           '<title>Layout2 level labels, separated by PDF stroke order</title>',
           '<rect width="960" height="560" fill="#f5f8f7"/>',
           '<g font-family="Arial, sans-serif" fill="#14364a">',
           '<text x="24" y="32" font-size="22" font-weight="bold">Maraval  /  25 printed levels from Layout2</text>',
           '<text x="24" y="57" font-size="15">Amber marks the four additional readings. Numbers at top left identify labels, not survey points.</text>']
    records = []
    for i,(group,value) in enumerate(zip(groups, READINGS)):
        if i in previous and float(value) != float(previous[i]['printed_level_m']):
            raise ValueError('Review transcription '+str(i))
        pts = [p for glyph in group for segment in glyph for p in segment]
        left, top, right, bottom = bounds(pts)
        xmid, ymid = (left+right)/2, (top+bottom)/2
        if i in previous and math.dist((xmid,ymid), (float(previous[i]['page_x_pt']),
                                                       float(previous[i]['page_y_pt']))) > .005:
            raise ValueError('Label location changed '+str(i))
        records.append([i,value,f'{xmid:.2f}',f'{ymid:.2f}',len(group),
                        EXTRA.get(i,'R30 matched'), 'no' if i in EXTRA else 'yes'])
        # Rotate the individual pen strokes for readers, without substituting typeset digits.
        def rotate(p):
            return ((p.x-p.y)/math.sqrt(2), (p.x+p.y)/math.sqrt(2))
        a,b,c,d = bounds([rotate(p) for p in pts])
        x, y = 22+184*(i%5), 76+88*(i//5)
        bg = '#fff0ce' if i in EXTRA else '#ffffff'
        color = '#874207' if i in EXTRA else '#00665c'
        art.append(f'<rect x="{x}" y="{y}" rx="6" width="177" height="80" fill="{bg}"/>')
        title = f'{i:02d}   '+EXTRA.get(i,'')
        art.append(f'<text x="{x+10}" y="{y+20}" font-size="14" font-weight="bold" fill="{color}">{title}</text>')
        def pos(p):
            u,v = rotate(p)
            return f'{x+89+(u-(a+c)/2)*5.5:.2f},{y+49+(v-(b+d)/2)*5.5:.2f}'
        paths = ' '.join('M'+pos(p)+'L'+pos(q) for glyph in group for p,q in glyph)
        art.append(f'<path d="{paths}" stroke="#15374a" stroke-linecap="round" stroke-width="1.8" fill="none"><title>Label {i}, {value} m</title></path>')
    art.append('<text x="24" y="542" font-size="15">R55   /   Source: Layout2, field book 148. Text locations do not establish ground coordinates or surface type.</text></g></svg>')
    (ROOT/'label_vectors.svg').write_text('\n'.join(art)+'\n',encoding='utf-8')
    with (ROOT/'label_audit.csv').open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['label_id','printed_m','text_x_pt','text_y_pt','glyph_count','source_group','compare'])
        w.writerows(records)


if __name__ == '__main__':
    main()
