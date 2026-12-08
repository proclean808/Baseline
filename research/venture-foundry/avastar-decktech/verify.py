from pathlib import Path
from hashlib import sha256
import re
import sys
import fitz
from PIL import Image, ImageOps, ImageDraw

pdf=Path(sys.argv[1])
doc=fitz.open(pdf)
assert len(doc)==14
titles=['Cinematic storytelling','Functional workflow demonstration','Interactive presentation experience']
cue_path=Path(__file__).with_name('cues.txt')
groups=[]
for s in cue_path.read_text().splitlines():
    row=s.split('|')
    if len(row)==3:groups.append([])
    else:groups[-1].append(row)
assert len(groups)==3 and all(len(x)==12 for x in groups)
full='\n'.join(p.get_text() for p in doc)
for s in ['PlatFormula.One','LiveVibe Venture Lab Studio','AvaStar DeckTech','From Idea to Impact.','From Seed to Scale.','Hyper[AI]gent Studio','Hyper[AI]gents','Ide[AI]te Ventures Fund I','RECORDING','PENDING']:
    assert s in full,s
for s in ['Avatar DeckTech','Supademo','PerfectPitch','Platformula.ONE','StitchPitch']:
    assert s not in full,s
for x in range(3):
    board=doc[x+1]
    assert titles[x] in board.get_text()
    assert len(board.get_links()) == 14
    content = board.get_text()
    for row in groups[x]:assert row[1] in content,row[1]
    assert content.splitlines().count('RECORDING')==2
    assert content.splitlines().count('PENDING')==2
    for j in range(2):
        page=doc[4+2*x+j]
        extracted=page.get_text()
        assert all(extracted.count(s)==6 for s in ('HUMAN NARRATION','PICTURE / MOVEMENT','TRANSITION / NEXT CUE'))
        compact=' '.join(extracted.split())
        for cue in groups[x][j*6:j*6+6]:
            for item in cue[1:]:
                assert ' '.join(item.split()) in compact, (x,j,item)
    offset=0
    for j,cue in enumerate(groups[x]):
        dur=int(cue[0])
        def stamp(t):return f'{t//60:02d}:{t%60:02d}'
        assert f'{stamp(offset)}–{stamp(offset+dur)}' in doc[4+2*x+j//6].get_text()
        offset+=dur
    print(f'Treatment {x+1}: 12 illustrated frames, 12 complete cue rows, {stamp(offset)}, 2 pending recording slots')
hashes=[]
for x in range(3):
    p=doc[x+1]
    for i in range(12):
        left=48+i%4*340; bottom=535-(i//4)*218
        top=900-bottom-323*9/16
        clip=fitz.Rect(left,top,left+323,900-bottom)
        pm=p.get_pixmap(clip=clip,matrix=fitz.Matrix(1,1),alpha=False)
        assert max(pm.samples)-min(pm.samples)>45
        hashes.append(sha256(pm.samples).hexdigest())
assert len(set(hashes))==36
assert all(p.rect==fitz.Rect(0,0,1440,900) for p in doc)
for p in doc:
    for ln in p.get_links():
        assert p.rect.contains(ln['from'])
        if ln['kind']==fitz.LINK_GOTO:assert 0<=ln['page']<len(doc)
        if ln['kind']==fitz.LINK_URI:assert ln['uri'].startswith('https://')
    for b in p.get_text('blocks'):
        assert p.rect.contains(fitz.Rect(b[:4])), (p.number,b)
    name=Path(__file__).parent/f'page-{p.number+1:02d}.png'
    p.get_pixmap(matrix=fitz.Matrix(.85,.85),alpha=False).save(name)
assert sum(l['kind']==fitz.LINK_URI for p in doc for l in p.get_links())==29
for start,end,cols,width in [(1,4,2,780),(5,10,2,675),(11,14,2,780)]:
    cards=[]
    for n in range(start,end+1):
        with Image.open(Path(__file__).parent/f'page-{n:02d}.png') as im:
            cards.append(ImageOps.contain(im,(width,width)))
    h=cards[0].height
    sheet=Image.new('RGB',(cols*width,(len(cards)+cols-1)//cols*h),'#0a1119')
    for i,im in enumerate(cards):sheet.paste(im,(i%cols*width,i//cols*h))
    sheet.save(Path(__file__).parent/f'contact-{start:02d}.png')
print('14 pages rendered, 36 unique frame renders, PDF destinations, 29 source links, all cue fields and timings verified')
print('PDF SHA-256',sha256(pdf.read_bytes()).hexdigest())
