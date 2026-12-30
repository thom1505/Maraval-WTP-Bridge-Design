"""Read mapped river strokes from the private georeferenced project context sheet.
This intermediate file stays private. No PDF is uploaded by these scripts.
"""
from pathlib import Path
import hashlib,sys,json,fitz
def extract(pdf):
    if hashlib.sha256(pdf.read_bytes()).hexdigest()!='31a5c00d77185c761ea3c46743c369702ae2626602de7c797f667cb9318132be':
        raise ValueError('Expected original context PDF used in R37')
    with fitz.open(pdf) as doc:
        page=doc[0]
        assert abs(page.rect.width-1008)<.01 and abs(page.rect.height-612)<.01 and not page.rotation
        paths=[]
        for d in page.get_drawings():
            c=d.get('color')
            if not c or len(c)!=3 or max(abs(x-y) for x,y in zip(c,[.45098,.69804,1.]))>.0001:continue
            items=d['items']
            if len(items)<300:continue
            assert all(x[0]=='l' for x in items)
            assert all(v[2]==w[1] for v,w in zip(items,items[1:]))
            paths.append([list(items[0][1])]+[list(v[2]) for v in items])
        assert sorted(map(len,paths))==[379,398]
        return sorted(paths,key=len)
if __name__=='__main__':
    dst=Path(sys.argv[2])
    dst.write_text(json.dumps(extract(Path(sys.argv[1]))))
