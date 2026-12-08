import sys
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from art import Art, frame, color, D, E, S, W, M, G

here=Path(__file__).resolve().parent
for n,f in [('Body','OpenSans-Regular'),('Bold','OpenSans-Bold'),('Heavy','OpenSans-ExtraBold')]:
    pdfmetrics.registerFont(TTFont(n,f'/usr/share/fonts/truetype/open-sans/{f}.ttf'))
PAGE=(1440,900)
out=sys.argv[1] if len(sys.argv)>1 else 'AvaStar_DeckTech_Storyboard_Review.pdf'
c=canvas.Canvas(out,pagesize=PAGE,pageCompression=1)
c.setTitle('AvaStar DeckTech | PlatFormula.One Storyboard Review')
c.setAuthor('PlatFormula.One')
a=Art(c)
treatments=[]
for raw in (here/'cues.txt').read_text().strip().splitlines():
    row=raw.split('|')
    if len(row)==3:treatments.append((row[0],row[1],[]))
    else:treatments[-1][2].append((int(row[0]),*row[1:]))
refs=[]
for raw in (here/'references.txt').read_text().strip().splitlines():
    row=raw.split('|')
    if len(row)==1:refs.append((row[0],[]))
    else:refs[-1][1].append(row)

def txt(x,y,s,size=20,col=W,font='Body'):
    c.setFont(font,size);c.setFillColor(color(col));c.drawString(x,y,s)

def wrap(s,width,size,font='Body'):
    result=[]; line=''
    for word in s.split():
        p=(line+' '+word).strip()
        if pdfmetrics.stringWidth(p,font,size)>width and line:
            result.append(line);line=word
        else:line=p
    if line:result.append(line)
    return result

def para(x,y,s,width,size=20,col=M,font='Body',leading=None):
    for line in wrap(s,width,size,font):
        txt(x,y,line,size,col,font)
        y-=leading or size*1.32
    return y

def button(x,y,w,label,anchor):
    a.rect(x,y,w,34,'#102433','#3C6078',4)
    txt(x+12,y+11,label,13,E,'Bold')
    c.linkRect('',anchor,(x,y,x+w,y+34),relative=0,thickness=0)

def link(x,y,label,url,size=13):
    txt(x,y,label,size,E,'Bold')
    c.linkURL(url,(x,y-3,x+pdfmetrics.stringWidth(label,'Bold',size),y+size+2),relative=0,thickness=0)

def base(tag,num,anchor=None):
    a.rect(0,0,*PAGE,D)
    a.line([(48,853),(1392,853)],G,.8)
    txt(48,867,'PlatFormula.One  /  AvaStar DeckTech',14,W,'Bold')
    txt(1110,867,tag,13,E,'Bold')
    a.line([(48,42),(1392,42)],G,.8)
    txt(48,20,'Founder review  /  December 7, 2026',12,M)
    txt(1353,20,f'{num:02d}',13,S,'Bold')
    if anchor:c.bookmarkPage(anchor)
    if num>1:
        txt(1169,20,'Creative comparison',12,M,'Bold')
        c.linkRect('','compare',(1166,15,1296,35),relative=0,thickness=0)

def heading(s,sub):
    txt(48,797,s,40,W,'Heavy')
    para(49,765,sub,1300,17,M)

def stamp(t):
    return f'{t//60:02d}:{t%60:02d}'

base('CREATIVE COMPARISON',1,'compare')
c.addOutlineEntry('Creative comparison','compare',0)
txt(48,792,'Three ways to tell the venture story',47,W,'Heavy')
txt(48,758,'From Idea to Impact. From Seed to Scale.',22,E,'Bold')
txt(48,722,'AI-Native Venture-Building Engine, Startup Accelerator and LiveVibe Venture Lab Studio',16,M)
txt(48,696,'Transforming founder intent into functional products, commercially viable ventures and investor-ready opportunities through an integrated, human-directed AI ecosystem.',14,M)
comparisons=[
    ('Lead with the founder’s idea','One uninterrupted visual journey. A recurring filament gives the workflow, two products and commercial paths a common visual thread.','Both product recordings sit inside the cinematic movement.','Fixed master with a timed human voice track.','Approval needed for the visual treatment and capture cut.'),
    ('Prove how the venture gets built','Follow the founder’s decisions from blueprint to distinct products, acceptance tests and commercial next steps.','Browser task and native device task each resolve with a receipt.','Fixed sequence with room to hold on evidence.','Approval needed for a representative venture and test tasks.'),
    ('Let the presentation demonstrate itself','Change the story live. Pause, inspect evidence, switch audience or language, and resume under presenter control.','Embedded product clips stay linked to approved sources.','Open-ended live delivery with a timed baseline.','Approval needed for audience paths and disclosure rehearsal.')
]
for i,(t,(name,sub,rows),comp) in enumerate(zip(range(1,4),treatments,comparisons)):
    x=48+i*454
    frame(c,t,[1,4,9][i],x,438,432)
    c.linkRect('',f'board{t}',(x,438,x+432,681),relative=0,thickness=0)
    txt(x,407,f'TREATMENT {t:02d}  /  {stamp(sum(r[0] for r in rows))} BASELINE',12,E,'Bold')
    txt(x,375,name,23,W,'Heavy')
    txt(x,344,comp[0],16,S,'Bold')
    para(x,315,comp[1],414,15,M)
    for y,label,value in zip([254,200,146],['Product evidence','Delivery','Approval focus'],comp[2:]):
        txt(x,y,label,12,W,'Bold')
        para(x,y-19,value,412,14,M)
    button(x,66,147,'Open storyboard',f'board{t}')
c.showPage()

captions=[
    ['Filament ignites','Planes align','Resources join','Four workflow stations','Founder-approved studio entry','Platform and native app','Web and native recordings pending','Product evidence becomes scenes','Pause and reroute','Three audience paths','Founder opens scoped access','Commercial signal returns'],
    ['Bulb and intake note','Problem, outcome and criteria','One venture record','Education through engineering','Founder-approved build','Browser and installable build','Independent tests and receipts','Editable scene assembly','Founder overrides sequence','Demo, pilot and meeting','Identity, scope and revocation','Next founder decision'],
    ['Bulb and chapter spine','Open a blueprint branch','Explore founder resources','Jump to approved evidence','Open studio chapter','Choose web or native','Pause on verified footage','Clips, facts and language tracks','Pause, customize and resume','Select the audience route','Approve, deny or revoke','Close session and retain feedback']
]
for t,(name,sub,rows) in enumerate(treatments,1):
    base(f'TREATMENT {t:02d}  /  STORYBOARD',t+1,f'board{t}')
    c.addOutlineEntry(name,f'board{t}',0)
    heading(name,sub)
    txt(49,732,'CONCEPT ILLUSTRATIONS  /  16:9 FRAMES  /  FRAME 07 RESERVES SPACE FOR VERIFIED RECORDINGS',11,S,'Bold')
    button(1218,750,174,'Open narration & motion',f'cue{t}a')
    for i,(dur,title,*_) in enumerate(rows):
        x=48+(i%4)*340; y=535-(i//4)*218
        frame(c,t,i+1,x,y,323)
        c.linkRect('',f'cue{t}{"a" if i<6 else "b"}',(x,y,x+323,y+181.68),relative=0,thickness=0)
        txt(x,y-17,f'{i+1:02d}',11,E,'Bold')
        txt(x+27,y-17,title,13,W,'Bold')
        txt(x+27,y-33,captions[t-1][i],11,M)
    c.showPage()

for t,(name,sub,rows) in enumerate(treatments,1):
    offset=0
    for part in range(2):
        anchor=f'cue{t}{"a" if part==0 else "b"}'
        base(f'TREATMENT {t:02d}  /  PRODUCTION CUES',5+(t-1)*2+part,anchor)
        c.addOutlineEntry(f'{name} · cues {part*6+1:02d}–{part*6+6:02d}',anchor,0)
        heading(name,f'Human narration and edit cues · Frames {part*6+1:02d}–{part*6+6:02d} · Baseline {stamp(sum(r[0] for r in rows))}')
        button(1232,751,160,'Return to storyboard',f'board{t}')
        if t==3:txt(49,723,'Live Q&A, disclosure decisions and extended product playback can lengthen this baseline.',13,S)
        else:txt(49,723,'Timing includes picture movement and edit handles. Product inserts require verified recordings.',13,S)
        for j,(dur,title,voice,motion,transition) in enumerate(rows[part*6:part*6+6]):
            n=part*6+j+1; top=694-j*105
            a.rect(48,top-90,1344,97,'#0E1B28' if j%2==0 else '#0B1621')
            txt(63,top-12,f'{n:02d}     {stamp(offset)}–{stamp(offset+dur)}',12,E,'Bold')
            t_end=para(63,top-37,title,183,16,W,'Bold',18)
            assert t_end>=top-92
            for x,w,s,label in [(266,338,voice,'HUMAN NARRATION'),(625,365,motion,'PICTURE / MOVEMENT'),(1012,360,transition,'TRANSITION / NEXT CUE')]:
                txt(x,top-13,label,11,S,'Bold')
                last=para(x,top-34,s,w,15,W if x==266 else M,leading=17)
                assert last >= top-102, (t,n,label,last,top)
            offset+=dur
        c.showPage()

for j,(section,records) in enumerate(refs):
    base('COMPETITIVE REFERENCE ATTRIBUTION',11+j,f'refs{j}')
    c.addOutlineEntry(section,f'refs{j}',0)
    heading(section,'Component-level references · Primary material checked December 7, 2026 · Discovery dates and historical provenance are shown per entry.')
    txt(48,727,'Visual and functional patterns inform original work. Vendor assets, code, narration, and interface designs require separate rights review before reuse.',14,S)
    step=76 if len(records)>7 else 86
    for i,(vendor,date,prov,url,status,element,applies) in enumerate(records):
        top=697-i*step
        a.line([(48,top+8),(1392,top+8)],G,.6)
        link(49,top-12,vendor,url,17)
        txt(49,top-34,date,12,M,'Bold')
        para(49,top-52,prov,259,12,M,leading=14)
        para(325,top-11,status,325,14,W,'Bold',17)
        para(666,top-11,element,546,14,M,leading=17)
        para(1232,top-11,applies,155,13,E,'Bold',16)
    c.showPage()

base('EVIDENCE & APPROVAL',14,'evidence')
c.addOutlineEntry('Evidence and founder approval','evidence',0)
heading('Evidence and founder approval','The review covers the storyboard, human narration and motion specifications. Production depends on the founder’s selection.')
repo='https://github.com/proclean808/Baseline'
branch=repo+'/blob/research/avatar-decktech-reconciliation-20261207/research/venture-foundry/'
root=repo+'/blob/main/research/venture-foundry/'
sources=[
('Research reconciliation · draft PR #22',repo+'/pull/22'),
('Consolidated 45-company index',branch+'AVATAR-DECKTECH-45-COMPANY-INDEX.md'),
('Historical research recovery',branch+'AVATAR-DECKTECH-HISTORICAL-RECOVERY.md'),
('Commercial capability buckets',branch+'AVATAR-DECKTECH-COMMERCIAL-BUCKETS.md'),
('Original donor registry · 6f2c1518',repo+'/blob/6f2c1518e780885f25d2b766f746cf4c2f4de434/research/venture-foundry/PITCH-MOBILE-FOUNDER-DONOR-REGISTRY.md'),
('Canonical competitive intelligence registry',root+'COMPETITIVE-INTELLIGENCE-REGISTRY.md'),
('November 17 partner intake',branch+'PARTNER-CAPABILITY-INTAKE-2026-11-17.md'),
('December 5 competitive intelligence capture',branch+'2026-12-05-CONVERGENCE-AND-HYPERAGENT.md'),
('360-degree capability harvest handoff',branch+'CLAUDE-HANDOFF-360-CAPABILITY-HARVEST.md'),
('Existing founder-engine implementation','https://github.com/proclean808/founder-engine'),
('Originating shared conversation · details unavailable','https://chatgpt.com/share/6b1748d3-7d88-83e8-bdf1-d1102d7fb4b1')
]
txt(49,707,'Research lineage',23,W,'Heavy')
for i,(label,url) in enumerate(sources):link(50,672-i*29,label,url,15)
para(50,327,'Recovered records include the November 17 intake and December 5 convergence notes. Full thread transcripts and several historical artifact links remain unresolved. Earlier research filenames preserve repository history.',520,16,M)
para(50,218,'Source reviewed in founder-engine includes the evidence-bound pitch, access tokens and venture studio workflow. Its existing pitch surface renders synthetic presenters. This production direction uses a human presenter and excludes visible avatars.',520,16,M)
txt(630,707,'Capture and acceptance',23,W,'Heavy')
for y,label,s in [
    (671,'Product proof','Frame 07 requires two distinct recordings. Capture a browser task through its visible result and an installable native app task on a physical device. Attach commit or build ID, test result, date, and a receipt covering each action.'),
    (560,'Presenter acceptance','Verify pause and resume at the same marker, audience routing, language switch, source-grounded answers and human escalation. Validate that the edit source and approved facts stay linked to the clips.'),
    (450,'ZeroTrust disclosure','PF1-Server governs founder grants. Verify identity, scope, expiry, recipient watermark, download restrictions and receipt. Test default denial, out-of-scope access, expiry and immediate revocation. Keep confidential content inaccessible in unattended sessions.'),
    (321,'Disclosure limits','Watermarks and download controls can deter copying. An external camera or other recording method remains possible.'),
    (228,'Founder decision','Select one treatment for production. After approval, verify the web and native products before recording, then extend founder-engine and test the presenter and disclosure controls.')
]:
    txt(631,y,label,16,E,'Bold')
    para(631,y-24,s,738,16,M)
c.showPage()
c.save()
