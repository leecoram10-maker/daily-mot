"""python shots.py SHOT OUTDIR [--still N] [--scale .5] : renders one shot (or N evenly spaced stills)"""
import sys, os, math, random, time, json, argparse
DIR = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [DIR, DIR+'/../nuh-yuh-money']
import lib as L, bpy
from lib import *
zip_ = zip
from timing import SHOTS, FPS
ap = argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('out'); ap.add_argument('--still', type=int, default=0); ap.add_argument('--scale', type=float, default=1); ap.add_argument('--spp', type=int, default=8); ap.add_argument('--part', default='0/1'); A = ap.parse_args()
ENV = json.load(open(DIR+'/env.json'))
env = lambda T: ENV[min(len(ENV)-1, max(0, int(T*FPS)))]
sin, cos, pi = math.sin, math.cos, math.pi
cl = lambda x, a=0, b=1: max(a, min(b, x))
sm = lambda x: (lambda q: q*q*(3-2*q))(cl(x))
lerp = lambda a, b, k: a+(b-a)*k
def back(x): x = cl(x); return 1+2.70158*(x-1)**3+1.70158*(x-1)**2
def drop(t, h=9):  # falls in, squashes, settles: returns height, squash
    if t < 0: return 50, 1
    if t < .16: return h*(1-(t/.16)**2), 1
    q = t-.16; return 0, 1-.28*math.exp(-q*9)*cos(q*26)
blink = lambda t, k=2.3: -1 if (t % k) < .1 else 1
SK = (236,178,140)
def You(**k): return Person(**{**dict(skin=SK, haircol=(74,46,28)), **k})
def YouTub(**k): return You(bare=True, trunks=True, bottom=(240,80,140), chain=True, **{**dict(hat='bucket'), **k})
def Cop1(): return Person(skin=(240,190,160), top=(215,245,40), bottom=(28,30,44), hat='bobby', hivis=True, tash=True, haircol=(150,80,30), belly=1.12)
def Cop2(): return Person(skin=(116,72,46), top=(215,245,40), bottom=(28,30,44), hat='wpc', hivis=True, hair='bun', haircol=(25,18,16), iris=(80,50,30))

def handpos(p, i, off=(0,0,0)):
    bpy.context.view_layer.update(); return p.arm[i].h.matrix_world.translation + Vector(off)
def Drunk(**k): return You(**{**dict(top=(70,150,150), bottom=(50,60,100)), **k})
def pint(loc=(0,0,0), full=True, s=1):
    G = empty(loc); G.scale = (s,)*3; gl = mat((205,225,235),.1); cyl((0,0,0),(0,0,.1),.2,gl,G)
    if full: cyl((0,0,.08),(0,0,.62),.2,mat((240,150,20),.15,emit=.15),G,.26); cyl((0,0,.6),(0,0,.76),.265,mat((255,250,235),.8),G,.275); [ball((cos(a)*.15,sin(a)*.15,.77),.11,mat((255,250,235),.8),G,seg=12) for a in (0,1.3,2.6,3.9,5.2)]
    else: cyl((0,0,.08),(0,0,.74),.2,mat((205,225,232),.08),G,.27); cyl((0,0,.72),(0,0,.755),.235,mat((120,140,150),.2),G)
    torus((.33,0,.42),.17,.045,gl,G,(rad(90),0,0)); return G
def ticket(txt='£200'):
    im = Image.new('RGB',(330,430),(255,236,120)); d = ImageDraw.Draw(im); F = lambda z: ImageFont.truetype(LIL,z); d.rectangle((8,8,322,422),outline=(20,20,20),width=8); d.text((165,70),'FINE',font=F(96),fill=(200,20,30),anchor='mm'); d.rectangle((40,135,290,145),fill=(60,60,60)); d.text((165,240),txt,font=F(118),fill=(20,20,20),anchor='mm'); d.text((165,360),'CHEERS!',font=F(52),fill=(90,80,40),anchor='mm')
    G = empty(); pic(im,1.0,1.3,(0,-.01,0),parent=G,emit=.15); box((0,.02,0),(1.0,.03,1.3),mat((230,210,100),.8),G,bev=0); return G
def pub(bar=True, z0=0):
    """inside the Dizzy Duck"""
    world((255,205,150),.42); wd, wl = mat((104,58,32),.5,0,.2,3), mat((150,90,50),.45,0,.2,4); gr = mat((24,92,70),.9); box((0,4,4),(24,.2,16),gr,bev=0); box((0,0,-.1),(24,14,.2),mat((132,44,44),.95,0,.4,12),bev=0); box((0,3.86,1.4),(24,.1,2.8),wd,bev=0); [box((x*1.5,3.8,1.4),(1.2,.06,2.2),wl) for x in range(-4,5)]; box((0,3.8,2.85),(24,.16,.16),wl)
    light((-4,-9,8),(0,0,3.5),820,4,(1,.88,.7)); light((4,-5,7),(0,0,3),260,3,(1,.75,.5)); light((0,2,9),(0,0,4),260,2,(1,.85,.6))
    if bar:
        for z in (4.7,6.1): box((0,3.55,z),(6.4,.5,.12),wl)
        random.seed(6); cs = [(40,120,60),(150,40,30),(230,170,40),(60,90,170),(120,70,30),(200,200,210),(120,40,120)]
        for z in (4.76,6.16):
            for i in range(13): x = -2.9+i*.48; c = mat(random.choice(cs),.1); h = random.uniform(.55,.8); cyl((x,3.5,z),(x,3.5,z+h),.14,c,seg=14); cyl((x,3.5,z+h),(x,3.5,z+h+.25),.055,c,seg=10)
        sign(['THE DIZZY DUCK'],4.0,.8,(0,3.75,7.75),(130,20,30),(255,210,80))
    else:
        db_ = empty((-1.75,3.8,6.3)); [cyl((0,-.03*i,0),(0,-.03*i-.05,0),r_,mat(c,.8),db_) for i,(r_,c) in enumerate(((.95,(20,20,20)),(.8,(235,225,190)),(.62,(200,40,40)),(.46,(235,225,190)),(.3,(30,120,60)),(.12,(210,30,30))))]; [cyl((a,-.2,b),(a+.05,-.75,b+.1),.03,mat((255,200,0)),db_) for a,b in ((.1,.05),(.4,.35),(-.35,.2))]
        return sign(['NO SINGING','NO CRYING'],1.7,1.1,(1.75,3.78,6.4),(245,235,205),(120,30,20))
def counter(y=-1.5, z=2.5):
    wd = mat((104,58,32),.5,0,.2,3); box((0,y,z/2),(9,1.3,z),wd); [box((x*1.5,y-.67,z/2),(1.2,.05,z*.7),mat((150,90,50),.45,0,.2,4)) for x in range(-3,4)]; box((0,y,z+.06),(9.2,1.6,.16),mat((170,100,55),.25,0,.1,4)); torus_ = cyl((-4.5,y-.85,.5),(4.5,y-.85,.5),.07,GOLD())
def pumps(x=1.55, y=-1.4, z=2.64):
    for i, c in enumerate(((200,30,40),(30,120,70),(30,60,150))): cyl((x+i*.42,y,z),(x+i*.42,y,z+.4),.1,GOLD()); cyl((x+i*.42,y,z+.4),(x+i*.42,y,z+1.15),.09,mat(c,.25),None,.13)
def pubfront(night=True, lamp=True):
    world((40,50,100) if night else (125,205,250), .95 if night else 1); (sun((40,0,-30),1.3,(.65,.75,1)) if night else sun((48,0,-32),3,(1,.95,.85))); light((-4,-12,6),(0,0,3),1500,5,(1,.92,.8)); light((0,1,6.4),(0,-1,0),300 if lamp else 0,2.5,(1,.75,.4))
    box((0,6,-.1),(60,40,.2),mat((84,88,98),.85,0,.4,18),bev=0); box((0,3.0,.07),(60,3,.2),mat((150,150,155),.9)); box((0,5,5),(26,.5,12),brick((150,66,48),(128,54,40)),bev=0); gr = mat((20,80,60),.5); box((0,4.7,2.4),(9.4,.3,4.8),gr)
    w = mat((255,205,110),.3,emit=1.3)
    for q in (-1,1): box((q*2.75,4.5,2.9),(2.2,.12,2.4),mat((240,225,190),.5)); box((q*2.75,4.45,2.9),(1.9,.12,2.1),w); [box((q*2.75+k*.48,4.38,2.9),(.07,.08,2.1),mat((240,225,190),.5),bev=0) for k in (-1,0,1)]
    box((0,4.5,1.9),(1.9,.14,3.8),mat((110,40,30),.5)); [cyl((.6,4.4,1.8),(.6,4.25,1.8),.1,GOLD())]; sign(['THE DIZZY DUCK'],6.2,1.15,(0,4.45,5.5),(130,20,30),(255,210,80),emit=.35); [box((q*2.4,4.7,8.2),(1.5,.2,2),WHITE()) for q in (-1,1)]; [box((q*2.4,4.58,8.2),(1.2,.1,1.7),mat((90,120,160),.2,emit=.2)) for q in (-1,1)]
    if night: random.seed(3)

def carry():
    pubfront(); cam = camera(); c1, c2, y = Cop1(), Cop2(), Drunk(scale=.86); p = pint(s=1.15); drops = splash(14,(0,0,0),3,.7,2.2,.8,(.03,.06)); hl = [light((q*4,-4,5),(0,0,3),0,2,c) for q,c in ((-1,(.3,.5,1)),(1,(.3,.5,1)))]
    def f(t, T):
        w = sin(t*13); h = abs(sin(t*6.5)); x = lerp(.55,-.5,t/3.06); e = env(T)
        y.pose(loc=(x-2.05,-.5,2.32+.16*h), rot=(0,90+3*w,0), head=(6*w,-14+6*sin(t*9),10*w), L=(-1.95,-.35,1.0+.15*sin(t*8)), R=(.9,-.9,.55+.2*w), legs=(24*w,-24*w), mouth='flat', amt=.55+.6*abs(sin(t*10)), lids=(.15,.5), brow=(.3,1), cross=10)
        c1.pose(loc=(x-1.35,.95,.14*h), rot=(0,0,6), L=(-.75,-1.3,.02), R=(.75,-1.3,.02), head=(0,4*w,14), look=(.5,-.2), tilt=(.8,.8), mouth='frown', legs=(22*w,-22*w), lids=(.4,.4))
        c2.pose(loc=(x+1.2,.95,.14*h), rot=(0,0,-6), L=(-.75,-1.3,.02), R=(.75,-1.3,.02), head=(0,-4*w,10), look=(.3,-.3), tilt=(.7,.7), mouth='frown', legs=(-22*w,22*w), lids=(.4,.4))
        q = handpos(y,0,(.0,-.12,-.1)); p.location = q; p.rotation_euler = (0,.35*sin(t*8),0); [setattr(l.data,'energy',260*max(0,sin(t*8+i*pi))) for i, l in enumerate(hl)]
        cam((.1*w,-15.8+1.4*sm(t/3),3.9),(0,0,3.35),50,1.2*sin(t*6.5))
    return f
def innocent():
    nd = pub(False); cam = camera(); y = Drunk(); b = Person(skin=(214,150,120),top=(30,30,36),bottom=(40,40,46),hair=None,haircol=(60,35,20),tash=True,scale=1.22,belly=1.15); p = pint(s=1.15)
    def f(t, T):
        w = sin(t*4.5); k = sm((t-.1)/.3); pu = sm(abs(t-1.5)*4)
        b.pose(loc=(1.0,.5,0), rot=(0,2*w,-10), head=(0,4*w,-12), L=(-1.0,-.7,.9), R=(1.0,-.6,.6), lids=(.1,.1), tilt=(.7,.7), mouth='frown', look=(-.7,-.25))
        y.pose(loc=(-1.05,-.5,0), rot=(0,5+5*w,14), head=(0,14+8*w,0), R=(1.75,-.35,1.75), L=(-1.3,-.9,1.35+.1*w), lids=(.15,.3), cross=9, brow=(.6,.9), mouth='smile', amt=.2+.7*env(T)); p.location = handpos(y,0,(0,-.15,-.1)); p.rotation_euler = (0,.12*w,0)
        nd.location.x = .1; u = t-2.2; nd.rotation_euler = (0,0 if u<0 else rad(38*min(1,u*5)+6*sin(u*18)*math.exp(-u*3)),0); nd.location.z = 7.75-(0 if u < .32 else 9*(u-.32)**2)
        cam((.3*sin(t),-12.8+.8*sm(t/2.8),4.6),(0,0,4.15),50,1.5*w)
    return f
def swaying():
    pub(True); cam = camera(); y = Drunk(); counter(); p = pint(s=1.2); [pint((x,-1.75,2.64),False,.9) for x in (-2.0,-1.45,1.7)]
    def f(t, T):
        w = sin(t*3.4); y.pose(loc=(.12*w,-.0,.15), rot=(0,5*w,0), head=(4*sin(t*2.2),-12*w,6*w), L=(-1.1,-1.3,1.15), R=(1.15,-1.15,1.5+.12*w), lids=(.0+.2*w,.45), cross=20, brow=(.1,1.1), mouth='smile', amt=.1+.9*env(T)); p.location = handpos(y,1,(0,-.15,-.1)); p.rotation_euler = (0,-.2*w,0); cam((0,-10.3+1.2*sm(t/2.2),4.9),(0,0,4.55),50,3*w)
    return f
def where():
    pub(True); cam = camera(); m = LawMan(); counter(); pumps(); [pint((x,-1.7,2.64),True,.9) for x in (-2.0,-1.4)]
    def f(t, T):
        e = env(T); w = sin(t*11); m.pose(loc=(0,.1,.3), lean=(5,0,0), head=(6*e,5*sin(t*7),0), L=(-1.75,-.9,1.9+.18*w), R=(1.75,-.9,1.9-.18*w), pl=(-1,0,-.7), pr=(1,0,-.7), lids=(1,1), brow=(1,1), tilt=(.9,.9), mouth='flat', amt=.15+1.2*e); cam((0,-11+1.6*sm(t/1.6),4.9),(0,0,4.6),50,-2+1.5*sin(t*4))
    return f
def library():
    cam = camera(); world((225,215,195),.5); wd = mat((110,66,38),.6,0,.2,3); box((0,4,4),(24,.2,16),wd,bev=0); box((0,0,-.1),(24,14,.2),mat((60,80,70),.95),bev=0); light((-4,-9,8),(0,0,3.5),850,4,(1,.95,.85)); light((5,-4,7),(0,0,3),250,3); random.seed(9); cs = [(170,40,40),(40,80,150),(40,120,80),(220,180,60),(110,60,130),(210,200,180)]
    for z in range(5):
        box((0,3.5,2.2+z*1.5),(7.4,.8,.12),mat((140,86,50),.5)); x = -3.5
        while x < 3.5: v = random.uniform(.16,.3); h = random.uniform(.85,1.2); box((x+v/2,3.4,2.26+z*1.5+h/2),(v*.94,.6,h),mat(random.choice(cs),.7),rot=(0,0,0),bev=.02); x += v
    sign(['SILENCE'],3.2,.9,(0,3.0,8.1),(245,240,225),(30,30,30)); y = Drunk(); l = Person(skin=(238,190,160),top=(120,90,140),hair='bun',haircol=(150,150,155),glasses=True,scale=.95); box((0,-1.4,1.0),(7,1.8,2.1),wd); box((0,-1.4,2.1),(7.3,2.1,.15),mat((160,100,60),.4)); p = pint(s=1.2); [box((-2.1+.05*i,-1.5,2.26+i*.2),(.9,.65,.18),mat(cs[i],.7),rot=(0,0,.15*i)) for i in range(3)]
    def f(t, T):
        k = back((t-.3)/.25); w = sin(t*4); y.pose(loc=(-.85,0,-.1), rot=(0,4*w,8), head=(0,-8*w,0), L=(-.9,-1.2,1.0), R=(1.0,-1.1,1.75), cross=14, lids=(.1,.4), brow=(.3,1), mouth='smile', amt=.9); p.location = handpos(y,1,(0,-.15,-.1)); p.rotation_euler = (0,-.3+.1*w,0)
        l.pose(loc=(lerp(4.2,1.35,k),.3,.05), rot=(0,0,-16), head=(4,0,-10), L=(-.28,-1.35,2.2), point=(True,False), pl=(-1,0,-.5), R=(1,-.5,.3), look=(-.8,0), lids=(.3,.3), tilt=(1,1), mouth='frown'); cam((0,-12.2+.6*t,4.9),(0,0,4.35),50)
    return f
def one():
    pub(True); cam = camera(); y = Drunk(); counter(.4); m = LawMan(scale=.9); cl_ = ball((0,0,0),(.3,.14,.24),WHITE()); g = pint(None or (0,0,0),False,1); 
    def f(t, T):
        e = env(T); k = sm(t/.75); w = sin(t*12)*(1-k); o = back((t-1.15)/.25) if t > 1.15 else 0
        y.pose(loc=(lerp(-4.2,-.95,k),-1.5,.08*abs(w)), rot=(0,0,lerp(60,16,k)), legs=(26*w,-26*w), R=(1.25,-1.0,lerp(.3,2.15,o)), pr=(1,0,-.9), point=(False,o>.3), L=(-1.1,-.3,.2), lids=(.7*blink(t,1.3),)*2, brow=(.5,.5), mouth='smile', amt=.7*e*(t>.9), look=(.25*k,0), head=(0,5*o,0))
        m.pose(loc=(1.35,1.6,.25), rot=(0,0,-10), head=(3,-5,-10), look=(-.7,-.1), lids=(.0,.35), brow=(-.1,.9), tilt=(.4,-.2), mouth='smirk', L=(-.35+.1*sin(t*14),-1.35,1.5), R=(.55,-1.35,1.35)); g.location = handpos(m,1,(-.1,-.2,-.1)); cl_.location = handpos(m,0,(0,-.1,.1))
        cam((0,-13.4+.9*sm(t/2.2),4.7),(0,0,4.0),50)
    return f
def nine():
    pub(False); cam = camera(); y = Drunk(); G = empty((.75,.4,0)); red = mat((190,20,40),.3); box((0,0,1.2),(2.3,1.4,2.4),red,G,bev=.1); box((0,.1,3.9),(2.3,1.2,3.0),red,G,bev=.1); box((0,-.6,2.5),(2.3,.9,.3),mat((255,200,40),.25,.6),G,rot=(rad(18),0,0))
    im = Image.new('RGB',(600,420),(20,20,40)); d = ImageDraw.Draw(im); F = ImageFont.truetype(LIL,210)
    for i in range(3): d.rounded_rectangle((20+i*193,60,196+i*193,360),20,fill=(255,250,235)); d.text((108+i*193,214),'7' if i<2 else '£',font=F,fill=(210,20,40) if i<2 else (20,140,60),anchor='mm')
    pic(im,1.95,1.3,(0,-.56,3.5),parent=G,emit=.9); tp = sign(['MEGA','MUMMY'],2.1,1.15,(0,-.56,4.8),(255,200,30),(190,20,40),parent=G,emit=.8); lam = [mat((255,220,60),.3,emit=.01+i*.001) for i in (1,2)]; [ball((q*1.08,-.55,3.0+i*.42),.1,lam[i%2],G,seg=12) for q in (-1,1) for i in range(6)]; [cyl((x,-.95,2.66),(x,-.98,2.74),.14,mat(c,.3,emit=.5),G) for x,c in ((-.6,(40,200,90)),(0,(255,80,40)),(.6,(60,120,255)))]; gl = light((.4,-2.6,3.4),(-.8,-.6,4),5,2,(1,.75,.5)); box((-1.5,-2.9,.9),(3.2,1.3,1.9),mat((104,58,32),.5,0,.2,3)); ps = [pint((-2.75+.42*(i%5)+.2*(i//5),-2.75-.35*(i//5)+.3,1.86),False,.72) for i in range(9)]
    def f(t, T):
        w = sin(t*3); k = sm((t-1.1)/.35); e = env(T); kiss = (t > 3.0)*abs(sin((t-3.0)*6))
        y.pose(loc=(lerp(-1.5,-.72,k),-.35,0), rot=(0,lerp(6*w,11+2*w,k),lerp(0,-10,k)), head=(0,lerp(8*w,16,k),lerp(10,16,k)), L=(lerp(-1.2,.3,k),lerp(-.5,-1.35,k),lerp(.4,1.0,k)), R=(lerp(1.2,1.75,k),-.9,lerp(.9,1.75,k)), pl=(-1,-.5,-.6), pr=(1,-.5,-.4), lids=(lerp(.2,-1,k),lerp(.4,-1,k)), cross=12*(1-k), brow=(.8,.8), tilt=(-.8,-.8), mouth='smile', amt=.8*e*(t<3.1) if kiss < .2 else .25)
        for i, l in enumerate(lam): l.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .2+2.2*(sin(t*9+i*pi) > 0)
        for i, o in enumerate(ps): o.scale = (.72*(back((t-.05-i*.085)/.15) if t > .05+i*.085 else .001),)*3
        cam((lerp(-.3,.2,t/3.9),-12.9+1.4*sm(t/3.9),4.6),(0,0,3.75),50,1.5*w)
    return f
def police():
    pub(False); cam = camera(); c1, c2 = Cop1(), Cop2(); wd = mat((120,66,36),.45,0,.2,3); dr = []; box((0,2.2,7.3),(6.1,.6,.5),wd); box((0,2.95,4),(7,.1,8.4),mat((24,36,84),1,emit=.35)); ball((1.5,2.8,6.0),(.3,.05,.3),mat((255,245,210),.5,emit=2)); [box((q*4.95,2.3,5),(4,.3,10),mat((24,92,70),.9)) for q in (-1,1)]; box((0,2.36,9.5),(6.2,.3,4),mat((24,92,70),.9)); [box((q*2.75,2.2,3.5),(.5,.4,7.2),wd) for q in (-1,1)]
    for q in (-1,1): g = empty((q*2.5,2.2,0)); box((-q*1.22,0,3.0),(2.4,.14,5.2),mat((150,40,34),.4),g); box((-q*1.22,-.02,4.2),(1.5,.16,1.6),mat((190,215,230),.15,emit=.2),g); dr.append(g)
    bl = [light((q*3,3.5,5),(0,0,3),0,2,(.25,.45,1)) for q in (-1,1)]; sil = light((0,2.7,5.8),(0,-3,3),500,2,(.8,.9,1))
    def f(t, T):
        k = sm((t-.1)/1.15); w = sin(t*11)*(1-sm((t-1.1)/.2)); o = back(t/.3)*78
        for g, q in zip_(dr,(-1,1)): g.rotation_euler = (0,0,rad(-q*(-o)))
        for i, (c, x) in enumerate(((c1,-1.05),(c2,1.05))):
            s_ = 1 if i else -1; c.pose(loc=(x,lerp(1.9,-1.0,k),.1*abs(w)), rot=(0,2*w*s_,0), legs=(26*w*s_,-26*w*s_), L=(-1.2,-.2+.5*w,.1) if t < 1.25 or i else (-1.0,-.75,.1), R=(1.2,-.2-.5*w,.1), lids=(.1,.1), tilt=(.9,.9), mouth='frown', look=(.3*-s_*(t>1.3),0), head=(0,0,0))
        for i, l in enumerate(bl): l.data.energy = 350*max(0,sin(t*8+i*pi))
        cam((0,-12.6-.3*k,2.9+.9*k),(0,0,3.6),50)
    return f
def law():
    wd = courtset(); cam = camera(); m = LawMan(); box((0,-1.6,1.3),(4.4,1.5,2.6),wd); box((0,-1.6,2.65),(4.8,1.8,.2),mat((150,92,54),.4)); g = empty((0,0,.3)); g.parent = m.arm[1].h; br = mat((130,70,34),.35); cyl((0,0,-.4),(0,0,.8),.075,br,g); cyl((0,-.45,.85),(0,.45,.85),.3,br,g,bev=.06); [torus((0,y_,.85),.3,.04,GOLD(),g,(rad(90),0,0)) for y_ in (-.35,.35)]; cyl((.95,-1.9,2.75),(.95,-1.9,2.9),.5,br); pint((-1.75,-1.7,2.74),True,.95)
    X = 24.02-21.22
    def f(t, T):
        e = env(T); h = 1-sm((t-X+.12)/.12) if t < X else sm((t-X)/.3); h = h if t > X-.3 else 1; im = math.exp(-(t-X)*9) if t >= X else 0; q = .16*im*sin(t*80)
        m.pose(loc=(0,0,.35), lean=(5*(1-h),0,0), head=(5*e,5*sin(t*2),6*sin(t*1.4)), R=(lerp(1.0,1.75,h),lerp(-1.25,-.7,h),lerp(1.5,2.3,h)), L=(-1.0,-1.3,1.35+.35*abs(sin(t*3))), lids=(.6*blink(t,2),)*2, brow=(.5*e+.2,)*2, mouth='flat', amt=.1+1.2*e, pr=(1,.3,lerp(.5,-.6,h))); g.rotation_euler = (rad(lerp(25,-10,h)),0,0); cam((q,-12.6+1.5*sm(t/3.4),5.0+q),(0,0,4.9),50)
    return f
def old():
    world((230,220,200),.6); light((-4,-9,8),(0,0,3.5),800,4); sun((45,0,-30),1.2); cam = camera(); box((0,6,-.1),(60,40,.2),mat((120,118,112),.9,0,.8,5),bev=0); box((0,5,5),(26,.5,12),brick((120,90,80),(100,76,66)),bev=0); [box((q*2.5,4.7,4.6),(1.9,.1,2.4),WHITE()) for q in (-1,1)]; [box((q*2.5,4.62,4.6),(1.6,.1,2.1),mat((70,80,90),.2)) for q in (-1,1)]; sign(['GIN 1d'],2.4,1.0,(.5,4.6,7.3),(40,30,30),(240,230,200)); cyl((-2.55,2.8,0),(-2.55,2.8,6.4),.1,BLACK()); box((-2.55,2.8,6.9),(.7,.7,.9),mat((255,240,190),.3,emit=1.2)); cyl((-2.55,2.8,7.3),(-2.55,2.8,7.8),.55,BLACK(),None,.05)
    c = Person(skin=(240,200,175),top=(30,34,50),bottom=(26,28,40),hat='bobby',tash=True,haircol=(70,50,40),belly=1.25); v = Person(top=(110,80,70),bottom=(70,66,70),hair='mop',haircol=(110,80,50),tash=True); hat = empty((0,0,.72),v.head); k_ = mat((26,24,28),.5); cyl((0,0,0),(0,0,.08),1.35,k_,hat); cyl((0,0,.05),(0,0,1.35),.85,k_,hat,.92); cyl((0,0,.1),(0,0,.32),.9,mat((130,40,40),.6),hat); [ball((0,-.6,1.3-.3*i),.06,mat((215,215,220),.2,1),c.chest,seg=12) for i in range(4)]; p = pint(s=1.15)
    def f(t, T):
        w = sin(t*3.6); v.pose(loc=(-1.1,-.3,0), rot=(0,6*w,10), head=(0,-10*w,8), L=(-1.3,-.9,1.6), R=(1.0,-.6,.5), cross=18, lids=(.1,.5), brow=(.2,1), mouth='smile', amt=.5+.3*w); hat.rotation_euler = (0,rad(14+6*w),0); p.location = handpos(v,0,(0,-.15,-.1)); p.rotation_euler = (0,.2*w,0)
        c.pose(loc=(1.2,.1,0), rot=(0,0,-22), head=(0,0,-10), L=(-1.75,-.55,1.75), R=(1.0,-1.1,1.1+.3*abs(sin(t*9))), look=(-.8,0), lids=(.2,.2), tilt=(1,1), mouth='frown', amt=.35*abs(sin(t*7))); cam((.3*sin(t),-13.2+.9*sm(t/2.3),4.4),(0,0,3.95),50)
    return f
def fine():
    pub(True); cam = camera(); y = Drunk(); c = Cop2(); tk = ticket(); counter(1.4,2.5)
    def f(t, T):
        k = back((t-.35)/.25) if t > .35 else 0; w = sin(t*3.5); y.pose(loc=(-1.0,-.6,0), rot=(0,4*w,12), head=(0,-6*w,4), L=(-1.1,-.6,.4), R=(.6,-1.2,.8), look=(.5,-.2), lids=(lerp(.2,1,k),lerp(.4,1,k)), cross=14*(1-k), brow=(1.2*k,1.2*k), tilt=(-.8*k,-.8*k), mouth='flat' if k else 'smile', amt=.9*k)
        c.pose(loc=(1.25,-.2,0), rot=(0,0,-24), head=(0,4*w,-8), L=(lerp(-.8,-.85,k),-1.45,lerp(.6,1.35,k)), R=(1.0,-.5,.3), look=(-.7,0), lids=(.1,.1), mouth='smirk', tilt=(.5,.5)); tk.location = handpos(c,0,(-.05,-.28,-.15)); tk.scale = (max(.01,k),)*3; tk.rotation_euler = (rad(-5),rad(6*sin(t*9)),0); cam((0,-12.9+1.2*sm(t/2),4.4),(0,0,3.95),50)
    return f
def cowm():
    G = empty(); w, k, pk = mat((248,246,240),.6), mat((30,26,26),.6), mat((245,165,170),.5); B = empty((0,0,2.35),G); ball((0,.5,0),(1.25,2.0,1.2),w,B); [ball((x,y_,z),s_,k,B) for x,y_,z,s_ in ((.8,-.3,.45,.62),(-.95,.6,.2,.6),(.9,1.4,-.1,.6),(-.2,1.2,1.0,.5),(-.75,-.85,.35,.38))]; ball((0,1.2,-1.1),(.5,.45,.35),pk,B)
    L_ = [empty((q*.7,y_,1.6),G) for y_ in (-.6,1.7) for q in (-1,1)]; [(cyl((0,0,.1),(0,0,-1.35),.3,w,l,.24),cyl((0,0,-1.3),(0,0,-1.6),.27,k,l)) for l in L_]
    H = empty((0,-1.9,3.5),G); ball((0,.0,.15),(.8,.72,.85),w,H); ball((.42,-.1,.35),(.42,.55,.5),k,H); ball((0,-.42,-.45),(.72,.58,.5),pk,H); [ball((q*.25,-.95,-.4),(.1,.06,.14),mat((120,50,60)),H,seg=12) for q in (-1,1)]; [ball((q*1.0,.1,.4),(.48,.14,.24),w if q<0 else k,H,(0,rad(q*18),0)) for q in (-1,1)]; [tube([(q*.4,.1,.85),(q*.65,.1,1.1),(q*.6,.0,1.4)],[.14,.11,.03],mat((235,220,180),.4),H) for q in (-1,1)]; ey = Eyes(H,[(q*.33,-.6,.3) for q in (-1,1)],.26,mat((200,190,185),.6),(60,40,25),(30,26,26)); cyl((-.1,-.2,-1.0),(.1,-.2,-1.0),.05,k,H); torus((0,.15,-.75),.62,.07,mat((170,40,40),.6),H,(rad(25),0,0)); cyl((0,-.5,-1.35),(0,-.5,-1.0),.26,GOLD(),H,.14); tube([(-.3,-.95,-.68),(0,-1.02,-.74),(.3,-.95,-.68)],.03,mat((120,50,60)),H); tl = tube([(0,2.4,.4),(.5,2.7,.2),(.7,2.7,-.6)],[.09,.07,.12],k,B); return G, H, L_, ey, B
def cow():
    pubfront(lamp=False); cam = camera(); G, H, L_, ey, B = cowm(); y = Drunk(legs=True); c = Cop1(); p = pint(s=1.15); bl = [light((q*4,-3,6),(0,0,3),0,2,(.25,.45,1)) for q in (-1,1)]
    def f(t, T):
        w = sin(t*5); wk = sm(t/.9); G.location = (-.15,lerp(3.0,-.2,wk),0); G.rotation_euler = (0,0,rad(18)); [setattr(l,'rotation_euler',(rad(18*sin(t*9+i*pi/2*3)*(1-sm((t-.8)/.2))),0,0)) for i, l in enumerate(L_)]; H.rotation_euler = (rad(4*sin(t*4)),rad(5*w),rad(-16*sm((t-1.5)/.2))); ey.set((.9*sm((t-1.5)/.2),0),(.75*blink(t,1.4),)*2,(.3,.9),(-.3,-.3))
        y.pose(loc=(-.35,lerp(3.3,.1,wk)+.35,2.15+.05*abs(w)), rot=(0,7*w,16), head=(0,-12*w,0), L=(-1.5,-.5,2.0+.1*w), R=(.7,-1.1,.55), legs=(0,0), cross=16, lids=(.1,.4), brow=(.4,1), mouth='smile', amt=1); y.leg[0].rotation_euler = (rad(20),rad(62),0); y.leg[1].rotation_euler = (rad(20),rad(-62),0); p.location = handpos(y,0,(0,-.15,-.1)); p.rotation_euler = (0,.25*w,0)
        k = back((t-1.45)/.3) if t > 1.45 else 0; c.pose(loc=(lerp(5,1.95,k),-1.5,0), rot=(0,0,-30), L=(-1.3,-.9,1.75), R=(.9,-.5,.3), look=(-.8,.3), tilt=(1,1), lids=(.3,.3), mouth='frown', amt=.5*abs(sin(t*8))); [setattr(l.data,'energy',260*max(0,sin(t*8+i*pi))) for i, l in enumerate(bl)]
        cam((0,-16.4+.9*sm(t/3),4.5),(0,0,4.1),50)
    return f
def barman():
    pub(True); cam = camera(); counter(); pumps(1.35); m = LawMan(); y = Drunk(); p = pint(s=1.15); e1 = [pint((-2.3+.3*i,-1.95+.2*(i%2),2.64),False,.72) for i in range(3)]
    def f(t, T):
        e = env(T); c = sm((t-3.3)/.25); w = sin(t*4); sl = sm((t-2.2)/.5)
        m.pose(loc=(.75,.35,.3), rot=(0,0,lerp(8,0,c)), head=(2*e-3*c,-4*(1-c),lerp(-12,0,c)+14*sin(t*6)*c*(t<4.3)), R=(1.15,-1.35,lerp(1.5+.35*abs(sin(t*3.2))*(t<2),2.0,c)), L=(lerp(-.8,-1.3,c),lerp(-1.4,-1.0,c),lerp(1.25,2.0,c)), look=(lerp(-.7,0,c)+.8*sin(t*6)*c*(t<4.3),0), lids=(lerp(.0,1,c),lerp(.4,1,c)), brow=(lerp(-.1,1.1,c),lerp(.9,1.1,c)), tilt=(lerp(.5,-.9,c),lerp(-.2,-.9,c)), mouth='smirk' if c < .5 else 'frown', amt=(.1+.9*e)*(1-c)+.35*c)
        y.pose(loc=(-1.75,-3.1,-.35), rot=(0,7+4*w,-165), head=(0,8*w,0), R=(.9,-1.1,1.5), L=(-1,-.5,.4)); p.location = (lerp(.1,-1.15,sl),-1.85,2.64) if t < 2.9 else (-1.15,-1.85,2.64+.0); cam((0,-12.6+1.4*sm(t/5),5.1),(.1,0,4.5),50)
    return f
def argue():
    pubfront(); cam = camera(); y = Drunk(); m = LawMan(scale=.9); c = Cop1(); p = pint(s=1.2); tk = ticket()
    def f(t, T):
        a = back((t-.1)/.25) if t > .1 else 0; b = back((t-1.75)/.25) if t > 1.75 else 0; s_ = sm((t-1.75)/.2); w = sin(t*4); z = math.exp(-max(0,t-2.9)*3) if t > 2.9 else 0
        m.pose(loc=(lerp(-4.8,-2.1,a),-.35,0), rot=(0,0,26), R=(1.25,-1.15,1.45), L=(-1,-.5,.3), look=(.7,0), lids=(.1,.4), brow=(0,.8), mouth='smile', amt=.5*env(T)*(t<1.7)); p.location = handpos(m,1,(.1,-.15,-.05))
        c.pose(loc=(lerp(4.8,2.1,b),-.35,0), rot=(0,0,-26), L=(-1.25,-1.15,1.35), R=(1,-.5,.3), look=(-.7,0), lids=(.1,.1), tilt=(.9,.9), mouth='frown'); tk.location = handpos(c,0,(-.1,-.5,.15)); tk.rotation_euler = (0,rad(5*sin(t*9)),0)
        y.pose(loc=(0,.7,0), rot=(0,3*w,0), head=(-4*s_*(t>2.9),4*w,lerp(-24,24,s_) if t < 2.9 else 0), L=(lerp(-1.2,-1.45,s_),-1.0,lerp(1.5,1.7,s_)), R=(1.45,-.9,lerp(.6,1.7,s_)), look=(lerp(-.8,.8,s_) if t < 2.9 else 0,0), lids=(.5,.7) if t < 1.75 else (1,1), cross=6*(1-s_), brow=(.5+.7*s_,)*2, tilt=(-.3,-.3) if s_<.5 else (-1,-1), mouth='smile' if s_ < .5 else 'flat', amt=.5*a*(1-s_)+s_*(.3+.9*env(T))); cam((0,-14.0+1.0*sm(t/3.5),4.3),(0,0,3.85),50)
    return f
def end():
    pub(True); cam = camera(); m = LawMan(); p = pint(s=1.25); box((0,-1.9,1.1),(4.6,1.6,2.2),mat((104,58,32),.5,0,.2,3)); box((0,-1.9,2.25),(5.0,1.9,.16),mat((170,100,55),.25,0,.1,4)); [pint((x,-1.9+.25*(i%2),2.33),False,.8) for i,x in enumerate((-2.0,-1.5,1.8))]; c1, c2, y = Cop1(), Cop2(), Drunk(scale=.86); fm = mat((255,250,238),.9); random.seed(4); fo = [ball((x+random.uniform(-.02,.02),-1.2+.38*abs(x),-.40-.42*abs(x)**1.3+dz),random.uniform(.085,.125),fm,m.head,seg=12) for x in (-.4,-.3,-.2,-.1,0,.1,.2,.3,.4) for dz in (0,.09)]; duck((1.35,-2.1,2.33),None,.28)
    def f(t, T):
        e = env(T); dk = sm((t-.1)/.2)*(1-sm((t-.6)/.2)); [setattr(o,'hide_render',t<.55) for o in fo]; w = sin(t*13)
        m.pose(loc=(0,-.1,.1), head=(-10*dk+4*e,-5+6*sin(t*1.8),(-14 if t<1.55 else 14)*sm(abs(t-1.55)*5)*(t<2.9)*(1-dk)), R=(lerp(1.35,.55,dk),-1.25,lerp(1.5,2.05,dk)), L=(-1.1,-1.25,1.0), look=(0,.05), lids=(.1,.5), brow=(.1,1.0), tilt=(.3,-.2), mouth='smirk', amt=.05+1.1*e*(t>.6)); p.location = handpos(m,1,(-.05,-.18,-.1)); p.rotation_euler = (rad(-25*dk),-.25*dk,0)
        x = lerp(-6.5,6.5,cl((t-.3)/3.6)); h = abs(sin(t*6.5)); y.pose(loc=(x-2.05,2.1,2.9+.14*h), rot=(0,90+3*w,0), L=(-1.9,-.35,1.55), R=(.9,-.9,.5), legs=(24*w,-24*w), mouth='flat', amt=.9, lids=(.3,.8), brow=(.5,1), cross=8); [c.pose(loc=(x+q,3.0,.5+.14*h), L=(-.75,-1,.1), R=(.75,-1,.1), tilt=(.8,.8), mouth='frown', legs=(20*w,-20*w)) for c,q in ((c1,-1.35),(c2,1.2))]
        cam((0,-12.3+1.2*sm(t/4),4.7),(0,0,4.1),50)
    return f
def wheel():
    world((255,190,0),1.0); cam = camera(); light((-4,-9,6),(0,0,4),700,4,(1,.96,.88)); light((5,-7,3),(0,0,4),250,4); light((0,5,6),(0,0,4),700,3); m = LawMan()
    box((0,6,4),(40,.2,30),mat((255,190,0),1,emit=.35),bev=0); w = empty((0,5,4.6)); [box((sin(a)*9,0,cos(a)*9),(1.6,.05,18),mat((240,150,0),1,emit=.25),w,(0,a,0),0) for a in [i*pi/8 for i in range(16)]]
    def f(t, T):
        a = -t*19; w.rotation_euler = (0,-t*2.4,0); e = env(T)
        m.pose(loc=(0,0,0), lean=(4,0,0), rot=(0,3*sin(t*20),0), head=(6*e,5*sin(t*13),0), R=(1.25+.6*cos(a),-1.2,2.0+.6*sin(a)), L=(-1.25-.6*cos(a),-1.2,2.0+.6*sin(a)), lids=(1,1), brow=(.9,.9), tilt=(.7,.7), mouth='flat', amt=.35+1.1*e, point=(True,True))
        cam((0,-11+2.2*back(t/.25)*.8,4.3),(0,0,4.15),50,3*sin(t*11))
    return f
def courtset():
    world((120,95,75),.6); wd = mat((120,70,40),.5,0,.2,3); box((0,4,5),(24,.3,14),mat((140,84,48),.6,0,.2,3),bev=0); [box((x*2.4,3.8,5.5),(1.9,.12,7),wd) for x in range(-3,4)]; box((0,0,-.1),(24,14,.2),mat((110,30,36),.95),bev=0); light((-4,-9,8),(0,0,4),900,4,(1,.93,.82)); light((5,-4,7),(0,0,3),250,3,(.8,.85,1)); light((0,3,9),(0,0,4),350,2)
    return wd
name, a, b = next(s for s in SHOTS if s[0] == A.shot)
n0, n1 = round(a*FPS), round(b*FPS); L.reset()
for k in ('S','col','M'): globals()[k] = getattr(L,k)
upd = globals()[name](); setup(int(720*A.scale), int(1280*A.scale), A.spp); os.makedirs(A.out, exist_ok=True)
fr = list(range(n0,n1))
if A.still: fr = [n0+int((i+.5)*(n1-n0)/A.still) for i in range(A.still)]
p, q = map(int,A.part.split('/')); fr = fr[p::q]; t0 = time.time()
for f in fr:
    o = f'{A.out}/{f:05d}.jpg'
    if os.path.exists(o) and not A.still: continue
    upd((f-n0)/FPS, f/FPS); bpy.context.scene.render.filepath = o+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(o+'.tmp.jpg', o)
print('SHOT', name, len(fr), 'frames', round((time.time()-t0)/max(1,len(fr)),2), 's/frame', flush=True)
