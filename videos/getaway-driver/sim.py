# Pedals, speed, revs and a closed route through the city. The picture and the sound both read this.
import numpy as np,json,itertools,sys
from scipy.interpolate import PchipInterpolator as P
from scipy.ndimage import gaussian_filter1d as G
from scipy.optimize import least_squares
T=63.;FPS=30;N=1890;SR=240;n=int(T*SR);t=np.arange(n)/SR;MPH=.44704
GO=3.;END=58.3
TC=[6.,8.75,11.25,13.5,15.75,18.5,21.75,24.75,27.25,30.5,33.5,39.75,42.75,45.25,47.75,50.25,52.75,55.25]
NC=len(TC);HAND={3,9,12,15}       # handbrake turns: longer brake and clutch
ALLEY=[(3,4),(4,5)]               # tight legs between these corners
C=[];B=[];A=[];GE=[(0,0),(2.55,1)]
def add(L,a,b):L.append([round(a,3),round(b,3)])
for i in range(5):add(A,.25+i*.5,.45+i*.5);add(C,.5+i*.5,.68+i*.5)
C.pop();add(C,2.45,GO);add(A,2.75,3.55)
def fill(a,b,g,per):
    k=max(1,round((b-a)/per));w=(b-a)/k
    for i in range(k):
        x=a+i*w;add(C,x,x+min(.2,w*.36));GE.append((x+.08,g));add(A,x+min(.22,w*.4),x+w-.05);g=g+1 if g<5 else 4
prev=3.6;g=2
for i,q in enumerate(TC):
    per=.75 if q<20 else .66 if q<40 else .52
    fill(prev,q-.8,g,per)
    if i in HAND:add(B,q-.72,q-.12);add(C,q-.66,q-.08);GE.append((q-.55,2));add(A,q-.04,q+.24);add(C,q+.28,q+.42);add(A,q+.46,q+.84)
    elif i%3==1:add(B,q-.76,q-.6);add(C,q-.66,q-.48);GE.append((q-.6,3));add(B,q-.5,q-.34);add(C,q-.36,q-.18);GE.append((q-.3,2));add(A,q-.18,q+.1);add(C,q+.14,q+.28);add(A,q+.32,q+.84)
    else:add(B,q-.74,q-.5);add(C,q-.54,q-.36);GE.append((q-.48,2));add(A,q-.32,q-.04);add(C,q,q+.15);add(A,q+.18,q+.4);add(C,q+.44,q+.58);add(A,q+.6,q+.84)
    prev=q+.88;g=3
add(C,56.13,56.3);GE.append((56.2,3));add(A,56.33,56.72);add(C,56.76,56.92);GE.append((56.8,4));add(A,56.95,57.2);add(B,57.3,58.35);add(C,57.45,58.2);GE+=[(57.7,1),(58.9,0)]
# waiting: nervous little revs, which run straight on into the start
for x in(59.75,60.25,60.75,61.25,61.75,62.25,62.75):add(A,x,x+.17)
for x in(60.,61.,62.):add(C,x,x+.18)
C.sort();B.sort();A.sort();GE.sort()
for L in(C,A,B):
    for p,q in zip(L,L[1:]):assert q[0]-p[1]>.015,(p,q)
allr=sorted(A+B)
for p,q in zip(allr,allr[1:]):assert q[0]-p[1]>.015,('right foot',p,q)
on=lambda L:sum(((t>=a)&(t<b)).astype(float) for a,b in L)
c,b,g=on(C),on(B),on(A)
print('presses: clutch',len(C),'brake',len(B),'gas',len(A),'total',len(C)+len(B)+len(A),'longest hold',max(y-x for x,y in C+B+A))
# speed: slow at each corner, flat out between
K=[(0,0),(2.98,0),(4.2,26)]
for i,q in enumerate(TC):
    nx=TC[i+1] if i<NC-1 else 57.;pk=min(74,30+13*(nx-q-1.1));K+=[(q-.85,None),(q-.1,27),(q+.35,28),(nx-.95,pk) if nx-q<4 else (nx-1,76)]
K=[k for k in K if k[1] is not None];K=K[:3]+[(5.2,38)]+K[3:-1]+[(57.25,46),(END,0),(63,0)]
v0=np.maximum(P(*zip(*K))(t),0)
cum=lambda v:np.concatenate([[0],np.cumsum((v[1:]+v[:-1])/2)/SR*MPH])
s0=cum(v0);at=lambda s,q:float(np.interp(q,t,s))
D4=np.array([(0,1),(1,0),(0,-1),(-1,0)])
bnd=[0]+TC+[END];Ls=np.array([at(s0,b_)-at(s0,a_) for a_,b_ in zip(bnd,bnd[1:])])
R=9.;La=R*np.pi/2;cut=R-La/2     # a rounded corner is shorter than a square one
def verts(sg,L):
    h=np.concatenate([[0],np.cumsum(sg)])%4;ex=np.full(NC+1,2*cut);ex[0]=ex[-1]=cut
    return np.concatenate([[[0,0]],np.cumsum(D4[h]*(L+ex)[:,None],0)]),h
def segd(a,b,c_,d):
    # closest approach of two axis-aligned segments
    lo1,hi1=np.minimum(a,b),np.maximum(a,b);lo2,hi2=np.minimum(c_,d),np.maximum(c_,d)
    return np.hypot(*np.maximum(0,np.maximum(lo2-hi1,lo1-hi2)))
def score(sg):
    V,h=verts(sg,Ls);e=np.abs(V[-1]).sum()
    if e>150:return None
    seg=[(V[i],V[i+1]) for i in range(NC+1)];seg[0]=(np.array(V[0])-[0,.01],V[1]);bad=0
    for i in range(NC+1):
        st=(V[i+1],V[i+1]+D4[h[i]]*38) if i<NC else None
        for j in range(NC+1):
            if j>i+1 and not(i==0 and j==NC):
                q=segd(*seg[i],*seg[j]);bad+=max(0,30-q)
            if st is not None and j not in(i,i+1):bad+=max(0,18-segd(*st,*seg[j]))*1.5
    return bad*3+e
best=None;rng=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 1)
if len(sys.argv)>1:
    res=[]
    for m in range(1<<NC):
        sg=[1 if m>>k&1 else -1 for k in range(NC)]
        if abs(sum(sg))!=4:continue
        if any(sg[k]==sg[k+1]==sg[k+2]==sg[(k+3)%NC] for k in range(NC-3)):continue
        V,h=verts(sg,Ls)
        if np.abs(V[-1]).sum()>90:continue
        q=score(sg)
        if q is not None:res.append((q,sg))
    res.sort(key=lambda x:x[0]);print(len(res),res[:4]);json.dump(res[0][1],open('turns.json','w'))
sg=json.load(open('turns.json'))
# nudge the straights so the route closes exactly on itself
bump=np.array([np.where((t>a_)&(t<b_),np.sin(np.pi*np.clip((t-a_)/(b_-a_),0,1))**2,0) for a_,b_ in [(4.,TC[0]-.4)]+[(a+.5,b_-.5) for a,b_ in zip(TC,TC[1:])]+[(TC[-1]+.5,57.4)]])
def lay(al,full=False):
    v=v0*(1+al@bump);s=cum(v);S=s[-1];u=np.arange(0,S,.05) if not full else np.linspace(0,S,int(S/.05)+1)
    sm=lambda x:x*x*(3-2*x);h=sum(k*np.pi/2*sm(np.clip((u-at(s,q))/(La*1.25)+.5,0,1)) for k,q in zip(sg,TC));d=u[1]
    X=np.concatenate([[0],np.cumsum(np.sin((h[1:]+h[:-1])/2))*d]);Z=np.concatenate([[0],np.cumsum(np.cos((h[1:]+h[:-1])/2))*d]);return v,s,u,h,X,Z
r=least_squares(lambda al:np.concatenate([[lay(al)[4][-1]*3,lay(al)[5][-1]*3],al*2]),np.zeros(NC+1),diff_step=1e-3)
al=r.x
for _ in range(6): # finish exactly
    v,s,u,h,X,Z=lay(al,1);J=np.array([[(lay(al+1e-3*e,1)[k][-1]-(X,Z)[k-4][-1])/1e-3 for e in np.eye(NC+1)] for k in(4,5)]);al=al-np.linalg.pinv(J)@np.array([X[-1],Z[-1]])
v,s,u,h,X,Z=lay(al,1);S=s[-1];print('closes to',X[-1],Z[-1],'length',S,'speed change',np.round(al,2),'top',v.max());X-=u/S*X[-1];Z-=u/S*Z[-1]
def pos(q,k=0):
    o=np.floor(q/S);w=q-o*S;return np.interp(w,u,X),np.interp(w,u,Z),np.interp(w,u,h)+o*h[-1]
# revs
gear=np.zeros(n,int)
for a_,k in GE:gear[t>=a_]=k
RT=[0,190,118,88,72,60];rc=950.;rpm=np.zeros(n);cor=np.zeros(n,bool)
for q in TC:cor|=(t>q-.3)&(t<q+.75)
for it in range(2):
    for i in range(n):
        if c[i] or gear[i]==0:tgt,tau=(5800,.10) if g[i] else (1000 if v[i]<2 else 1900,.10)
        elif cor[i]:tgt,tau=(6400,.10) if g[i] else (3300,.08)
        elif t[i]<4.4 and v[i]>0:tgt,tau=max(4200,v[i]*RT[gear[i]]),.06
        else:tgt,tau=max(v[i]*RT[gear[i]]*(1.12 if g[i] else 1),950),.05
        rc+=(min(tgt,6700)-rc)/SR/tau;rpm[i]=rc
a=np.gradient(v,1/SR);a=G(a,SR*.09,mode='wrap')
def spring(f,w=13,z=.28):
    x=y=0.;o=np.zeros(n)
    for _ in range(2):
        for i in range(n):y+=(w*w*(f[i]-x)-2*z*w*y)/SR;x+=y/SR;o[i]=x
    return o
pitch=spring(np.clip(a/45,-1,1)*.06)
# weaving through the oncoming cars, and swinging wide before each bend
TR=[dict(t=34.9,l=-1.9),dict(t=35.7,l=1.7),dict(t=36.45,l=-1.9),dict(t=37.15,l=1.7),dict(t=37.85,l=-1.9)]
lk=[(0,0),(34.2,0)]+[(q['t'],-np.sign(q['l'])*1.45) for q in TR]+[(38.6,0),(63,0)]
lat=P(*zip(*lk))(t)
yaw=np.zeros(n)
for k,q in zip(sg,TC):yaw+=k*(np.interp(t,[q-.95,q-.62,q-.3,q+.1,q+.35,q+.62,q+1.0],[0,-.2,.42,.92,.62,.72,0]))
yaw+=np.interp(t,[57.35,57.8,58.25,58.6,59.6],[0,-.42,-.3,-.05,0])
yaw=G(yaw,SR*.05,mode='wrap')+np.arctan2(np.gradient(lat,1/SR),np.maximum(v*MPH,6))*.9
fr=np.array([int(i*SR/FPS) for i in range(N)]);sf=s[fr];px,pz,ph=pos(sf)
hh=pos(s)[2];o=np.concatenate([hh-h[-1],hh,hh+h[-1]]);hc=G(np.roll(o,0),SR*.17)[n:2*n];hc=np.interp((t-.04),t,hc)[fr];hc[0]=hc[0]
rnd=lambda x,d=4:[round(float(y),d) for y in x]
sc=[at(s,q) for q in TC]
V=[]
for q in sc:
    x0,z0,h0=pos(q-La*.7);x1,z1,h1=pos(q+La*.7);d0=np.array([np.sin(h0),np.cos(h0)]);k=(np.array([x1-x0,z1-z0])@d0);V.append([x0+d0[0]*k,z0+d0[1]*k,round(d0[0]),round(d0[1])])
# coarse route for building the streets
st=.5;U=np.arange(0,S,st);rx,rz,rh=pos(U)
json.dump(dict(C=C,B=B,A=A,GE=GE,TC=TC,sg=sg,sc=rnd(sc),V=[[float(q) for q in x] for x in V],S=S,H=float(h[-1]),alley=ALLEY,TR=TR,
 v=rnd(v[fr],2),s=rnd(sf),rpm=rnd(rpm[fr],0),gear=gear[fr].tolist(),pitch=rnd(pitch[fr],5),x=rnd(px),z=rnd(pz),h=rnd(ph,5),hc=rnd(hc,5),yaw=rnd(yaw[fr],5),lat=rnd(lat[fr]),
 U=rnd(U),rx=rnd(rx),rz=rnd(rz),rh=rnd(rh,5)),open('timeline.json','w'))
np.savez('sim.npz',t=t,v=v,s=s,rpm=rpm,g=g,c=c,b=b,gear=gear,cor=cor)
json.dump([[float(x) for x in X[::60]],[float(x) for x in Z[::60]],[list(map(float,q)) for q in V]],open('map.json','w'))
print('turns',''.join('R' if k>0 else 'L' for k in sg),'hc ends',hc[0],hc[-1],h[-1],'v at corners',[int(v[int(q*SR)]) for q in TC])
