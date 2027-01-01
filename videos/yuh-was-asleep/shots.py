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

def Boxy(**k):
    y = You(**{**dict(bare=True, trunks=True, bottom=(250,248,250)), **k}); m = mat((225,25,60),.5); tb = torus((0,0,.36),.74,.07,m,y.chest); tb.scale = (1.07,.77,1.3)
    def heart(x, yy, z, p, s=.1): [ball((x+q*s*.62,yy,z+s*.35),(s*.72,.05,s*.72),m,p,seg=14) for q in (-1,1)]; cyl((x,yy+.0,z+s*.2),(x,yy,z-s*1.15),s*1.1,m,p,.01,seg=14).scale = (1,1,1)
    for g in y.leg: heart(0,-.33,-.3,g); heart(.16*(1 if g.location.x>0 else -1),-.31,-.55,g,.075)
    return y
def pillow(s=1):
    G = empty(); G.scale = (s,)*3; ball((0,0,0),(.78,.3,.56),mat((235,240,255),.9),G); [ball((a*.62,0,b*.42),(.2,.14,.17),mat((235,240,255),.9),G,seg=16) for a in (-1,1) for b in (-1,1)]; [box((x*.3,-.285+.05*abs(x),0),(.07,.03,.8-.12*abs(x)),mat((110,160,230),.9),G,bev=0) for x in (-1,0,1)]; return G
def key_():
    G = empty(); g = GOLD(); torus((0,0,.42),.16,.035,g,G,(rad(90),0,0)); ball((0,0,.1),(.2,.1,.27),mat((25,25,30),.3),G); [cyl((0,-.09,z),(0,-.12,z),.05,mat(c,.4),G,seg=12) for z,c in ((.18,(230,40,40)),(.03,(220,220,220)))]; box((0,0,-.35),(.11,.06,.5),mat((215,220,228),.2,1),G,bev=.01); [box((.08,0,-.3-.12*i),(.08,.05,.06),mat((215,220,228),.2,1),G,bev=0) for i in range(3)]; di = empty((.3,0,.2),G); box((0,0,0),(.24,.24,.24),mat((255,90,160),.8),di,(0,rad(15),0)); [ball((a,-.13,b),.03,WHITE(),di,seg=8) for a,b in ((0,0),(-.06,.06),(.06,-.06))]; return G
def zhat(p):  # paper party hat
    g = empty((.1,-.1,.8),p.head); g.rotation_euler = (0,rad(10),0); cyl((0,0,0),(0,0,1.05),.5,mat((250,60,140),.6),g,.03); [torus((0,0,z),r,.045,mat((255,220,40),.5),g) for z,r in ((.15,.43),(.5,.26))]; ball((0,0,1.08),.14,mat((90,220,240),.7),g); return g
def street():
    world((46,58,112),.95); sun((40,0,-30),1.3,(.7,.78,1)); light((-4,-12,7),(0,0,3),1500,5,(1,.93,.82)); light((5,-8,5),(0,0,3),350,4,(.75,.85,1))
    box((0,6,-.1),(60,40,.2),mat((80,84,96),.85,0,.4,18),bev=0); box((0,7.5,.07),(60,6,.24),mat((150,150,158),.9)); [box((x*2.6,-5.6,.01),(1.5,.25,.02),WHITE(),bev=0) for x in range(-4,5)]; box((0,10.4,5),(34,.5,10),brick((150,70,52),(128,56,42)),bev=0); lit = mat((255,210,110),.4,emit=1.1); dk = mat((58,74,116),.2); random.seed(7); W_ = WHITE()
    for i in range(-3,4):
        x = i*3.1
        for z in (2.9,6.6): box((x-.75,10.1,z),(1.3,.1,1.7),W_); box((x-.75,10.04,z),(1.1,.1,1.5),lit if random.random() < .5 else dk); box((x-.75,9.98,z),(.06,.08,1.5),W_,bev=0)
        box((x+.75,10.1,1.7),(1.15,.14,3.2),mat(random.choice([(190,40,50),(30,110,90),(230,180,40),(40,70,150)]),.5))
    ball((2.6,12,12.6),.9,mat((255,248,220),.5,emit=2)); cyl((-3.3,5.6,0),(-3.3,5.6,7.6),.1,BLACK()); tube([(-3.3,5.6,7.5),(-3.2,5.5,8.1),(-2.5,5.3,8.1)],.09,BLACK()); ball((-2.4,5.2,7.95),(.4,.3,.2),mat((255,235,170),.3,emit=2.5))
def car(loc=(0,0,0), c=(235,45,55), lights=False, driver=None):
    """little cartoon hatchback, nose towards -Y, open windows"""
    G = empty(loc); p = mat(c,.22); dk = mat((32,32,40),.6); ch = mat((205,210,220),.2,1); gl = mat((255,248,215),.2,emit=2.2 if lights else .25)
    box((0,0,1.2),(3.2,6.3,1.15),p,G,bev=.38); box((0,-2.0,1.78),(2.9,2.1,.42),p,G,bev=.18); box((0,2.55,1.9),(2.9,1.1,.5),p,G,bev=.2); box((0,.75,4.3),(2.95,3.1,.32),p,G,bev=.15); box((0,2.2,2.6),(2.7,.35,1.7),dk,G,bev=.1); box((0,.5,1.79),(2.7,3,.06),dk,G,bev=0); box((0,-.85,1.95),(2.7,.45,.4),dk,G,bev=.1)
    for q in (-1,1):
        tube([(q*1.42,-1.05,1.75),(q*1.36,-.85,3),(q*1.3,-.6,4.25)],.11,p,G); tube([(q*1.42,2.35,1.75),(q*1.36,2.25,3),(q*1.3,2.1,4.25)],.15,p,G); cyl((q*1.43,.95,1.75),(q*1.33,.95,4.25),.08,p,G); ball((q*1.72,-.95,2.15),(.24,.14,.2),p,G); ball((q*1.06,-3.08,1.45),(.42,.16,.42),ch,G); ball((q*1.06,-3.15,1.45),(.35,.14,.35),gl,G); ball((q*1.06,-3.27,1.5),(.13,.06,.16),dk,G)
        for y_ in (-2.0,2.0): cyl((q*1.2,y_,.68),(q*1.68,y_,.68),.68,mat((26,26,30),.8),G,bev=.1); cyl((q*1.66,y_,.68),(q*1.72,y_,.68),.36,ch,G)
    tube([(-.5,-3.19,1.28),(0,-3.22,1.16),(.5,-3.19,1.28)],.055,dk,G); box((0,-3.15,.72),(3.0,.22,.28),ch,G,bev=.1); sign(['ZZZ 1'],1.15,.34,(0,-3.28,.76),(250,250,240),(20,20,20),parent=G); return G
def boot():
    """back of the car, boot lid on a hinge"""
    G = empty(); p = mat((235,45,55),.22); dk = mat((28,28,34),.7); ch = mat((205,210,220),.2,1); box((0,-.35,1.55),(4.9,.45,1.7),p,G,bev=.2); [box((q*2.3,1.1,1.6),(.4,3.0,1.8),p,G,bev=.15) for q in (-1,1)]; box((0,2.4,1.6),(4.6,.3,2),dk,G); box((0,1,.8),(4.5,3,.2),dk,G); box((0,-.62,.85),(5.1,.25,.32),ch,G,bev=.1); [box((q*2.02,-.62,1.9),(.6,.14,.6),mat((255,40,30),.25,emit=.8),G,bev=.1) for q in (-1,1)]; sign(['ZZZ 1'],1.5,.46,(0,-.6,1.45),(255,215,40),(20,20,20),parent=G); [cyl((q*1.75,.6,.6),(q*2.25,.6,.6),.62,mat((26,26,30),.8),G,bev=.1) for q in (-1,1)]; cyl((1.2,-.5,.45),(1.2,-.85,.45),.13,ch,G)
    H = empty((0,2.5,2.5),G); box((0,-1.55,.05),(4.7,3.1,.22),p,H,bev=.1); box((0,-1.55,-.08),(4.2,2.7,.1),dk,H); return G, H
def cabin(win=True):
    """inside the car, looking at the back seat"""
    world((70,80,120),.75); rd, r2 = mat((196,62,58),.7), mat((222,92,80),.7); dk = mat((52,54,66),.8); light((-3,-8,7),(0,1,3),750,4,(1,.92,.82)); light((4,-5,5),(0,1,3),260,3,(.75,.85,1)); light((0,5,7),(0,2,4),160,2,(.6,.75,1))
    box((0,1.0,1.1),(7,2.4,1.1),rd,bev=.3); [box((x*1.75,-.05,1.15),(1.6,.5,.95),r2,bev=.2) for x in (-1,0,1)]; box((0,2.1,2.9),(7,.7,3.0),rd,bev=.3); [box((x*1.75,1.72,2.95),(1.6,.3,2.5),r2,bev=.14) for x in (-1,0,1)]; box((0,0,-.1),(12,8,.3),dk,bev=0); box((0,1.5,8.35),(9,6,1.6),mat((226,214,196),.9),bev=.3); box((0,2.9,4.35),(7,1.2,.25),dk)
    [box((q*3.35,2.6,6),(1.1,.9,4),mat((226,214,196),.9),bev=.3) for q in (-1,1)]; [box((q*3.6,0,2.4),(.5,6,4),dk,bev=.2) for q in (-1,1)]; box((0,9,6),(30,.1,14),mat((34,46,104),1,emit=.55),bev=0); ball((1.6,8.7,7.3),(.5,.1,.5),mat((255,248,220),.5,emit=2)); random.seed(2); [ball((random.uniform(-3.5,3.5),8.8,random.uniform(5.4,8)),.045,mat((255,255,255),.5,emit=3),seg=8) for _ in range(22)]
def snore(t, f=.5): return .12+.75*max(0,sin(t*2*pi*f))
def fold(y, a): y.leg[0].rotation_euler = (0,rad(a[0]),0); y.leg[1].rotation_euler = (0,rad(a[1]),0)
def sleeper(y, t, loc, rot, **k): y.pose(**{**dict(loc=loc, rot=rot, lids=(-1,-1), brow=(.1,.1), mouth='flat', amt=snore(t)), **k})
def hold(o, p, at, rot=(0,0,0)):  # park a prop in chest space
    bpy.context.view_layer.update(); o.matrix_world = p.chest.matrix_world @ Matrix.Translation(Vector(at)) @ Euler([rad(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((1,1,1,1))

def drag():
    street(); cam = camera(); G = car((2.15,-.2,0),lights=True); c1, c2, y = Cop1(), Cop2(), Boxy(scale=.86); p = pillow(.95); p.parent = y.chest; p.location = (.1,-.82,1.15); hl = [light((q*4,-4,5),(0,0,3),0,2,(.3,.5,1)) for q in (-1,1)]
    def f(t, T):
        tug = abs(sin(t*6.5)); w = sin(t*13); x = lerp(1.75,1.2,sm(t/3))-.28*tug
        sleeper(y,t,(x+.35,-.2,2.72+.05*w),(0,-90+3*w,0),head=(0,8*sin(t*6.5),8),L=(-.55,-1.15,1.0),R=(.6,-1.15,1.2),legs=(10*w,-10*w)); G.rotation_euler = (0,rad(1.6*sin(t*6.5)),0); G.location.z = .05*tug
        c1.pose(loc=(x-3.05,1.25,.05*tug), rot=(0,-5*tug,-4), L=(-.6,-1.3,.5), R=(.85,-1.3,.45), head=(8,4*w,12), look=(.4,-.4), tilt=(.9,.9), mouth='frown', amt=.45*tug, lids=(.35,.35), legs=(8*w,-8*w))
        c2.pose(loc=(x-1.35,1.5,.05*tug), rot=(0,-5*tug,4), L=(-.8,-1.3,.4), R=(.7,-1.3,.45), head=(8,4*w,-4), look=(.1,-.6), tilt=(.8,.8), mouth='frown', lids=(.3,.3), legs=(-8*w,8*w)); [setattr(l.data,'energy',260*max(0,sin(t*8+i*pi))) for i, l in enumerate(hl)]
        cam((-.7+.05*w,-17.0+1.3*sm(t/3),3.9),(-.7,0,3.25),50,1.0*sin(t*6.5))
    return f
def snailm(s=1):
    G = empty(); G.scale = (s,)*3; b = mat((190,215,120),.5); tube([(-.9,0,.1),(-.3,0,.2),(.5,0,.2),(.95,0,.35),(1.1,0,.95)],[.06,.2,.24,.24,.22],b,G); ball((1.12,0,1.15),(.36,.33,.34),b,G); sh = mat((215,120,60),.4); ball((-.1,0,.85),(.78,.42,.74),sh,G); tube([(-.1+cos(a)*(.68-.1*a),-.38-.02*a,.85+sin(a)*(.64-.1*a)) for a in [i*.5 for i in range(13)]],.06,mat((120,60,30),.5),G); [(cyl((1.1+q*.16,-.05,1.4),(1.15+q*.26,-.1,1.85),.05,b,G),ball((1.15+q*.26,-.1,1.92),.17,WHITE(),G,seg=16),ball((1.2+q*.26,-.25,1.93),.08,BLACK(),G,seg=12)) for q in (-1,1)]; tube([(.98,-.3,1.06),(1.15,-.35,1.0),(1.32,-.3,1.08)],.03,mat((70,60,30)),G); return G
def snail():
    street(); cam = camera(); G = car((.1,1.0,0)); y = Boxy(scale=.8,legs=True); sn = snailm(.8); cn = empty((.55,.9,4.45)); o, w_ = mat((255,110,20),.5), WHITE(); box((0,0,.06),(1.1,1.1,.12),o,cn,bev=.03); cyl((0,0,.1),(0,0,1.3),.42,o,cn,.08); torus((0,0,.62),.27,.07,w_,cn); [setattr(tube([(1.55-.0*i,-.6,2.0),(1.75+.1*i,-1.5,1.9-.5*i),(1.62,-2.1,1.6-.4*i)],.012,mat((235,235,240),.5)),'hide_render',False) for i in range(3)]; p = pillow(.8)
    def f(t, T):
        b = .04*sin(t*3.1); sleeper(y,t,(.05,1.0,-.28+b),(0,-7,0),head=(6,-10+4*sin(t*3.1),8),L=(-.6,-1.1,.9),R=(.6,-1.1,.9)); hold(p,y,(.0,-.8,.95)); p.scale = (.8,)*3; G.scale = (1,1,1+.008*sin(t*3.1)); cn.location.z = 4.45+.03*sin(t*3.1)
        sn.location = (lerp(-3.9,2.1,t/3.14),-4.9,0); sn.scale = (.8*(1+.07*sin(t*9)),.8,.8); cam((0,-17.0+1.2*sm(t/3),4.0),(0,0,3.25),50)
    return f
def asleep():
    cabin(); cam = camera(); y = Boxy(); p = pillow(1.25)
    def f(t, T):
        sleeper(y,t,(1.0,.1,.2),(0,-16,0),head=(-4,-14,4),L=(-.75,-1.05,1.7),R=(.55,-1.15,1.1),amt=.35+.6*abs(sin(t*4.6))); hold(p,y,(-.75,.35,2.75),(0,20,0)); p.scale = (1.25,)*3; cam((-.45,-9.6+1.4*sm(t/1.3),4.9),(-.25,0,4.85),50,-3)
    return f
def crash():
    street(); cam = camera(); G = car((-.75,0,0)); G2 = empty((0,0,0)); y = Boxy(scale=.8); m = LawMan(scale=.86); b = empty((-.75,-4.45,0)); cyl((0,0,0),(0,0,1.35),.24,mat((255,205,0),.4),b,.22); ball((0,0,1.35),.23,mat((255,205,0),.4),b); [torus((0,0,z),.24,.035,BLACK(),b) for z in (.5,.95)]; whl = torus((0,0,0),.5,.07,mat((25,25,30),.5),None,(rad(72),0,0))
    def f(t, T):
        X = 1.62; u = t-X; yy = lerp(1.5,-.85,cl(t/X)) if u < 0 else -.85+.3*(1-math.exp(-u*6)); im = math.exp(-u*5)*sin(u*30) if u > 0 else 0; G.location = (-.75,yy,.0); G.rotation_euler = (rad(3*im),0,0); b.rotation_euler = (rad(-9*im-(6 if u>0 else 0)),0,0); e = env(T)
        sleeper(y,t,(-.75,yy+.55,-.28+.04*im),(0,0,0),head=(18+10*im,0,8*sin(t*2)),L=(-.5,-1.15,1.0),R=(.5,-1.15,1.0)); whl.location = (-.75,yy-.55,2.2)
        m.pose(loc=(2.0,-2.3,0), rot=(0,0,-14), head=(6*e,5*sin(t*7),-6), look=(-.5*sin(t*3),-.1), L=(-1.5,-1.0,1.5+.35*sin(t*11)), R=(1.35,-1.0,2.0-.35*sin(t*11)), pl=(-1,0,-.7), pr=(1,0,-.7), lids=(1,1), brow=(1,1), tilt=(.9,.9), mouth='flat', amt=.15+1.2*e); cam((.35,-16.6+1.0*sm(t/3),4.0),(.35,0,3.35),50,1.2*im)
    return f
def bar():
    pub(True); cam = camera(); y = Drunk(); zhat(y); counter(); p = pint(s=1.2); gs = [pint((x,-1.95+.02*i,2.64+z),False,.68) for i,(x,z) in enumerate([(-2.3,0),(-1.8,0),(-1.3,0),(1.35,0),(1.85,0),(2.3,0),(-2.05,.54),(-1.55,.54),(1.6,.54),(2.1,.54),(-1.8,1.08),(1.85,1.08)])]; random.seed(5); cf = [(ball((0,0,0),(.07,.02,.07),mat(random.choice([(255,210,40),(255,70,140),(80,210,240),(120,230,90)]),.5,emit=.3),seg=8),random.uniform(-3,3),random.uniform(-2.6,1),random.uniform(0,7),random.uniform(1.2,2.2)) for _ in range(60)]
    def f(t, T):
        g = sm((t-1.0)/.25); w = sin(t*5); y.pose(loc=(.1*w*(1-g),0,.15), rot=(0,4*w*(1-g),0), head=(-20*g,-6*w*(1-g),0), L=(-1.1,-1.3,1.1), R=(lerp(1.15,.42,g),lerp(-1.15,-1.35,g),lerp(1.55,2.15,g)), lids=(lerp(.5,-1,g),lerp(.7,-1,g)), brow=(.8,.8), cross=8, mouth='smile', amt=.9*(1-g)+.5*g); p.location = handpos(y,1,(0,-.15,-.1)); p.rotation_euler = (0,lerp(-.15*w,-.95,g),0)
        for i, o in enumerate(gs): o.scale = (.68*max(.001,back((t-.9-i*.12)/.15) if t > .9+i*.12 else .001),)*3
        for o, x, yy, z, v in cf: o.location = (x+.2*sin(t*3+z),yy,9-((z+t*v)%7)); o.rotation_euler = (t*5+z,t*4,0)
        cam((0,-11.4+1.1*sm(t/2.8),4.9),(0,0,4.65),50,1.5*w)
    return f
def nah():
    pubfront(lamp=False); cam = camera(); y = Drunk(); zhat(y); k = key_(); h = torus((0,0,0),.62,.075,mat((255,225,90),.3,emit=1.6)); G = car((4.3,3.6,0)); G.scale = (.9,)*3
    def f(t, T):
        r = T-16.22; o = back(r/.3) if r > 0 else 0; d = sm((T-18.15)/.3); pv = y.pose; w = sin(t*3); nk = sm((T-17.75)/.12)
        y.pose(loc=(-.45,-.6,0), rot=(0,3*w,0), head=(-5*o,(12*sin((T-17.8)*16) if 17.8<T<18.5 else 3*w),(10*sin((T-17.8)*16) if 17.8<T<18.5 else 0)), L=(lerp(-1.1,-1.3,nk),lerp(-.5,-1.25,nk),lerp(.3,1.7,nk)), pl=(-1,0,-.6), R=(lerp(1.35,.62,d),lerp(-1.05,-.95,d),lerp(1.95,.55,d)), lids=(lerp(.3,-1,o*(T<17.1)),lerp(.5,-1,o*(T<17.1))), brow=(.6,.6), tilt=(-.3,-.3), cross=10*(1-o), mouth='smile', amt=.75*env(T)*(T>17.3)); bpy.context.view_layer.update(); H = y.head.matrix_world.translation; h.location = H+Vector((0,0,2.1+.05*w)); h.scale = (max(.001,o),)*3; h.rotation_euler = (rad(18),rad(6*w),0); q = handpos(y,1,(0,-.15,-.25)); k.location = (q.x,q.y-.1,q.z-.15-.25*sm((T-18.5)/.2)); k.scale = (1.5*(1-sm((T-18.55)/.15))+.001,)*3; k.rotation_euler = (0,.35*sin(t*8)*(1-d),0)
        cam((0,-14.0+1.1*sm(t/3.2),4.3),(0,0,3.9),50)
    return f
def backseat():
    cabin(); cam = camera(); y = Boxy(); p = pillow(1.2); k = None
    def f(t, T):
        a = sm(t/.8); w = sin(t*3.0); b = sm((T-20.72)/.35); br = .03*sin(t*pi)
        y.pose(loc=(lerp(lerp(5.2,.6,a),1.95,b),lerp(-.4,-.2,b),lerp(.35,1.3,b)+br+.25*abs(sin(t*8))*(1-a)), rot=(0,lerp(lerp(18,-8,a),-52,b),0), head=(0,lerp(-6*w,-10,b),0), L=(-.55,-1.1,lerp(.9,1.9,b)), R=(.7,-1.1,lerp(1.0,1.3,b)), lids=(lerp(.3,-1,sm((T-21.3)/.3)),lerp(.5,-1,sm((T-21.1)/.3))), brow=(.3,.3), cross=10*(1-b), mouth='smile', amt=(.1+.3*env(T)) if T < 22.2 else snore(T-22.5,.75)); fold(y,(lerp(0,-112,b),lerp(0,-96,b))); hold(p,y,(lerp(-.1,-.35,b),lerp(-.85,.4,b),lerp(1.1,2.7,b)),(0,20*b,0)); p.scale = (1.2,)*3
        cam((0,-13.0+1.5*sm(t/4.6),4.6),(0,0,4.1),50,1.0*sin(t*1.5))
    return f
def knock():
    cabin(); cam = camera(); y = Boxy(); p = pillow(1.2); c1, c2 = Cop1(), Cop2(); tr = empty(); cyl((0,-.1,0),(0,.6,0),.13,mat((40,40,46),.4),tr); cyl((0,-.35,0),(0,-.1,0),.24,mat((40,40,46),.4),tr,.14); cyl((0,-.4,0),(0,-.35,0),.21,mat((255,250,220),.3,emit=9),tr); tl = light((0,3,6),(-1.4,0,3.6),0,.5,(1,.97,.85)); bl = [light((q*3,6,7),(0,0,4),0,2,(.25,.45,1)) for q in (-1,1)]
    def f(t, T):
        k = back((t-.15)/.35) if t > .15 else 0; kn = max([math.exp(-(T-x)*14) if T > x else 0 for x in (24.46,24.94,25.38)]); wk = sm((T-25.62)/.12)
        sleeper(y,t,(1.95,-.2,1.15+.1*kn),(0,-52,0),head=(0,-10,0),L=(-.55,-1.1,1.9),R=(.7,-1.1,1.3),amt=snore(T-22.5,.75)*(1-wk)+.5*wk,lids=(lerp(-1,1,wk),-1) if wk else (-1,-1),brow=(.1+.9*wk,.1)); fold(y,(-112,-96)); hold(p,y,(-.35,.4,2.7),(0,20,0)); p.scale = (1.2,)*3
        c1.pose(loc=(-1.25,4.6,lerp(-2.5,1.55,k)), head=(12,0,6), L=(-.9,-1,1.6), R=(.95,-1.1,2.2), look=(.1,-.6), tilt=(.9,.9), lids=(.3,.3), mouth='frown'); c2.pose(loc=(1.25,4.6,lerp(-2.5,1.45,k)), head=(12,0,-6), L=(-.55,-1.1-.35*kn,2.35), R=(.9,-1,1.4), look=(-.2,-.6), tilt=(.9,.9), lids=(.3,.3), mouth='frown')
        tr.location = handpos(c1,1,(0,-.3,.1)); tr.rotation_euler = (rad(25),0,0); tl.location = (-.3,2.6,6.1); tl.data.energy = 260*sm((t-.5)/.1); [setattr(l.data,'energy',300*max(0,sin(t*8+i*pi))) for i, l in enumerate(bl)]; cam((.05*kn,-11.9-.3*t,4.9+.08*kn),(0,0,4.7),50)
    return f
def law():
    street(); cam = camera(); G, H = boot(); m = LawMan(); gv = empty((0,0,.3)); gv.parent = m.arm[1].h; br = mat((130,70,34),.35); cyl((0,0,-.4),(0,0,.8),.075,br,gv); cyl((0,-.45,.85),(0,.45,.85),.3,br,gv,bev=.06); [torus((0,y_,.85),.3,.04,GOLD(),gv,(rad(90),0,0)) for y_ in (-.35,.35)]; X = 30.28-26.1
    def f(t, T):
        o = back((t-.02)/.3); H.rotation_euler = (rad(-100*o),0,0); r = back((t-.12)/.3) if t > .12 else 0; e = env(T); no = 27.35 < T < 28.6; h = sm((t-X+.55)/.25) if t < X-.12 else 1-sm((t-X+.12)/.12); im = math.exp(-(t-X)*9) if t > X else 0; q = .16*im*sin(t*80); hh = h if t < X else 0
        m.pose(loc=(0,.95,lerp(-3.2,.55,r)), head=(5*e,5*sin(t*2),(13*sin(t*13) if no else 6*sin(t*1.4))), L=((-1.15,-1.3,1.65+.1*sin(t*13)) if no else (-1.1,-1.3,1.35+.35*abs(sin(t*3)))), R=(lerp(1.25,1.75,hh),lerp(-1.25,-.7,hh),lerp(1.45,2.3,hh)), pr=(1,.3,lerp(.5,-.6,hh)), point=(no,False), lids=(.6*blink(t,2),)*2, brow=(.5*e+.2,)*2, mouth='flat', amt=.1+1.2*e); gv.rotation_euler = (rad(lerp(25,-10,hh)),0,0); G.location.z = .12*im*abs(sin(t*40)); cam((q,-14.2+1.9*sm(t/4.5),4.9+q),(0,0,4.25),50)
    return f
def licence():
    im = Image.new('RGB',(560,360),(235,170,190)); d = ImageDraw.Draw(im); F = lambda z: ImageFont.truetype(LIL,z); d.rounded_rectangle((6,6,554,354),24,outline=(150,60,90),width=8); d.text((280,48),'DRIVING LICENCE',font=F(52),fill=(90,30,60),anchor='mm'); d.rectangle((36,96,206,310),fill=(200,220,235)); d.ellipse((66,126,176,250),fill=(236,178,140)); d.pieslice((60,112,182,232),180,360,fill=(74,46,28)); d.rectangle((66,250,176,310),fill=(70,150,150)); [d.ellipse((x-7,180,x+7,194),fill=(20,20,20)) for x in (100,142)]; d.arc((95,195,147,230),20,160,fill=(90,40,30),width=5); [d.rectangle((236,112+i*44,236+(270,200,240,160)[i],128+i*44),fill=(170,100,130)) for i in range(4)]
    G = empty(); pic(im,2.0,1.29,(0,-.02,0),parent=G,emit=.15); st = Image.new('RGB',(330,120),(215,20,35)); d = ImageDraw.Draw(st); d.rectangle((6,6,323,113),outline='white',width=6); d.text((165,60),'10 POINTS',font=F(62),fill='white',anchor='mm'); s = pic(st,1.45,.53,(.2,-.06,-.2),(0,rad(-14),0),G,.25); return G, s
def points():
    street(); cam = camera(); y = Boxy(); c1, c2 = Cop1(), Cop2(); li, st = licence(); tk = ticket('£2,500'); p = pillow(.95); G = car((.6,4.9,0))
    def f(t, T):
        a = back(t/.25); b = back((T-32.66)/.25) if T > 32.66 else 0; s_ = sm((T-32.66)/.2); w = sin(t*4); z = (T-31.0)/.14; st.scale = (lerp(3,1,sm(z)),)*3 if z > 0 else (.001,)*3; im = math.exp(-(T-31.14)*9) if T > 31.14 else 0
        c1.pose(loc=(lerp(-4.8,-2.05,a),-.35,0), rot=(0,0,22), R=(1.0,-1.3,1.25-.12*im), L=(-1,-.5,.3), look=(.7,0), lids=(.1,.1), tilt=(.9,.9), mouth='frown'); li.scale = (.84,)*3; li.location = handpos(c1,1,(-.3,-.5,.15)); li.rotation_euler = (0,rad(4*sin(t*5)+6*im),0)
        c2.pose(loc=(lerp(4.8,2.1,b),-.35,0), rot=(0,0,-22), L=(-1.1,-1.3,1.15), R=(1,-.5,.3), look=(-.7,0), lids=(.1,.1), tilt=(.8,.8), mouth='smirk'); tk.location = handpos(c2,0,(.18,-.5,.1)); tk.rotation_euler = (0,rad(5*sin(t*9)),0)
        y.pose(loc=(0,.7,0), rot=(0,2*w,0), head=(0,4*w,lerp(-22,22,s_)), L=(-.45,-1.15,.95), R=(.45,-1.15,.85), look=(lerp(-.8,.8,s_),-.3), lids=(1,1) if T > 31.05 else (.1,.3), brow=(1.1,1.1), tilt=(-1,-1), mouth='flat', amt=.35+.6*s_*math.exp(-max(0,T-33.4))); hold(p,y,(0,-.85,.9)); p.scale = (.95,)*3; cam((.08*im*sin(t*70),-14.3+1.0*sm(t/3.8),4.3),(0,0,3.85),50)
    return f
def prison():
    world((90,100,120),.5); room((120,130,142),(84,88,96),skirting=False); cam = camera(); light((-3,-9,8),(0,0,3),800,3,(.9,.95,1)); light((3,2,8),(0,0,3),300,2,(1,.9,.7)); y = Boxy(); p = pillow(1.0); box((0,2.4,1.0),(6,1.4,.35),mat((96,104,112),.8)); box((2.0,3.75,7.2),(1.7,.1,1.3),mat((60,80,150),.3,emit=.7)); [cyl((1.3+i*.35,3.65,6.5),(1.3+i*.35,3.65,7.9),.05,mat((60,64,70),.4,.8)) for i in range(5)]; B = empty(); br = mat((95,102,112),.3,.9); [cyl((x*.78,-1.9,0),(x*.78,-1.9,10),.09,br,B) for x in range(-5,6)]; [box((0,-1.9,z),(9,.22,.25),br,B) for z in (.3,5.9,9.6)]; sc = mat((215,220,225),.9); [box((-2.4+i*.16,3.88,5.6),(.05,.03,.6),sc,bev=0) for i in range(3)]
    X = 35.82-34.72
    def f(t, T):
        h = drop(t-X+.16,14); B.location.z = h[0] if t > X-.16 else 14; im = math.exp(-(t-X)*7) if t > X else 0; q = .16*im*sin(t*75); wk = sm((t-X)/.1)
        sleeper(y,t,(0,-.5,0),(0,4*sin(t*2.5),0),head=(0,-10+14*wk,0),L=(-.5,-1.1,1.05),R=(.5,-1.1,.95),lids=(lerp(-1,1,wk),)*2,brow=(1.1*wk,)*2,tilt=(-wk,-wk),amt=lerp(snore(t,1),.8,wk),squash=1+.1*im); hold(p,y,(0,-.85,1.0)); cam((q,-12.2+1.0*sm(t/1.7),4.2+q),(0,0,4.0),50)
    return f
def prove():
    wd = courtset(); cam = camera(); m = LawMan(); y = Boxy(scale=.95); p = pillow(.9); box((1.05,.1,1.5),(3.6,1.2,3.0),wd); box((1.05,.1,3.05),(3.9,1.5,.2),mat((150,92,54),.4)); dk = mat((134,80,46),.5); box((-1.3,-2.5,1.0),(2.5,.2,2.0),wd); box((-1.3,-2.5,2.05),(2.7,.35,.14),mat((150,92,54),.4))
    def f(t, T):
        e = env(T); a = T > 37.6; n = sm((T-38.6)/.2); w = sin(t*11)
        m.pose(loc=(1.05,1.4,1.0), rot=(0,0,-8), head=(5*e,4*sin(t*2),-14), look=(-.6,-.4), L=(-1.5,-1.25,lerp(1.5,1.35+.15*sin(t*9),1)) if a else (-.9,-1.3,1.9), pl=(-1,0,-.4), R=(1.1,-1.2,1.2+.3*abs(sin(t*4))), point=(True,False), lids=(.5,.5), brow=(.1,.8), tilt=(.4,-.1), mouth='smirk', amt=.08+1.15*e)
        y.pose(loc=(-1.35,-1.3,.0), rot=(0,0,14), head=(0,5*sin(t*2),lerp(24,10*w,n)), L=(lerp(-.5,-1.45,n),-1.1,lerp(1.1,1.7,n)), R=(lerp(.5,1.35,n),-1.1,lerp(1.1,1.75,n)), pl=(-1,0,-.6), pr=(1,0,-.6), look=(lerp(.7,0,n),.1), lids=(1,1), brow=(1,1), tilt=(-1,-1), mouth='smile' if n > .5 else 'frown', amt=.1+.5*n*abs(sin(t*9))); hold(p,y,(0,-.8,1.0)); p.scale = (.9*(1-n)+.001,)*3; cam((0,-14.6+1.3*sm(t/3.6),4.8),(0,0,4.1),50)
    return f
def key():
    courtset(); cam = camera(); y = Boxy(); k = key_(); gl = mat((255,235,130),.3,emit=2.5); st = [box((0,0,0),(.07,.02,2.6),gl,bev=0) for i in range(6)]; m = LawMan(scale=.9)
    def f(t, T):
        u = sm((T-41.45)/.35); s_ = sm((T-40.75)/.2); w = sin(t*16); pop_ = back((T-41.8)/.25) if T > 41.8 else 0
        y.pose(loc=(-.25,-.9,0), rot=(0,0,0), head=(lerp(22*s_,0,u),4*w*(1-u)*s_,0), L=(-1.15,-.5,1.1+.15*pop_), R=(lerp(1.1,lerp(.62,1.35,u),s_),lerp(-.5,-1.15,s_),lerp(.4,lerp(.5,2.15,u),s_)), look=(lerp(0,.75,u),lerp(-.8*s_,.25,u)), lids=(1,1), brow=(1.1,1.1), tilt=(-1,-1), mouth='frown' if u < .5 else 'flat', amt=.1+.75*pop_); q = handpos(y,1,(0,-.2,.65)); k.location = q; k.scale = (1.5*s_+.001 if T > 41.3 else .001,)*3; k.rotation_euler = (0,.3*sin(t*14)*u,0)
        for i, o in enumerate(st): o.location = q+Vector((0,.35,0)); o.rotation_euler = (0,i*pi/6+t*1.2,0); o.scale = (pop_*.9+.001,)*3
        m.pose(loc=(2.0,1.5,.2), rot=(0,0,-14), head=(0,0,-10), look=(-.7,-.2), L=(-1.0,-1.1,.9), lids=(.05,.4), brow=(0,1), mouth='smirk', amt=.5*pop_); z = s_*(1-u); cam((lerp(0,.25,z),lerp(-13.2,-8.2,z),lerp(4.2,2.9,z)),(lerp(.1,.1,z),0,lerp(3.9,2.7,z)),50)
    return f
def argue():
    street(); cam = camera(); y = Boxy(); c1, c2 = Cop1(), Cop2(); G = car((0,5.0,0)); wh = empty(); dk = mat((28,28,34),.5); torus((0,0,0),.62,.1,dk,wh,(rad(90),0,0)); ball((0,0,0),(.2,.08,.2),dk,wh); [cyl((0,0,0),(sin(a)*.6,0,cos(a)*.6),.055,dk,wh) for a in (pi/2,-pi/2,pi)]; p = pillow(1.1)
    def f(t, T):
        a = back((T-43.05)/.25) if T > 43.05 else 0; b = back((T-45.0)/.25) if T > 45 else 0; s_ = sm((T-45.0)/.2); z = T > 46.15; w = sin(t*4)
        c1.pose(loc=(lerp(-4.8,-2.1,a),-.35,0), rot=(0,0,24), R=(1.15,-1.2,1.35), L=(-1,-.5,.3), look=(.7,0), lids=(.1,.1), tilt=(.9,.9), mouth='frown'); wh.location = handpos(c1,1,(-.2,-.4,.15)); wh.rotation_euler = (0,.5*sin(t*5),0)
        c2.pose(loc=(lerp(4.8,2.1,b),-.35,0), rot=(0,0,-24), L=(-1.15,-1.2,1.3), R=(1,-.5,.3), look=(-.7,0), lids=(.1,.1), tilt=(.9,.9), mouth='frown'); p.location = handpos(c2,0,(.15,-.4,.1)); p.rotation_euler = (0,rad(12*sin(t*5)),0); p.scale = (.95,)*3
        y.pose(loc=(0,.7,0), rot=(0,3*w,0), head=(-10*z,4*w,0 if z else lerp(-24,24,s_)), L=(-1.45,-.9,1.7+.1*w), R=(1.45,-.9,1.7-.1*w), pl=(-1,0,-.6), pr=(1,0,-.6), look=(0 if z else lerp(-.8,.8,s_),.5*z), lids=(1,1), brow=(1,1), tilt=(-1,-1), mouth='flat', amt=.1+.85*env(T)); cam((0,-14.2+1.0*sm(t/4),4.3),(0,0,3.85),50)
    return f
def end():
    cabin(); cam = camera(); m = LawMan(); y = Boxy(scale=.92); p = pillow(1.1); mk = empty((0,0,0),m.head); pk = mat((150,90,210),.7); [ball((q*.36,-1.0,.68),(.42,.16,.24),pk,mk) for q in (-1,1)]; [tube([(q*.28-.16+.0,-1.16,.7),(q*.36,-1.18,.62),(q*.52,-1.14,.7)],.025,WHITE(),mk) for q in (-1,1)]; duck((-1.95,2.0,4.5),None,.32)
    def f(t, T):
        e = env(T); g = 0; m.pose(loc=(-.45,.1,.1), head=(4*e,4*sin(t*1.8),(-14 if T<48.35 else 14)*sm(abs(T-48.35)*5)*(47.6<T<49.5)), L=(-1.25,-1.15,1.5) if T < 48.35 else (-1.05,-1.2,1.1), R=(1.0,-1.2,1.1) if T < 48.35 else (1.2,-1.25,1.5), look=(0,.05), lids=(.1,.5), brow=(.1,1.0), tilt=(.3,-.2), mouth='smirk', amt=.05+1.1*e)
        sleeper(y,T,(2.35,-.15,-.05+.04*sin(t*3)),(0,-15,0),head=(0,-16,0),L=(-.5,-1.1,1.0),R=(.5,-1.1,.9),amt=snore(t+.3,.7)); hold(p,y,(0,-.85,.95)); p.scale = (.95,)*3; cam((0,-12.4+1.0*sm(t/4),4.5),(.1,0,4.1),50)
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
