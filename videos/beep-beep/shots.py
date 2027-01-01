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
def car(loc=(0,0,0), c=(235,45,55), lights=False, driver=None):
    """little cartoon hatchback, nose towards -Y, open windows"""
    G = empty(loc); p = mat(c,.22); dk = mat((32,32,40),.6); ch = mat((205,210,220),.2,1); gl = mat((255,248,215),.2,emit=2.2 if lights else .25)
    box((0,0,1.2),(3.2,6.3,1.15),p,G,bev=.38); box((0,-2.0,1.78),(2.9,2.1,.42),p,G,bev=.18); box((0,2.55,1.9),(2.9,1.1,.5),p,G,bev=.2); box((0,.75,4.3),(2.95,3.1,.32),p,G,bev=.15); box((0,2.2,2.6),(2.7,.35,1.7),dk,G,bev=.1); box((0,.5,1.79),(2.7,3,.06),dk,G,bev=0); box((0,-.85,1.95),(2.7,.45,.4),dk,G,bev=.1)
    for q in (-1,1):
        tube([(q*1.42,-1.05,1.75),(q*1.36,-.85,3),(q*1.3,-.6,4.25)],.11,p,G); tube([(q*1.42,2.35,1.75),(q*1.36,2.25,3),(q*1.3,2.1,4.25)],.15,p,G); cyl((q*1.43,.95,1.75),(q*1.33,.95,4.25),.08,p,G); ball((q*1.72,-.95,2.15),(.24,.14,.2),p,G); ball((q*1.06,-3.08,1.45),(.42,.16,.42),ch,G); ball((q*1.06,-3.15,1.45),(.35,.14,.35),gl,G); ball((q*1.06,-3.27,1.5),(.13,.06,.16),dk,G)
        for y_ in (-2.0,2.0): cyl((q*1.2,y_,.68),(q*1.68,y_,.68),.68,mat((26,26,30),.8),G,bev=.1); cyl((q*1.66,y_,.68),(q*1.72,y_,.68),.36,ch,G)
    tube([(-.5,-3.19,1.28),(0,-3.22,1.16),(.5,-3.19,1.28)],.055,dk,G); box((0,-3.15,.72),(3.0,.22,.28),ch,G,bev=.1); sign(['ZZZ 1'],1.15,.34,(0,-3.28,.76),(250,250,240),(20,20,20),parent=G); return G
def steer(): return torus((0,0,0),.5,.07,mat((25,25,30),.5),None,(rad(72),0,0))
def driver(y, G, w, x, yy, z=0, **k):
    """sit a .8 scale person in a car"""
    G.location = (x,yy,z); w.location = (x,yy-.55,2.2+z); y.pose(**{**dict(loc=(x,yy+.55,-.16+z),L=(-.5,-1.15,1.0),R=(.5,-1.15,1.0)),**k})
def cuffs():
    c = mat((205,210,220),.2,1); return [torus((0,0,0),.24,.05,c) for _ in (0,1)]
NEXT = dict(skin=(150,98,62),top=(240,120,40),haircol=(28,20,18),hair='curls',iris=(80,50,30))
def gavel(m):
    gv = empty((0,0,.3)); gv.parent = m.arm[1].h; br = mat((130,70,34),.35); cyl((0,0,-.4),(0,0,.8),.075,br,gv); cyl((0,-.45,.85),(0,.45,.85),.3,br,gv,bev=.06); [torus((0,y_,.85),.3,.04,GOLD(),gv,(rad(90),0,0)) for y_ in (-.35,.35)]; return gv
def dock(wd, x=-1.3): box((x,-2.5,1.0),(2.5,.2,2.0),wd); box((x,-2.5,2.05),(2.7,.35,.14),mat((150,92,54),.4))
GRAN = dict(skin=(244,206,182),top=(150,90,190),bottom=(90,70,120),hair='bun',haircol=(205,205,212),glasses=True)
SUIT = dict(skin=(226,170,130),top=(44,58,96),bottom=(44,58,96),haircol=(30,24,22))
CURL = dict(skin=(150,98,62),top=(255,196,30),bottom=(60,70,110),haircol=(28,20,18),hair='curls',iris=(80,50,30))
MUM = dict(skin=(238,186,150),top=(230,80,90),bottom=(50,70,120),hair='bob',haircol=(120,66,34))
KID1 = dict(skin=(238,186,150),top=(60,150,220),bottom=(50,55,80),haircol=(120,66,34),scale=.62)
KID2 = dict(skin=(238,186,150),top=(90,200,110),bottom=(50,55,80),haircol=(140,80,40),hair='bob',scale=.55)
LAD = dict(skin=(244,200,170),top=(110,112,124),bottom=(50,55,70),haircol=(196,100,40))
def copcar(loc=(0,0,0)):
    G = car(loc,(244,246,250)); [box((-1.6*0+q*1.62,-2.2+i*.9,1.25+j*.36),(.05,.9,.36),mat((240,235,40),.4) if (i+j)%2 else mat((30,70,190),.4),G,bev=0) for q in (-1,1) for i in range(6) for j in (0,1)]; box((0,-3.17,1.06),(2.0,.05,.26),mat((240,235,40),.4),G,bev=0); sign(['POLICE'],1.7,.34,(0,-3.03,1.95),(250,250,250),(30,60,170),parent=G); box((0,.6,4.55),(2.1,.5,.14),BLACK(),G); lm = [ball((q*.62,.6,4.75),(.42,.25,.24),mat((40,90,255),.2,emit=2.8),G) for q in (-1,1)]
    def f(t): [setattr(l,'scale',(.42,.25,.24) if sin(t*12+i*pi) > 0 else (.3,.18,.14)) for i,l in enumerate(lm)]
    return G, f
def blues(at=((-4,-5,5),(4,-5,5))):
    b = [light(p,(0,0,4),0,2,(.2,.4,1)) for p in at]
    def f(t, on=1): [setattr(l.data,'energy',1000*on*max(0,sin(t*13+i*pi))) for i,l in enumerate(b)]
    return f
def hold(o, p, i, off=(0,0,0), rot=(0,0,0)): o.location = handpos(p,i,off); o.rotation_euler = [rad(a) for a in rot]
def snug(y, cu):
    bpy.context.view_layer.update()
    for i, o in enumerate(cu): o.matrix_world = y.arm[i].h.matrix_world @ Matrix.Translation((0,0,-.08))
GOWN = (226,40,120)
def Law(gown=True):
    """Di Law Man in a dressing gown and bunny slippers"""
    if gown: k = ((24,24,30),.7,0,0,8,0); M.pop(k,None); M[k] = mat(GOWN,.95,0,.4,9)
    m = LawMan()
    if gown:
        M.pop(k); torus((0,.05,.35),1.06,.1,mat((255,214,60),.8),m.chest).scale = (1,.84,1); [tube([(.25,-.98,.35),(.3+q*.12,-1.15,.0),(.34+q*.2,-1.25,-.45)],.07,mat((255,214,60),.8),m.chest) for q in (-1,1)]; f = mat((252,240,246),1,0,.6,12); p = mat((255,150,190),.8)
        for q in (-1,1):
            G = empty((q*.62,-1.5,-1.3),m.chest); ball((0,0,0),(.42,.6,.32),f,G); [(ball((e*.17,-.1,.55),(.1,.08,.4),f,G,(0,rad(e*12),0)),ball((e*.17,-.17,.55),(.05,.04,.28),p,G,(0,rad(e*12),0)),ball((e*.16,-.5,.16),.06,BLACK(),G,seg=12)) for e in (-1,1)]; ball((0,-.6,.05),.07,p,G,seg=12)
    return m
def rollers(p, c=(255,110,170)):
    a = mat(c,.5); b = mat((255,200,225),.5)
    for x,z,y in ((-.55,.86,-.42),(0,1.02,-.42),(.55,.86,-.42),(-.3,1.12,.0),(.32,1.12,.0),(-.92,.5,-.25),(.92,.5,-.25)): cyl((x-.22,y,z),(x+.22,y,z),.19,a,p.head,bev=.04); cyl((x-.25,y,z),(x-.21,y,z),.2,b,p.head); cyl((x+.21,y,z),(x+.25,y,z),.2,b,p.head)
NITE = {**GRAN,'top':(150,200,250),'bottom':(150,200,250)}
def Gran(**k):
    g = Person(**{**NITE,**k}); rollers(g); k.get('legs',True) and cyl((0,0,-1.0),(0,0,.7),.98,mat((150,200,250),.85),g.chest,.66); ball((0,-.64,1.5),(.12,.06,.1),mat((255,110,170),.6),g.chest); return g
def cap_(p, c=(70,110,220)):
    a = mat(c,.85); cyl((0,.02,.5),(0,.02,.74),1.0,WHITE(),p.head,.97,.08); tube([(0,.02,.7),(.1,.02,1.3),(.7,0,1.7),(1.25,-.1,1.2)],[.93,.66,.34,.1],a,p.head); ball((1.27,-.1,1.1),.2,WHITE(),p.head)
def pin():
    G = empty(); w = mat((222,170,110),.5); cyl((0,0,-.6),(0,0,.6),.21,w,G,bev=.05); [cyl((0,0,q*.6),(0,0,q*.95),.08,mat((180,60,50),.4),G) for q in (-1,1)]; return G
def cat():
    G = empty(); c = mat((245,150,50),.8); d = mat((214,110,30),.8); ball((0,.5,0),(.42,.75,.4),c,G); ball((0,-.35,.3),.45,c,G); [(cyl((q*.27,-.35,.62),(q*.33,-.35,.95),.16,c,G,.01),ball((q*.17,-.74,.4),(.13,.06,.15),WHITE(),G),ball((q*.17,-.8,.4),.06,BLACK(),G,seg=12)) for q in (-1,1)]; ball((0,-.78,.15),(.1,.05,.14),mat((70,16,20),.6),G)
    [cyl((q*.3,y_,-.1),(q*.75,y_*1.5,-.35),.1,c,G) for q in (-1,1) for y_ in (0,.9)]; tube([(0,1.1,.1),(.1,1.6,.5),(-.2,1.7,1.1)],.12,d,G); [torus((0,y_,0),.42,.05,d,G,(rad(90),0,0)) for y_ in (.3,.7)]; return G
def bin_(c=(70,140,90)):
    G = empty(); m = mat(c,.5); box((0,0,.85),(1.1,1.0,1.6),m,G,bev=.1); L_ = empty((0,.5,1.7),G); box((0,-.5,.05),(1.25,1.15,.16),m,L_,bev=.06); [cyl((q*.5,.45,.18),(q*.62,.45,.18),.18,BLACK(),G) for q in (-1,1)]; return G, L_
def bulb(s=1):
    """old brass car horn, mouth towards -Y"""
    G = empty(); G.scale = (s,)*3; g = GOLD(); cyl((0,.2,0),(0,-.7,0),.1,g,G,.2); cyl((0,-.7,0),(0,-1.15,0),.2,g,G,.55); torus((0,-1.15,0),.55,.06,g,G,(rad(90),0,0)); cyl((0,-1.1,0),(0,-1.16,0),.5,mat((90,50,10),.6),G); b = ball((0,.5,0),(.32,.42,.32),mat((30,30,36),.5),G); return G, b
def waves(n=4, c=(255,214,40)):
    """rings of noise coming out of the horn towards the camera"""
    m = mat(c,.4,emit=.9); o = [torus((0,0,0),1,.021,m,None,(rad(90),0,0)) for _ in range(n)]
    def f(t, on, at, every=.36, R=4.2):
        for i,g in enumerate(o): k = ((t+i*every/n)%every)/every; s = .3+R*k; g.location = (at[0],at[1]-2.2*k,at[2]); g.scale = (s,s,1.6*(1-k)+.1) if on else (.001,)*3
    return f
def nstreet(day=False, lit=.5, seed=7, curt=False):
    """terraced street, night or day. Returns the glowing window panes"""
    if day: world((125,205,250),1); sun((48,0,-32),2.6,(1,.95,.85)); light((-4,-12,5),(0,0,3),900,6,(1,.96,.9))
    else: world((46,58,112),.95); sun((40,0,-30),1.3,(.7,.78,1)); light((-4,-12,7),(0,0,3),1500,5,(1,.93,.82)); light((5,-8,5),(0,0,3),350,4,(.75,.85,1))
    box((0,-9,-.1),(70,50,.2),mat((84,90,104),.85,0,.4,18),bev=0); box((0,7.5,.07),(60,6,.24),mat((170,172,180),.9),bev=0); [box((x*2.6,-5.9,.01),(1.5,.25,.02),WHITE(),bev=0) for x in range(-5,6)]; box((0,10.4,5),(40,.5,10),brick((168,80,58),(142,64,46)),bev=0); rf = box((0,11.4,10.9),(40,3.4,.3),mat((88,60,58),.9),rot=(rad(42),0,0)); on = mat((255,214,110),.4,emit=1.15); dk = mat((140,190,220),.15) if day else mat((58,74,116),.2); random.seed(seed); P = []
    for i in range(-3,4):
        x = i*3.1
        for z in (2.9,6.6):
            a = x-.75; box((a,10.1,z),(1.3,.1,1.7),WHITE()); box((a,10.04,z),(1.1,.1,1.5),dk); p = box((a,10.02,z),(1.1,.1,1.5),on); p.hide_render = day or random.random() > lit; P.append((p,a,z)); box((a,9.96,z),(.06,.08,1.5),WHITE(),bev=0)
        box((x+.75,10.1,1.7),(1.15,.14,3.2),mat(random.choice([(190,40,50),(30,110,90),(230,180,40),(40,70,150)]),.5)); ball((x+1.1,9.98,1.6),.07,GOLD(),seg=12)
    if day: [ball((-5+i*5.2,30,15.5+i%2*1.4),(3.4,1,1.3),mat((255,255,255),1,emit=.6)) for i in range(3)]; ball((3.4,28,17.5),1.3,mat((255,220,60),.5,emit=1.4))
    else:
        ball((2.6,14,15.2),1.0,mat((255,248,220),.5,emit=2)); random.seed(3); [ball((random.uniform(-9,9),30,random.uniform(14,26)),.07,mat((255,255,255),.5,emit=3),seg=8) for _ in range(40)]
        cyl((-3.9,5.6,0),(-3.9,5.6,7.6),.1,BLACK()); tube([(-3.9,5.6,7.5),(-3.8,5.5,8.1),(-3.1,5.3,8.1)],.09,BLACK()); ball((-3.0,5.2,7.95),(.4,.3,.2),mat((255,235,170),.3,emit=2.5))
    return P
def hornbtn(w):
    cyl((0,0,-.03),(0,0,.1),.24,mat((225,30,40),.3,emit=.3),w,bev=.03); [cyl((0,0,0),(sin(a)*.5,cos(a)*.5,0),.05,mat((25,25,30),.5),w) for a in (pi/2,-pi/2,pi)]
def honk(close):
    """the big beep: everything blows away"""
    P = nstreet(); cam = camera(); G = car(lights=True); y = Drunk(scale=.8); w = steer(); hornbtn(w); gr = [tube([(x,-1.0+.35*x*x-d_,-.56+.95*x*x+.12*x) for x in (-.5,-.25,0,.25,.5)],[r*.35,r,r*1.1,r,r*.35],m_,y.head) for r,m_,d_ in ((.15,mat((70,16,20),.6),0),(.115,WHITE(),.06))]; wv = waves(5); bn = [bin_(c) for c in ((70,140,90),(60,100,190),(60,60,70))]; kt = cat(); random.seed(8); pn = [(box((0,0,0),(.34,.02,.44),mat(random.choice([(250,250,240),(255,230,120),(190,225,255)]),.9),bev=0),random.uniform(-1,1),random.uniform(.4,1),random.random(),random.uniform(3,9)) for _ in range(26)]; cu = []
    for q in (-1,1): o = tube([(0,0,0),(q*.5,-.9,-.1),(q*1.1,-1.6,.25),(q*1.7,-2.5,-.1)],[.3,.5,.62,.3],mat((240,80,110),.8),None); cu.append((q,o))
    def f(t, T):
        sh = sin(t*85); on = T < .5 or T < 18.1; u = t+(.12 if close else 0); wv(t,on,(0,-3.6,2.0),.3,4.6)
        driver(y,G,w,.05*sh,0,.05*abs(sh),head=(6,4*sin(t*40),0),L=(-.42,-1.2,1.12),R=(.42,-1.2,1.12),lids=(.45,.45),brow=(.1,.1),tilt=(1.1,1.1),mouth='smirk'); [setattr(o,'hide_render',True) for o in y.mouth.o.values()]; G.rotation_euler = (rad(-2.5+.8*sh),rad(1.0*sin(t*61)),0)
        for i,(g,l) in enumerate(bn): q = (-1,1,-1)[i]; k = u*(1.1,1.0,.7)[i]; g.location = (q*(2.0+.9*k),2.6-3.2*k-i*.9,.6+7.5*k-4.6*k*k); g.rotation_euler = (rad(160*k),rad(q*230*k),rad(40*q)); l.rotation_euler = (rad(-70-20*sh),0,0)
        k = u*.75; kt.location = (lerp(2.0,-1.9,k),-1.5-2.0*k,5.5+2.6*k-2*k*k); kt.rotation_euler = (rad(20),rad(-360*k),rad(12)); kt.scale = (1.15,)*3
        for o,a,b,c,r in pn: k = (u*1.3+c)%1; o.location = (a*(1.6+4.5*k),2-7.5*k*b,1+6.5*k*b+1.2*sin(r*k)); o.rotation_euler = (r*k*2,r*k,r*k*1.5)
        for q,o in cu: o.location = (q*1.8,9.6,6.9); o.scale = (1.1,1.6,1.0+.25*sin(t*40+q))
        for i,(p,_,_) in enumerate(P): p.hide_render = (i*7)%11/11 > (t*1.0+.35 if not close else .6)
        j = .1*sh; cam((j,(-12.3+.8*t) if close else lerp(-13.2,-16.4,sm(t/.9)),3.9 if close else 4.6),(0,0,3.3 if close else 4.2),50,2.2*sin(t*47))
    return f
def blast(): return honk(True)
def beep(): return honk(False)
def nick():
    nstreet(lit=1); cam = camera(); y = Drunk(); c1, c2 = Cop1(), Cop2(); cu = cuffs(); bl = blues(); g = Gran(); r_ = pin(); s_ = Person(**{**SUIT,'top':(90,130,220),'bottom':(90,130,220)}); cap_(s_)
    def f(t, T):
        im = math.exp(-t*7); w = sin(t*4); bp_ = 2.14 < T < 2.62; bl(t,.55); y.pose(loc=(0,-.9,0),rot=(0,2*w,0),head=(-14*im,2*w,7*sin(t*3)),L=(-.45,-1.3,1.35+.1*w),R=(.45,-1.3,1.35+.1*w),look=(0,.1),lids=(1,1),brow=(1.1,1.1),tilt=(-1,-1),mouth='frown',amt=.05+.95*max(env(T),1.0*bp_)); snug(y,cu)
        c1.pose(loc=(-2.0,.0,0),rot=(0,0,20),R=(1.0,-1.2,1.5),L=(-1,-.5,.3),look=(.7,0),lids=(.15,.15),tilt=(.9,.9),mouth='frown'); c2.pose(loc=(2.0,.0,0),rot=(0,0,-20),L=(-1.0,-1.2,1.5),R=(1,-.5,.3),look=(-.7,0),lids=(.1,.1),tilt=(.8,.8),mouth='frown')
        g.pose(loc=(-1.55,3.6,2.5),L=(-1.0,-.8,2.2+.3*sin(t*11)),R=(1.0,-.8,1.2),look=(.6,-.2),lids=(.3,.3),tilt=(1,1),mouth='frown'); hold(r_,g,0,(0,0,.5),(0,-20+20*sin(t*11),0)); s_.pose(loc=(1.55,3.6,2.5),L=(-.6,-1,1.3),R=(.6,-1,1.3),look=(-.6,-.2),lids=(.1,.1),tilt=(.7,.7),mouth='frown'); cam((.15*im*sin(t*70),-14.6+1.2*sm(t/2.2)-1.4*im,4.5),(0,0,4.1),50)
    return f
def never():
    nstreet(lit=.6); cam = camera(); y = Drunk(); cu = cuffs(); bl = blues(); k = cat(); c = Cop1()
    def f(t, T):
        bl(t,.5); e = env(T); no = sin((T-2.9)*14)*(2.9<T<3.95 or 4.25<T<5.4); z = T > 4.05; y.pose(loc=(-.35,-.9,0),rot=(0,2*sin(t*3),0),head=(-6*z,0,15*no),L=(-.5,-1.3,1.5+.12*sin(t*9)),R=(.5,-1.3,1.5+.12*sin(t*9)),look=(0,.15),lids=(1,1),brow=(1.1,1.1),tilt=(-1,-1),mouth='frown',amt=.05+1.0*e); snug(y,cu)
        c.pose(loc=(2.1,1.2,0),rot=(0,0,-20),L=(-.45,-1.25,1.45),R=(.5,-1.25,1.3),look=(-.5,-.4),lids=(.05,.05),tilt=(.5,.5),mouth='flat',head=(8,0,0)); k.location = (-2.2,-.6,.45); k.rotation_euler = (0,0,rad(14+14*sin(t*14)*(no != 0))); cam((0,-13.0+.9*sm(t/2.8),4.4),(0,0,3.95),50)
    return f
def likkle():
    nstreet(lit=.6); cam = camera(); G = car((0,2.4,0)); y = Drunk(); cu = cuffs(); H, b = bulb(2.6); bl = blues()
    def f(t, T):
        bl(t,.4); e = env(T); k = back((t-.35)/.3) if t > .35 else 0; sq = .18*abs(sin(t*16)); H.location = (.1,1.9,6.5); H.rotation_euler = (rad(6),0,rad(52+5*sin(t*16))); H.scale = (2.6*max(.001,k),)*3; b.scale = (.32*(1+sq),.42,.32*(1+sq)); y.pose(loc=(0,-2.0,0),head=(0,6,-6),L=(-.32,-1.3,1.45),R=(.32,-1.3,1.45),look=(.2,-.1),lids=(.9,.9),brow=(1,1),tilt=(-1,-1),mouth='smile',amt=.05+.9*e,point=(True,True)); snug(y,cu); cam((0,-15.4+.5*t,4.6),(0,0,4.5),50)
    return f
def rass():
    nstreet(lit=.7); cam = camera(); m = Law(); mg = empty(); cyl((0,0,0),(0,0,.55),.27,mat((255,214,40),.3),mg); torus((.3,0,.28),.16,.05,mat((255,214,40),.3),mg,(rad(90),0,0)); cyl((0,0,.5),(0,0,.57),.23,mat((90,50,30),.5),mg); dp = splash(26,(0,0,0),5,1.6,3.2,60,(.05,.11)); kt = cat()
    def f(t, T):
        e = env(T); a = back(t/.28); r = T > 8.1; j = abs(sin(t*9)); hb = 7.8 < T < 8.05
        m.pose(loc=(0,-2.0,lerp(-8,0,a)+.2*j*r),head=(6*e,6*sin(t*8),0),look=(0,.05),L=(-1.6,-1.0,2.0+.5*sin(t*13)),R=(1.3,-1.35,1.9+.1*sin(t*13)),pl=(-1,0,-.5),lids=(1,1),brow=(1,1),tilt=(1,1),mouth='flat',amt=.15+1.2*max(e,hb),point=(True,False)); hold(mg,m,1,(0,-.25,.05),(0,12*sin(t*9),0)); kt.location = (-2.5,1.5,.45+.9*j*r); kt.rotation_euler = (0,0,rad(20)); cam((.05*sin(t*50)*e*r,-13.8+1.1*sm(t/2.1),4.5),(0,0,3.85),50)
    return f
def arrive():
    nstreet(lit=.0); cam = camera(); G = car((0,0,0),lights=True); G.rotation_euler = (0,0,rad(90)); y = Drunk(scale=.8); w = steer(); w.rotation_euler = (rad(72),0,rad(90)); kt = cat(); zz = [sign(['Z'],.6,.6,(0,0,0),(46,58,112),(255,255,255)) for _ in range(0)]
    def f(t, T):
        q = cl(t/1.6); x = lerp(-9.5,-.2,1-(1-q)**2.2); br = math.exp(-max(0,t-1.55)*7)*sin(max(0,t-1.55)*25)*(t>1.55); G.location = (x,0,.04*abs(sin(t*18))*(q<1)); G.rotation_euler = (0,rad(3*br),rad(90)); lk = sm((t-1.75)/.25)
        y.pose(loc=(x-.55,0,-.16),rot=(0,0,90-62*lk),head=(0,0,-20*lk),L=(-.5,-1.15,1.0),R=(.5,-1.15,1.0),look=(0,.2*lk),lids=(.55*blink(t,1.4),)*2,mouth='smile' ,amt=.12*(1-lk)); w.location = (x+.55,0,2.2); kt.location = (2.5,-3.2,.45); kt.rotation_euler = (0,0,rad(-50+25*sin(t*2))); cam((0,-19.5+1.2*sm(t/2.4),4.9),(0,0,4.7),50)
    return f
def coulda():
    world((90,110,190),.9); cam = camera(); light((-4,-10,7),(0,0,4),900,5,(1,.93,.82)); light((5,-7,4),(0,0,4),300,4,(.8,.88,1)); box((0,3.4,5),(24,.4,14),brick((168,80,58),(142,64,46)),bev=0); box((0,0,-.1),(24,14,.2),mat((150,152,160),.9),bev=0); box((1.5,3.1,3.2),(3.3,.3,6.6),WHITE()); dr = mat((30,120,90),.4); box((1.5,2.95,3.1),(2.8,.3,6.2),dr); [box((1.5+q*.65,2.77,z),(.95,.06,1.8),mat((22,96,72),.4)) for q in (-1,1) for z in (1.7,4.6)]; ball((2.55,2.6,3.0),.13,GOLD()); torus((1.5,2.68,4.4),.26,.07,GOLD(),None,(rad(90),0,0)); sign(['2'],.6,.6,(1.5,2.72,5.4),(250,250,245),(20,20,20)); box((1.5,1.9,.1),(3.2,1.8,.2),mat((70,60,55),1,0,.8,20)); ball((-2.3,2.9,6.2),(.3,.25,.4),mat((255,225,150),.3,emit=2.5)); y = Drunk(); ph = phone(); ha = torus((0,0,0),.62,.075,mat((255,225,90),.3,emit=1.6),y.head); ha.location = (0,.1,1.5)
    def f(t, T):
        p = T > 14.0; k = abs(sin((T-13.5)*pi/.19)) if 13.5 < T < 14.0 else 1; u = t if not p else T-14.0; s_ = back(u/.22); rg = p*sin(t*60)*.04
        if not p: y.pose(loc=(-.85,.3,0),rot=(0,0,22),head=(0,4,8),L=(-1.1,-.4,.3),R=(lerp(1.45,1.3,k),lerp(-.2,-.6,k),2.35),look=(.6,.1),lids=(.8,.8),brow=(.8,.8),tilt=(-.5,-.5),mouth='smile',squash=.85+.15*s_); ph.location = (0,0,-50)
        else: y.pose(loc=(-.5,-.3,0),rot=(0,0,-8),head=(0,-8,6),L=(-1.1,-.5,1.0),R=(1.12,-.62,2.55),pr=(1,0,-.8),look=(.2,.3),lids=(.8,.8),brow=(.8,.8),tilt=(-.5,-.5),mouth='smile',amt=.3+.3*sin(t*13),squash=.85+.15*s_); hold(ph,y,1,(rg,-.22,.3),(0,14,165))
        ha.rotation_euler = (0,rad(5*sin(t*4)),0); cam((0,-13.0+.7*sm(t/2.3),4.3),(0,0,4.0),50)
    return f
def lean():
    nstreet(lit=0); cam = camera(); G = car(lights=True); y = Drunk(scale=.8); w = steer(); hornbtn(w)
    def f(t, T):
        k = sm((T-15.95)/.45); ya = sm(t/.2)*(1-sm((T-15.9)/.15)); driver(y,G,w,0,0,0,head=(lerp(-12,10,k),-12*ya,0),L=(-1.05,-.9,lerp(2.3,1.9,k)),R=(lerp(.9,.18,k),lerp(-.9,-1.2,k),lerp(2.4,1.75,k)),pr=(1,0,-.2),point=(False,True),look=(0,lerp(.2,-.8,k)),lids=(lerp(.0,.28,k),)*2,brow=(lerp(.6,-.3,k),)*2,tilt=(lerp(-.5,.8,k),)*2,mouth='smirk',amt=.95*ya); cam((0,lerp(-12.3,-9.6,sm(t/1.2)),4.0),(0,0,lerp(3.4,3.2,k)),50,-3*k)
    return f
def cot():
    """baby's room"""
    world((120,110,170),.8); light((-4,-9,7),(0,0,3),800,4,(1,.93,.85)); light((5,-6,5),(0,0,3),300,3,(.75,.85,1)); box((0,4,5),(24,.3,14),mat((150,190,235),.95),bev=0); box((0,0,-.1),(24,14,.2),mat((170,120,80),.7),bev=0); random.seed(6); [ball((random.uniform(-5,5),3.85,random.uniform(2,11)),(.2,.03,.2),mat((255,240,150),.8),seg=12) for _ in range(26)]; w = WHITE(); box((0,-.9,2.15),(5.0,.25,.3),w); box((0,-.9,.55),(5.0,.25,.3),w); [cyl((x*.56,-.9,.6),(x*.56,-.9,2.1),.07,w) for x in range(-4,5)]; [(cyl((q*2.5,-.9,0),(q*2.5,-.9,2.7),.16,w),ball((q*2.5,-.9,2.8),.22,GOLD())) for q in (-1,1)]; box((0,.6,1.1),(4.8,2.6,.5),mat((255,236,160),.95),bev=.15)
def baby():
    cot(); cam = camera(); b = Person(skin=(150,98,62),top=(255,214,90),bottom=(255,214,90),hair=None,haircol=(28,20,18),iris=(80,50,30),scale=.95); tube([(0,-.55,.85),(.05,-.75,1.2),(.25,-.7,1.3),(.22,-.65,1.08)],[.1,.08,.06,.03],mat((28,20,18),.9),b.head); tr = [(ball((0,0,-50),(.11,.11,.16),mat((90,200,245),.1,emit=.4),seg=10),random.random(),(-1,1)[i%2],random.uniform(.6,1.3)) for i in range(40)]; dm = empty(); torus((0,-.1,0),.2,.06,mat((255,110,170),.4),dm,(rad(90),0,0)); cyl((0,-.05,0),(0,.05,0),.3,mat((255,200,225),.4),dm,bev=.03); ball((0,.2,0),(.13,.2,.13),mat((240,200,130),.4),dm)
    def f(t, T):
        w = sin(t*22); k = sm(t/.12); b.pose(loc=(0,.5,-.35+.1*abs(w)),head=(-12,5*sin(t*9),0),L=(-1.3,-.8,2.1+.35*w),R=(1.3,-.8,2.1-.35*w),lids=(-1,-1) ,brow=(.6,.6),tilt=(-1,-1),mouth='flat',amt=1.1); b.mouth.g.scale = (1.5,1,.42+.05*w); H = b.head.matrix_world.translation
        for o,p,q,v in tr: u = ((t*1.5+p)%1)*.9; o.location = (H.x+q*(.55+2.6*v*u),H.y-.85-.8*u,H.z+.25+3.6*u*v-7*u*u)
        u = t; dm.location = (.2+2.2*u,-1.8-2.0*u,3.6+5*u-5*u*u); dm.rotation_euler = (rad(300*u),rad(500*u),0); cam((.05*w,-11.5+.6*t,4.1),(0,0,3.75),50,2*sin(t*17))
    return f
def dog():
    nstreet(lit=.8); cam = camera(); br = mat((196,130,70),.85); cr = mat((250,232,205),.85); dk = mat((110,66,36),.85); G = empty(); ball((0,.6,1.5),(1.15,1.0,1.5),br,G); ball((0,-.1,1.35),(.75,.5,1.1),cr,G); [(cyl((q*.55,-.45,1.1),(q*.6,-.6,.15),.27,br,G,.22),ball((q*.6,-.8,.17),(.34,.45,.2),cr,G)) for q in (-1,1)]; torus((0,.1,2.55),.72,.13,mat((220,30,40),.4),G); ball((0,-.68,2.35),.17,GOLD(),G); H = empty((0,0,3.5),G); ball((0,0,.1),(1.05,.95,.95),br,H); up = empty((0,-.6,-.2),H); ball((0,-.35,.05),(.6,.65,.35),cr,up); ball((0,-.95,.25),(.22,.17,.17),BLACK(),up); jw = empty((0,-.45,-.35),H); ball((0,-.25,-.1),(.5,.58,.2),cr,jw); ball((0,-.28,.04),(.4,.5,.1),mat((90,20,24),.6),jw); ball((0,-.45,.12),(.22,.42,.06),mat((240,100,110),.5),jw); [cyl((q*.33,-1.1,-.28),(q*.33,-1.1,-.46),.08,WHITE(),H,.01) for q in (-1,1)]
    er = [empty((q*.75,0,.7),H) for q in (-1,1)]; [tube([(0,0,0),(q*.55,-.1,.15),(q*.75,-.2,-.9)],[.25,.38,.2],dk,e) for q,e in zip_((-1,1),er)]; ey = Eyes(H,[(q*.4,-.72,.35) for q in (-1,1)],.27,dk,(80,50,30),(70,40,20)); k_ = box((0,3.0,2.4),(4.6,2.5,4.8),mat((190,60,50),.8)); [box((q*1.35,2.9,5.5),(3.9,3.1,.25),mat((90,60,56),.9),rot=(0,rad(q*38),0)) for q in (-1,1)]; ball((0,1.9,2.0),(1.55,.4,2.0),mat((40,24,24),.9)); sign(['KILLA'],1.8,.6,(0,1.68,4.55),(250,240,210),(40,30,30)); wv = waves(3,(255,255,255))
    def f(t, T):
        k = max(0,sin((t+.03)*2*pi/.3)); G.location = (0,-1.6,.35*k); H.rotation_euler = (rad(-16*k),0,rad(5*sin(t*9))); jw.rotation_euler = (rad(30*k),0,0); [setattr(e,'rotation_euler',(0,rad(-q*45*k),0)) for q,e in zip_((-1,1),er)]; ey.set((0,0),(.9,.9),(.2,.2),(1,1)); wv(t,k > .1,(0,-3.2,3.6),.3,2.6); cam((0,-12.6+.6*t,3.9),(0,0,3.75),50,2.5*sin(t*21)*k)
    return f
def gran():
    world((110,90,150),.75); cam = camera(); light((-4,-9,8),(0,0,4),900,4,(1,.92,.82)); light((5,-6,5),(0,0,4),320,3,(.75,.85,1)); box((0,4,5),(24,.3,16),mat((214,150,180),.95),bev=0); [box((x*.9,3.82,5),(.3,.05,16),mat((236,186,206),.95),bev=0) for x in range(-7,8)]; box((0,0,-.1),(24,14,.2),mat((120,84,58),.7),bev=0); box((0,2.9,2.3),(5.4,.3,3.6),mat((120,74,44),.6,0,.2,4)); box((0,.8,1.0),(5.0,4.2,1.0),WHITE(),bev=.2); q_ = box((0,-.1,1.55),(5.2,2.9,.6),mat((120,190,150),.95,0,.5,5),bev=.25); box((0,2.0,1.95),(3.0,1.0,.7),WHITE(),bev=.25); sign(['BLESS','DIS','HOUSE'],1.5,1.8,(-2.0,3.75,6.6),(255,246,225),(190,40,70)); cyl((2.3,3.75,6.9),(2.3,3.6,6.9),.75,mat((130,80,46),.5)); cyl((2.3,3.62,6.9),(2.3,3.55,6.9),.63,WHITE()); [cyl((2.3,3.5,6.9),(2.3+a,3.5,6.9+b),.05,BLACK()) for a,b in ((.22,.36),(0,.5))]
    g = Gran(); p = pin(); bk = empty((0,0,0)); tl = mat((120,190,150),.95,0,.5,5); tube([(-2.4,0,0),(-1,-.3,.5),(.6,.2,.1),(2.4,-.2,.5)],[.3,.8,.7,.3],tl,bk); ft = [(ball((0,0,-50),(.07,.03,.2),WHITE(),seg=8),random.uniform(-2.5,2.5),random.uniform(2,6),random.random()) for _ in range(34)]; sp_ = [(tube([(sin(a)*3.4,2.5,cos(a)*3.4),(sin(a)*6,2.5,cos(a)*6)],.07,WHITE()),a) for a in (i*pi/7 for i in range(14))]
    def f(t, T):
        q = cl(t/.55); z = lerp(-1.0,1.6,1-(1-q)**2.5)+.18*sin(t*7)*(q>=1); y_ = lerp(.8,-3.4,sm(t/1.3)); w = sin(t*17); e = T > 21.9; bk.location = (0,-.2-1.5*q,1.8+6.5*q-9*q*q*.9); bk.rotation_euler = (rad(200*q),0,0); q_.hide_render = True
        g.pose(loc=(0,y_,z-.2),rot=(rad(0)-16,5*sin(t*6),0),L=(-1.2,-1.0,2.0) if not e else (-1.3,-.9,1.4),R=(1.2,-1.0,2.5+.35*w),pr=(1,0,0),head=(-4,4*w*.5,0),look=(0,0),lids=(1,1),brow=(-.3,-.3),tilt=(1.1,1.1),mouth='flat',amt=.75+.3*abs(w),legs=(-28+20*w,-28-20*w)); hold(p,g,1,(.1,-.1,.35),(0,20+28*w,0)); p.scale = (1.5,)*3
        for o,x,v,ph in ft: u = t+ph*.3; o.location = (x+.5*sin(u*5+ph*9),-.6-ph*2,1.8+v*u-2.4*u*u); o.rotation_euler = (u*5,u*3+ph,0)
        for o,a in sp_: o.location = (0,0,4.6); s_ = 1+.12*sin(t*20+a*3); o.scale = (s_,1,s_)
        cam((.04*w,-14.2+.8*sm(t/2),4.3),(0,0,4.7),50,1.5*w*q)
    return f
def lights():
    world((46,58,112),.95); cam = camera(); light((-4,-12,9),(0,8,5),2300,5,(1,.93,.82)); light((5,-6,6),(0,8,4),420,4,(.75,.85,1)); box((0,10.4,5),(40,.5,24),brick((168,80,58),(142,64,46),scale=1.2),bev=0); on = mat((255,214,110),.4,emit=1.1); bo = mat((50,90,255),.4,emit=1.0); dk = mat((58,74,116),.2); X = []
    W = [(-1.75,9.3,22.95),(1.75,9.3,23.2),(-1.75,6.0,23.45),(1.75,2.7,23.72),(-1.75,2.7,23.98),(1.75,6.0,25.28)]; ps = []
    for i,(x,z,t0) in enumerate(W):
        box((x,10.05,z),(2.7,.2,2.7),WHITE(),bev=.05); box((x,9.98,z),(2.35,.2,2.35),dk); p = box((x,9.95,z),(2.35,.2,2.35),bo if i == 5 else on); q = [Gran(legs=False,scale=.72),None,None,None,None,None][0] if i == 0 else Person(**{**(SUIT,CURL,MUM,LAD)[i-1],'scale':.72,'legs':False,**({'top':(90,130,220)} if i == 1 else {})}) if i < 5 else Person(skin=(240,190,160),top=(215,245,40),hat='bobby',hivis=True,tash=True,haircol=(150,80,30),scale=.72,legs=False)
        if i in (1,4): cap_(q,(70,110,220) if i == 1 else (60,160,90))
        box((x,8.8,z-1.5),(2.9,.9,.75),mat((150,92,54),.6)) ; [ball((x+(j-2)*.55,8.6,z-1.05),.24,mat(((250,70,90),(255,210,40),(250,120,200))[j%3],.7)) for j in range(5)]; ps.append((p,q,x,z,t0))
    [setattr(o,'hide_render',True) for _,q,*_ in ps for o in q.chest.children if abs(o.location.z-.15) < .01 and abs(o.scale.z-.5) < .01]
    wg = [ball((0,0,-50),(.34,.2,.2),mat((40,90,255),.2,emit=3),ps[5][1].head)]; wg[0].location = (0,0,1.85); bl = light((1.75,4,6.5),(1.75,10,6),0,2,(.2,.4,1)); pn_ = pin(); sh = sun((40,0,-30),.9,(.7,.78,1))
    def f(t, T):
        for i,(p,q,x,z,t0) in enumerate(ps):
            o = T > t0; u = T-t0; p.hide_render = not o; k = back(u/.25) if o else 0; w = sin(t*11+i*2); q.pose(loc=(x,9.0,z-3.0+lerp(-60,0,o)+lerp(-.28,0,k)*o),head=(0,4*w,0),L=(-1.0,-1.0,1.9+.3*w),R=(1.0,-1.0,1.9-.3*w),look=(0,-.3) if i < 5 else (0,-.1),lids=(.2,.2),brow=(-.2,-.2),tilt=(1,1),mouth='frown',amt=(.35+.55*abs(sin(t*9+i))) if i < 5 and T < 25.2 else 0)
            if i < 5 and T > 25.35: q.head.rotation_euler = (0,0,rad((16,-16,26,-16,16)[i])); q.eyes.set(((.8,-.2,1,0,.8)[i],(-.6,-.9,0,.9,.5)[i]),(1,1),(.8,.8),(-1,-1))
        hold(pn_,ps[0][1],1,(0,-.1,.3),(0,20*sin(t*11),0)); pn_.scale = (.8,)*3; b = T > 25.28; bl.data.energy = 900*b*max(0,sin(t*13)); wg[0].scale = (.34,.2,.2) if sin(t*13) > 0 else (.24,.14,.14); z_ = sm((T-25.3)/.7); cam((0,lerp(-9.6,-7.0,z_)+.3*sm(t),5.3),(lerp(0,.35,z_),10,lerp(5.4,5.7,z_)),50)
    return f
def law():
    nstreet(lit=.6); cam = camera(); m = Law(); G = car((0,3.6,0)); G.rotation_euler = (0,0,rad(90)); y = Drunk(scale=.8); ps = empty((-2.55,1.4,0)); cyl((0,0,0),(0,0,4.2),.08,mat((150,155,165),.3,.6),ps); sign(['P'],1.2,1.2,(0,-.1,4.5),(30,80,190),(255,255,255),parent=ps); mg = empty(); cyl((0,0,0),(0,0,.55),.27,mat((255,214,40),.3),mg); torus((.3,0,.28),.16,.05,mat((255,214,40),.3),mg,(rad(90),0,0)); cyl((0,0,.5),(0,0,.57),.23,mat((90,50,30),.5),mg); kt = cat()
    def f(t, T):
        e = env(T); ob = T > 28.0; w = sin(t*14)*(28.0 < T < 28.7); m.pose(loc=(.25,-1.8,0),head=(5*e,5*sin(t*2),6*sin(t*1.5)+14*w),L=(-1.25,-1.2,1.5) ,R=(1.15,-1.3,1.6+.25*abs(sin(t*3.2))) if not ob else (1.15,-1.3,2.15+.14*sin(t*9)),point=(False,ob),lids=(.55*blink(t,2),)*2,brow=(.5*e+.2,)*2,tilt=(.4*ob,)*2,mouth='flat',amt=.1+1.2*e); hold(mg,m,0,(0,-.25,-.05),(0,0,180))
        y.pose(loc=(-.55,3.6,-.16),rot=(0,0,30),L=(-.5,-1.15,1.0),R=(.5,-1.15,1.0),look=(.5,-.1),lids=(.9,.9),brow=(.9,.9),tilt=(-1,-1),mouth='frown'); kt.location = (2.6,-2.6,.45); kt.rotation_euler = (0,0,rad(-25)); cam((0,-15.0+1.2*sm(t/4.3),4.6),(0,0,4.0),50)
    return f
def tryit(day):
    nstreet(day=day,lit=0); cam = camera(); G = car(lights=not day); y = Drunk(scale=.8); w = steer(); hornbtn(w); c = Cop1(); sw = empty(); br = mat((226,178,110),.9); [box((0,0,z),(.95,.75,.14),br,sw,bev=.06) for z in (-.13,.17)]; box((0,0,.0),(1.02,.8,.07),mat((90,180,70),.7),sw); box((0,0,.06),(.98,.78,.06),mat((230,60,50),.5),sw)
    def f(t, T):
        k = sm(t/.3); n = sin(t*17); p = back((t-.32)/.25) if t > .32 else 0; driver(y,G,w,0,0,0,head=(8*(1-p),0,26*p),L=(-.55,-1.25,1.9) if day else (-.5,-1.15,1.0),R=(lerp(.9,.2,k),-1.2,lerp(2.3,1.7,k)) if p < .5 else (.75,-1.0,2.3),point=(False,True),look=(lerp(0,.9,p),-.6*(1-p)),lids=(lerp(.35,1,p),)*2,brow=(p,p),tilt=(lerp(.7,-1,p),)*2,mouth='smirk' if p < .5 else 'frown'); sw.scale = (1.1,)*3
        if day: hold(sw,y,0,(0,-.2,.25),(0,10,0))
        else: sw.location = (0,0,-50)
        c.pose(loc=(2.35,.6,lerp(-6,0,p)),rot=(0,0,-32),head=(4,0,-14+16*n),L=(-1.0,-1.1,2.1+.1*n),point=(True,False),R=(1,-.5,.2),look=(-.7,-.3),lids=(.1,.1),tilt=(1,1),mouth='frown'); cam((.3*p,-13.2+.5*t,4.1),(.3*p,0,3.55),50)
    return f
def night(): return tryit(False)
def noon(): return tryit(True)
def danger():
    nstreet(day=True); cam = camera(); G = car(); G.rotation_euler = (0,0,rad(-90)); y = Drunk(scale=.8); B = car((0,0,0),(60,120,235)); B.rotation_euler = (0,0,rad(-90)); g = Person(**{**GRAN,'scale':.8}); wv = waves(4,(90,230,120))
    def f(t, T):
        x = lerp(-9.5,-4.1,1-(1-cl(t/.95))**2); sk = T > 33.7; G.location = (2.8,0,0); y.pose(loc=(3.35,0,-.16),rot=(0,0,-45),L=(-.35,-1.2,1.15),R=(.35,-1.2,1.15),look=(-.7,0),lids=(1,1),brow=(1,1),tilt=(-.9,-.9),mouth='flat',amt=.9); B.location = (x,-.1,.05*abs(sin(t*20))*(t<.95)); B.rotation_euler = (0,rad(4*math.exp(-max(0,t-.95)*6)*(t>.95)),rad(-90+180)); g.pose(loc=(x-.5,0,-.16),rot=(0,0,55),L=(-.5,-1.1,1),R=(.5,-1.1,1),head=(0,0,-30),look=(.2,.2),lids=(1,1) if t > .8 else (-1,-1),brow=(1,1),mouth='flat',amt=.7*(t>.8)); wv(t,True,(-.7,-2.4,2.0),.4,2.0); cam((-.4,-27.5+.8*t,5.4),(-.2,0,4.8),50)
    return f
def court():
    wd = courtset(); cam = camera(); m = LawMan(); gv = gavel(m); y = Drunk(scale=.95); box((1.05,.1,1.5),(3.6,1.2,3.0),wd); box((1.05,.1,3.05),(3.9,1.5,.2),mat((150,92,54),.4)); dock(wd); H, b = bulb(1.0); cu = cuffs()
    def f(t, T):
        e = env(T); X = 35.3; k = sm((T-X)/.15); hz = 1-sm((T-X+.12)/.12) if T < X+.25 else min(1,(T-X-.25)/.4); im = math.exp(-max(0,T-X)*8)*(T>X); H.location = (0,0,-50); H.scale = (.9,)*3; H.rotation_euler = (0,0,rad(55))
        m.pose(loc=(1.05,1.4,1.0),rot=(0,0,-8),head=(5*e,4*sin(t*2),-14),look=(-.6,-.4),L=(-1.1,-1.3,1.5),R=(lerp(1.2,1.5,hz),lerp(-1.3,-.7,hz),lerp(1.45,2.4,hz)),pr=(1,.3,lerp(.5,-.6,hz)),lids=(.5,.5),brow=(.1,.6),tilt=(.5,.5),mouth='flat',amt=.1+1.15*e); gv.rotation_euler = (rad(lerp(25,-10,hz)),0,0)
        y.pose(loc=(-1.35,-1.3,.1*im),rot=(0,0,10),head=(-8*k,3*sin(t*3),14*(1-k)),look=(.5*(1-k),lerp(.2,.9,k)),L=lerp(Vector((-.45,-1.2,1.2)),Vector((-.9,-.95,2.5)),k),R=lerp(Vector((.45,-1.2,1.2)),Vector((.9,-.95,2.5)),k),lids=(1,1),brow=(1.1,1.1),tilt=(-1,-1),mouth='frown' if not k else 'flat',amt=.25+.6*k); cam((.1*im*sin(t*80),-14.8+1.2*sm(t/2.2),4.7),(0,0,4.1),50)
    return f
def vanm():
    G = empty(); w = mat((248,249,252),.3); dk = mat((32,32,40),.6); box((0,1.0,2.55),(3.2,5.0,3.9),w,G,bev=.3); box((0,-2.2,1.35),(3.1,2.6,1.5),w,G,bev=.3); box((0,-1.55,4.3),(2.95,1.2,.35),w,G,bev=.14); box((0,-.9,1.95),(2.9,1.2,.1),dk,G,bev=0); box((0,0,.6),(3.1,6.6,.35),dk,G)
    for q in (-1,1): tube([(q*1.4,-2.55,2.0),(q*1.36,-2.3,3),(q*1.3,-2.0,4.25)],.11,w,G); ball((q*1.72,-2.3,2.5),(.24,.14,.3),dk,G); ball((q*1.05,-3.45,1.5),(.34,.14,.34),mat((255,248,215),.2,emit=1.2),G); [(cyl((q*1.25,y_,.7),(q*1.66,y_,.7),.7,mat((26,26,30),.8),G,bev=.1),cyl((q*1.64,y_,.7),(q*1.7,y_,.7),.36,mat((205,210,220),.2,1),G)) for y_ in (-2.1,2.2)]
    return G
def van():
    world((168,205,235),1); sun((46,0,-30),2.2,(1,.96,.9)); light((-4,-14,7),(0,0,3),1300,6,(1,.97,.93)); cam = camera(); box((0,-12,-.1),(70,32,.2),mat((84,90,104),.85,0,.4,18),bev=0); box((0,9,.05),(70,11,.3),mat((186,188,194),.9),bev=0); [box((x*2.6,-5.9,.01),(1.5,.25,.02),WHITE(),bev=0) for x in range(-5,6)]; box((0,12,4.5),(17,2,9),brick((196,120,78),(172,100,66)),bev=0); box((0,11.5,9.2),(18,3.4,.5),mat((70,80,96),.7)); sign(['TRAIN STATION'],8.2,1.5,(0,10.85,7.4),(20,60,140),(255,255,255)); [(box((x,10.95,3),(2.0,.1,4.2),WHITE()),box((x,10.9,3),(1.7,.1,3.9),mat((110,160,190),.15))) for x in (-4.8,-1.6,1.6,4.8)]; [ball((-6+i*6,32,17+i%2*1.4),(3.4,1,1.3),mat((255,255,255),1,emit=.5)) for i in range(3)]
    V = vanm(); d = Person(**{**LAD,'scale':.8}); fr = Person(skin=(150,98,62),top=(60,170,110),haircol=(28,20,18),iris=(80,50,30)); cs = box((0,0,0),(.9,.6,1.2),mat((230,70,60),.5),bev=.1); wv = waves(4); c = Cop1(); bn, bl_ = bin_((60,100,190)); nb = box((0,0,0),(.5,.06,.7),WHITE(),bev=.02)
    def f(t, T):
        x = lerp(-9.5,-.9,1-(1-cl((T-37.6)/1.5))**2)+.18*max(0,T-39.1); hk = 39.45 < T < 40.35; V.location = (x,-1.0,.04*abs(sin(t*20))); V.rotation_euler = (0,rad(1.5*sin(t*60)*hk),rad(90)); wkx = x+1.5; d.pose(loc=(wkx,-1.0,.0),rot=(0,0,90-45*sm((T-39.2)/.2)),L=(-.4,-1.15,1.1),R=(.4,-1.15,1.1) if T < 40.2 else (1.0,-.9,2.5+.2*sin(t*16)),look=(.6,.1),lids=(.9,.9),brow=(.7,.7),mouth='smile',amt=.5*(T>39.3)*abs(sin(t*8)))
        wv(t,hk,(x+3.2,-3.0,1.9),.34,2.2); fx = lerp(7,2.9,sm(t/1.0)); wk = sin(t*10)*(t<1.0); j = abs(sin(t*9))*(40.0<T<41.2); fr.pose(loc=(fx,4.5,.2+.3*j),legs=(25*wk,-25*wk),L=(-1.1,-.9,1.2) if T < 40 else (-1.1,-.8,2.5+.3*sin(t*14)),R=(1.1,-.3,.2),look=(-.7,-.2) if T > 39.5 else (0,0),lids=(.8,.8) if T < 39.5 else (1,1),brow=(.8,.8),mouth='smile',amt=.6*(T>40)); cs.location = (fx+1.35,4.5,.85)
        p = back((T-40.75)/.3) if T > 40.75 else 0; bn.location = (-2.9,3.9,.2); bl_.rotation_euler = (rad(-75*cl(p)),0,0); bn.scale = (1.5,)*3; c.pose(loc=(-2.9,4.0,lerp(-5.6,1.75,p)),L=(-.4,-1.2,2.1),R=(.5,-1.2,2.0+.1*sin(t*25)),look=(.6,-.2),lids=(.15,.15),tilt=(1,1),mouth='smirk'); nb.location = (-2.95,2.55,lerp(-9,5.05,p)); cam((0,-23.5+1.5*sm(t/5),5.4),(0,0,4.9),50)
    return f
def guilty():
    wd = courtset(); cam = camera(); m = LawMan(); gv = gavel(m); y = Person(**{**LAD,'scale':.95}); box((1.05,.1,1.5),(3.6,1.2,3.0),wd); box((1.05,.1,3.05),(3.9,1.5,.2),mat((150,92,54),.4)); dock(wd)
    def f(t, T):
        e = env(T); X = [42.62,44.5]; h, im = 1, 0
        for x in X:
            if x-.5 < T < x: h = min(h,1-sm((T-x+.1)/.1))
            if x <= T < x+.35: h = 0
            if T >= x: im = math.exp(-(T-x)*8)
        m.pose(loc=(1.05,1.4,1.0),rot=(0,0,-8),head=(5*e,4*sin(t*2),-14),look=(-.6,-.4),L=(-1.1,-1.3,1.5),R=(lerp(1.2,1.5,h),lerp(-1.3,-.7,h),lerp(1.45,2.4,h)),pr=(1,.3,lerp(.5,-.6,h)),lids=(.5,.5),brow=(.1,.6),tilt=(.5,.5),mouth='flat',amt=.1+1.15*e); gv.rotation_euler = (rad(lerp(25,-10,h)),0,0); k = T > X[1]
        y.pose(loc=(-1.35,-1.3,.14*im),rot=(0,0,10),head=(0,3*sin(t*3),18*(not k)),look=(.5*(not k),.2),L=(-.45,-1.2,1.2) if not k else (-.75,-1.0,2.75),R=(.45,-1.2,1.2) if not k else (.75,-1.0,2.75),lids=(1,1),brow=(1.1,1.1),tilt=(-1,-1),mouth='frown' if not k else 'flat',amt=.9*k); q = .15*im*sin(t*80); cam((q,-14.4+1.3*sm(t/2.9),4.8+q),(0,0,4.1),50)
    return f
def end():
    nstreet(lit=.9); cam = camera(); m = Law(); y = Drunk(scale=.92); cu = cuffs(); g = Gran(); H, b = bulb(.8); wv = waves(3)
    def f(t, T):
        e = env(T); X = 46.72; pk = back((T-47.45)/.3) if T > 47.45 else 0; hk = T > 47.85; m.pose(loc=(-1.0,-.4,0),rot=(0,0,6),head=(4*e,4*sin(t*1.8),(-14 if T<X else 14)*sm(abs(T-X)*5)*(46.0<T<47.6)),L=(-1.25,-1.15,1.9) if T < X else (-1.05,-1.2,1.1),R=(1.0,-1.2,1.1) if T < X else (1.2,-1.25,1.9),look=(0,.05),lids=(.5*blink(t+.4,1.9),)*2,brow=(.1,1.0),tilt=(.3,-.2),mouth='smirk',amt=.05+1.1*e)
        y.pose(loc=(1.65,-.1,.25*hk*abs(sin(t*20))),rot=(0,0,-8),head=(0,3*sin(t*2),-10),look=(-.3,.2-.7*hk),L=(-.45,-1.3,1.15),R=(.45,-1.3,1.15),lids=(1,1),brow=(1,1),tilt=(-1,-1),mouth='frown' if not hk else 'flat',amt=.9*hk); snug(y,cu); g.root.scale = (.8,)*3; g.pose(loc=(.1,-3.4,lerp(-6.5,-1.6,pk)),L=(-1.0,-.8,1.0),R=(.95,-1.15,1.75),head=(0,0,8),look=(.2,.1),lids=(.3,.3),brow=(.2,.2),tilt=(1,1),mouth='smirk'); hold(H,g,1,(.1,-.15,.35),(0,0,-58)); b.scale = (.32,.42*(1-.3*hk),.32); wv(t,hk,tuple(H.location+Vector((-.5,-.8,0))),.3,1.3); cam((0,-13.9+.9*sm(t/3.1),4.6),(0,0,4.15),50)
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