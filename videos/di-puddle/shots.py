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
WAT = {}
def water(c=(60,185,232), em=.28):
    """glossy cartoon water with moving ripples; returns the material"""
    k = (c,em)
    if k in WAT: return WAT[k][0]
    m = bpy.data.materials.new('w'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(c),1); b.inputs['Roughness'].default_value = .1; b.inputs['Emission Color'].default_value = (*lin(c),1); b.inputs['Emission Strength'].default_value = em
    t = n.new('ShaderNodeTexNoise'); t.noise_dimensions = '4D'; t.inputs['Scale'].default_value = 1.6; u = n.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .6; u.inputs['Distance'].default_value = .2; q = n.new('ShaderNodeNewGeometry'); l.new(q.outputs['Position'],t.inputs['Vector']); l.new(t.outputs[0],u.inputs['Height']); l.new(u.outputs['Normal'],b.inputs['Normal']); WAT[k] = (m,t.inputs['W']); return m
def flow(t): [setattr(w,'default_value',t*1.5) for _,w in WAT.values()]
FOAM = lambda: mat((246,252,255),.5,emit=.25)
def puddle(blobs, z=.03):
    for i,(x,y,a,b) in enumerate(blobs): cyl((x,y,-.06),(x,y,z+i*.003),1,water(),seg=48).scale = (a,b,1)
def rings(spots, every=.8, R=.7):
    o = [(torus((x,y,.06),1,.05,FOAM()),i*.37) for i,(x,y) in enumerate(spots)]
    def f(t):
        for g,p in o: k = ((t+p)%every)/every; s = .05+R*k; g.scale = (s,s*.7,max(.02,.5*(1-k)))
    return f
def rain(n=230, seed=4, hx=7, y0=-7, y1=6):
    """one mesh of falling streaks that loops"""
    random.seed(seed); V, F_ = [], []
    for i in range(n):
        x,y,z = random.uniform(-hx,hx),random.uniform(y0,y1),random.uniform(0,13); h = random.uniform(.35,.75); w = .014
        for dz in (0,13): k = len(V); V += [(x-w,y,z+dz),(x+w,y,z+dz),(x+w+.1*h,y,z+dz+h),(x-w+.1*h,y,z+dz+h)]; F_.append((k,k+1,k+2,k+3))
    me = bpy.data.meshes.new('r'); me.from_pydata(V,[],F_); o = link(me,mat((214,236,250),.4,emit=.35),None,False)
    def f(t): k = (t*24)%13; o.location = (-k*.1,0,-k)
    return f
def street(wet=True, shelter=True, back=True, pud=True):
    """rainy road, pavement and bus stop"""
    world((168,200,226),1.0); sun((46,0,-30),2.0,(1,.98,.94)); light((-4,-12,6),(0,0,3),1000,6,(1,.97,.93))
    box((0,-4,-.1),(70,11,.2),mat((84,90,104),.45,0,.4,18),bev=0); box((0,8.6,.02),(70,14,.46),mat((176,178,184),.8,0,.2,10),bev=0); box((0,1.55,.03),(70,.3,.5),mat((206,208,212),.7),bev=.04); [box((x*2.6,-6.2,.01),(1.5,.22,.02),WHITE(),bev=0) for x in range(-5,6)]
    if back: houses(13,6,x0=-11); [ball((-5.4+i*5.2,30,15.5+i%2*1.4),(3.8,1,1.5),mat((214,222,232),1,emit=.35)) for i in range(4)]; [ball((-3.4+i*5.2,29.6,14.9+i%2*1.4),(2.6,1,1.1),mat((196,206,220),1,emit=.3)) for i in range(4)]
    if shelter:
        r = mat((226,44,54),.35); g = mat((176,216,232),.15); [cyl((q*3.3,3.9,.25),(q*3.3,3.9,7.2),.1,r) for q in (-1,1)]; box((0,3.3,7.35),(7.4,2.6,.28),r,bev=.1); box((0,4.1,4.2),(6.4,.08,5.2),g,bev=0); [box((q*1.07,4.03,4.2),(.07,.07,5.2),r,bev=0) for q in (-1,1)]; A.shot in ('wave','rain','hit','drip') and sign(['BUS STOP'],4.4,.72,(0,1.96,7.4),(250,250,248),(200,30,40))
    if pud: puddle(((0,-2.2,3.9,1.9),(-2.6,-1.6,2.6,1.5),(2.8,-2.7,2.6,1.4)))
def brolly(c=(255,80,150), c2=(255,240,245)):
    """umbrella, handle end at the origin"""
    G = empty(); cyl((0,0,0),(0,0,2.5),.045,mat((60,50,50),.4),G); H_ = empty((0,0,1.75),G); ball((0,0,0),(1.5,1.5,.85),mat(c,.6),H_,cut=((0,0,0),(0,0,1))); ball((0,0,.01),(1.46,1.46,.8),mat([int(v*.8) for v in c],.7),H_,cut=((0,0,0),(0,0,1))); ball((0,0,.87),.07,mat((60,50,50),.4),H_); [tube([(1.5*sin(a)*cos(b),-1.5*cos(a)*cos(b),.86*sin(b)) for b in (0,.5,1.0,1.5)],.03,mat(c2,.6),H_) for a in (-1.2,-.6,0,.6,1.2)]; return G, H_
def ring(c=(255,90,150)):
    G = empty(); torus((0,0,0),1.15,.36,mat(c,.3),G); [setattr(ball((1.15*sin(a),-1.15*cos(a),0),(.17,.39,.385),WHITE(),G,(0,0,a)),'rotation_euler',(0,0,a+pi/2*0)) for a in (i*pi/3+.5 for i in range(6))]; return G
def bag():
    G = empty(); box((0,0,-.55),(.95,.45,1.0),mat((255,150,40),.6),G,bev=.08); torus((0,0,.0),.25,.035,mat((255,150,40),.6),G,(rad(90),0,0)); tube([(.2,0,-.2),(.3,0,.5),(.42,0,.95)],.11,mat((214,150,76),.8),G); tube([(-.2,0,-.2),(-.3,0,.35),(-.35,0,.6)],[.08,.08,.05],mat((236,246,226),.6),G); [tube([(-.33,0,.5),(-.4+q*.2,0,.85),(-.45+q*.35,0,1.0)],[.07,.09,.03],mat((70,160,60),.7),G) for q in (-1,0,1)]; return G
def fish(c=(255,140,40)):
    G = empty(); ball((0,0,0),(.5,.16,.27),mat(c,.3),G); [ball((.55,0,q*.16),(.2,.05,.15),mat(c,.4),G,(0,-q*.6,0)) for q in (-1,1)]; ball((-.28,-.14,.07),.07,WHITE(),G,seg=12); ball((-.3,-.2,.07),.04,BLACK(),G,seg=12); ball((.02,-.15,0),(.05,.05,.24),WHITE(),G); return G
def surf(depth=4.5, parent=None):
    """big cartoon wave, curling towards +X, unit height about 1 at scale 1"""
    P = [(-9,0),(-7,.1),(-5,.28),(-3.6,.5),(-2.4,.74),(-1.3,.92),(-.2,1.0),(.9,.97),(1.7,.84),(2.1,.66),(1.95,.56),(1.5,.64),(.9,.66),(.3,.58),(-.1,.42),(-.15,.26),(.2,.12),(.9,.03),(1.5,0)]
    H0 = 8.2; Q = []
    for i in range(len(P)-1):
        a,b,c,d = P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for k in range(5): u = k/5; Q.append(tuple(.5*(2*b[j]+(c[j]-a[j])*u+(2*a[j]-5*b[j]+4*c[j]-d[j])*u*u+(3*b[j]-a[j]-3*c[j]+d[j])*u**3) for j in (0,1)))
    Q.append(P[-1]); n = len(Q); bm = bmesh.new(); A_ = [bm.verts.new((x,-depth/2,z*H0)) for x,z in Q]; B_ = [bm.verts.new((x,depth/2,z*H0)) for x,z in Q]; bm.faces.new(A_); bm.faces.new(B_[::-1]); [bm.faces.new((A_[i],B_[i],B_[(i+1)%n],A_[(i+1)%n])) for i in range(n)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); me = bpy.data.meshes.new('w'); bm.to_mesh(me); bm.free(); G = empty((0,0,0),parent); link(me,water((40,160,224),.3),G,False); random.seed(6); fm = []
    for i in range(0,n-12):
        x,z = Q[i]
        if x < -3.2 and i < 40: continue
        if 22 < i < 62: fm += [ball((x+random.uniform(-.1,.1),-depth/2+random.uniform(-.15,.9),z*H0+random.uniform(-.1,.2)),random.uniform(.22,.46),FOAM(),G,seg=14)]
    for s_, c in ((.82,(120,214,246)),(.62,(150,226,250)),(.42,(120,214,246))): tube([((x+.5)*s_-.9*(1-s_)*2,-depth/2-.03,z*H0*s_) for x,z in P[4:9]],[.05,.12,.16,.12,.04],mat(c,.3,emit=.3),G)
    [ball((random.uniform(-.6,1.9),-depth/2-.1,random.uniform(0,.8)),random.uniform(.25,.5),FOAM(),G,seg=14) for _ in range(14)]
    return G, fm
def drips(ps, n=10, seed=2):
    """water running off people: ps = [(person, reach)]"""
    random.seed(seed); m = mat((90,200,245),.1,emit=.4); D = [(p,ball((0,0,-50),(.045,.045,.1),m,seg=10),random.uniform(-.95,.95),random.uniform(-.95,-.5),random.choice((4.0,3.6,2.6,2.1)),random.random(),random.uniform(.55,.8)) for p in ps for _ in range(n)]
    def f(t):
        for p,o,x,y,z,ph,ev in D: k = (t+ph)%ev; s_ = p.root.scale.x; z1 = z-6*k*k; o.location = (p.root.location.x+x*s_,p.root.location.y+y*s_,p.root.location.z+z1*s_) if z1 > .1 else (0,0,-50)
    return f
def soak(p, c=(74,46,28)):  # hair plastered over the face
    m = mat(c,.25); [tube([(x*.7,-.45,.92),(x,-.9+.25*abs(x),.5),(x*1.08,-.97+.3*abs(x),z)],[.14,.12,.04],m,p.head) for x,z in ((-.62,-.1),(-.3,.22),(.02,.3),(.34,.2),(.66,-.15))]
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

def queue():
    g, s_, c, k = Person(**GRAN), Person(**SUIT), Person(**CURL), Person(**{**KID1,'scale':.66}); return g, s_, c, k
def wave():
    street(); cam = camera(); g, s_, c, k = queue(); W_, fm = surf(); rn = rain(); sp = splash(90,(-.6,.2,2.5),3,3.4,8,60,(.08,.24)); u1, H1 = brolly()
    def f(t, T):
        q = cl(t/.62); x = lerp(-3.1,.9,q*q*.6+q*.4); rn(t); flow(t*2); W_.location = (x,-.7,-.3); W_.rotation_euler = (0,rad(5*q),0); W_.scale = (1,1,1.0+.06*sin(t*9)); sp(t-.28,t>.4); sh = .05*sin(t*55)
        g.pose(loc=(-.35+sh,1.9-.6*0,.25),rot=(0,6*q,0),L=(-1.0,-.8,2.5),R=(1.05,-.8,2.4),pl=(-1,0,0),pr=(1,0,0),head=(-8,0,26),look=(-.9,.5),lids=(1,1),brow=(1.1,1.1),tilt=(-1,-1),mouth='flat',amt=1.05)
        k.pose(loc=(1.25-sh,1.2,.25),L=(-.9,-.9,2.3),R=(.9,-.9,2.3),pl=(-1,0,0),pr=(1,0,0),head=(-8,0,30),look=(-.9,.6),lids=(1,1),brow=(1,1),tilt=(-1,-1),mouth='flat',amt=.9)
        c.pose(loc=(2.3+sh,2.6,.25),R=(1.1,-.9,2.4),L=(-.8,-1.1,1.9),head=(-4,0,34),look=(-.9,.4),lids=(1,1),brow=(1.1,1.1),tilt=(-1,-1),mouth='flat',amt=1); s_.pose(loc=(-2.5,2.7,.25),L=(-1,-.9,2.4),R=(1,-.9,2.4),head=(-20,0,20),look=(-.5,.9),lids=(1,1),brow=(1,1),tilt=(-1,-1),mouth='flat',amt=1)
        hold(u1,c,1,(0,0,-.1),(0,25+30*q,0)); H1.scale = (1,1,1-2*sm((t-.25)/.15)); j = .1*sm(t/.5); cam((j*sin(t*70),-15.2+1.3*sm(t),4.5),(0,0,4.4),50,2.5*j*sin(t*50))
    return f
def nick():
    street(); cam = camera(); y = Drunk(); c1, c2 = Cop1(), Cop2(); cu = cuffs(); rn = rain(); rg = rings([(-1.8,-2.6),(1.9,-3.1),(.3,-3.8),(-.9,-1.2),(3,-1.8)]); bl = blues(); d = drips([y],12); dk = duck((1.4,-3.3,0),None,.34)
    def f(t, T):
        rn(t); rg(t); flow(t); bl(t,.7); im = math.exp(-t*7); e = env(T); no = sin((T-2.1)*15)*(2.2<T<2.95 or 3.3<T<4.1); w = sin(t*4)
        y.pose(loc=(0,-.9,.0),rot=(0,2*w,0),head=(-14*im,2*w,16*no),L=(-.45,-1.3,1.35+.1*w+.5*im),R=(.45,-1.3,1.35+.1*w+.5*im),look=(0,.1),lids=(1,1),brow=(1.1,1.1),tilt=(-1,-1),mouth='flat' if T < 2 else 'frown',amt=.1+.95*e); snug(y,cu); d(t)
        c1.pose(loc=(-2.0,.0,0),rot=(0,0,20),R=(1.0,-1.2,1.5),L=(-1,-.5,.3),look=(.7,0),lids=(.15,.15),tilt=(.9,.9),mouth='frown'); c2.pose(loc=(2.0,.0,0),rot=(0,0,-20),L=(-1.0,-1.2,1.5),R=(1,-.5,.3),look=(-.7,0),lids=(.1,.1),tilt=(.8,.8),mouth='frown'); dk.location = (1.5-.5*t,-3.3,.02+.04*sin(t*5)); dk.rotation_euler = (0,rad(8*sin(t*4)),rad(-50)); cam((.15*im*sin(t*70),-14.6+1.2*sm(t/3.2)-1.4*im,4.4),(0,0,3.9),50)
    return f
def likkle():
    street(); cam = camera(); y = Drunk(); cu = cuffs(); rn = rain(); d = drips([y],8); drop_ = ball((0,0,0),(.2,.2,.27),water((70,190,240),.5)); g = Person(**GRAN); r_ = ring(); b = bag(); rg = rings([(-1.8,-2.6),(1.9,-3.1),(.3,-3.8)])
    def f(t, T):
        rn(t); rg(t); flow(t); d(t); e = env(T); y.pose(loc=(-.55,-.9,0),head=(0,5,-8),L=(-.3,-1.35,1.2),R=(.35,-1.35,1.2),look=(.1,-.6),lids=(.9,.9),brow=(1,1),tilt=(-1,-1),mouth='smile',amt=.05+.8*e,point=(True,True)); snug(y,cu); q = (handpos(y,0)+handpos(y,1))/2; drop_.location = q+Vector((0,-.25,.52+.05*sin(t*8))); drop_.scale = (.17+.02*sin(t*12),.17,.24)
        x = lerp(4.6,.9,t/1.36); z = -1.35+.12*sin(t*6); g.pose(loc=(x,-3.4+.4*0,z),rot=(0,7*sin(t*5),0),L=(-1.2,-.7,2.0+.5*sin(t*14)),R=(1.2,-.7,2.0-.5*sin(t*14)),look=(-.3,.1),lids=(1,1),brow=(1,1),tilt=(-1,-1),mouth='flat',amt=.8); g.root.scale = (.8,)*3; r_.location = (x,-3.4,.55+.12*sin(t*6)); r_.scale = (.85,)*3; r_.rotation_euler = (0,rad(7*sin(t*5)),t); hold(b,g,1,(0,0,0)); cam((0,-14.0+.5*t,4.3),(0,0,3.75),50)
    return f
def rass():
    street(); cam = camera(); m = LawMan(snorkel=True); rn = rain(); sp = splash(40,(0,-2.2,.1),4,2.2,4.2,.7,(.05,.13)); rg = rings([(0,-2.4),(0,-2.4),(0,-2.4)],.9,3.0); dk = duck((-2.0,-3.4,0),None,.42); fs = fish()
    def f(t, T):
        rn(t); flow(t*1.5); e = env(T); r = T > 7.55; a = back(t/.28); rg(t); sp(t); j = abs(sin(t*9))
        m.pose(loc=(0,-2.2,lerp(-6.5,-1.05,a)+.2*j*r),head=(6*e,6*sin(t*8),0),look=(0,.05),L=(-1.6,-1.0,2.0+.5*sin(t*13)),R=(1.6,-1.0,2.0-.5*sin(t*13)),pl=(-1,0,-.5),pr=(1,0,-.5),lids=(1,1),brow=(1,1),tilt=(1,1),mouth='flat',amt=.15+1.2*e,point=(True,True)); dk.location = (-1.75+.1*sin(t*3),-3.9,.05*sin(t*7)); dk.rotation_euler = (0,rad(9*sin(t*6)),rad(25)); q = ((t+.1)%1.2)/1.2; fs.location = (1.0+1.6*q,-3.3,-.5+9*q*(1-q)*1.1); fs.rotation_euler = (0,rad(lerp(50,-70,1-q)),pi); cam((.05*sin(t*50)*e*r,-13.6+1.3*sm(t/2.6),4.3),(0,0,3.55),50)
    return f
def rain_():
    street(); cam = camera(); g, s_, c, k = queue(); rn = rain(330); rg = rings([(-1.8,-2.6),(1.9,-3.1),(.3,-3.8),(-.9,-1.6),(2.6,-1.6)]); u1, H1 = brolly((255,80,150)); u2, H2 = brolly((60,120,235))
    def f(t, T):
        rn(t); rg(t); flow(t); w = sin(t*3.2)
        g.pose(loc=(-.75,1.9,.25),rot=(0,1.5*w,0),L=(-.75,-1.1,1.75),R=(1.0,-.6,.5),head=(0,2*w,0),look=(.8*sin(t*2),0),lids=(.5,.5),mouth='flat'); hold(u1,g,0,(.05,0,-.1),(0,-4,0)); 
        k.pose(loc=(.75,1.2,.25+.18*abs(sin(t*7))),L=(-1.0,-.6,1.5),R=(1.0,-.6,1.5),look=(0,.5),head=(-12,0,0),lids=(1,1),mouth='smile',amt=.5); s_.pose(loc=(-2.5,2.7,.25),L=(-.45,-1.2,1.2),R=(.45,-1.2,1.1),look=(.5,-.1),lids=(.2,.2),tilt=(.6,.6),mouth='frown',head=(0,0,10));
        c.pose(loc=(2.35,2.3,.25),rot=(0,-1.5*w,0),R=(.75,-1.1,1.75),L=(-.6,-1.1,1.3),look=(-.4,-.6),head=(8,0,0),lids=(.4,.4),mouth='flat'); hold(u2,c,1,(0,0,-.1),(0,6,0)); cam((0,-16.6+1.5*sm(t/2.2),4.9),(0,0,4.5),50)
    return f
def mobay():
    street(shelter=False,pud=False,back=False); houses(17,6,x0=-11); [ball((-5.4+i*5.2,34,15.5+i%2*1.4),(3.8,1,1.5),mat((214,222,232),1,emit=.35)) for i in range(4)]; cam = camera(); sd = mat((246,218,150),.9,0,.3,20)
    cyl((0,-1.6,-.05),(0,-1.6,.3),1,sd,seg=48).scale = (5.6,4.6,1); cyl((0,-1.8,-.05),(0,-1.8,.36),1,water((40,196,214),.4),seg=48).scale = (4.9,3.9,1); rn = rain(160); rg = rings([(-1.8,-2.6),(1.9,-3.1),(.3,-4.2)]); [setattr(o,'name','r') for o in ()]
    def palm(x,y,s,l):
        G = empty((x,y,.2)); G.scale = (s,)*3; tr = mat((166,116,70),.9); tube([(0,0,0),(l*.3,0,2),(l,0,4.4)],[.26,.2,.15],tr,G); [(tube([(l,0,4.4),(l+1.1*cos(a),1.1*sin(a)*.6,5.0+.1*(i%2)),(l+2.2*cos(a),2.2*sin(a)*.6,4.0)],[.1,.34,.05],mat((50,160,70) if i%2 else (70,186,84),.8),G)) for i,a in enumerate(i_*2*pi/8 for i_ in range(8))]; [ball((l+q*.2,-.2,4.25),.17,mat((110,66,36),.8),G) for q in (-1,1)]; return G
    p1, p2 = palm(-2.9,2.2,1.25,.7), palm(3.1,2.8,1.45,-.8); sg = empty((0,2.6,0)); [cyl((q*1.3,0,0),(q*1.3,0,3.3),.1,mat((130,84,46),.8),sg) for q in (-1,1)]; sign(['WELCOME TO','MONTEGO BAY'],4.1,1.7,(0,-.14,3.9),(0,150,70),(255,214,0),parent=sg,sizes=[.55,.8]); box((0,0,3.9),(4.3,.16,1.9),mat((130,84,46),.8),sg)
    m = LawMan(snorkel=True); r_ = ring((255,200,20)); dk = duck((0,0,0),None,.4); cr = empty((2.2,-5.3,.35)); rc = mat((236,60,40),.4); ball((0,0,.2),(.42,.3,.24),rc,cr); [ball((q*.5,-.1,.42),(.17,.1,.17),rc,cr) for q in (-1,1)]; [(cyl((q*.14,-.2,.35),(q*.14,-.2,.6),.03,rc,cr),ball((q*.14,-.22,.63),.08,WHITE(),cr,seg=12),ball((q*.14,-.29,.63),.045,BLACK(),cr,seg=12)) for q in (-1,1)]; cv = empty((0,0,0)); tr_ = [cyl((0,0,0),(0,0,.01),.01,sd)]
    def f(t, T):
        rn(t); rg(t); flow(t); b = T > 13.4; z = .08*sin(t*3); s_ = back((T-13.4)/.35) if b else 0; sg.scale = (max(.001,s_),)*3
        for p,ph in ((p1,0),(p2,.12)): k = back((T-13.6-ph)/.35) if T > 13.6+ph else 0; p.scale = (max(.001,1.3*k),)*3; p.rotation_euler = (0,rad(3*sin(t*2+ph*9)),0)
        x = lerp(4.0,-.2,sm(t/2.2)); m.root.scale = (.72,)*3; m.pose(loc=(x,-2.3,-.55+z),rot=(0,4*sin(t*3),8),head=(0,4*sin(t*2),0),L=(-1.5,-.8,1.8+.5*sin(t*6)),R=(1.5,-.8,1.8-.5*sin(t*6)),lids=(.3,.3),brow=(.4,.4),mouth='smile',look=(0,0),amt=.1); r_.location = (x,-2.3,.85+z); r_.scale = (1.08,)*3; r_.rotation_euler = (0,rad(4*sin(t*3)),t*.6); dk.location = (-1.9+.3*sin(t),-3.9,.33+.05*sin(t*5)); dk.rotation_euler = (0,rad(8*sin(t*5)),rad(35)); cr.location.x = 1.7+.6*sin(t*3); cam((0,lerp(-13.5,-17.2,sm(t/2.0)),lerp(4.4,6.0,sm(t/2))),(0,0,lerp(2.2,3.6,sm(t/2))),50)
    return f
def smile():
    street(shelter=False,pud=False); cam = camera(); G = car(); y = Drunk(scale=.8); w = steer(); rn = rain(200); wp = [empty((q*.75-.25,-.98,2.1),G) for q in (-1,1)]; [cyl((0,0,0),(0,-.0,1.0),.035,BLACK(),o) for o in wp]; hn = [tube([(q*.62,-.72,.62),(q*.98,-.85,.78),(q*1.02,-.88,1.12)],[.17,.13,.02],mat((220,20,30),.4,emit=.25),y.head) for q in (-1,1)]; gr = [tube([(x,-1.0+.35*x*x-d_,-.56+.95*x*x+.12*x) for x in (-.5,-.25,0,.25,.5)],[r*.35,r,r*1.1,r,r*.35],m_,y.head) for r,m_,d_ in ((.15,mat((70,16,20),.6),0),(.115,WHITE(),.06))]
    def f(t, T):
        rn(t); k = sm((T-16.95)/.5); ev = T > 17.3; a = 40*sin(t*7); [setattr(o,'rotation_euler',(rad(-10),rad(a),0)) for o in wp]; hk = back((T-17.35)/.25) if ev else 0
        for o in hn: o.scale = (1,1,max(.001,hk)); o.hide_render = not ev
        driver(y,G,w,0,0,.03*abs(sin(t*13)),head=(6*k,-4*k,0),look=(lerp(.9*sin(t*3),.55,k),-.1),lids=(lerp(.9,.3,k),)*2,brow=(lerp(.5,-.5,k),)*2,tilt=(1.2*k,1.2*k),mouth='flat' if k < .3 else 'smirk',amt=0); [setattr(o,'hide_render',T < 17.2) for o in gr]; [setattr(o,'hide_render',True) for o in y.mouth.o.values() if T >= 17.2]; G.rotation_euler = (0,rad(.8*sin(t*11)),0); cam((0,lerp(-14.2,-10.2,sm((T-15.6)/2.2)),3.9),(0,0,lerp(3.1,3.35,k)),50,4*k)
    return f
def splosh():
    street(shelter=False,pud=False); puddle(((0,-1,7,4.6),)); cam = camera(); G = car(); y = Drunk(scale=.8); w = steer(); ws = []; rn = rain(140); sp = splash(100,(0,-2.6,.2),8,5.0,5.5,60,(.07,.2)); s2 = splash(50,(0,-3.0,.1),9,3.4,4,.5,(.06,.16))
    for q in (-1,1): g, _ = surf(3.0); ws.append((q,g))
    def f(t, T):
        rn(t); flow(t*2); d = lerp(7.5,.6,sm(t/.45)); k = back((t-.05)/.35) if t > .05 else 0; driver(y,G,w,0,d,0,L=(-.95,-.8,2.45),R=(.95,-.8,2.45),pl=(-1,0,0),pr=(1,0,0),lids=(.9,.9),brow=(1,1),tilt=(.8,.8),mouth='smile',amt=1,head=(-6,6*sin(t*16),0)); G.rotation_euler = (rad(-4),rad(2*sin(t*30)),0); sp(t+.06,t>.06); s2(t)
        for q,g in ws: g.location = (q*(1.9+.35*t),d+3.6,-.15); g.scale = (q*.56,1,max(.01,.98*k))
        cam((.08*sin(t*60),-14.3+.8*t,3.6),(0,0,4.0),50,2*sin(t*23))
    return f
def hit():
    street(); cam = camera(); g, s_, c, k = queue(); W_, fm = surf(3.2); rn = rain(); sp = splash(120,(.2,-.2,2.6),13,3.6,8,60,(.09,.26)); u1, H1 = brolly()
    def f(t, T):
        rn(t); flow(t*2); q = cl(t/.55); W_.location = (lerp(-4.6,1.6,q),-.2,-.4); W_.rotation_euler = (0,rad(lerp(-4,16,q)),0); sp(t-.08,t>.22); v = sm((t-.18)/.3); sh = .05*sin(t*60)
        g.pose(loc=(-.2+1.2*v+sh,1.3,.25+.9*v),rot=(0,24*v,0),L=(-1.1,-.8,2.3),R=(1.1,-.8,2.3),pl=(-1,0,0),pr=(1,0,0),head=(-10,0,22),look=(-.8,.5),lids=(1,1),brow=(1.1,1.1),tilt=(-1,-1),mouth='flat',amt=1.05,legs=(-40*v,30*v)); hold(u1,g,1,(0,0,-.1),(0,30+60*v,0)); H1.scale = (1,1,1-2*v)
        k.pose(loc=(1.9+v,1.0,.25+1.4*v),rot=(0,50*v,0),L=(-1,-.7,2.3),R=(1,-.7,2.3),lids=(1,1),brow=(1,1),tilt=(-1,-1),look=(-.9,.4),mouth='flat',amt=1); s_.pose(loc=(-2.0+.8*v,2.4,.25+.5*v),rot=(0,20*v,0),L=(-1,-.8,2.4),R=(1,-.8,2.4),lids=(1,1),brow=(1,1),tilt=(-1,-1),look=(-.9,.6),mouth='flat',amt=1); c.pose(loc=(2.4+.5*v,2.8,.25),L=(-1,-.8,2.3),R=(1,-.8,2.3),lids=(1,1),brow=(1,1),tilt=(-1,-1),look=(-.9,.3),mouth='flat',amt=1); cam((.12*sin(t*66)*v,-13.2+.6*t,3.0),(0,0,4.1),50,-4+3*sin(t*30)*v)
    return f
def granny():
    street(pud=False); box((0,-1,.28),(60,9,.5),water(),bev=0); cam = camera(); g = Person(**GRAN); soak(g,(205,205,212)); r_ = ring(); b = bag(); rn = rain(); sp = splash(46,(0,-2.6,.5),5,2.1,4.5,.6,(.05,.14)); fs = fish(); rg = rings([(0,-2.6),(0,-2.6)],.7,3)
    def f(t, T):
        rn(t); flow(t*1.5); sp(t); x = lerp(-1.2,.9,t/1.14); z = .14*sin(t*7); rg(t); g.pose(loc=(x,-2.4,-1.0+z),rot=(0,8*sin(t*6),10),lean=(10,0,0),L=(-1.1+.5*cos(t*13),-1.2,1.7+.8*sin(t*13)),R=(1.1,-.9,2.3),pr=(1,0,0),head=(-6,6*sin(t*6),6),look=(.3,.2),lids=(1,1),brow=(1,1),tilt=(.6,.6),mouth='flat',amt=.55+.4*abs(sin(t*11))); r_.location = (x,-2.4,.85+z); r_.rotation_euler = (0,rad(8*sin(t*6)),.6*t); hold(b,g,1,(0,0,.95),(0,15*sin(t*6),0)); q = (t%.9)/.9; fs.location = (-2.1+.9*q,-3.4,.1+7.5*q*(1-q)*1.4); fs.rotation_euler = (0,rad(lerp(50,-60,1-q)),pi); cam((0,-13.4+.6*t,4.2),(0,0,3.5),50,2*sin(t*5))
    return f
def drip():
    street(); cam = camera(); g, s_, c, k = queue(); soak(g,(205,205,212)); soak(s_,(30,24,22)); soak(k,(120,66,34)); rn = rain(120); d = drips([g,s_,c,k],13); fs = fish(); fs.parent = s_.head; fs.location = (0,-.1,1.25); dk = duck((0,0,1.0),k.head,.36); u1, H1 = brolly(); H1.scale = (1,1,-1); H1.location.z = 3.0; rg = rings([(-1.8,-2.6),(1.9,-3.1),(.3,-3.8)]); sw = mat((70,150,80),.5); [tube([(q*.5,-.6,.95),(q*.75,-.8,.4),(q*.7,-.85,-.3+.2*q)],[.08,.1,.03],sw,c.head) for q in (-1,1)]
    def f(t, T):
        rn(t); rg(t); flow(t); sk = sin(t*38)*(21.9 < T < 22.5); d(t*1.3); bk = blink(t,1.1); A_ = dict(lids=(.25*bk,)*2,tilt=(.7,.7),mouth='frown')
        g.pose(loc=(-.65,1.7,.25),rot=(0,6*sk,0),head=(0,5*sk,22*sk),L=(-.75,-1.1,1.75),R=(1.3,-.3,.1),look=(0,-.1),**A_); hold(u1,g,0,(.05,0,-.1),(0,-6,0)); k.pose(loc=(.8,1.0,.25),rot=(0,7*sk,0),head=(0,5*sk,25*sk),L=(-1.3,-.3,.2),R=(1.3,-.3,.2),look=(0,0),**A_)
        s_.pose(loc=(-2.4,2.3,.25),rot=(0,6*sk,0),head=(0,0,20*sk),L=(-1.3,-.3,.1),R=(1.3,-.3,.1),look=(.1,0),**A_); fs.rotation_euler = (0,rad(14*sin(t*19)),0); c.pose(loc=(2.35,2.0,.25),rot=(0,-6*sk,0),head=(0,0,-22*sk),L=(-1.3,-.3,.1),R=(1.3,-.3,.1),look=(0,0),**A_); cam((0,-15.8+1.3*sm(t/2.2),4.6),(0,0,4.1),50)
    return f
def dead():
    street(shelter=False,pud=False); cam = camera(); G = car(); y = Drunk(scale=.8); w = steer(); rn = rain(160); bl = blues(((-3,-6,4),(3,-6,4))); c = Cop1(); te = [ball((0,0,-50),(.06,.05,.1),mat((90,200,245),.1,emit=.4),seg=10) for _ in range(8)]
    def f(t, T):
        rn(t); b = sm((T-24.45)/.12); j = abs(sin(t*11))*(1-b); bl(t,1.2*b); driver(y,G,w,0,0,.05*j,head=(lerp(-10+14*sin(t*11),0,b),6*sin(t*5.5)*(1-b),lerp(0,18*sm((T-25.0)/.2),b)),L=(-.5,-1.15,lerp(1.1+.45*j,1.0,b)),R=(.5,-1.15,lerp(1.1+.45*sin(t*11)**2,1.0,b)),look=(.9*b*sm((T-25.0)/.1),.1*b),lids=(-1,-1) if not b else (1,1),brow=(1,1),tilt=(-.5-.5*b,)*2,mouth='smile' if T < 24.45 else 'flat' if T < 25 else 'frown',amt=(.6+.45*j)*(1-b)+.35*(b>.5)*(T<25)); G.rotation_euler = (0,rad(2.2*sin(t*11)*(1-b)),0)
        H = y.head.matrix_world.translation
        for i,o in enumerate(te): u = (t*1.3+i*.13)%1; q = (-1,1)[i%2]; o.location = (H.x+q*(.6+1.1*u),H.y-.7,H.z+.3+1.3*u-2.4*u*u) if not b else (0,0,-50)
        p = back((T-24.75)/.35) if T > 24.75 else 0; c.pose(loc=(2.35,.6,lerp(-6,0,p)),rot=(0,0,-32),head=(4,0,-14),L=(-1.0,-1.1,1.9),R=(1,-.5,.2),look=(-.7,-.3),lids=(.2,.2),tilt=(1,1),mouth='smirk'); cam((lerp(0,.45,p),-12.6+.6*sm(t/3)-1.3*p,4.0),(lerp(0,.45,p),0,3.3),50,1.5*sin(t*5.5)*(1-b))
    return f
def law():
    street(); cam = camera(); m = LawMan(snorkel=True); u1, H1 = brolly((0,155,58),(255,209,0)); rn = rain(200); rg = rings([(0,-2.2),(0,-2.2),(-2.2,-3.6),(2.1,-3.5)],1.0,2.4); dk = duck((0,0,0),None,.42); bk = car((0,0,0)); bk.rotation_euler = (0,0,rad(90)); bk.scale = (.22,)*3; wk_ = [ball((0,0,-50),random.uniform(.06,.16),FOAM(),seg=10) for _ in range(26)]
    def f(t, T):
        rn(t); rg(t); flow(t); e = env(T); z = .05*sin(t*2.4); ob = T > 28.4; m.pose(loc=(-.1,-2.0,-1.0+z),head=(5*e,5*sin(t*2),6*sin(t*1.5)),L=(-1.15,-1.0,1.9+.06*sin(t*4)),R=(1.0,-1.3,1.55+.25*abs(sin(t*3.2))) if not ob else (1.15,-1.3,2.1+.14*sin(t*9)),point=(False,ob),lids=(.6*blink(t,2),)*2,brow=(.5*e+.2,)*2,tilt=(.3*ob,)*2,mouth='flat',amt=.1+1.2*e); hold(u1,m,0,(0,0,-.1),(0,-14,0)); u1.scale = (1.15,)*3
        x = lerp(-4.2,4.4,cl((T-26.95)/1.9)); bk.location = (x,-3.9,.05); dk.location = (1.9+.2*sin(t),-3.2,.05*sin(t*5)); dk.rotation_euler = (0,rad(8*sin(t*5)),rad(-30)); 
        for i,o in enumerate(wk_): k = (t*2.2+i*.137)%1; o.location = (x-.55-.9*k,-3.9+(-1,1)[i%2]*(.3+.5*k),.1+2.6*k*(1-k)*(.5+.5*(i%3))) if -4 < x < 4.2 else (0,0,-50)
        cam((0,-14.8+1.2*sm(t/4.3),4.6),(0,0,3.45),50)
    return f
def fine():
    street(); cam = camera(); y = Drunk(); c = Cop1(); tk = ticket('£100'); tk.scale = (1.9,)*3; rn = rain(160); rg = rings([(-1.8,-2.6),(1.9,-3.1),(.3,-3.8)]); d = drips([y],8); u1, H1 = brolly((60,120,235))
    def f(t, T):
        rn(t); rg(t); flow(t); a = back(t/.25); s_ = math.exp(-max(0,T-31.05)*7)*(T>31.05); s2 = math.exp(-max(0,T-31.95)*7)*(T>31.95); w = sin(t*5)
        c.pose(loc=(lerp(-5,-1.7,a),-.6,0),rot=(0,0,16),R=(1.15,-1.3,1.55+.2*s_),L=(-.75,-.9,2.0),look=(.7,0),lids=(.15,.15),tilt=(.9,.9),mouth='smirk'); tk.location = handpos(c,1,(.42,-.55,.35)); tk.rotation_euler = (0,rad(3*w+7*s_),0); hold(u1,c,0,(0,0,-.1),(0,-10,0))
        y.pose(loc=(1.75,-.6,0),rot=(0,4*s_,-14),head=(-6,0,-10),look=(-.8,-.3),L=(-1.0,-.7,2.55),R=(1.0,-.7,2.55),pl=(-1,0,0),pr=(1,0,0),lids=(1,1),brow=(1.1,1.1),tilt=(-1,-1),mouth='flat',amt=.4+.5*(T>31)*abs(sin(t*6))); d(t); cam((.06*(s_+s2)*sin(t*70),-14.4+1.0*sm(t/2.4),4.5),(0,0,4.0),50)
    return f
def court():
    wd = courtset(); cam = camera(); m = LawMan(); gv = gavel(m); y = Drunk(scale=.95); soak(y); box((1.05,.1,1.5),(3.6,1.2,3.0),wd); box((1.05,.1,3.05),(3.9,1.5,.2),mat((150,92,54),.4)); dock(wd); d = drips([y],14); puddle(((-1.3,-4.6,2.0,1.0),)); rg = rings([(-1.3,-4.6),(-1.8,-4.8)]); dk = duck((-.4,-4.8,.03),None,.34); bl = []
    def f(t, T):
        e = env(T); flow(t); rg(t); d(t); k = sm((T-33.8)/.2); g = cl((T-33.9)/1.2); hz = abs(sin((T-33.85)*pi/.47)) if T > 33.85 else 1; im = math.exp(-((T-33.85)%.47)*9)*(T>34.3)
        m.pose(loc=(1.05,1.4,1.0),rot=(0,0,-8),head=(5*e,4*sin(t*2),-14),look=(-.6,-.4),L=(-1.1,-1.3,1.5),R=(lerp(1.2,1.5,hz),lerp(-1.3,-.7,hz),lerp(1.45,2.4,hz)),pr=(1,.3,lerp(.5,-.6,hz)),lids=(.5,.5),brow=(.1,.6),tilt=(.5,.5),mouth='flat',amt=.1+1.15*e); gv.rotation_euler = (rad(lerp(25,-10,hz)),0,0)
        y.pose(loc=(-1.35,-1.3,.1*im),rot=(0,0,10),head=(-8*k,3*sin(t*3),14*(1-k)),look=(.5*(1-k),lerp(.2,.9,k)),L=lerp(Vector((-.45,-1.2,1.2)),Vector((-.9,-.95,2.5)),k),R=lerp(Vector((.45,-1.2,1.2)),Vector((.9,-.95,2.5)),k),lids=(1,1),brow=(1.1,1.1),tilt=(-1,-1),mouth='frown' if not k else 'flat',amt=.25+.6*g); dk.location.x = -.5+.2*sin(t*2); cam((.1*im*sin(t*80),-14.8+1.2*sm(t/2.6),4.7),(0,0,4.1),50)
    return f
def mumma():
    street(shelter=False,pud=False); puddle(((0,-2.4,6,2.2),)); cam = camera(); m = Person(**MUM); k1, k2 = Person(**KID1), Person(**KID2); W_, fm = surf(3.0); G = car((0,0,0),(60,120,235)); G.rotation_euler = (0,0,rad(90)); d_ = Person(**{**LAD,'scale':.8}); P, pf = copcar(); P.rotation_euler = (0,0,rad(90)); rn = rain(200); sp = splash(110,(0,.2,2.0),21,3.4,7.5,60,(.08,.22)); dd = drips([m,k1,k2],10); bp_ = [(box((0,.62,1.0),(.95,.45,1.1),mat(c,.6),k.chest,bev=.12)) for k,c in ((k1,(255,90,60)),(k2,(160,90,220)))]; bl = blues()
    def f(t, T):
        rn(t); flow(t*1.6); pf(t); X = 37.35; u = T-X; v = sm(u/.2); x = lerp(-9,9.5,cl((T-36.9)/.75)); G.location = (x,-3.9,0); d_.pose(loc=(x,-3.9,-.16),rot=(0,0,90),L=(-.5,-1.1,1),R=(.5,-1.1,1),lids=(.9,.9),mouth='smile',amt=.4)
        px = lerp(-9,-2.0,sm((T-37.75)/.6)); P.location = (px,-4.3,0); bl(t,.9*(T>37.9)); W_.location = (lerp(-6.5,6.5,cl((T-37.02)/.72)),-.9,-.5); W_.scale = (.8,1,.86 if T < 37.8 else .001); sp(u+.13,u>0); wk = (1-v)*sin(t*8)
        sx = lambda a: a if not v else a+.06*sin(t*40)*math.exp(-u*4)
        E = dict(lids=(.6,.6),mouth='smile',amt=.1) if not v else dict(lids=(.9,.9) if u > .5 else (1,1),brow=(1,1),tilt=(-1,-1),mouth='frown' if u > .6 else 'flat',amt=.0 if u > .6 else .95)
        m.pose(loc=(sx(-.15),2.1,.25+.06*abs(wk)),L=(-1.1,-.5,.5) if not v else (-1.25,-.7,1.1),R=(1.1,-.5,.5) if not v else (1.25,-.7,1.1),legs=(24*wk,-24*wk),look=(0,-.1),**E); k1.pose(loc=(sx(-1.95),1.8,.25+.1*abs(wk)),legs=(30*wk,-30*wk),L=(-1.1,-.4,.4),R=(1.15,-.4,1.6) if not v else (1.2,-.6,1.0),look=(.3,.2),**E); k2.pose(loc=(sx(1.65),1.7,.25+.1*abs(wk)),legs=(-30*wk,30*wk),R=(1.1,-.4,.4),L=(-1.15,-.4,1.9) if not v else (-1.2,-.6,1.0),look=(-.3,.2),**E); dd(t) if v else None; cam((.1*sin(t*60)*math.exp(-max(0,u)*4)*(u>0),-15.4+1.1*sm(t/3.5),4.5),(0,0,3.9),50)
    return f
def guilty():
    wd = courtset(); cam = camera(); m = LawMan(); gv = gavel(m); y = Person(**{**LAD,'scale':.95}); box((1.05,.1,1.5),(3.6,1.2,3.0),wd); box((1.05,.1,3.05),(3.9,1.5,.2),mat((150,92,54),.4)); dock(wd)
    def f(t, T):
        e = env(T); X = [39.2,40.85]; h, im = 1, 0
        for x in X:
            if x-.5 < T < x: h = min(h,1-sm((T-x+.1)/.1))
            if x <= T < x+.35: h = 0; 
            if T >= x: im = math.exp(-(T-x)*8)
        m.pose(loc=(1.05,1.4,1.0),rot=(0,0,-8),head=(5*e,4*sin(t*2),-14),look=(-.6,-.4),L=(-1.1,-1.3,1.5),R=(lerp(1.2,1.5,h),lerp(-1.3,-.7,h),lerp(1.45,2.4,h)),pr=(1,.3,lerp(.5,-.6,h)),lids=(.5,.5),brow=(.1,.6),tilt=(.5,.5),mouth='flat',amt=.1+1.15*e); gv.rotation_euler = (rad(lerp(25,-10,h)),0,0); k = T > X[1]
        y.pose(loc=(-1.35,-1.3,.14*im),rot=(0,0,10),head=(0,3*sin(t*3),18*(not k)),look=(.5*(not k),.2),L=(-.45,-1.2,1.2) if not k else (-.75,-1.0,2.75),R=(.45,-1.2,1.2) if not k else (.75,-1.0,2.75),lids=(1,1),brow=(1.1,1.1),tilt=(-1,-1),mouth='frown' if not k else 'flat',amt=.9*k); q = .15*im*sin(t*80); cam((q,-14.4+1.3*sm(t/2.7),4.8+q),(0,0,4.1),50)
    return f
def harsh():
    street(); cam = camera(); m = Person(**MUM); k1, k2 = Person(**KID1), Person(**KID2); soak(m,(120,66,34)); soak(k1,(120,66,34)); rn = rain(120); dd = drips([m,k1,k2],12); dk = duck((0,0,1.0),k1.head,.34); rg = rings([(-1.8,-2.6),(1.9,-3.1),(.3,-3.8)]); tw = mat((250,250,248),.95); torus((0,-.05,1.72),.62,.2,tw,m.chest)
    def f(t, T):
        rn(t); rg(t); flow(t); dd(t); e = env(T); h = T > 42.65; n = sin((T-42.6)*10)*h; m.pose(loc=(0,-.3,0),rot=(0,2*sin(t*3),0),head=(0,3*n,20*n),L=(-1.3,-1.0,1.5+.25*h),R=(1.3,-1.0,1.5+.25*h),pl=(-1,0,-.6),pr=(1,0,-.6),look=(0,0),lids=(.85,.85),brow=(.9,.9),tilt=(-.9,-.9),mouth='frown',amt=.05+1.1*e)
        for k,x,s_ in ((k1,-1.95,1),(k2,1.9,-1)): k.pose(loc=(x,-.7,0),head=(-6,0,22*n*s_ if h else -18*s_*-1),L=(-1.0,-.6,.6),R=(1.0,-.6,.6),look=(.6*s_,.5) if not h else (0,0),lids=(.8,.8),brow=(.8,.8),tilt=(-.6,-.6),mouth='frown'); 
        cam((0,-13.9+1.3*sm(t/2.3),4.3),(0,0,3.9),50)
    return f
def end():
    street(); cam = camera(); m = LawMan(); y = Drunk(scale=.92); soak(y); cu = cuffs(); g = Person(**GRAN); soak(g,(205,205,212)); r_ = ring(); rn = rain(130); rg = rings([(-1.8,-3.6),(1.9,-3.9),(.3,-4.4)]); d = drips([y],8); b = bag()
    def f(t, T):
        rn(t); rg(t); flow(t); e = env(T); pk = sm((T-46.35)/.9); m.pose(loc=(-1.0,-.4,0),rot=(0,0,6),head=(4*e,4*sin(t*1.8),(-14 if T<45.5 else 14)*sm(abs(T-45.5)*5)*(44.8<T<46.5)),L=(-1.25,-1.15,1.9) if T < 45.5 else (-1.05,-1.2,1.1),R=(1.0,-1.2,1.1) if T < 45.5 else (1.2,-1.25,1.9),look=(0,.05),lids=(.5*blink(t+.4,1.9),)*2,brow=(.1,1.0),tilt=(.3,-.2),mouth='smirk',amt=.05+1.1*e)
        y.pose(loc=(1.65,-.1,0),rot=(0,0,-8),head=(0,3*sin(t*2),-10),look=(-.3,.2-.7*pk),L=(-.45,-1.3,1.15),R=(.45,-1.3,1.15),lids=(1,1),brow=(1,1),tilt=(-1,-1),mouth='frown'); snug(y,cu); d(t); x = lerp(4.6,.5,pk); z = .1*sin(t*5); g.root.scale = (.8,)*3; g.pose(loc=(x,-3.2,-1.35+z),rot=(0,6*sin(t*5),0),L=(-1.1,-.9,1.9+.4*sin(t*11)),R=(1.1,-.9,2.2),head=(0,0,20),look=(.7,.3),lids=(.3,.3),brow=(.2,.2),tilt=(1,1),mouth='frown'); r_.location = (x,-3.2,.5+z); r_.scale = (.85,)*3; r_.rotation_euler = (0,rad(6*sin(t*5)),t*.5); hold(b,g,1,(0,0,.5)); cam((0,-13.9+.9*sm(t/3.5),4.6),(0,0,4.05),50)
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
upd = globals()[name if name != 'rain' else 'rain_'](); [setattr(m_.cycles,"emission_sampling","NONE") for m_ in bpy.data.materials]; setup(int(720*A.scale), int(1280*A.scale), A.spp); os.makedirs(A.out, exist_ok=True)
fr = list(range(n0,n1))
if A.still: fr = [n0+int((i+.5)*(n1-n0)/A.still) for i in range(A.still)]
p, q = map(int,A.part.split('/')); fr = fr[p::q]; t0 = time.time()
for f in fr:
    o = f'{A.out}/{f:05d}.jpg'
    if os.path.exists(o) and not A.still: continue
    upd((f-n0)/FPS, f/FPS); bpy.context.scene.render.filepath = o+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(o+'.tmp.jpg', o)
print('SHOT', name, len(fr), 'frames', round((time.time()-t0)/max(1,len(fr)),2), 's/frame', flush=True)