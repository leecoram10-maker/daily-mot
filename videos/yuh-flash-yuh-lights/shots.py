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
    im = Image.new('RGB',(330,430),(255,236,120)); d = ImageDraw.Draw(im); F = lambda z: ImageFont.truetype(LIL,z); d.rectangle((8,8,322,422),outline=(20,20,20),width=8); d.text((165,70),'FINE',font=F(96),fill=(200,20,30),anchor='mm'); d.rectangle((40,135,290,145),fill=(60,60,60)); d.text((165,240),txt,font=F(118 if len(txt)<5 else 82),fill=(20,20,20),anchor='mm'); d.text((165,360),'CHEERS!',font=F(52),fill=(90,80,40),anchor='mm')
    G = empty(); pic(im,1.0,1.3,(0,-.01,0),parent=G,emit=.15); box((0,.02,0),(1.0,.03,1.3),mat((230,210,100),.8),G,bev=0); return G
def car(loc=(0,0,0), c=(235,45,55), lights=False, driver=None):
    """little cartoon hatchback, nose towards -Y, open windows"""
    G = empty(loc); p = mat(c,.22); dk = mat((32,32,40),.6); ch = mat((205,210,220),.2,1); gl = mat((255,248,215),.2,emit=2.2 if lights else .25)
    box((0,0,1.2),(3.2,6.3,1.15),p,G,bev=.38); box((0,-2.0,1.78),(2.9,2.1,.42),p,G,bev=.18); box((0,2.55,1.9),(2.9,1.1,.5),p,G,bev=.2); box((0,.75,4.3),(2.95,3.1,.32),p,G,bev=.15); box((0,2.2,2.6),(2.7,.35,1.7),dk,G,bev=.1); box((0,.5,1.79),(2.7,3,.06),dk,G,bev=0); box((0,-.85,1.95),(2.7,.45,.4),dk,G,bev=.1)
    for q in (-1,1):
        tube([(q*1.42,-1.05,1.75),(q*1.36,-.85,3),(q*1.3,-.6,4.25)],.11,p,G); tube([(q*1.42,2.35,1.75),(q*1.36,2.25,3),(q*1.3,2.1,4.25)],.15,p,G); cyl((q*1.43,.95,1.75),(q*1.33,.95,4.25),.08,p,G); ball((q*1.72,-.95,2.15),(.24,.14,.2),p,G); ball((q*1.06,-3.08,1.45),(.42,.16,.42),ch,G); ball((q*1.06,-3.15,1.45),(.35,.14,.35),gl,G); ball((q*1.06,-3.27,1.5),(.13,.06,.16),dk,G)
        for y_ in (-2.0,2.0): cyl((q*1.2,y_,.68),(q*1.68,y_,.68),.68,mat((26,26,30),.8),G,bev=.1); cyl((q*1.66,y_,.68),(q*1.72,y_,.68),.36,ch,G)
    tube([(-.5,-3.19,1.28),(0,-3.22,1.16),(.5,-3.19,1.28)],.055,dk,G); box((0,-3.15,.72),(3.0,.22,.28),ch,G,bev=.1); sign(['ZZZ 1'],1.15,.34,(0,-3.28,.76),(250,250,240),(20,20,20),parent=G); return G
GREEN = lambda i=0: mat([(58,140,52),(74,160,58),(46,118,46)][i%3],.95,0,.8,4)
def hedge(x0, x1, y, h, d=.9, seed=1, parent=None, top=True):
    """box hedge with a lumpy outline"""
    G = empty((0,0,0),parent); random.seed(seed); box(((x0+x1)/2,y,h/2),(x1-x0,d*1.3,h),GREEN(2),G,bev=.25); n = int((x1-x0)*2.2)
    for i in range(n):
        x = x0+(i+.5)*(x1-x0)/n
        ball((x,y+random.uniform(-.1,.1),h-.05),(.42,d*.75,random.uniform(.3,.5)),GREEN(i),G,seg=18)
        for k in range(max(1,int(h*1.1))): ball((x+random.uniform(-.2,.2),y-d*.58,random.uniform(.2,h-.2)),(.42,.28,.38),GREEN(i+k),G,seg=18)
    return G
def lane(night=False, back=True):
    """country road. Front of everything is -Y"""
    if night: world((46,58,112),.95); sun((40,0,-30),1.3,(.7,.78,1)); light((-4,-12,7),(0,0,3),1500,5,(1,.93,.82)); light((5,-8,5),(0,0,3),350,4,(.75,.85,1))
    else: world((125,205,250),1); sun((48,0,-32),3.0,(1,.95,.85)); light((-4,-12,4),(0,0,2.8),900,6,(1,.96,.9))
    box((0,10,-.14),(90,60,.2),mat((92,168,62),.95,0,.5,30),bev=0); box((0,-2,-.1),(60,13,.2),mat((92,96,106),.85,0,.4,18),bev=0); [box((x*2.6,-5.4,.01),(1.5,.22,.02),WHITE(),bev=0) for x in range(-5,6)]
    if back:
        hedge(-9,9,6.2,2.3,seed=3); [ball((x,30,-2.5),(r,6,z),GREEN(i),seg=40) for i,(x,r,z) in enumerate(((-9,13,9),(8,15,10.5),(0,11,7)))]
        for x, y_, s in ((-4.6,9,1.25),(4.9,10,1.5)): cyl((x,y_,0),(x,y_,3.4*s),.28*s,mat((110,72,44),.9)); [ball((x+a*s,y_,(4.2+b)*s),c*s,GREEN(i),seg=24) for i,(a,b,c) in enumerate(((0,.6,1.25),(-.9,0,.95),(.9,.05,1)))]
        if not night: [ball((-4.6+i*6.4,40,17+i*1.5),(3.6,1,1.2),mat((255,255,255),1,emit=.6)) for i in range(3)]
def twigs(p):
    b = mat((96,62,36),.9); [(tube([(x,-.3,z),(x*1.35+.05,-.35,z+.35),(x*1.5+dx,-.35,z+.7)],[.045,.04,.02],b,p.head),[ball((x*1.45+dx*.8+q*.16,-.4,z+.5+.13*k),(.17,.05,.1),GREEN(k),p.head,(0,q*.6,0),seg=12) for k,q in enumerate((-1,1,-.3))]) for x,z,dx in ((-.62,1.2,-.1),(.5,1.35,.15),(.0,1.6,.05))]
def leaves(n, org, seed=3, at=0):
    random.seed(seed); D = [(ball((0,0,-50),(.15,.03,.09),GREEN(i),seg=8),random.uniform(-3,3),random.uniform(-2.5,.5),random.uniform(3,8),random.uniform(0,6)) for i in range(n)]
    def f(t):
        u = t-at
        for o,vx,vy,vz,p in D: o.location = (org[0]+vx*u,org[1]+vy*u,org[2]+vz*u-5.5*u*u) if 0 < u < 2 else (0,0,-50); o.rotation_euler = (p+u*7,p*2+u*5,u*4)
    return f
def steer(): return torus((0,0,0),.5,.07,mat((25,25,30),.5),None,(rad(72),0,0))
def driver(y, G, w, x, yy, z=0, **k):
    """sit a .8 scale person in a car"""
    G.location = (x,yy,z); w.location = (x,yy-.55,2.2+z); y.pose(**{**dict(loc=(x,yy+.55,-.16+z),L=(-.5,-1.15,1.0),R=(.5,-1.15,1.0)),**k})
def beams(G):
    m = mat((255,250,215),.3,emit=7); hs = [ball((q*1.06,-3.2,1.45),(.5,.2,.5),m,G) for q in (-1,1)]
    def f(a): [setattr(h,'scale',(.5*a+.001,.2*a+.001,.5*a+.001)) for h in hs]
    return f
def pulse(T, xs, w=.13): return max([1-abs((T-x-w/2)/(w/2)) if x < T < x+w else 0 for x in xs]+[0])**.4
def gun():
    """speed gun, lens towards -Y"""
    G = empty(); k = mat((40,42,50),.4); cyl((0,-.55,0),(0,.35,0),.26,k,G,.3,bev=.05); cyl((0,-.6,0),(0,-.54,0),.21,mat((90,200,255),.1,emit=.8),G); cyl((0,.1,-.15),(0,.25,-.75),.1,k,G); box((0,.05,.32),(.2,.5,.12),mat((255,205,0),.4),G); return G
def halo(): return torus((0,0,0),.62,.075,mat((255,225,90),.3,emit=1.6))
def cuffs():
    c = mat((205,210,220),.2,1); return [torus((0,0,0),.24,.05,c) for _ in (0,1)]
def confetti(n=60):
    random.seed(5); cf = [(ball((0,0,0),(.07,.02,.07),mat(random.choice([(255,210,40),(255,70,140),(80,210,240),(120,230,90)]),.5,emit=.3),seg=8),random.uniform(-3.2,3.2),random.uniform(-3.6,1),random.uniform(0,7),random.uniform(1.4,2.6)) for _ in range(n)]
    def f(t,on=True):
        for o,x,yy,z,v in cf: o.location = (x+.2*sin(t*3+z),yy,9-((z+t*v)%8)) if on else (0,0,-50); o.rotation_euler = (t*5+z,t*4,0)
    return f
def note():
    im = Image.new('RGB',(300,160),(200,150,220)); d = ImageDraw.Draw(im); d.rectangle((6,6,293,153),outline=(110,60,140),width=7); d.text((150,80),'£20',font=ImageFont.truetype(LIL,92),fill=(90,40,120),anchor='mm'); return im
MAN = dict(skin=(240,196,168),top=(120,130,150),bottom=(70,66,60),hair='grey',haircol=(190,190,195),glasses=True)
NEXT = dict(skin=(150,98,62),top=(240,120,40),haircol=(28,20,18),hair='curls',iris=(80,50,30))

def bush():
    lane(); cam = camera(); G = car((.75,.4,0)); y = Drunk(scale=.8); w = steer(); bm_ = beams(G); hedge(-5,-1.35,-1.9,2.5,.9,7); c = Cop1(); twigs(c); lf = leaves(46,(-2.3,-1.9,2.5)); l2 = leaves(24,(1.0,-3,3),9,1.56)
    def f(t, T):
        u = cl((t-.8)/.78); p = sm(t/.16); im = math.exp(-(t-1.56)*6)*sin((t-1.56)*26) if t > 1.56 else 0; hit = t > 1.56; sl = .1*sin(t*9)*hit; lf(t); l2(t); tr = .04*sin(t*40)*(t < .8)
        driver(y,G,w,.75,.4+.35*hit*(1-math.exp(-(t-1.56)*5)),0,head=(-8*hit,0,6*sin(t*22)*hit),look=(lerp(-.9,.1,hit),-.5*hit),lids=(1,1),brow=(1.1,1.1),tilt=(-1,-1),mouth='flat',amt=.9 if hit else .5); G.rotation_euler = (rad(7*im),0,0)
        a = back(u) if u < .9 else 1; z0 = lerp(-3.6,.35,back(t/.3)); c.root.scale = (.9,)*3
        c.pose(loc=(lerp(-2.45,-2.25,u)+sl*.3,lerp(-.9,-2.55,sm(u*1.3)),lerp(z0,2.72,u)+3.0*sin(pi*u)+tr+.1*im),rot=(0,lerp(0,88,sm(u*1.15))+2*sl*10,0),L=(lerp(-1.3,-.8,u),-1.0,lerp(2.5,2.3,u)),R=(lerp(1.3,.95,u),-1.0,lerp(2.5,2.4,u)),pl=(-1,0,-.5),pr=(1,0,-.5),head=(-6,lerp(0,-22,u),0),look=(0,0),lids=(1,1) if t < 1.56 else (.6,.6),brow=(1,1) if u < 1 else (0,0),tilt=(.9,.9),mouth='flat',amt=.95 if t < 1.9 else .2+.5*abs(sin(t*7)),legs=(30*sin(t*16)*(u>0),-30*sin(t*16)*(u>0)))
        bm_(pulse(T,(2.84,3.2))); q = abs(im)*.14; cam((lerp(-.5,-.05,sm(t/1.2))+q,-16.6+1.5*sm(t/3.6),4.2),(lerp(-.45,-.05,sm(t/1.2)),0,3.45),50,1.4*im)
    return f
def never():
    lane(); cam = camera(); y = Drunk(); c1, c2 = Cop1(), Cop2(); twigs(c1); h = halo(); G = car((.2,4.2,0)); cu = cuffs()
    def f(t, T):
        w = sin(t*4); hp = back((T-6.66)/.3) if T > 6.66 else 0; no = sin((T-4.1)*15)*(4.1<T<4.9 or 5.2<T<5.95); e = env(T)
        y.pose(loc=(0,-.1,.1*abs(sin(t*6))*(hp>0)), rot=(0,2*w,0), head=(-10*hp,2*w,22*no*.7), L=(-.5,-1.3,1.35+.1*w), R=(.5,-1.3,1.35+.1*w), look=(0,.4*hp), lids=(lerp(1,.9,hp),)*2, brow=(1.1,1.1), tilt=(-1,-1), mouth='smile' if hp else 'flat', amt=.1+.9*e); bpy.context.view_layer.update(); H = y.head.matrix_world.translation; h.location = H+Vector((0,0,1.55+.05*w)); h.scale = (max(.001,hp),)*3; h.rotation_euler = (rad(18),rad(6*w),0)
        for i, o in enumerate(cu): o.matrix_world = y.arm[i].h.matrix_world @ Matrix.Translation((0,0,-.08))
        c1.pose(loc=(-2.15,.3,0), rot=(0,0,20), R=(1.0,-1.2,1.5), L=(-1,-.5,.3), look=(.7,0), head=(0,0,0), lids=(.15,.15), tilt=(.9,.9), mouth='frown', amt=0); c2.pose(loc=(2.15,.3,0), rot=(0,0,-20), L=(-1.0,-1.2,1.5), R=(1,-.5,.3), look=(-.7,0), lids=(.1,.1), tilt=(.8,.8), mouth='frown'); cam((0,-14.3+1.1*sm(t/3.6),4.4),(0,0,3.95),50)
    return f
def rass():
    lane(); cam = camera(); m = LawMan(); c = Cop1(); c.root.scale = (.95,)*3; twigs(c); G = car((1.2,4.6,0))
    def f(t, T):
        e = env(T); j = abs(sin(t*9)); r = T > 9.0
        m.pose(loc=(-.95,-.9,.25*j*r), rot=(0,0,10), lean=(4,0,0), head=(6*e,6*sin(t*8),16), look=(.5,.1), L=(-1.5,-1.0,1.7+.4*sin(t*13)), R=(1.3,-1.1,1.9-.4*sin(t*13)), pl=(-1,0,-.7), pr=(1,0,-.7), lids=(1,1), brow=(1,1), tilt=(1,1), mouth='flat', amt=.15+1.2*e, point=(False,True))
        c.pose(loc=(1.75,.6,0), rot=(0,-5*r,-16), lean=(-5*r,0,0), head=(0,0,-8), L=(-.5,-1.15,1.0), R=(.5,-1.15,.95), look=(-.7,0), lids=(.1,.1) if not r else (.9,.9), brow=(.8*r,)*2, tilt=(.3,.3), mouth='frown'); cam((.05*sin(t*50)*e*r,-13.4+1.4*sm(t/2.6),4.5),(0,0,4.0),50)
    return f
def home():
    lane(back=False); box((0,18,-.09),(7.4,70,.2),mat((92,96,106),.85,0,.4,18),bev=0); cam = camera(); G = car(); y = Drunk(scale=.8); w = steer(); hs = [hedge(q*6-2.6,q*6+2.6,0,2.1,seed=i+2) for i,q in enumerate((-1,1,-1,1,-1,1))]; gr = [ball((x,40,-4),(r,6,z),GREEN(i),seg=40) for i,(x,r,z) in enumerate(((-10,15,11),(9,17,13)))]; di = empty((0,0,0),G); tube([(.95,-.9,4.1),(.95,-.95,3.5)],.015,WHITE(),di); box((.95,-.95,3.4),(.26,.26,.26),mat((255,90,160),.8),di); dn = [box((0,0,.02),(.24,2.2,.02),WHITE(),bev=0) for _ in range(6)]
    def f(t, T):
        b = .05*abs(sin(t*14)); s_ = T > 13.35
        driver(y,G,w,0,0,b,head=(0,0 if s_ else 9*sin(t*9),-26*sm((T-13.3)/.15)),look=(-.9*s_,0),lids=(lerp(.5,1,s_),)*2,brow=(1.0*s_,)*2,mouth='smile' if not s_ else 'flat',amt=.5*abs(sin(t*9)) if not s_ else .45); G.rotation_euler = (0,rad(1.5*sin(t*9)),0)
        for i, h in enumerate(hs): h.location.y = (i//2)*11+14-((t*22)%33); h.location.y += 33*(h.location.y < -11)
        for i, o in enumerate(dn): o.location = (0,-14+((i*6+t*22*-1)%36),.02)
        cam((.0,-15.8+1.3*sm(t/2),4.1),(0,0,3.3),50,.5*sin(t*14))
    return f
def trap():
    lane(); cam = camera(); c = Cop1(); c.root.scale = (1.12,)*3; twigs(c); g = gun(); g.scale = (1.5,)*3; hedge(-6,6,-2.6,3.3,.9,11); sg = empty((1.42,-3.7,0)); sg.scale = (.8,)*3; cyl((0,0,0),(0,0,2.6),.07,mat((150,155,165),.4),sg); ball((0,0,3),(.72,.05,.72),mat((215,25,35),.5),sg); ball((0,-.04,3),(.56,.05,.56),WHITE(),sg); sign(['30'],.72,.6,(0,-.11,3),(250,250,248),(20,20,20),parent=sg).hide_render = False; dk = duck((-1.6,-2.6,3.55),None,.38); random.seed(4)
    def f(t, T):
        r = back((t-.1)/.35) if t > .1 else 0; hid = sm((T-15.3)/.2)*(1-sm((T-16.3)/.15)); sh = sin(t*3.4)
        c.pose(loc=(-.1+.35*sh*hid,-1.1,lerp(-4.0,.55,r)-1.0*hid+.05*sin(t*5)), rot=(0,5*sh,0), head=(4,4*sh,14*sh), look=(.9*sin(t*3.4+.6),-.1), L=(-1.25,-1.1,1.9), R=(.9,-1.35,2.05), pr=(1,0,-.8), lids=(.95,.95) if not hid else (.3,.3), brow=(.9,.2), tilt=(-.2,.5), mouth='smirk', amt=0); g.location = handpos(c,1,(.0,-.35,.25)); g.rotation_euler = (0,0,rad(10*sh)); cam((0,-13.6+1.6*sm(t/3),5.1),(0,0,4.35),50)
    return f
def flick():
    lane(); cam = camera(); G = car(); y = Drunk(scale=.8); w = steer(); bm_ = beams(G)
    def f(t, T):
        p = pulse(T,(17.76,18.14,18.46),.2); driver(y,G,w,0,0,.03*abs(sin(t*12)),head=(0,-6,0),R=(.9,-1.15,1.25+.25*p),look=(0,0),lids=(.4,1),brow=(0,1),mouth='smirk',amt=0); bm_(p); cam((0,-12.6+.8*sm(t/1.4),3.7),(0,0,3.0),50,3*p)
    return f
def slow():
    lane(back=False); box((0,18,-.09),(7.4,70,.2),mat((92,96,106),.85,0,.4,18),bev=0); [hedge(q*6.6-2.6,q*6.6+2.6,yy_,2.1,seed=i+2) for i,(q,yy_) in enumerate((q,yy_) for yy_ in (2,8,14,20) for q in (-1,1))]; [ball((x,40,-4),(r_,6,z),GREEN(i),seg=40) for i,(x,r_,z) in enumerate(((-10,15,11),(9,17,13)))]; [ball((-4.6+i*6.4,46,17+i*1.5),(3.6,1,1.2),mat((255,255,255),1,emit=.6)) for i in range(3)]; cam = camera(); G = car((0,0,0),(60,120,235)); y = Person(scale=.8,**NEXT); w = steer(); fl = light((0,-14,3),(0,0,2.5),0,3,(1,.98,.85)); sm_ = [ball((0,0,-9),.3,mat((235,235,240),1),seg=14) for _ in range(10)]
    def f(t, T):
        b = sm((T-19.85)/.4); x0 = cl((T-18.76)/1.09); yy = lerp(15,.9,x0) if T < 19.85 else .9-1.3*(1-math.exp(-(T-19.85)*4)); nod = math.exp(-max(0,T-19.85)*4)*sin(max(0,T-19.85)*16)*(T>19.85); wv = sm((T-20.15)/.12)
        driver(y,G,w,0,yy,0,head=(10*nod,0,0),R=(lerp(.5,.95,wv),-1.2,lerp(1.0,1.75,wv)),lids=(1,1) if T < 20.1 else (.5,.5),brow=(1.0*(T<20.1),)*2,look=(0,0),mouth='smile',amt=.8 if T < 20.1 else .35); G.rotation_euler = (rad(6*nod+3*(T>19.85)*(T<20.2)),0,0); fl.data.energy = 5200*pulse(T,(18.86,19.14),.2)
        for i, o in enumerate(sm_):
            u = (T-19.85)-i*.03; o.location = ((-1,1)[i%2]*(1.9+u*1.2+.1*i),yy-1.6,.35+u*1.2) if u > 0 else (0,0,-9); o.scale = (max(.001,.18+u*.4-max(0,u-.4)*1.2),)*3
        cam((0,-14.6,3.9),(0,0,3.2),50,-2*nod)
    return f
def cape(p, c=(225,30,50)):
    nx, nz_ = 9, 10; me = bpy.data.meshes.new('cape'); V = [(0,0,0)]*(nx*nz_); me.from_pydata(V,[],[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(nz_-1) for i in range(nx-1)]); o = link(me,mat(c,.8),p.chest); so = o.modifiers.new('s','SOLIDIFY'); so.thickness = .05; torus((0,0,1.75),.5,.09,mat(c,.8),p.chest).scale = (1,.9,1)
    def f(t, a=1):
        for j in range(nz_):
            k = j/(nz_-1)
            for i in range(nx): u = i/(nx-1)*2-1; me.vertices[j*nx+i].co = (u*(.55+1.05*k)+a*1.5*k*k,.45+.9*k*a+.16*k*sin(t*9+u*4-k*5),1.85-2.9*k+a*.9*k*k+.12*k*sin(t*8+u*3))
        me.update()
    return f
def Bat():
    y = Person(skin=SK,top=(70,74,92),bottom=(40,44,60),hair=None,haircol=(74,46,28)); k = mat((28,28,40),.6); ball((0,.03,.05),(1.0,.945,1.04),k,y.head,cut=((0,0,-.13),(0,0,1))); [cyl((q*.62,.0,.7),(q*.78,.0,1.65),.27,k,y.head,.03) for q in (-1,1)]
    br = mat((250,240,120),.7); [ball((0,0,.12),(.86,.64,.42),mat((250,60,120),.7),y.chest)]; im = Image.new('RGB',(300,200),(196,150,100)); d = ImageDraw.Draw(im); d.text((150,100),'HERO',font=ImageFont.truetype(LIL,105),fill=(30,24,20),anchor='mm'); pic(im,.95,.6,(0,-.66,1.05),(rad(-6),rad(5),0),y.chest); return y, cape(y)
def signal():
    """lamp beam in the sky with a headlight on it"""
    im = Image.new('RGB',(400,400),(255,240,150)); d = ImageDraw.Draw(im); k = (40,40,60); d.pieslice((40,110,230,290),90,270,fill=k); d.rectangle((134,110,170,290),fill=k); [d.line((200,140+i*40,330,125+i*50),fill=k,width=16) for i in range(4)]
    me = bpy.data.meshes.new('d'); n = 40; me.from_pydata([(cos(i/n*2*pi),0,sin(i/n*2*pi)) for i in range(n)],[],[tuple(range(n))]); p = pic(im,1,1,(0,0,-50),emit=1.5); m = p.data.materials[0]; uv = me.uv_layers.new(); [setattr(uv.data[i],'uv',(.5+.5*cos(i/n*2*pi),.5+.5*sin(i/n*2*pi))) for i in range(n)]; return link(me,m,None,False)
def bat():
    lane(True); cam = camera(); y, cp = Bat(); G = car((0,1.2,0)); s = signal(); s.location = (5.0,14,16.9); s.scale = (2.3,)*3
    def f(t, T):
        r = back(t/.25); cp(t,1); y.pose(loc=(0,.6,lerp(3.0,4.46,r)), rot=(0,0,-8), head=(-8,0,-12), look=(-.3,.4), L=(-1.05,-.35,.35), R=(1.05,-.35,.35), pl=(-1.5,0,-.2), pr=(1.5,0,-.2), lids=(.35,.35), brow=(.2,.9), tilt=(.5,.5), mouth='smirk', amt=0); cam((-.6,-15.0+1.2*sm(t/1.5),2.5),(0,0,5.3),44,-2)
    return f
def blue():
    lane(True); cam = camera(); y, cp = Bat(); c = Cop1(); twigs(c); hedge(-7,7,3.0,2.6,.9,5); bl = [light((q*4,-5,5),(0,0,4),0,2,(.2,.4,1)) for q in (-1,1)]
    def f(t, T):
        k = sm((t-.35)/.5); g = sm((T-23.2)/.12); cp(t*.5,lerp(.6,0,sm(t/.4))); tr = .025*sin(t*60)*g
        c.pose(loc=(1.35,1.4,lerp(-7.0,.55,k)), rot=(0,0,8), head=(8,0,10), look=(-.6,-.3), L=(lerp(-.9,-1.0,g),-1.35,lerp(1.2,1.55,g)), R=(1.1,-.9,1.2), lids=(.35,.35), tilt=(1,1), mouth='smirk')
        y.pose(loc=(-.55+tr,-.6,0), head=(0,0,lerp(0,24,sm((T-23.35)/.2))), look=(lerp(0,.95,sm((T-22.7)/.1)),0), L=(-1.05,-.35,.35), R=(1.05,-.35,.35), lids=(lerp(.35,1,sm((T-22.9)/.1)),)*2, brow=(1.1*sm((T-22.9)/.1),)*2, tilt=(lerp(.5,-1,sm((T-22.9)/.1)),)*2, mouth='smirk' if T < 22.9 else 'frown', amt=.0 if T < 23.3 else .5); [setattr(l.data,'energy',1100*max(0,sin(t*13+i*pi))*(T>22.3)) for i,l in enumerate(bl)]; cam((.1,-12.8+1.4*sm(t/1.6),4.9),(.1,0,4.4),50)
    return f
def van():
    """side of a speed camera van with an open hatch"""
    G = empty(); w = mat((212,220,232),.5); yl, bu = mat((240,235,40),.4), mat((30,70,190),.4)
    box((0,0,1.75),(8.4,.3,2.7),w,G,bev=.1); box((0,0,7.3),(8.4,.3,1.3),w,G,bev=.1); [box((q*3.2,0,4.8),(2.0,.3,3.8),w,G,bev=.1) for q in (-1,1)]; box((0,2.6,4.5),(8.4,.2,7),mat((70,80,105),.8),G,bev=0); box((0,1.3,.9),(8.4,2.6,.3),mat((70,80,105),.8),G,bev=0)
    for i in range(10):
        for j in (0,1): box((-3.78+i*.84,-.17,.95+j*.56),(.84,.04,.56),(yl,bu)[(i+j)%2],G,bev=0)
    sign(['SPEED CAMERA'],3.9,.62,(0,-.18,2.5),(244,246,250),(30,60,160),parent=G); box((0,-.25,3.08),(4.6,.55,.16),mat((60,64,76),.5),G); [cyl((q*2.6,-.35,.55),(q*2.6,.3,.55),.75,mat((26,26,30),.8),G,bev=.1) for q in (-1,1)]; [cyl((q*2.6,-.42,.55),(q*2.6,-.34,.55),.4,mat((205,210,220),.2,1),G) for q in (-1,1)]
    H = empty((0,-.15,6.7),G); box((0,-1.1,0),(4.3,2.1,.14),w,H,bev=.05); return G, H
def law():
    lane(); cam = camera(); G, H = van(); m = LawMan(scale=.9); cm = gun(); cm.scale = (1.5,)*3; tp = [cyl((1.55,-.3,3.1),(1.55+q*.3,-.3,3.1),.03,BLACK()) for q in (-1,1)]; cyl((1.55,-.25,3.1),(1.55,-.25,3.75),.07,BLACK()); cm.location = (1.55,-.3,4.1); lamp = [ball((q*.9,-.1,8.15),(.5,.3,.25),mat((40,90,255),.2,emit=2.5)) for q in (-1,1)]; fl = light((1.5,-3,5),(0,0,4.5),0,1.5)
    def f(t, T):
        o = back((t-.02)/.3); H.rotation_euler = (rad(lerp(85,-12,o)),0,0); r = back((t-.15)/.35) if t > .15 else 0; e = env(T); ob = T > 26.9
        m.pose(loc=(-.35,1.6,lerp(-3.2,.85,r)), head=(5*e,5*sin(t*2),6*sin(t*1.5)), L=(-1.0,-1.25,1.55+.3*abs(sin(t*3.2))), R=(1.0,-1.25,1.2+.2*sin(t*2.6)) if not ob else (1.1,-1.3,1.9+.12*sin(t*9)), point=(False,ob), lids=(.6*blink(t,2),)*2, brow=(.5*e+.2,)*2, tilt=(.3*ob,)*2, mouth='flat', amt=.1+1.2*e); cm.rotation_euler = (0,0,rad(-14+12*sin(t*1.7))); fl.data.energy = 900*pulse(T,(24.7,26.5),.14); [setattr(l,'scale',((.5,.3,.25) if sin(t*11+i*pi) > 0 else (.38,.22,.18))) for i,l in enumerate(lamp)]; cam((0,-15.2+1.7*sm(t/4.3),5.0),(0,0,4.6),50)
    return f
def fine():
    lane(); cam = camera(); y = Drunk(); c = Cop1(); twigs(c); tk = ticket('£1,000'); tk.scale = (1.9,)*3; G = car((1.8,5,0))
    def f(t, T):
        a = back(t/.25); s_ = math.exp(-max(0,T-28.72)*7)*(T>28.72); w = sin(t*5)
        c.pose(loc=(lerp(-5,-1.75,a),.2,0), rot=(0,0,16), R=(1.15,-1.3,1.55+.2*s_), L=(-1,-.5,.3), look=(.7,0), lids=(.15,.15), tilt=(.9,.9), mouth='smirk'); tk.location = handpos(c,1,(.42,-.55,.35)); tk.rotation_euler = (0,rad(3*w+7*s_),0)
        y.pose(loc=(1.75,.3,0), rot=(0,4*s_,-14), head=(-6,0,-10), look=(-.8,-.3), L=(-1.0,-.7,2.55), R=(1.0,-.7,2.55), pl=(-1,0,0), pr=(1,0,0), lids=(1,1), brow=(1.1,1.1), tilt=(-1,-1), mouth='flat', amt=.45+.5*(T>28.7)*abs(sin(t*6))); cam((.06*s_*sin(t*70),-13.6+1.0*sm(t/2),4.5),(0,0,4.0),50)
    return f
def gavel(m):
    gv = empty((0,0,.3)); gv.parent = m.arm[1].h; br = mat((130,70,34),.35); cyl((0,0,-.4),(0,0,.8),.075,br,gv); cyl((0,-.45,.85),(0,.45,.85),.3,br,gv,bev=.06); [torus((0,y_,.85),.3,.04,GOLD(),gv,(rad(90),0,0)) for y_ in (-.35,.35)]; return gv
def dock(wd, x=-1.3): box((x,-2.5,1.0),(2.5,.2,2.0),wd); box((x,-2.5,2.05),(2.7,.35,.14),mat((150,92,54),.4))
def guilty():
    wd = courtset(); cam = camera(); m = LawMan(); gv = gavel(m); y = Person(scale=.95,**MAN); box((1.05,.1,1.5),(3.6,1.2,3.0),wd); box((1.05,.1,3.05),(3.9,1.5,.2),mat((150,92,54),.4)); dock(wd)
    def f(t, T):
        X = 32.46; e = env(T); h = sm((T-X+.5)/.3) if T < X-.1 else 1-sm((T-X+.1)/.1); im = math.exp(-(T-X)*8) if T > X else 0; q = .15*im*sin(t*80); k = T > X
        m.pose(loc=(1.05,1.4,1.0), rot=(0,0,-8), head=(5*e,4*sin(t*2),-14), look=(-.6,-.4), L=(-1.1,-1.3,1.5), R=(lerp(1.2,1.5,h),lerp(-1.3,-.7,h),lerp(1.45,2.4,h)), pr=(1,.3,lerp(.5,-.6,h)), lids=(.5,.5), brow=(.1,.6), tilt=(.5,.5), mouth='flat', amt=.1+1.15*e); gv.rotation_euler = (rad(lerp(25,-10,h)),0,0)
        y.pose(loc=(-1.35,-1.3,.12*im), rot=(0,0,10), head=(0,3*sin(t*3),lerp(18,0,k)), look=(.5*(not k),.2), L=(-.45,-1.2,1.2) if not k else (-.9,-.95,2.5), R=(.45,-1.2,1.2) if not k else (.9,-.95,2.5), lids=(.9,.9) if not k else (1,1), brow=(.5+.6*k,)*2, tilt=(-1,-1), mouth='smile' if not k else 'flat', amt=.9*k); cam((q,-14.4+1.3*sm(t/2.7),4.8+q),(0,0,4.1),50)
    return f
def cost():
    courtset(); cam = camera(); y = Person(**MAN); wl = empty(); lb = mat((120,74,40),.6); box((0,0,0),(1.0,.1,.62),lb,wl,bev=.04); box((0,-.03,.32),(1.0,.3,.06),lb,wl); im = note(); N_ = [pic(im,.95,.5,(0,0,-50),emit=.2) for _ in range(14)]; mo = empty(); [ball((q*.16,0,0),(.17,.03,.12),mat((200,190,170),.9),mo,(0,q*.5,0),seg=10) for q in (-1,1)]
    def f(t, T):
        w = sin(t*6); y.pose(loc=(0,-.2,0), rot=(0,2*w,0), head=(10,2*w,0), look=(0,-.7 if T < 34.7 else .1), L=(-.42,-1.25,1.35), R=(.42,-1.25,1.35), lids=(1,1), brow=(1.1,1.1), tilt=(-1,-1), mouth='frown', amt=0 if T > 34.9 or T < 33.5 else .7); q = (handpos(y,0)+handpos(y,1))/2+Vector((0,-.3,.1)); wl.location = q; wl.rotation_euler = (0,rad(4*w),0)
        for i, o in enumerate(N_):
            u = T-33.25-i*.1; o.location = (q.x+(-1,1)[i%2]*(.35+u*(2.0+.4*(i%4))),q.y+.1-u*.4,q.z+.3+u*3.0) if 0 < u < 2.4 else (0,0,-50); o.rotation_euler = (.5*sin(u*6+i),u*3+i,.5*sin(u*5))
        v = T-34.85; mo.location = (q.x+.5*sin(v*6),q.y-.3,q.z+.4+1.1*v) if v > 0 else (0,0,-50); mo.scale = (1.5*(.5+.5*abs(sin(t*30))),1.5,1.5); cam((0,-12.6+1.2*sm(t/2.4),4.5),(0,0,4.0),50)
    return f
def lorrym(loc=(0,0,0)):
    G = empty(loc); p = mat((30,150,110),.3); k = mat((30,32,40),.4); ch = mat((210,215,225),.2,1); box((0,0,3.6),(4.9,3,5.4),p,G,bev=.25); box((0,-1.5,4.6),(4.3,.12,1.9),mat((120,190,225),.1),G); box((0,-1.52,2.3),(3.0,.12,1.5),k,G); [box((0,-1.6,1.75+i*.28),(2.8,.08,.1),ch,G) for i in range(5)]; box((0,-1.55,1.0),(5.1,.4,.5),ch,G,bev=.1); [ball((q*1.95,-1.62,1.75),(.36,.14,.36),mat((255,248,215),.2,emit=1.2),G) for q in (-1,1)]; [cyl((q*2.0,-.6,.7),(q*2.5,-.6,.7),.72,mat((26,26,30),.8),G,bev=.1) for q in (-1,1)]; box((0,5,4.6),(5.2,7,6.8),mat((245,245,240),.5),G); sign(['BIG TINGS LTD'],4.0,.62,(0,-1.58,6.0),(30,150,110),(255,230,90),parent=G); [cyl((q*2.2,1.2,5),(q*2.2,1.2,8.6),.13,ch,G) for q in (-1,1)]; return G
def lorry():
    lane(); cam = camera(); G = lorrym((0,3.2,0)); y = Person(skin=(232,170,140),top=(235,70,50),bottom=(60,80,130),hat='bucket',haircol=(70,44,26),tash=True,belly=1.22); cf = confetti(70); h = light((0,-3,8),(0,0,3),0,3)
    def f(t, T):
        X = 38.1; win = T > X; d = sin(t*9.5); j = abs(sin(t*9.5)); cf(t,win); k = .6 if not win else 1
        y.pose(loc=(.75*sin(t*4.75)*k,-1.2,.35*j*k), rot=(0,9*d*k,18*sin(t*4.75)), lean=(0,-7*d,0), head=(0,8*d,0), L=(-1.25,-.9,1.7+.7*d) if not win else (-1.0,-.5,2.75-.2*j), R=(1.25,-.9,1.7-.7*d) if not win else (1.0,-.5,2.75-.2*j), pl=(-1,0,-.5), pr=(1,0,-.5), lids=(.3,.3) if not win else (-1,-1), brow=(.8,.8), mouth='smile', amt=.1 if not win else .9, legs=(28*d,-28*d)); G.location.z = .05*j; cam((0,-14.2+1.0*sm(t/3),4.4),(0,0,4.0),50,1.5*d*win)
    return f
def prove():
    lane(); cam = camera(); c1, c2 = Cop1(), Cop2(); twigs(c1); g = gun(); g.scale = (1.3,)*3; G = car((.1,4.4,0))
    def f(t, T):
        s_ = sm((T-39.5)/.2); sh = .12*abs(sin(t*6))*s_; n = sin(t*9)*s_
        c1.pose(loc=(-1.3,-.2,sh), rot=(0,0,8), head=(8*(1-s_),0,lerp(20,14*n,s_)), look=(.5*(1-s_),-.5*(1-s_)), L=(lerp(-.7,-1.45,s_),-1.1,lerp(1.1,1.65,s_)), R=(lerp(.55,1.1,s_),-1.2,lerp(1.45,1.6,s_)), pl=(-1,0,-.6), pr=(1,0,-.6), lids=(.9,.9), brow=(1,.3+.7*s_), tilt=(-.6,-.6), mouth='frown', amt=0); g.location = handpos(c1,1,(0,-.3,.3)); g.rotation_euler = (0,rad(12*sin(t*16)*(1-s_)),rad(-40))
        c2.pose(loc=(1.5,-.1,sh*.8), rot=(0,0,-8), head=(6*(1-s_),0,lerp(-20,-14*n,s_)), look=(-.6*(1-s_),-.4*(1-s_)), L=(lerp(-.6,-1.2,s_),-1.1,lerp(1.0,1.65,s_)), R=(lerp(.6,1.45,s_),-1.1,lerp(1.0,1.65,s_)), pl=(-1,0,-.6), pr=(1,0,-.6), lids=(.8,.8), brow=(.3+.7*s_,1), tilt=(-.6,-.6), mouth='frown', amt=0); cam((0,-13.2+1.0*sm(t/2.3),4.5),(0,0,4.0),50)
    return f
def argue():
    lane(); cam = camera(); y = Drunk(); c = Cop1(); twigs(c); G = car((0,0,0),(60,120,235)); d = Person(scale=.8,**NEXT); w = steer(); tk = ticket('£1,000'); cu = cuffs()
    def f(t, T):
        X = 43.34; x = lerp(3.2,-1.6,t/3.04); G.rotation_euler = (0,0,rad(-30)); 
        d.pose(loc=(x+.25,3.05,-.16),rot=(0,0,-18),L=(-.5,-1.15,1.0),R=(1.0,-1.1,1.9+.25*sin(t*9)),head=(0,8*sin(t*4),0),lids=(.5,.5),mouth='smile',amt=.55); G.location = (x,2.6,.04*abs(sin(t*9))); w.location = (x-.25,2.1,2.2)
        s_ = sm((T-42.5)/.2); hit = T > X; im = math.exp(-(T-X)*8) if hit else 0
        y.pose(loc=(.2,-1.9,0), rot=(0,0,-4), head=(-16*im,0,lerp(28,0,s_)), look=(lerp(.8,0,s_),.1+.5*hit), L=(-.5,-1.3,1.15), R=(.5,-1.3,1.15), lids=(1,1) if not hit else (.9,.9), brow=(1,1), tilt=(-1,-1), mouth='flat' if not hit else 'frown', amt=.15+.7*env(T)*(not hit))
        for i, o in enumerate(cu): o.matrix_world = y.arm[i].h.matrix_world @ Matrix.Translation((0,0,-.08))
        a = back((T-42.55)/.25) if T > 42.55 else 0; c.pose(loc=(lerp(-5,-2.0,a),-1.5,0), rot=(0,0,24), R=(lerp(1.0,1.2,sm((T-43.1)/.2)),-1.3,lerp(1.4,2.3,sm((T-43.1)/.2))), L=(-1,-.5,.3), look=(.7,.1), lids=(.1,.1), tilt=(.9,.9), mouth='smirk'); bpy.context.view_layer.update(); H = y.head.matrix_world.translation
        tk.location = handpos(c,1,(.1,-.4,.3)) if not hit else H+Vector((.05,-1.12,.72)); tk.rotation_euler = (0,rad(4 if not hit else -7),0); tk.scale = (.95 if not hit else .8,)*3; cam((.08*im*sin(t*70),-15.2+1.0*sm(t/3),4.4),(0,0,3.85),50)
    return f
def end():
    lane(); cam = camera(); m = LawMan(); y = Drunk(scale=.92); c = Cop1(); twigs(c); hedge(-7,7,2.6,3.3,.9,13); cu = cuffs()
    def f(t, T):
        e = env(T); pk = back((T-46.55)/.25) if T > 46.55 else 0
        m.pose(loc=(-1.0,-.4,0), rot=(0,0,6), head=(4*e,4*sin(t*1.8),(-14 if T<45.45 else 14)*sm(abs(T-45.45)*5)*(44.7<T<46.6)), L=(-1.25,-1.15,1.9) if T < 45.45 else (-1.05,-1.2,1.1), R=(1.0,-1.2,1.1) if T < 45.45 else (1.2,-1.25,1.9), look=(0,.05), lids=(.5*blink(t+.4,1.9),)*2, brow=(.1,1.0), tilt=(.3,-.2), mouth='smirk', amt=.05+1.1*e)
        y.pose(loc=(1.65,-.1,0), rot=(0,0,-8), head=(0,3*sin(t*2),-10-12*pk), look=(-.3,.2), L=(-.45,-1.3,1.15), R=(.45,-1.3,1.15), lids=(1,1), brow=(1,1), tilt=(-1,-1), mouth='frown', amt=.5*pk)
        for i, o in enumerate(cu): o.matrix_world = y.arm[i].h.matrix_world @ Matrix.Translation((0,0,-.08))
        c.pose(loc=(.55,4.0,lerp(-2.2,.75,pk)), look=(.8*sin(t*5),-.2), lids=(1,1), brow=(.9,.9), L=(-1,-.6,1), R=(1,-.6,1), mouth='smirk'); cam((0,-13.6+1.0*sm(t/3.5),4.6),(0,0,4.15),50)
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
upd = globals()[name](); [setattr(m_.cycles,"emission_sampling","NONE") for m_ in bpy.data.materials]; setup(int(720*A.scale), int(1280*A.scale), A.spp); os.makedirs(A.out, exist_ok=True)
fr = list(range(n0,n1))
if A.still: fr = [n0+int((i+.5)*(n1-n0)/A.still) for i in range(A.still)]
p, q = map(int,A.part.split('/')); fr = fr[p::q]; t0 = time.time()
for f in fr:
    o = f'{A.out}/{f:05d}.jpg'
    if os.path.exists(o) and not A.still: continue
    upd((f-n0)/FPS, f/FPS); bpy.context.scene.render.filepath = o+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(o+'.tmp.jpg', o)
print('SHOT', name, len(fr), 'frames', round((time.time()-t0)/max(1,len(fr)),2), 's/frame', flush=True)
