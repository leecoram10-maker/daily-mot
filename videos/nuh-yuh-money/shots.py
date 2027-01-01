"""python shots.py SHOT OUTDIR [--still N] [--scale .5] : renders one shot (or N evenly spaced stills)"""
import sys, os, math, random, time, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib as L, bpy
from lib import *
from timing import SHOTS, FPS
ap = argparse.ArgumentParser(); ap.add_argument('shot'); ap.add_argument('out'); ap.add_argument('--still', type=int, default=0); ap.add_argument('--scale', type=float, default=1); ap.add_argument('--spp', type=int, default=8); ap.add_argument('--part', default='0/1'); A = ap.parse_args()
ENV = json.load(open(HERE+'/env.json'))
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

def drag():
    garden(); cam = camera(); _, tub = hottub(); c1, c2, y = Cop1(), Cop2(), YouTub(shades=True); dk = duck((.9,-1.1,1.3)); sp = splash(90, (0,-.3,1.3), 2, 2.4, 6, .9)
    def f(t, T):
        w = sin(t*17); h = sin(t*9); up = .15+.55*sm(t/2.3)
        tub(t); sp(t); dk.location = (1.0+.1*sin(t*7),-1.15,1.33+.12*sin(t*11)); dk.rotation_euler = (.2*sin(t*9),.25*sin(t*13),t)
        y.pose(loc=(.12*w,-.25,-.35+up+.1*h), rot=(0,5*w,8*h), lean=(-6+4*w,0,0), head=(8*h,9*w,0), L=(-1.5,-.35,1.5+.12*h), R=(1.5,-.35,1.5-.12*h), mouth='flat', amt=.9+.3*h, pl=(-.3,.2,-1), pr=(.3,.2,-1), lids=(1,1))
        y.shades.location = (.05*w,-.06,-.12-.04*h); y.shades.rotation_euler = (0,rad(13+5*w),0)
        c1.pose(loc=(-2.1,.3,.0), rot=(0,-4+3*w,38), lean=(-4+5*h,0,0), head=(4*w,0,8), L=(-.35,-1.35,1.25+.1*h), R=(.9,-1.25,1.3+.12*h), tilt=(.9,.9), mouth='frown', amt=.25+.25*w, look=(.7,0))
        c2.pose(loc=(2.1,.3,.0), rot=(0,4+3*w,-38), lean=(-4-5*h,0,0), head=(-4*w,0,-8), L=(-.9,-1.25,1.3-.12*h), R=(.35,-1.35,1.25-.1*h), tilt=(.9,.9), mouth='frown', amt=.25-.25*w, look=(-.7,0))
        k = sm(t/2.5); s = .05; cam((s*sin(t*31),-16.2+2.2*k,4.1+s*cos(t*27)), (0,0,3.05+.25*k), 50, 1.5*sin(t*5))
    return f
def deny():
    garden(); cam = camera(); _, tub = hottub(); c1, c2, y = Cop1(), Cop2(), YouTub(); sp = splash(25,(0,-.3,1.3),3,1.4,3,1.2)
    def f(t, T):
        tub(t); sp(t); n = 1 if t < 1.55 else -1; e = env(T)
        y.pose(loc=(0,-.5,.5), head=(0,0,20*sin(t*8.5)*sm(t*4)), L=(-1.25,-.75,1.55+.15*sin(t*12)), R=(1.25,-.75,1.55-.15*sin(t*12)), mouth='frown', amt=.3+.5*abs(sin(t*9)), lids=(.9,.9), tilt=(-1,-1), brow=(.7,.7), look=(.4*n,0))
        c1.pose(loc=(-2.0,.5,.15), rot=(0,0,28), head=(0,0,8), R=(1.15,-1.0,1.5), L=(-.9,-.5,.6), tilt=(.8,.8), mouth='frown', look=(.8,0), lids=(.3*blink(t),)*2)
        c2.pose(loc=(2.0,.5,.15), rot=(0,0,-28), head=(0,0,-8), L=(-1.15,-1.0,1.5), R=(.9,-.5,.6), tilt=(.8,.8), mouth='frown', look=(-.8,0), lids=(.3*blink(t+1),)*2)
        k = sm(t/2.9); cam((-.5+1.0*k,-9.2+.7*k,4.5),(0,0,3.95),50)
    return f
def zip():
    garden(); cam = camera(); c1, c2, y = Cop1(), Cop2(), YouTub(); cf = empty(); cuffs = [torus((q*.34,0,0),.26,.06,mat((210,215,225),.15,1),cf) for q in (-1,1)]; cyl((-.12,0,0),(.12,0,0),.05,mat((210,215,225),.15,1),cf);
    zb = [box((x*.1,-.95,-.54-.0*x),(.055,.05,.14),mat((215,218,225),.2,1),y.head,(0,0,0),.01) for x in range(-4,5)]
    zs = box((0,0,0),(.13,.12,.24),mat((255,200,40),.2,1),y.head,bev=.03)
    def f(t, T):
        k = sm((t-1.45)/.85); zs.location = (lerp(-.55,.55,k),-1.0,-.54); zs.hide_render = t < 1.4; x = lerp(-.55,.55,k); shut = t > 1.4
        for i, z in enumerate(zb): z.hide_render = not (shut and (i-4)*.1 < x-.02)
        side = sin(t*3.2) if t < 3 else 0
        y.pose(loc=(0,0,0), head=(0,3*sin(t*2),0), R=(lerp(1.1,x+.25,sm((t-.9)/.4)) if t<2.7 else 1.0,-1.18,lerp(.6,2.22,sm((t-.9)/.4)) if t<2.7 else .6), L=(-1.1,-.5,.3), mouth='flat', amt=0 if t>.9 else .1+.4*env(T), look=((1 if side>0 else -1)*.9,0) if t<2.9 else (0,.0), lids=(.75*blink(t,1.7),)*2, brow=(.3,.3), tilt=(-.5,-.5), pr=(1,.5,-.4))
        c1.pose(loc=(-2.1,1.0,0), rot=(0,0,24), look=(.6,0), lids=(.15,.15), mouth='frown', tilt=(.5,.5)); c2.pose(loc=(2.1,1.0,0), rot=(0,0,-24), look=(-.6,0), lids=(.15,.15), mouth='frown', tilt=(.5,.5))
        cf.location = (0,-2.2,lerp(-1,3.1,back((t-2.62)/.25)) if t > 2.62 else -5); cf.rotation_euler = (.3,.15*sin(t*14),0)
        p = sm(t/3.4); cam((0,-7.6+1.5*p,4.45),(0,0,4.0),50)
    return f
def bedroom(night=True, grey=False):
    world((18,24,54) if night else (190,205,220), .35 if night else .55)
    room((62,70,110) if night else ((128,134,140) if grey else (150,175,190)), (70,52,48))
    box((0,1.6,1.7),(5.2,.3,3.4),mat((110,70,44),.6,0,.2,4)); box((0,-.6,.9),(4.9,4.4,1.0),WHITE(),bev=.2); box((0,-1.5,1.35),(5.0,3.0,.7),mat((70,90,170) if night else (120,128,138),.95,0,.5,5),bev=.3); box((0,1.0,2.0),(3.0,.5,1.3),WHITE(),bev=.25)
    sign(['LIVE','LAUGH','OVERDRAFT'],1.7,1.5,(-1.75,3.85,7.0),(235,225,205),(70,60,60),rot=(0,rad(-5),0)); 
    box((1.95,3.8,6.9),(1.7,.1,2.1),WHITE()); box((1.95,3.74,6.9),(1.4,.08,1.8),mat((16,24,60) if night else (150,190,220),.3,emit=.4))
    if night: ball((2.2,3.6,7.3),(.34,.05,.34),mat((250,245,210),.5,emit=2))
def broke():
    bedroom(False,True); cam = camera(); light((-5,-8,7),(0,0,3),520,5,(.85,.92,1)); y = You(top=(96,104,112),legs=False,sit=True,bottom=(84,92,130)); ph = phone(y.chest)
    def f(t, T):
        y.pose(loc=(0,-.3,.55), head=(-10,2*sin(t*2),0), L=(-.45,-1.25,1.0), R=(.45,-1.25,1.0), look=(0,-.8), lids=(.05 if blink(t)>0 else -1,)*2, brow=(-.2,-.2), tilt=(-1,-1), mouth='frown', pl=(-1,0,-.6), pr=(1,0,-.6))
        ph.location = (0,-1.4,1.25); ph.rotation_euler = (rad(28),0,rad(180)); k = sm(t/3.4); cam((.0,-10.5+.8*k,4.9),(0,0,4.9),50)
    return f
def rich():
    bedroom(False); cam = camera(); light((-5,-8,7),(0,0,3),700,5,(1,.95,.85)); y = You(top=(96,104,112),legs=False,sit=True,bottom=(84,92,130)); ph = phone(y.chest); gl = light((0,-3.2,2.6),(0,0,4.2),0,1.2,(1,.85,.3)); random.seed(4); g = GOLD()
    coins = []
    for i in range(70): o = cyl((0,0,-.04),(0,0,.04),.24,g,seg=20); coins.append((o,random.uniform(-3.2,3.2),random.uniform(-2.2,1.3),random.uniform(0,1.7),random.uniform(4,9)))
    def f(t, T):
        q = t-.95; b = back(q/.25) if q > 0 else 0; sh = .06*sin(t*50)*(q > 0)
        y.pose(loc=(sh,-.3,.55+.5*b*(q>0)+.05*sin(t*20)*(q>0)), head=(-8+14*b,0,3*sin(t*14)*b), L=(lerp(-.45,-1.5,b),-1.1,lerp(1.0,2.3,b)+.12*sin(t*23)*b), R=(.45+.35*b,-1.25,1.0-.3*b), look=(0,-.8+.8*b), lids=(lerp(.2,1,b),)*2, brow=(1.6*b,1.6*b), mouth='flat', amt=1.5*b, squash=1+.16*b)
        y.eyes.g[0].scale = y.eyes.g[1].scale = (1-.35*b,1,1-.35*b); ph.location = (.35*b,-1.45,1.25-.3*b); ph.rotation_euler = (rad(28),0,rad(180)); gl.data.energy = 160*b
        for o, x, yy, d, r in coins: u = q-.1-d; z = 11-.5*16*u*u; o.location = (x,yy,z) if 0 < u and z > 1 else (0,0,-50); o.rotation_euler = (r*u+1.2,r*u*.7,0)
        k = back(q/.3) if q > 0 else 0; cam((0,-9.7+1.5*k,4.9),(0,0,4.9),50)
    return f
def clerk():
    world((210,225,235),.7); room((214,206,190),(96,104,120)); cam = camera(); light((-4,-9,8),(0,0,3),600,5); light((5,-7,6),(0,0,3),250,4); w = Person(skin=(200,140,105),top=(225,90,70),hair='bob',haircol=(50,30,30),glasses=True,iris=(60,100,60),legs=False)
    box((0,-1.3,1.4),(6,2.2,.2),mat((170,120,76),.5,0,.2,4)); m = box((1.55,-1.5,2.45),(1.9,.25,1.4),mat((45,48,55),.4),rot=(0,0,rad(-28))); box((1.55,-1.3,1.7),(.3,.3,.5),mat((45,48,55),.4)); kb = box((-.25,-1.95,1.56),(2.0,.7,.1),mat((235,235,238),.5)); cyl((-2.1,-1.6,1.5),(-2.1,-1.6,2.1),.26,mat((250,250,250),.3)); 
    sign(['BANK OF','OOPS'],3.0,1.3,(0,3.8,6.7),(14,60,120),(255,255,255)); sign(['DAYS SINCE','MISTAKE: 0'],1.35,.9,(-1.95,3.8,4.9),(250,250,245),(200,40,40)); cf = torus((-2.42,-1.6,1.82),.16,.045,mat((250,250,250),.3),rot=(rad(90),0,0))
    def f(t, T):
        oops = t > 1.5; w.pose(loc=(0,0,-.35), head=(-6+3*sin(t*16)*(not oops),4*sin(t*3),-10 if not oops else 0), L=(-.55+.2*sin(t*21),-1.55,.62+.15*abs(sin(t*24))), R=(.35+.2*cos(t*19),-1.55,.62+.15*abs(cos(t*22))) if not oops else (.45,-1.15,2.0), look=(.5,-.5) if not oops else (0,0), lids=(.3,.3) if not oops else (1,1), mouth='smile' if not oops else 'flat', amt=0 if not oops else .55, brow=(0,0) if not oops else (1.2,1.2))
        k = sm(t/2.2); cam((-.3+.5*k,-10.2+.9*k,4.3),(0,0,3.95),50)
    return f
def wait():
    world((180,205,225),.6); b = world((180,205,225),.6); room((226,190,120),(120,84,58)); cam = camera(); l = light((-5,-8,7),(0,0,3),600,4); y = You(top=(70,150,150),legs=False); box((0,-1.5,1.5),(6.4,2.4,.25),mat((150,98,60),.5,0,.2,4)); ph = phone(); ph.location = (0,-1.9,1.68); ph.rotation_euler = (rad(-82),0,0)
    ck = empty((-1.6,3.7,6.6)); cyl((0,.1,0),(0,0,0),1.0,BLACK(),ck); cyl((0,0,0),(0,-.06,0),.88,WHITE(),ck); hh = empty((0,-.1,0),ck); mh = empty((0,-.13,0),ck); box((0,0,.25),(.1,.04,.5),BLACK(),hh,bev=0); box((0,0,.36),(.06,.04,.72),mat((220,40,40)),mh,bev=0); [box((.76*sin(i*pi/6),-.07,.76*cos(i*pi/6)),(.05,.02,.14),BLACK(),ck,(0,i*pi/6,0),0) for i in range(12)]
    box((1.8,3.8,6.3),(1.7,.1,2.2),WHITE()); win = mat((150,200,240),.3,emit=.9); box((1.8,3.74,6.3),(1.4,.08,1.9),win); em = win.node_tree.nodes['Principled BSDF'].inputs['Emission Color']; stub = mat((120,90,70),.9)
    def f(t, T):
        d = sm(t/1.9); n = .5-.5*cos(d*2*pi); hh.rotation_euler = (0,d*4*pi,0); mh.rotation_euler = (0,d*48*pi,0); em.default_value = (*[lerp(a,c,n) for a,c in zip_(lin((150,200,240)),lin((8,12,50)))],1); l.data.energy = lerp(950,160,n); l.data.color = [lerp(a,c,n) for a,c in zip_((1,1,1),(.5,.6,1))]; b.inputs[1].default_value = lerp(.6,.18,n)
        e = t > 1.75; y.pose(loc=(0,-.1,-.35), lean=(6,0,0), head=(-16+2*sin(t*5),0,0) if not e else (0,0,12*sin((t-1.75)*9)), L=(-.95,-1.15,1.55), R=(.95,-1.15,1.55), look=(0,-1) if not e else ((1 if sin(t*9)>0 else -1)*.9,0), lids=(lerp(.7,0,d),)*2 if not e else (.6,.6), mouth='flat' if not e else 'smirk', brow=(0,0) if not e else (.9,-.1), pl=(-1,0,-.8), pr=(1,0,-.8))
        cam((0,-10.4+.7*sm(t/2.3),4.9),(0,0,4.1),50)
    return f
def shop():
    garden(); cam = camera(); G, tub = hottub((0,1.4,0)); tv = telly((0,0,0)); tv.scale = (.8,)*3; js = jetski(); js.scale = (.95,)*3; y = You(top=(150,50,190),bottom=(150,50,190),shades=True,hat='bucket',chain=True,shoe=(255,255,255)); du = splash(40,(0,1.4,1.5),6,2.2,6,99)
    dm = mat((225,215,190),1); P = [(ball((0,0,-50),.3,dm,seg=12),i) for i in range(30)]; times = (1.38,2.3,3.3)
    def f(t, T):
        hs = [drop(t-q) for q in times]; G.location = (0,1.6,hs[0][0]); G.scale = (1,1,hs[0][1]); tub(t); du(t-times[0]-.17, 0 < t-times[0]-.17 < 1)
        tv.location = (-1.3,-.9,hs[1][0]); tv.scale = (.6,.6,.6*hs[1][1]); tv.rotation_euler = (0,0,rad(-16)); js.location = (1.35,-1.9,hs[2][0]); js.scale = (.78,.78,.78*hs[2][1]); js.rotation_euler = (0,0,rad(35))
        for o, i in P:
            b = i//10; u = t-times[b]-.16; c = ((0,1.0),(-1.3,-.9),(1.35,-1.9))[b]; a = (i%10)/10*2*pi; r = 1.2+2.6*u; k = math.exp(-u*5) if u > 0 else 0; o.location = (c[0]+cos(a)*r,c[1]+sin(a)*r*.6,.3+.7*u) if 0 < u < .6 else (0,0,-50); o.scale = (.42*k,)*3
        land = max([0]+[math.exp(-(t-q-.16)*8) for q in times if t > q+.16]); j = abs(sin(t*8))*(1 if t < times[0] else .5)
        if t < times[0]: y.pose(loc=(0,-1.2,.9*j), rot=(0,0,0), L=(-2.2,-.3,2.5+.5*sin(t*15)), R=(2.2,-.3,2.5-.5*sin(t*15)), pl=(-1,0,-.3), pr=(1,0,-.3), head=(0,8*sin(t*8),0), mouth='smile', amt=1)
        else:
            x = lerp(0,.0,0); y.pose(loc=(0,lerp(-1.2,.9,sm((t-times[0]+.15)/.2)),lerp(0,1.0,sm((t-times[0])/.25))+.25*j), L=(-2.2,-.3,2.4+.5*sin(t*13)), R=(2.2,-.3,2.4-.5*sin(t*13)), pl=(-1,0,-.3), pr=(1,0,-.3), head=(0,10*sin(t*8),0), mouth='smile', amt=1)
        k = sm(t/1.3); q = .22*land*sin(t*70); cam((q,-12.5-2.2*k,4.9+q),(0,0,3.3),50)
    return f
def brum():
    world((120,132,148),.75); sun((50,0,-25),1.3,(.9,.95,1)); light((-4,-12,6),(0,0,3),700,6); cam = camera(); box((0,6,-.1),(60,40,.2),mat((72,76,82),.8,0,.4,20),bev=0); box((0,5.5,.08),(40,3,.2),mat((150,150,150),.9)); houses(8.6,5,6); box((0,7.0,.7),(40,.3,1.4),brick((130,70,54),(110,58,44)))
    pud = cyl((0,-.3,.0),(0,-.3,.03),2.7,mat((90,120,145),.03)); pud.scale.y = .6; js = jetski(); y = You(top=(150,50,190),bottom=(150,50,190),shades=True,hat='bucket',chain=True); cyl((-2.3,2.6,0),(-2.3,2.6,4.6),.09,mat((150,155,160),.3,1)); cyl((2.5,2.6,0),(2.5,2.6,3.6),.09,mat((150,155,160),.3,1)); sg = sign(['BIRMINGHAM'],3.7,.9,(-.75,2.45,6.9),(20,100,60),(255,255,255)); sign(['BEACH','MILES AWAY'],1.5,1.0,(2.15,2.45,5.6),(120,70,30),(255,255,255)); cyl((-1.2,2.6,0),(-1.2,2.6,7),.09,mat((150,155,160),.3,1)); ra = mat((190,215,235),.2,emit=.5); random.seed(2); R = [(cyl((0,0,0),(0,0,.5),.014,ra,seg=6),random.uniform(-4,4),random.uniform(-4,3),random.random()*9) for _ in range(110)]; pg = mat((120,126,140),.8); pi_ = [empty(),empty()]
    for g, x in zip_((pi_),(-2.3,2.0)): ball((0,0,.35),(.26,.4,.28),pg,g); ball((0,-.35,.72),.17,mat((80,120,110),.5),g); ball((0,-.53,.7),(.05,.12,.05),mat((240,170,60)),g); g.location = (x,-1.9,0); g.rotation_euler = (0,0,-x*.3)
    def f(t, T):
        js.location = (0,-.3,.1+.05*abs(sin(t*9))); js.rotation_euler = (0,rad(3*sin(t*9)),rad(28)); v = sm((t-.9)/.4)
        y.pose(loc=(.1,-.05,.15+.05*abs(sin(t*9))), rot=(0,3*sin(t*9),18), L=(-.6,-1.15,.75), R=(.75,-1.1,.75), head=(-4*v,0,-14+4*sin(t*4)), mouth='smile' if t<.9 else 'flat', amt=0)
        for o, x, yy, p in R: o.location = (x,yy,9-((t*15+p)%9))
        for i, g in enumerate(pi_): g.rotation_euler.x = .35*max(0,sin(t*11+i*2))
        cam((lerp(-.4,.4,t/1.7),-14.2+1.0*sm(t/1.7),4.3),(0,0,4.1),50)
    return f
def smug():
    garden(); cam = camera(); _, tub = hottub(); y = YouTub(shades=True); m = LawMan(snorkel=True,scale=.8); dr = empty((0,0,0),y.chest); cyl((0,0,0),(0,0,.55),.13,mat((255,140,40),.1,emit=.3),dr,.22); cyl((0,0,.5),(.14,0,1.0),.03,mat((255,60,120)),dr); ball((.2,0,.58),(.16,.05,.16),mat((255,220,40)),dr); duck((1.25,-1.15,1.3),None,.26); sp = splash(70,(.8,-.1,1.35),5,1.3,5.5,99)
    def f(t, T):
        tub(t); e = 1.92; k = back((t-e)/.3) if t > e else 0; sp(t-e, 0 < t-e < 1.1); z = lerp(-4.2+.75*sm((t-.9)/.5),-.1,k); sub = 0
        y.pose(loc=(-.95,-.1,-.5+.04*sin(t*3)), rot=(0,-6,6), head=(3*sin(t*3),-6*(1-k),0+22*k), L=(-1.5,-.5,1.55), R=(.55,-1.15,1.45+.1*sin(t*3)), look=(.9*k,0), mouth='smirk' if k<.5 else 'flat', amt=0 if k<.5 else .4); y.shades.location = (0,0,.28*k); dr.location = (.55,-1.35,1.62+.1*sin(t*3)); dr.rotation_euler = (0,.15*sin(t*3),0)
        m.pose(loc=(.78,-.05,z+sub+.03*sin(t*5)), head=(0,0,-16+2*sin(t*6)), look=(-.75,-.05), lids=(.02,.35), tilt=(.5,-.3), brow=(-.1,.8), mouth='smirk', amt=(.25+.8*env(T)) if t>e+.1 else 0, L=(-.7,-1.1,.6), R=(.7,-1.1,.6))
        if t < e:
            for o in m.root.children_recursive: o.hide_render = o not in (m.snork, m.ring_)
        else:
            for o in m.root.children_recursive:
                if o not in m.mouth.o.values() and o.parent != m.mouth.g: o.hide_render = False
        q = sm((t-e)/.4); cam((-.25,-12.6+1.1*q,4.5),(-.25,0,3.6),50)
    return f
def wheel():
    world((255,190,0),1.0); cam = camera(); light((-4,-9,6),(0,0,4),700,4,(1,.96,.88)); light((5,-7,3),(0,0,4),250,4); light((0,5,6),(0,0,4),700,3); m = LawMan()
    box((0,6,4),(40,.2,30),mat((255,190,0),1,emit=.35),bev=0); w = empty((0,5,4.6)); [box((sin(a)*9,0,cos(a)*9),(1.6,.05,18),mat((240,150,0),1,emit=.25),w,(0,a,0),0) for a in [i*pi/8 for i in range(16)]]
    def f(t, T):
        a = -t*19; w.rotation_euler = (0,-t*2.4,0); e = env(T)
        m.pose(loc=(0,0,0), lean=(4,0,0), rot=(0,3*sin(t*20),0), head=(6*e,5*sin(t*13),0), R=(1.25+.6*cos(a),-1.2,2.0+.6*sin(a)), L=(-1.25-.6*cos(a),-1.2,2.0+.6*sin(a)), lids=(1,1), brow=(.9,.9), tilt=(.7,.7), mouth='flat', amt=.35+1.1*e, point=(True,True))
        cam((0,-11+2.2*back(t/.25)*.8,4.3),(0,0,4.15),50,3*sin(t*11))
    return f
def google():
    bedroom(True); cam = camera(); y = You(top=(70,80,130),legs=False,sit=True,bottom=(84,92,130)); ph = phone(y.chest); g = light((0,-2.9,2.5),(0,-.2,4.4),150,.9,(.55,.75,1)); light((6,-5,8),(0,0,3),160,5,(.45,.5,.95)); light((-3,3,7),(0,0,4),120,2,(.5,.55,1))
    def f(t, T):
        ty = 2.2 < t < 4.2; y.pose(loc=(0,-.3,.5), head=(-9,0,1.5*sin(t*3)), L=(-.45,-1.25,1.0+.03*sin(t*30)*ty), R=(.45,-1.25,1.0+.03*cos(t*30)*ty), look=(.25*sin(t*6)*ty+(0 if t<4.25 else -.8 if t<4.3 else .8),-.75 if t<4.1 else 0), lids=(.7*blink(t,1.9),)*2, brow=(.5,.5), tilt=(-.6,-.6), mouth='flat' if t < 3.9 else 'smirk', pl=(-1,0,-.6), pr=(1,0,-.6)); ph.location = (0,-1.4,1.25); ph.rotation_euler = (rad(28),0,rad(180)); g.data.energy = 150+10*sin(t*17)
        cam((0,-10.3+1.0*sm(t/4.4),4.9),(0,0,5.0),50)
    return f
def ring():
    world((180,205,225),.5); room((226,190,120),(120,84,58)); cam = camera(); light((-5,-8,7),(0,0,3),1000,4,(1,.95,.88)); y = You(top=(150,50,190),legs=False); box((0,-1.5,1.5),(6.4,2.6,.25),mat((150,98,60),.5,0,.2,4))
    im = Image.new('RGB',(420,900),(16,70,140)); d = ImageDraw.Draw(im); F = lambda z: ImageFont.truetype(LIL,z); d.text((210,190),'YOUR BANK',font=F(78),fill='white',anchor='mm'); d.text((210,275),'calling...',font=F(46),fill=(190,215,255),anchor='mm'); d.ellipse((130,360,290,520),fill=(245,245,250)); d.text((210,442),'£',font=F(120),fill=(16,70,140),anchor='mm'); d.ellipse((50,690,170,810),fill=(225,40,50)); d.ellipse((250,690,370,810),fill=(40,190,90)); ph = phone(None,im); ph.scale = (1.55,)*3
    def f(t, T):
        r = (t%.74) < .5; j = r*sin(t*95); ph.location = (.05*j,-2.1,2.75+.05*abs(j)); ph.rotation_euler = (rad(-14),.05*j,.04*j); n = int(t/.74)
        y.pose(loc=(0,.1,.55), lean=(-4-5*n*.5,0,0), head=(2,0,2*j), L=(-1.3,-.6,1.9), R=(1.3,-.6,1.9), look=(0,-.9), lids=(1,1), brow=(1,1), tilt=(-.9,-.9), mouth='frown', amt=.3+.15*n+.15*r)
        cam((.03*j,-9.6+.5*n,5.0),(0,0,4.35),50)
    return f
def save():
    world((180,205,225),.5); room((226,190,120),(120,84,58)); cam = camera(); light((-5,-8,7),(0,0,3),1000,4,(1,.95,.88)); y = You(top=(150,50,190),bottom=(110,36,150),legs=False,sit=True); ph = phone(y.chest); box((0,.9,2.2),(5.6,1,3.6),mat((60,140,110),.95,0,.4,6),bev=.3); box((0,-.4,1.0),(5.6,2.4,1.4),mat((60,140,110),.95,0,.4,6),bev=.25)
    def f(t, T):
        e = sm((t-1.55)/.25); y.pose(loc=(0,-.3,.5), head=(-8+6*e,5*e,0), L=(-.45,-1.25,1.0), R=(.45,-1.25,1.0+.05*abs(sin(t*18))*(t<2.1)), look=(0,-.8+.8*e), lids=(lerp(.5,.1,e),lerp(.5,.1,e)), mouth='flat' if e<.5 else 'smirk', brow=(.8*e,-.1), tilt=(0,.4*e), pl=(-1,0,-.6), pr=(1,0,-.6)); ph.location = (0,-1.4,1.25); ph.rotation_euler = (rad(28),0,rad(180)); cam((0,-10.3+1.1*e,4.9),(0,0,5.0),50)
    return f
def know():
    world((255,190,0),.9); cam = camera(); light((-4,-9,6),(0,0,4),750,4,(1,.96,.88)); light((0,5,6),(0,0,4),700,3); m = LawMan(); box((0,6,4),(40,.2,30),mat((228,28,40),1,emit=.35),bev=0)
    def f(t, T):
        k = back(t/.22); e = env(T); m.pose(loc=(lerp(4,0,k),0,0), rot=(0,0,0), lean=(6,0,0), head=(3*e,-7,0), R=(1.25+.14*sin(t*16),-1.25,1.95), L=(-1.15,-.5,.3), point=(False,True), lids=(.0,.45), tilt=(.7,.1), brow=(-.1,.9), mouth='smirk', amt=.15+1.1*e, pr=(1,0,-1)); cam((0,-9.6+1.0*sm(t/1.3),4.5),(0,0,4.45),50,-3)
    return f
def courtset():
    world((120,95,75),.6); wd = mat((120,70,40),.5,0,.2,3); box((0,4,5),(24,.3,14),mat((140,84,48),.6,0,.2,3),bev=0); [box((x*2.4,3.8,5.5),(1.9,.12,7),wd) for x in range(-3,4)]; box((0,0,-.1),(24,14,.2),mat((110,30,36),.95),bev=0); light((-4,-9,8),(0,0,4),900,4,(1,.93,.82)); light((5,-4,7),(0,0,3),250,3,(.8,.85,1)); light((0,3,9),(0,0,4),350,2)
    return wd
def court():
    wd = courtset(); cam = camera(); m = LawMan(); box((0,-1.6,1.3),(3.8,1.3,2.6),wd); box((0,-1.6,2.65),(4.2,1.6,.2),mat((150,92,54),.4)); g, tip = scales(None,(0,0,0)); g.parent = m.arm[1].h; g.location = (0,0,.3)
    def f(t, T):
        e = env(T); tl = -14+6*sin(t*2) if t < 3.2 else 24+3*sin(t*6); m.pose(loc=(0,0,.35), head=(4*e,4*sin(t*1.7),5*sin(t*1.1)), R=(1.3,-1.05,1.3), L=(-1.0,-1.3,1.35+.35*abs(sin(t*3.1))*(t<5)), lids=(.5*blink(t,2.7),.5*blink(t,2.7)), brow=(.4*e,.4*e), mouth='flat', amt=.08+1.2*e, look=(0,.05), pr=(1,0,-.9)); tip(tl); cam((lerp(-.5,.5,t/5.3),-13.4+1.2*sm(t/5.3),5.2),(0,0,5.3),50)
    return f
def cell():
    world((90,100,120),.5); room((120,130,142),(84,88,96),skirting=False); cam = camera(); light((-3,-9,8),(0,0,3),800,3,(.9,.95,1)); light((3,2,8),(0,0,3),300,2,(1,.9,.7)); y = YouTub(hat=None); box((0,2.4,1.0),(6,1.4,.35),mat((96,104,112),.8)); box((2.2,3.75,7.2),(1.7,.1,1.3),mat((170,205,235),.3,emit=.7)); [cyl((1.5+i*.35,3.65,6.5),(1.5+i*.35,3.65,7.9),.05,mat((60,64,70),.4,.8)) for i in range(5)]; duck((-2.2,-.6,0),None,.45); B = empty(); br = mat((95,102,112),.3,.9); [cyl((x*.72,-1.9,0),(x*.72,-1.9,10),.09,br,B) for x in range(-5,6)]; [box((0,-1.9,z),(9,.22,.25),br,B) for z in (.3,5.9,9.6)]; random.seed(3); sc = mat((215,220,225),.9); [box((-2.6+i*.16+.1*(i//5),3.88,5.6),(.05,.03,.6),sc,bev=0) for i in range(7)]
    def f(t, T):
        h = drop(t-2.45,14); B.location.z = h[0] if t > 2.45 else 14; im = math.exp(-(t-2.61)*7) if t > 2.61 else 0; q = .16*im*sin(t*75); e = sm((t-2.6)/.15); gu = t > 3.3
        y.pose(loc=(0,-.6,0), rot=(0,0,0), head=(3*sin(t*2)-5*e,0,(22*sin(t*3.3))*(1-e)), L=(lerp(-1.1,-.72,e),lerp(-.5,-1.15,e),lerp(.3,1.35,e)), R=(lerp(1.1,.72,e),lerp(-.5,-1.15,e),lerp(.3,1.35,e)), look=((.9*sin(t*3.3),0) if not e else (0,.1)), lids=(.9,.9), brow=(.8+.7*e,)*2, tilt=(-1,-1), mouth='frown', amt=.25 if t<2.45 else (.9*math.exp(-(t-2.45)*2.5) if not gu else 0), squash=1+.1*im, pl=(-1,0,-.5), pr=(1,0,-.5))
        cam((q,-11.8+1.1*sm(t/4.6),4.2+q),(0,0,4.05),50)
    return f
def wpc():
    world((214,170,110),.6); room((196,140,70),(110,70,40)); cam = camera(); light((-4,-9,7),(0,0,3),800,4,(1,.86,.62)); light((4,2,8),(0,0,4),200,2,(1,.8,.5)); w = Person(skin=(240,188,158),top=(30,36,66),bottom=(30,36,66),hat='wpc',hair='curls',haircol=(196,140,66),iris=(80,130,90),legs=False); a, b = mat((214,110,40),.9), mat((120,70,34),.9); [torus((x*2.3+(z%2)*1.15,3.86,2.5+z*1.9),.72,.16,(a,b)[(x+z)%2],rot=(rad(90),0,0)) for x in range(-3,4) for z in range(5)]
    box((0,-1.5,1.5),(6.4,2.2,.25),mat((110,64,34),.5,0,.2,4)); r = mat((190,30,36),.25); box((-1.95,-1.7,1.85),(1.1,.8,.45),r,bev=.12); tube([(-2.55,-1.7,2.2),(-2.3,-1.7,2.35),(-1.6,-1.7,2.35),(-1.35,-1.7,2.2)],[.18,.11,.11,.18],r); cyl((-1.95,-2.0,1.98),(-1.95,-2.13,1.9),.25,WHITE()); env_ = empty((0,0,0),w.chest); pg = pic(Image.new('RGB',(50,70),(250,246,232)),1.1,1.5,(0,0,0),parent=env_); im = Image.new('RGB',(330,450),(250,246,232)); d = ImageDraw.Draw(im); F = lambda z: ImageFont.truetype(LIL,z); d.text((165,50),'PAYSLIP',font=F(58),fill=(40,40,60),anchor='mm'); [d.rectangle((30,110+i*40,300,118+i*40),fill=(180,175,165)) for i in range(4)]; d.text((165,320),'+£74',font=F(120),fill=(200,30,40),anchor='mm'); d.text((165,405),'OOPS',font=F(44),fill=(40,40,60),anchor='mm'); pic(im,1.15,1.57,(0,-.01,0),parent=env_)
    def f(t, T):
        k = back((t-1.9)/.3) if t > 1.9 else 0; w.pose(loc=(0,0,-.25), head=(0,4*sin(t*2.5),-8*(1-k)+3*sin(t*3)), L=(lerp(-.8,-.5,k),-1.35,lerp(.62,1.1,k)), R=(lerp(.8,.5,k),-1.35,lerp(.62,1.1,k)), look=(.0,-.9*k), lids=(.8*blink(t,2.1),)*2 if t<2.4 else (1,1), brow=(1.1*k,)*2, mouth='smile' if t<2.3 else 'flat', amt=.0 if t<2.3 else .6, pl=(-1,0,-.5), pr=(1,0,-.5)); env_.location = (0,-1.45,lerp(-1.5,1.15,k)); env_.rotation_euler = (rad(-12),0,rad(0)); cam((lerp(.6,-.3,t/4.7),-10.8+1.3*sm(t/4.7),4.2),(0,0,3.85),50)
    return f
def pig():
    world((214,170,110),.6); room((196,140,70),(110,70,40)); cam = camera(); light((-4,-8,8),(0,-1,2.5),700,3,(1,.88,.68)); light((4,-3,7),(0,-1,2),200,3); a, b = mat((214,110,40),.9), mat((120,70,34),.9); [torus((x*2.3+(z%2)*1.15,3.86,2.5+z*1.9),.72,.16,(a,b)[(x+z)%2],rot=(rad(90),0,0)) for x in range(-3,4) for z in range(5)]; box((0,-1,1.5),(6.4,3,.25),mat((110,64,34),.5,0,.2,4)); G = empty((0,-1,1.62)); p = mat((255,150,175),.25); p2 = mat((240,120,150),.3)
    ball((0,.3,1.25),(1.25,1.45,1.1),p,G); ball((0,-.95,1.4),(.85,.6,.78),p,G); cyl((0,-1.35,1.32),(0,-1.68,1.3),.36,p2,G,.34,.06); [ball((q*.13,-1.68,1.32),(.06,.04,.1),mat((120,40,60)),G,seg=12) for q in (-1,1)]; [cyl((q*.65,y_,0),(q*.65,y_,.6),.24,p2,G) for q in (-1,1) for y_ in (-.5,1.0)]; [ball((q*.55,-.95,2.1),(.24,.1,.34),p2,G,(0,rad(q*22),0)) for q in (-1,1)]; ey = Eyes(G,[(q*.34,-1.35,1.72) for q in (-1,1)],.17,p2,(60,40,30),(170,70,100)); w = mat((240,240,240),.6)
    for i in range(7): an = i*pi/12-.0; tube([(1.0,-.6,2.15),(1.0+1.1*cos(an)*.9,-.6,2.15-1.1*sin(an)*-1*.8)],.012,w,G)
    for r in (.35,.65,.95): tube([(1.0+r*cos(i*pi/12)*.9,-.6,2.15+r*.8*sin(i*pi/12)) for i in range(7)],.012,w,G)
    s = sign(['£74','NOT TOUCHED'],1.9,1.1,(0,0,0),(255,250,235),(190,30,40)); s.parent = G; s.rotation_euler = (rad(-8),0,rad(0)); co = [cyl((0,0,-.05),(0,0,.05),.25,GOLD()) for _ in range(3)]
    def f(t, T):
        s.location = (0,-2.05,lerp(-2,.45,back((t-.45)/.25)) if t>.45 else -4); ey.set((0,.0),(.8*blink(t+.9,1.2),)*2,(.6,.6),(-.8,-.8)); G.rotation_euler = (0,0,rad(5*sin(t*6))); G.scale = (1,1,1+.02*sin(t*9))
        for i, o in enumerate(co): o.location = (-2.2+.25*i*.3,-1.8+.3*i,1.7+.1*i)
        cam((lerp(-.6,.4,t/1.7),-8.6+.6*sm(t/1.7),4.2),(0,-1,3.25),50)
    return f
def gavel():
    wd = courtset(); cam = camera(); m = LawMan(); box((0,-1.6,1.3),(4.4,1.5,2.6),wd); box((0,-1.6,2.65),(4.8,1.8,.2),mat((150,92,54),.4)); g = empty((0,0,.3)); g.parent = m.arm[1].h; br = mat((130,70,34),.35); cyl((0,0,-.4),(0,0,.8),.075,br,g); cyl((0,-.45,.85),(0,.45,.85),.3,br,g,bev=.06); [torus((0,y_,.85),.3,.04,GOLD(),g,(rad(90),0,0)) for y_ in (-.35,.35)]; cyl((.95,-1.9,2.75),(.95,-1.9,2.9),.5,br)
    hits = (.98,1.66)
    def f(t, T):
        e = env(T); h = 1
        for x in hits:
            if x-.3 < t < x: h = min(h,1-sm((t-x+.12)/.12))
            elif x <= t < x+.25: h = min(h,sm((t-x)/.25))
        im = max([0]+[math.exp(-(t-x)*9) for x in hits if t>=x]); q = .16*im*sin(t*80)
        m.pose(loc=(0,0,.35), lean=(5*(1-h),0,0), head=(-4+6*e,5*sin(t*5),0), R=(lerp(1.0,1.75,h),lerp(-1.25,-.7,h),lerp(1.5,2.3,h)), L=(-1.0,-1.35,1.35), lids=(1,1), brow=(.9,.9), tilt=(.5,.5), mouth='flat', amt=.15+1.2*e, pr=(1,.3,lerp(.5,-.6,h))); g.rotation_euler = (rad(lerp(25,-10,h)),0,0); cam((q,-12+1.2*sm(t/2.2),5.0+q),(0,0,4.9),50)
    return f
def plead():
    garden(); cam = camera(); c1, c2, y = Cop1(), Cop2(), YouTub(hat=None); cf = empty((0,0,0),y.chest); mt = mat((210,215,225),.15,1); [torus((q*.3,0,0),.24,.055,mt,cf,(rad(15),0,0)) for q in (-1,1)]; cyl((-.08,0,0),(.08,0,0),.045,mt,cf); js = jetski(); js.scale = (.8,)*3; cb = empty(); k_ = mat((60,62,70),.4,.6); cyl((0,0,2.0),(0,0,14),.06,k_,cb); [cyl((0,0,2.0),(q*.75,0,.5),.045,k_,cb) for q in (-1,1)]; ball((0,0,2.05),.16,mat((255,200,0),.4),cb); tub = hottub((-.2,3.0,0))[1]; sp = splash(10,(0,-.9,4.2),9,1.0,1.5,.7,(.03,.06))
    def f(t, T):
        e = env(T); j = sin(t*11); tub(t); k = t/2.9; js.location = (lerp(3.4,-2.6,k),1.9,6.25+.12*sin(t*3)); js.rotation_euler = (rad(6*sin(t*3)),rad(8*sin(t*2.3)),rad(70)); cb.location = js.location
        sd = 1 if t < 1.35 else -1; y.pose(loc=(0,-.9,0), lean=(5,3*j,0), head=(3*j,0,16*sd*sm(abs(t-1.35)*5)), L=(-.3,-1.35,1.25+.18*j), R=(.3,-1.35,1.25+.18*j), look=(.8*sd,0), lids=(1,1), brow=(1,1), tilt=(-1.1,-1.1), mouth='frown', amt=.35+.9*e, pl=(-1,0,-.5), pr=(1,0,-.5)); cf.location = (0,-1.36,1.2+.18*j)
        c1.pose(loc=(-1.95,-.1,0), rot=(0,0,22), R=(1.1,-.85,1.35), look=(.7,0), lids=(.1*blink(t),)*2, mouth='frown', tilt=(.6,.6)); c2.pose(loc=(1.95,-.1,0), rot=(0,0,-22), L=(-1.1,-.85,1.35), look=(-.7,.5), lids=(.1*blink(t+1),)*2, mouth='flat', head=(0,8,0)); sp(t,False)
        cam((lerp(.4,-.4,k),-12.1+.9*sm(k),4.3),(0,0,3.85),50)
    return f
def chill():
    garden(); cam = camera(); _, tub = hottub(); m = LawMan(shades=True,bare=True); dr = empty((0,0,0),m.chest); cyl((0,0,0),(0,0,.6),.14,mat((40,200,120),.1,emit=.3),dr,.24); cyl((0,0,.5),(.14,0,1.1),.03,mat((255,60,120)),dr); ball((.22,0,.62),(.17,.05,.17),mat((255,220,40)),dr); dk = duck((-1.15,-1.15,1.3)); y = YouTub(hat=None); c1 = Cop1()
    def f(t, T):
        tub(t); e = env(T); up = sm((t-.35)/.3); n = t-1.6
        m.pose(loc=(.0,.15,-.75+.04*sin(t*3)), rot=(0,-5,0), head=(4*e,-5+6*sin(t*1.8),(-14 if t<1.55 else 14)*sm(abs(t-1.55)*5)*(t<2.9)), L=(-1.75,-.55,1.35), R=(.9,-1.2,1.55+.08*sin(t*3)), look=(0,.05), lids=(.1,.5), brow=(.2,1.0), tilt=(.3,-.2), mouth='smirk', amt=.05+1.1*e); m.shades.location = (0,-.06,-.24*up); m.shades.rotation_euler = (0,0,0); dr.location = (.9,-1.42,1.7+.08*sin(t*3)); dr.rotation_euler = (0,.15*sin(t*3),0); dk.location = (-1.1,-1.2,1.3+.04*sin(t*4)); dk.rotation_euler = (0,.08*sin(t*3),.4*sin(t))
        x = lerp(-4.6,5.8,cl((t-.1)/3.4)); w = sin(t*16); c1.pose(loc=(x+1.5,3.3,.1*abs(w)), rot=(0,0,55), L=(-.9,-.9,1.4), tilt=(.6,.6), mouth='frown'); y.pose(loc=(x-.3,3.3,.1*abs(w)), rot=(0,-14,40), L=(-1.3,-.4,2.3+.3*w), R=(1.5,-.3,1.4), mouth='flat', amt=.9, lids=(1,1), brow=(1,1), head=(0,8*w,0))
        cam((0,-11.6+1.3*sm(t/3.6),4.55),(0,0,3.75),50)
    return f
import builtins; zip_ = builtins.zip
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
