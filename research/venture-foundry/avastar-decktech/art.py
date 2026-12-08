from math import sin, cos, pi
from random import Random
from reportlab.lib.colors import HexColor, Color

D = '#0A1119'
E = '#57EAB4'
S = '#719CFF'
W = '#EDF6FB'
M = '#A6BBCA'
G = '#304758'

def color(x):
    return HexColor(x) if isinstance(x,str) else x

class Art:
    def __init__(self,c):
        self.c=c

    def rect(self,x,y,w,h,fill=None,stroke=None,r=0,weight=1):
        c=self.c
        if fill: c.setFillColor(color(fill))
        if stroke: c.setStrokeColor(color(stroke)); c.setLineWidth(weight)
        if r: c.roundRect(x,y,w,h,r,fill=bool(fill),stroke=bool(stroke))
        else: c.rect(x,y,w,h,fill=bool(fill),stroke=bool(stroke))

    def line(self,points,tone=G,weight=1):
        c=self.c
        c.setStrokeColor(color(tone)); c.setLineWidth(weight)
        p=c.beginPath()
        p.moveTo(*points[0])
        for q in points[1:]: p.lineTo(*q)
        c.drawPath(p)

    def curve(self,start,segs,tone=E,w=1,fill=None):
        c=self.c
        c.setStrokeColor(color(tone)); c.setLineWidth(w)
        p=c.beginPath(); p.moveTo(*start)
        for seg in segs: p.curveTo(*seg)
        if fill: c.setFillColor(color(fill)); p.close()
        c.drawPath(p,fill=bool(fill))

    def poly(self,points,fill=None,stroke=None):
        c=self.c
        p=c.beginPath(); p.moveTo(*points[0])
        for q in points[1:]: p.lineTo(*q)
        p.close()
        if fill: c.setFillColor(color(fill))
        if stroke: c.setStrokeColor(color(stroke)); c.setLineWidth(.8)
        c.drawPath(p,fill=bool(fill),stroke=bool(stroke))

    def dot(self,x,y,r,fill=None,stroke=None,w=1):
        c=self.c
        if fill: c.setFillColor(color(fill))
        if stroke: c.setStrokeColor(color(stroke)); c.setLineWidth(w)
        c.circle(x,y,r,fill=bool(fill),stroke=bool(stroke))

    def label(self,x,y,s,size=10,tone=W,bold=True,center=False):
        c=self.c
        c.setFont('Bold' if bold else 'Body',size)
        c.setFillColor(color(tone))
        (c.drawCentredString if center else c.drawString)(x,y,s)

    def glow(self,x,y,r,tone=E,power=.22):
        c=self.c
        c.saveState()
        c.setFillColor(color(tone))
        for i in range(24,0,-1):
            c.setFillAlpha(power*((25-i)/24)**1.45*.21)
            c.circle(x,y,r*i/24,fill=1,stroke=0)
        c.restoreState()

    def spark(self,x,y,r=5,tone=E):
        self.glow(x,y,r*5,tone,.23)
        self.dot(x,y,r*.45,tone)
        self.dot(x,y,r*.2,W)

    def bulb(self,x,y,s=1):
        c=self.c; c.saveState(); c.translate(x,y); c.scale(s,s)
        self.glow(0,15,74,E,.28)
        self.curve((-16,-28),[(-17,-14,-35,-5,-38,19),(-45,50,-24,69,0,69),(24,69,45,50,38,19),(35,-5,17,-14,16,-28)],'#8DE6D8',1.3,'#12302F')
        self.curve((-28,32),[(-26,48,-17,56,-4,59)],'#E2FFF5',2)
        self.line([(-12,-19),(-8,17),(0,30),(8,17),(12,-19)],'#BCFFE7',2)
        self.line([(-12,16),(-7,23),(-2,16),(3,23),(8,16),(13,23)],E,2)
        self.rect(-17,-42,34,15,'#122434','#678791',3)
        for j in range(3): self.line([(-12,-31-4*j),(12,-29-4*j)],'#81A6AD',.8)
        self.line([(-9,-44),(-5,-48),(5,-48),(9,-44)],'#8CABB7')
        c.restoreState()

    def device(self,x,y,w,h,phone=False,proof=False,tone=S):
        self.rect(x,y,w,h,'#05090E',tone,8 if phone else 4,1.2)
        self.rect(x+4,y+4,w-8,h-8,'#0E1925',None,5 if phone else 2)
        if phone:
            self.rect(x+w*.36,y+h-6,w*.28,2,'#35506A',None,1)
        else:
            self.line([(x+w*.5,y),(x+w*.5,y-8)],tone,1.4)
            self.line([(x+w*.36,y-8),(x+w*.64,y-8)],tone,1.4)
        midx=x+w/2; midy=y+h/2
        if proof:
            self.c.setDash(2,3)
            self.rect(x+8,y+9,w-16,h-18,None,'#53788D',3,.65)
            self.c.setDash()
            self.label(midx,midy+2,'RECORDING',7.5,M,True,True)
            self.label(midx,midy-8,'PENDING',7.5,tone,True,True)
        else:
            self.line([(midx-7,midy),(midx+7,midy)],G,.6)
            self.line([(midx,midy-7),(midx,midy+7)],G,.6)

    def paper(self,x,y,w,h,title,tone=S,turned=0):
        c=self.c; c.saveState(); c.translate(x,y); c.rotate(turned)
        self.rect(3,-4,w,h,'#080D15',None,3)
        self.rect(0,0,w,h,'#172637','#4B6276',3)
        self.rect(0,h-5,w,4,tone,None,1)
        self.label(10,h-19,title,8.8)
        for i in range(3):
            self.line([(10,h-29-i*9),(w-12-i*(5+i),h-29-i*9)],'#547188',.8)
        c.restoreState()

    def arrow(self,points,tone=E,w=1.2):
        self.line(points,tone,w)
        x,y=points[-1]; a,b=points[-2]
        from math import atan2
        r=atan2(y-b,x-a)
        self.poly([(x,y),(x-6*cos(r-.55),y-6*sin(r-.55)),(x-6*cos(r+.55),y-6*sin(r+.55))],tone)

    def shutters(self,x,y,w,h,split=False):
        self.rect(x,y,w,h,'#0D1924','#547088',3)
        o=9 if split else 1
        self.rect(x+5,y+5,w/2-5-o,h-10,'#1D3347',None,2)
        self.rect(x+w/2+o,y+5,w/2-5-o,h-10,'#1D3347',None,2)
        self.line([(x+w/2,y+7),(x+w/2,y+h-7)],E if split else '#445B69',1.2)
        for k in range(3):
            self.line([(x+9,y+16+k*7),(x+w/2-o-4,y+16+k*7)],'#2A4A5D',.7)
            self.line([(x+w/2+o+4,y+16+k*7),(x+w-9,y+16+k*7)],'#2A4A5D',.7)

    def tile(self,x,y,w,h,title,sub='',accent=S,active=False):
        self.rect(x,y,w,h,'#102535' if active else '#101C29',accent if active else '#334A5D',4)
        self.rect(x,y+h-3,w,2,accent,None,1)
        self.label(x+9,y+h-(13 if sub and h<40 else 17),title,8.7)
        if sub: self.label(x+9,y+(4.5 if h<40 else 8),sub,7.1 if h<40 else 7.5,M,False)

    def grain(self,n=120,seed=0):
        rnd=Random(seed)
        for _ in range(n):
            x,y=rnd.uniform(0,320),rnd.uniform(0,180)
            self.dot(x,y,rnd.uniform(.14,.54),rnd.choice(['#23394A','#152933','#2C435A']))

    def cinematic(self,k):
        self.c.linearGradient(0,5,320,165,[color('#02060A'),color('#0D1724'),color('#07151B')])
        self.grain(190,k)
        if k in {2,3,4,5,6,7,8,9,10,11}:
            for j in range(11):
                self.line([(18+26*j,0),(160+(j-5)*5,72)],'#172D3D',.55)
            for y in [9,20,32,49]: self.line([(0,y),(320,y)],'#172D3D',.55)
            self.curve((0,36),[(62,38,118,63,157,58),(215,48,263,23,320,32)],'#133F40',4.4)
            self.curve((0,36),[(62,38,118,63,157,58),(215,48,263,23,320,32)],E,1)
        if k==1:
            self.glow(154,112,130,S,.16)
            self.curve((0,46),[(60,46,83,35,131,47),(176,57,269,62,320,46)],'#24574F',1)
            self.bulb(157,84,1.05)
            self.spark(157,106,8)
        elif k==2:
            self.glow(144,91,100,S,.2)
            for j in range(3):
                t=j*11
                self.poly([(63+t,68+t),(162+t,41+t),(253+t,97+t),(153+t,124+t)],'#132B40' if j==2 else '#0E1D2E','#5C87AD')
            for j in range(5):
                self.line([(88+20*j,93-5*j),(171+19*j,145-5*j)],'#406C8C',.7)
            self.line([(135,86),(179,76),(224,102),(181,113),(135,86)],E,1.5)
            self.spark(181,113)
        elif k==3:
            for j,(sy,ey) in enumerate([(137,97),(100,91),(64,85)]):
                tone=[S,E,'#77CEE3'][j]
                self.curve((0,sy),[(105,sy+36,123,ey,188,ey),(229,ey,256,91,320,91)],tone,1.8)
                self.spark(58+j*34,sy+11,5,tone)
            self.glow(192,91,68,E,.23)
            self.dot(192,91,20,'#0F2D37','#548A93')
            self.dot(192,91,13,'#20485B',E)
            self.spark(192,91,7)
        elif k==4:
            for j,x in enumerate((62,127,192,257)):
                y=79+12*(j%2)
                self.poly([(x-23,y-22),(x,y-31),(x+24,y-16),(x,y-7)],'#12334A','#37647A')
                self.line([(x,y-12),(x,y+51)],E if j==2 else S,1.35)
                self.dot(x,y+27,17,None,'#4E8CAE')
                self.spark(x,y+27,6)
                self.label(x,y-41,['Learn','Research','Validate','Engineer'][j],8,M,False,True)
        elif k==5:
            for j in range(7):
                f=j*8
                self.poly([(160-110+f,20+f*.6),(160-110+f,154-f*.42),(160+110-f,154-f*.42),(160+110-f,20+f*.6)], None,'#2F5072' if j%2 else '#4C7291')
            self.glow(160,85,78,E,.30)
            self.rect(148,41,24,82,'#0A1922',E)
            self.line([(160,49),(160,118)],E,2)
            self.spark(160,84,10)
        elif k in {6,7}:
            self.glow(105,92,87,S,.18); self.glow(245,85,66,E,.17)
            self.device(40,51,141,83,proof=k==7)
            self.device(221,45,57,103,True,k==7,E)
            self.label(111,29,'Commercial platform',10,W,True,True)
            self.label(250,29,'Native app',10,W,True,True)
        elif k==8:
            for j in range(4):
                x=74+j*18; y=43+j*12
                self.poly([(x,y),(x+103,y-20),(x+150,y+28),(x+47,y+48)],'#142A40','#5383B5')
                self.line([(x+16,y-1),(x+95,y-15)],E if j==3 else '#366A8C',1.5)
            self.label(180,152,'AvaStar DeckTech',14,W,True,True)
            self.spark(196,96,5)
        elif k==9:
            self.curve((30,67),[(96,67,104,67,145,87),(188,103,230,125,292,126)],S,2)
            self.curve((146,87),[(203,67,234,53,292,52)],E,2)
            self.dot(145,87,32,'#102D38','#4BA398',1.5)
            self.rect(136,77,5,21,W,None,1); self.rect(148,77,5,21,W,None,1)
            self.label(145,31,'Presenter cue',10,M,True,True)
        elif k==10:
            for j,t in enumerate(['Customers','Strategic partners','Accredited investors']):
                y=126-j*40
                self.curve((29,86),[(109,86,135,y,196,y)], E if j==0 else S,1.8)
                self.spark(193,y,5,E if j==0 else S)
                self.label(207,y-3,t,9)
        elif k==11:
            self.glow(154,90,82,E,.18); self.shutters(110,38,87,103,True)
            self.line([(25,89),(111,89)],S,1.5); self.line([(196,89),(287,89)],E,1.5)
            self.spark(154,89,8)
            self.label(154,23,'Founder approval',10,M,True,True)
        elif k==12:
            self.glow(237,101,94,E,.21)
            self.curve((6,46),[(131,20,152,26,218,68),(272,102,299,146,242,152),(207,155,187,112,247,98)],E,1.6)
            self.bulb(242,101,.43)
            self.label(28,116,'PlatFormula.One',20)
            self.label(28,94,'From Idea to Impact.',11,M,False)
            self.label(28,78,'From Seed to Scale.',11,M,False)

    def workflow(self,k):
        self.rect(0,0,320,180,'#101C29')
        for x in range(0,321,16): self.line([(x,0),(x,180)],'#1A2B3B',.4)
        for y in range(0,181,16): self.line([(0,y),(320,y)],'#1A2B3B',.4)
        self.rect(0,0,320,17,'#0A1723')
        if k==1:
            self.rect(0,26,320,14,'#203242'); self.bulb(73,96,.65)
            self.paper(144,55,126,81,'Founder intent',E,-7)
            self.line([(225,54),(267,106)],S,2.5)
        elif k==2:
            self.paper(61,43,183,100,'Venture blueprint',S)
            for i,t in enumerate(['Customer','Problem','Outcome','Acceptance']):
                self.label(132,109-i*15,t,8.6,M)
                self.rect(115,108-i*15,7,7,None,E if i==3 else '#60788C',1)
            self.line([(64,37),(244,37)],E,1)
        elif k==3:
            for j,t in enumerate(['Education','Research','Engineering']):
                y=116-j*37
                self.tile(31,y,99,29,t,accent=[E,S,E][j])
                self.arrow([(131,y+14),(157,y+14),(178,87)],S,.8)
            self.paper(185,46,105,82,'Venture record',E)
        elif k==4:
            for j,t in enumerate(['Education','Research','Validation','Engineering']):
                x=18+j*74
                self.tile(x,70,65,45,t,accent=E if j==2 else S,active=j==2)
                if j!=3:self.arrow([(x+65,92),(x+74,92)], E,.65)
            self.label(208,45,'Founder decision',8.5,E,True,True)
            self.arrow([(208,54),(208,69)],E,.8)
        elif k==5:
            self.label(160,144,'LiveVibe Venture Lab Studio',13,W,True,True)
            self.paper(118,70,84,62,'Approved scope',E)
            self.arrow([(159,66),(159,58),(92,58),(92,49)],S)
            self.arrow([(161,66),(161,58),(232,58),(232,49)],E)
            self.tile(40,27,105,24,'Web workstream',accent=S)
            self.tile(179,27,105,24,'Native workstream',accent=E)
        elif k==6:
            self.rect(22,28,151,116,'#132737','#355369',5)
            self.rect(185,28,114,116,'#132737','#355369',5)
            self.device(39,67,117,60)
            self.device(223,58,38,70,True,tone=E)
            self.label(98,41,'Browser',10,W,True,True); self.label(242,41,'Installable build',9,W,True,True)
        elif k==7:
            self.device(24,65,152,86,proof=True)
            self.device(212,59,57,101,True,True,E)
            self.tile(38,25,125,25,'Web test receipt',accent=S)
            self.tile(189,25,104,25,'Native test receipt',accent=E)
        elif k==8:
            for j,t in enumerate(['Recordings','Approved facts','Human narration']):
                y=117-j*34; self.tile(25,y,103,27,t,accent=S if j==0 else E)
                self.arrow([(130,y+13),(151,y+13),(176,87)],'#658DAD',.85)
            self.paper(181,53,116,69,'AvaStar DeckTech',S)
        elif k==9:
            for j,(t,x) in enumerate([('Pause',30),('Change path',120),('Replay',212)]):
                self.tile(x,93,77,32,t,accent=E if j==1 else S,active=j==1)
                self.arrow([(x+38,91),(x+38,62)],E if j==1 else S,.8)
            self.line([(41,53),(279,53)],S,2)
            for x in (68,158,250): self.dot(x,53,4,'#132839',E)
            self.label(160,28,'Evidence stays attached',9,M,True,True)
        elif k==10:
            for j,(t,u) in enumerate([('Customer','Request demo'),('Strategic partner','Discuss pilot'),('Accredited investor','Request meeting')]):
                self.tile(23+j*93,59,88,59,t,u,E if j==0 else S)
        elif k==11:
            for j,(t,u) in enumerate([('Verify','Recipient'),('Authorize','Scope and time'),('Disclose','Watermark'),('Revoke','Close access')]):
                x=16+j*73
                self.tile(x,67,67,51,t,u,E if j==1 else S,active=j==1)
                if j<3:self.arrow([(x+67,92),(x+73,92)],E,.6)
            self.label(160,42,'Disclosure receipt recorded',9,M,True,True)
        elif k==12:
            self.paper(100,57,120,78,'Revised blueprint',E)
            self.arrow([(98,123),(66,123),(66,49),(250,49),(250,107),(224,107)],E,1.5)
            self.label(160,28,'Commercial finding',9,M,True,True)

    def interactive(self,k):
        self.c.linearGradient(0,0,320,180,[color('#07111B'),color('#162547'),color('#090F1C')])
        self.grain(85,k+53)
        self.line([(27,24),(293,24)],'#405881',.9)
        for j in range(12):
            x=28+j*24
            self.dot(x,24,4.1 if j+1==k else 2.1,E if j+1==k else '#647B9C')
        if k==1:
            self.bulb(160,96,.80)
            self.curve((42,50),[(102,47,117,47,150,58),(217,82,251,57,285,52)],'#3C6682',.8)
        elif k==2:
            self.paper(88,47,104,103,'Venture blueprint',S,-8)
            for j,t in enumerate(['Customer','Problem','Outcome']):
                self.tile(179,116-j*26,82,21,t,accent=E if j==0 else S,active=j==0)
        elif k==3:
            self.label(160,138,'PlatFormula.One',18,W,True,True)
            for j,t in enumerate(['Education','Research','Engineering']):
                self.tile(45+j*78,64,73,48,t,accent=[E,S,S][j],active=j==0)
            self.curve((61,55),[(114,38,197,36,260,54)],'#41678F',1)
        elif k==4:
            self.line([(39,92),(279,92)],S,1.1)
            for j,t in enumerate(['Learn','Research','Validate','Engineer']):
                x=46+76*j
                self.dot(x,92,6,'#192B49',E if j==2 else S)
                self.label(x,67,t,8.5,W,True,True)
            self.tile(154,111,96,37,'Approved source','Return to chapter',E,True)
            self.arrow([(198,110),(198,100)],E)
        elif k==5:
            self.label(160,144,'LiveVibe Venture Lab Studio',13,W,True,True)
            self.shutters(119,62,82,64)
            self.arrow([(118,82),(72,82),(72,62)],S)
            self.arrow([(202,82),(246,82),(246,62)],E)
            self.label(72,49,'Platform',9,W,True,True); self.label(246,49,'Native app',9,W,True,True)
        elif k in {6,7}:
            self.device(34,68,147,77,proof=k==7)
            self.device(224,58,56,95,True,k==7,E)
            self.label(106,45,'Platform',9,W,True,True); self.label(252,45,'Native app',9,W,True,True)
            if k==6:self.rect(28,55,160,94,None,E,5,1.1)
            else:self.arrow([(182,90),(210,90)],E)
        elif k==8:
            self.label(160,142,'AvaStar DeckTech',17,W,True,True)
            for j,t in enumerate(['Product clip','Approved facts','Language track']):
                self.tile(48+j*6,45+j*23,211,23,t,accent=[S,E,S][j],active=j==1)
            self.line([(261,52),(282,52),(282,119),(261,119)],'#557CA4')
        elif k==9:
            self.rect(30,47,116,100,'#11243A','#3F5E89',6)
            self.dot(88,98,23,'#1C3E55',E)
            self.rect(80,90,5,17,W,None,1);self.rect(90,90,5,17,W,None,1)
            self.label(88,59,'Audience playback',9,M,True,True)
            for j,(t,u) in enumerate([('Show the source','Approved evidence'),('Switch pathway','Presenter cue'),('Change language','Resume marker')]):
                self.tile(158,111-j*33,131,29,t,u,E if j==0 else S,active=j==0)
        elif k==10:
            for j,(t,u) in enumerate([('Customer','Use case'),('Strategic partner','Pilot'),('Accredited investor','Private discussion')]):
                self.tile(184,119-j*35,112,30,t,u,E if j==1 else S,active=j==1)
                self.arrow([(97,96),(124,96),(144,134-j*35),(180,134-j*35)],E if j==1 else '#5075A4',.9)
            self.label(31,94,'Choose path',10,W)
        elif k==11:
            self.shutters(114,48,92,99)
            self.tile(17,80,86,41,'Founder','Approve or deny',E,True)
            self.tile(217,80,86,41,'Recipient','Scope and expiry',S)
            self.label(160,36,'Receipt and revocation',8.5,M,True,True)
        elif k==12:
            self.bulb(248,101,.48)
            self.label(27,114,'PlatFormula.One',19,W)
            self.label(27,92,'From Idea to Impact.',10.5,M,False)
            self.label(27,76,'From Seed to Scale.',10.5,M,False)
            self.curve((28,56),[(99,43,207,42,245,75)],E,1.2)

def frame(c,t,k,x,y,w):
    c.saveState(); c.translate(x,y); c.scale(w/320,w/320)
    p=c.beginPath();p.rect(0,0,320,180);c.clipPath(p,stroke=0)
    a=Art(c)
    (a.cinematic,a.workflow,a.interactive)[t-1](k)
    a.rect(.42,.42,319.16,179.16,None,'#2D4558',0,.85)
    c.restoreState()
