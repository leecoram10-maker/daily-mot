# One source of truth: pedals -> speed, distance, revs, road path. Used by the picture and the sound.
import numpy as np,json
from scipy.interpolate import PchipInterpolator as P
from scipy.ndimage import gaussian_filter1d as G
T=63.;FPS=30;N=1890;SR=240;n=int(T*SR);t=np.arange(n)/SR;MPH=.44704
C=[[.75,6],[8,8.5],[10.5,11],[12.75,13.25],[14.75,15.25],[18.75,19.5],[21.25,21.5],[23.25,23.5],[27,27.5],[28.5,28.75],[31,31.25],[33.5,33.75],[36,36.25],[38.75,43.5],[45,45.25],[47,47.25],[49,49.25],[51,51.25],[56.5,59]]
B=[[17.5,19.7],[20.9,21.4],[22.9,23.4],[26.25,27.2],[29.8,30],[32.3,32.5],[38.5,41.2],[54.5,58.4]]
A=[[x,x+.22] for x in(2,2.5,3,3.5,4,4.5,5)]+[[5.5,7.9],[8.5,10.4],[11,12.65],[13.25,14.65],[15.25,17.2],[20.1,20.6],[22.1,22.6],[24.1,26],[27.5,28.4],[28.75,29.6],[30.25,30.9],[31.25,32.1],[32.75,33.4],[33.75,35.9],[36.25,38.2]]+[[x,x+.22] for x in(41.75,42.25,42.75)]+[[43.25,44.9],[45.25,46.9],[47.25,48.9],[49.25,50.9],[51.25,54.2]]
on=lambda L:sum(((t>=a)&(t<b)).astype(float) for a,b in L)
c,b,g=on(C),on(B),on(A);assert (b*g).max()==0
K=[(0,0),(5.95,0),(8,18),(8.5,18),(10.5,36),(11,36),(12.75,50),(13.25,50),(14.75,62),(15.25,62),(17.2,71),(17.5,71),(19.7,17),(20.1,16),(20.7,22),(20.9,22),(21.4,15),(22.1,15),(22.7,22),(22.9,22),(23.4,15),(24.1,15),(26,33),(26.25,33),(27.25,27),(28.5,28),(30,26),(32,28),(34,26),(35.2,28),(36,34),(36.25,34),(38.3,46),(38.5,46),(40.3,0),(43.4,0),(45,21),(45.25,21),(47,45),(47.25,45),(49,72),(49.25,72),(51,92),(51.25,92),(54.3,112),(54.5,112),(57.5,0),(63,0)]
v=np.maximum(P(*zip(*K))(t),0);s=np.concatenate([[0],np.cumsum((v[1:]+v[:-1])/2)/SR*MPH])
S=lambda x:float(np.interp(x,t,s))
GE=[(0,0),(1.2,1),(8.2,2),(10.7,3),(12.95,4),(14.95,5),(19.1,2),(36.1,3),(39.6,1),(45.1,2),(47.1,3),(49.1,4),(51.1,5),(57,1),(61.1,0)]
gear=np.zeros(n,int)
for a,k in GE:gear[t>=a]=k
R=[0,215,118,84,68,53] # rpm per mph
R5=[0,215,118,84,62,49]
off=(t>=59.25)&(t<61.95);drift=(t>27.5)&(t<35.2)
r=950.;rpm=np.zeros(n)
for i in range(n):
    if off[i]: tgt,tau=(0,.05)
    elif c[i] or gear[i]==0: tgt,tau=((5600,.13) if g[i] else (950,.16))
    elif t[i]>=59: tgt,tau=250,.06
    else:
        tgt=max(v[i]*(R5 if t[i]>45 else R)[gear[i]],950);tau=.05
        if drift[i]: tgt,tau=((5700,.16) if g[i] else (3000,.1))
        elif t[i]<7.2: tgt=max(tgt,3300)
        elif 43.4<t[i]<44.5: tgt=max(tgt,3300)
    r+=(tgt-r)/SR/tau;rpm[i]=r
rpm[t>=62.3]=950
a=G(np.gradient(v,1/SR),SR*.12)
# springy body: pitch from braking / pulling, heave from the bumps
def spring(f,w=13,z=.28):
    x=y=0.;o=np.zeros(n)
    for i in range(n): y+=(w*w*(f[i]-x)-2*z*w*y)/SR;x+=y/SR;o[i]=x
    return o
pitch=spring(np.clip(a/45,-1,1)*.055)
hit=lambda s0:np.exp(-((s-s0)/.55)**2)
hv=np.zeros(n);pb=np.zeros(n);bs=[S(20),S(22),S(24)]
for q in bs: f,k=hit(q-1.25),hit(q+1.25);hv+=.10*(f+k);pb+=.055*(f-k)
heave=spring(hv,17,.22);pitch=pitch+spring(pb,17,.25)
j=np.where((t>58.95)&(t<59.6),np.sin((t-58.95)*2*np.pi*7)*np.exp(-(t-58.95)*5),0);pitch=pitch+j*.05
fade=np.clip((62.5-t)/1,0,1);heave*=fade;pitch*=fade
# path: straight, once and a half round the roundabout, straight
s0,s1=S(27.3),S(35.4);u=np.linspace(0,1,8001);ac=.13
w=lambda x,a,b,e:np.clip(np.minimum((x-a)/e,(b-x)/e),0,1);sm=lambda q:q*q*(3-2*q)
l=sm(w(u,0,ac,ac/2.2))+sm(w(u,1-ac,1,ac/2.2));m=sm(w(u,ac,1-ac,.05))
du=u[1];th=np.radians(58);k=-l*(2*th/(l.sum()*du))+m*((2*np.pi+2*th)/(m.sum()*du))
h=np.cumsum(k)*du;h-=h[0];X=np.cumsum(np.sin(h))*du;Z=np.cumsum(np.cos(h))*du;Lr=s1-s0;X*=Lr;Z*=Lr;h[-1]=2*np.pi
print('exit x',X[-1],'len',Lr);X-=np.linspace(0,1,8001)*X[-1]
def pos(q):
    if q<=s0:return 0,q,0
    if q>=s1:return 0,s0+Z[-1]+q-s1,2*np.pi
    i=(q-s0)/Lr;return tuple(float(np.interp(i,u,y)) for y in(X,(s0+Z),h))
mi=4000;rad=1/(k[mi]/Lr);cx=X[mi]-rad;cz=s0+Z[mi]
fr=[int(i*SR/FPS) for i in range(N)]
px,pz,ph=np.array([pos(s[i]) for i in fr]).T
D=pos(s[-1])[1]
hc=np.array([np.mean([pos(s[i]+o)[2] for o in(-5,-3,-1,1,3,5)]) for i in fr])
dr=np.interp(t[fr],[27.4,28.1,28.5,28.8,29.8,30.2,31,31.3,32.3,32.8,33.5,33.9,34.6,35.5],[0,.62,.5,.75,.68,.52,.72,.55,.8,.55,.74,.55,.6,0]);dr=G(dr,3)
# rival: metres ahead of us
gk=[(0,3),(5.9,3),(8,17),(12,45),(16,80),(18.6,S(22)+.6-S(18.6))]+[(x,S(22)+.6-S(x)) for x in np.arange(19,25.1,.25)]+[(26,-60),(35.4,-24),(36.6,8),(37.5,45),(39,130),(45,130),(47,85),(49,48),(51,20),(52.6,3),(53.4,-6),(54.6,-16),(56,-14),(57.6,.5),(58.3,3),(58.9,3),(60.1,50),(60.5,52),(62,4),(62.4,3),(63,3)]
gap=P(*zip(*gk))(t[fr]);rx=np.array([pos(max(0,s[i]+q))[1] if not 26<t[i]<35.4 else 1e4 for i,q in zip(fr,gap)])
rnd=lambda x,d=4:[round(float(y),d) for y in x]
f=np.array(fr)
json.dump(dict(C=C,B=B,A=A,D=D,v=rnd(v[f],2),s=rnd(s[f]),rpm=rnd(rpm[f],0),gear=gear[f].tolist(),a=rnd(a[f],2),pitch=rnd(pitch[f],5),heave=rnd(heave[f],5),x=rnd(px),z=rnd(pz),h=rnd(ph,5),hc=rnd(hc,5),dr=rnd(dr),rz=rnd(rx),gap=rnd(gap),
 ev=dict(bump=[pos(q)[1] for q in bs],cx=float(cx),cz=float(cz),R=float(rad),zeb=pos(S(40.4))[1]+5.2,stop=2.6,ring0=s0,ring1=pos(s1)[1])),open('timeline.json','w'))
np.savez('sim.npz',t=t,v=v,s=s,rpm=rpm,g=g,c=c,b=b,gear=gear,off=off,a=a,gap=np.interp(t,t[fr],gap))
print('D',D,'R',rad,'c',cx,cz,'maxrpm',rpm.max(),[ (x,int(rpm[int(x*SR)])) for x in(0,7.9,10.4,12.6,14.6,17.4,29.5,38,46.9,48.9,50.9,54,62.9)])
