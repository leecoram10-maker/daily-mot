"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.0; END_LAST=58.0; TOTAL=63.0; SR=44100
Q=[(0.2, "Someone's selling your fucking e-bike.", [0.382, 0.56, 0.92, 1.12, 1.52]), (0.3, 'Your one.', [2.4, 2.72]), (0.25, 'The one that got nicked on Tuesday.', [3.2, 3.32, 3.44, 3.6, 3.72, 4, 4.6]), (0.3, 'Same scratch.', [5.12, 5.36]), (0.2, 'Same sticker.', [6, 6.32]), (0.2, 'Same fucking bell.', [6.96, 7.36, 7.84]), (0.35, 'Four hundred quid.', [8.72, 8.96, 9.36]), (0.3, '"No time wasters."', [10.16, 10.4, 10.68]), (0.3, 'So you message him.', [11.68, 11.84, 12.08, 12.36]), (0.2, '"Still available?"', [12.933, 13.12]), (0.4, '"Yes mate."', [14.13, 14.24]), (0.35, 'Yes mate.', [14.88, 15.28]), (0.2, 'The fucking cheek.', [15.92, 16.16, 16.64]), (0.5, 'You bring your biggest mate.', [17.568, 17.72, 17.92, 18.24, 18.64]), (0.35, 'He brings a hammer.', [19.4, 19.56, 20, 20.16]), (0.4, "You didn't ask him to bring a fucking hammer.", [20.88, 21, 21.24, 21.44, 21.56, 21.68, 21.8, 22.08, 22.4]), (0.45, 'You get the address.', [23.187, 23.28, 23.48, 23.8]), (0.35, "It's your road.", [24.48, 24.72, 25.16]), (0.55, "It's your fucking house.", [25.83, 26, 26.24, 26.64]), (0.5, 'You knock on your own door.', [27.577, 27.64, 27.92, 28.2, 28.4, 28.72]), (0.5, 'Your mum answers.', [29.52, 29.68, 30.12]), (0.4, '"Are you here for the bike?"', [30.702, 30.8, 30.92, 31.04, 31.16, 31.4]), (0.4, "She's been trying to get rid of it since fucking August.", [31.989, 32.16, 32.32, 32.44, 32.56, 32.72, 32.84, 32.92, 33.04, 33.36, 33.68]), (0.4, 'You say, "Mum. That\'s mine."', [34.6, 34.84, 35.36, 35.92, 36.4]), (0.3, 'She says, "It\'s four hundred."', [37.08, 37.36, 37.8, 38.08, 38.32]), (0.35, 'You say, "I\'m your fucking son."', [39.26, 39.36, 39.88, 40.12, 40.32, 40.8]), (0.45, 'She says, "Three eighty."', [41.726, 41.92, 42.44, 42.84]), (0.6, "And you've paid it.", [43.44, 43.6, 43.96, 44.16]), (0.45, "You've bought your own fucking bike,", [44.8, 45.013, 45.2, 45.36, 45.68, 46.16]), (0.25, 'off your own fucking mum.', [46.56, 46.72, 46.88, 47.2, 47.6]), (0.55, 'And your mate with the hammer?', [48.297, 48.36, 48.48, 48.6, 48.72, 48.96]), (0.4, 'He helped her fucking load it.', [49.6, 49.76, 50, 50.187, 50.48, 50.8])]
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/vo.mp3','-ar','16000','-ac','1','v16.wav'],check=True)
v16,_=sf.read('v16.wav',dtype='float32'); en=np.array([np.sqrt((v16[i:i+160]**2).mean()) for i in range(0,len(v16)-160,160)]); en=np.convolve(en,np.ones(3)/3,'same'); TH=np.percentile(en,95)*.045
P=[]
for i,(g,tx,w) in enumerate(Q):# true edges of each phrase from the loudness of the take
    q=en>TH; k=int((w[0]+.12)*100)
    while k<len(en)-1 and not q[k]:k+=1
    b0=int((Q[i-1][2][-1]+.15)*100) if i else 0
    while k>b0 and q[max(0,k-6):k].any():k-=1
    if i and k<=b0:# no silence between the lines: cut at the quietest point
        h=max(b0+2,int((w[0]+.1)*100)); k=b0+int(np.argmin(en[b0:h])); P[-1]=(P[-1][0],min(P[-1][1],k/100),*P[-1][2:]); print('joined',i,tx,k/100)
    s0=k; k=int((w[-1]+.12)*100)
    while k<len(en)-1 and q[k:k+9].any():k+=1
    if i+1<len(Q):k=min(k,int((Q[i+1][2][0]+.05)*100))
    e0=k
    P.append((s0/100,e0/100+.02,g,tx))
for i,(b,e) in {}.items():# quiet first or last sounds the loudness test misses
    p=P[i];P[i]=(b or p[0],e or p[1],*p[2:])
for p in P: print('%.2f %.2f %s'%(p[0],p[1],p[3]))
TX=[p[3] for p in P]; P=[p[:3] for p in P]
import re
ST=[q[2] for q in Q]
words=[]
for (s,e,_g),tx,st in zip(P,TX,ST):
    ws=tx.split(); assert len(ws)==len(st),tx
    st=[s]+st[1:]+[e]; words+=[(w,st[k],st[k+1]-.02) for k,w in enumerate(ws)]
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/vo.mp3','-ar',str(SR),'-ac','1','b44.wav'],check=True)
a,_=sf.read('b44.wav',dtype='float32')
pre,post=.05,.10
sp=sum((e-s) for s,e,_ in P)/R; g=sum(x[2] for x in P); k=(END_LAST-.06-sp)/g
print('speech %.2f gaps %.2f gap scale %.3f'%(sp,g,k))
out=np.zeros(int(TOTAL*SR),'f'); t=.06; ph=[]
for i,(s,e,gap) in enumerate(P):
    lo=P[i-1][1] if i else 0; s0=max(0,s-pre,(lo+s)/2 if i else 0); hi=P[i+1][0] if i+1<len(P) else 99; e0=min(e+post,(e+hi)/2 if hi<90 else e+.3,len(a)/SR)
    x=a[int(s0*SR):int(e0*SR)].copy(); f=int(.012*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f)
    sf.write('seg.wav',x,SR); subprocess.run(['ffmpeg','-v','error','-y','-i','seg.wav','-af',f'atempo={R}','seg2.wav'],check=True)
    y,_=sf.read('seg2.wav',dtype='float32'); st=max(0,int((t-(s-s0)/R)*SR)); n=min(len(y),len(out)-st); out[st:st+n]+=y[:n]
    ph.append(dict(s=t,e=t+(e-s)/R,src=s)); t+=(e-s)/R+gap*k
sf.write('vo.wav',out,SR)
wo=[];seen=set()
for w,s,e in words:
    i=max([j for j in range(len(P)) if P[j][0]<=s+.02] or [0]); f=lambda q:ph[i]['s']+(q-P[i][0])/R
    st=ph[i]['s'] if i not in seen else f(s); seen.add(i)
    wo.append(dict(w=w,s=round(max(st,ph[i]['s']-.03),3),e=round(min(max(f(e),st+.06),ph[i]['e']+.12),3),p=i))
assert len(seen)==len(P)
env=[float(np.sqrt((out[int(n/30*SR):int((n+1)/30*SR)]**2).mean())) for n in range(int(TOTAL*30))]
m=np.percentile(env,97); env=[round(min(1,x/m),3) for x in env]
json.dump(dict(total=TOTAL,phrases=ph,words=wo,env=env),open('timeline.json','w'))
for i,p in enumerate(ph): print(i,'%.2f-%.2f'%(p['s'],p['e']),' '.join(w['w'] for w in wo if w['p']==i))
