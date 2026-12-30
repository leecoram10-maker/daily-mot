"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.13; END_LAST=58.9; TOTAL=63.0; SR=44100
Q=[(0.2, "These are the five worst fucking e-bikes you could've got for Christmas.", [0.08, 0.28, 0.44, 0.64, 1.2, 1.76, 2.16, 2.6, 2.72, 2.96, 3.12, 3.48]), (0.45, 'Five. The Yozma IN10.', [4.4, 5.2, 5.36, 6.08]), (0.3, 'Forty mile an hour.', [7.28, 7.6, 7.84, 8]), (0.2, "That's it. Forty.", [8.56, 8.92, 9.44]), (0.2, 'Forty-eight volt battery.', [10.32, 10.8, 11.12]), (0.3, 'My fucking toothbrush has more.', [11.84, 12.04, 12.48, 13.04, 13.32]), (0.2, 'And it takes six hours to charge.', [13.84, 13.92, 14.16, 14.4, 14.72, 15.12, 15.6]), (0.2, "So that's Christmas Day gone.", [16.053, 16.16, 16.52, 16.8, 16.96]), (0.5, 'Four. The Vipcoo H3.', [17.76, 18.533, 18.64, 19.44]), (0.2, 'Also forty.', [20.4, 20.88]), (0.3, "They've copied the shit one's homework.", [21.653, 21.84, 22.08, 22.32, 22.48, 22.8]), (0.2, 'Twenty-three amp hours.', [23.76, 24.4, 24.64]), (0.2, "You'll get to your mate's house.", [25.387, 25.52, 25.68, 25.76, 25.92, 26.16]), (0.5, "You're fucking living there now.", [27.16, 27.28, 27.52, 27.84, 28.12]), (0.5, 'Three. A conversion kit.', [28.72, 29.44, 29.52, 30.16]), (0.2, "Your dad's put a motor on a mountain bike.", [31.013, 31.16, 31.4, 31.52, 31.84, 32.08, 32.16, 32.32, 32.88]), (0.2, 'No rear suspension.', [33.52, 33.68, 33.84]), (0.2, "The frame's shitting itself.", [34.827, 35, 35.4, 35.76]), (0.35, "So's your dad.", [36.52, 36.8, 37.04]), (0.2, 'You hit one speed bump,', [37.64, 37.76, 38, 38.24, 38.56]), (0.25, "and you're fucking taller.", [38.933, 39.04, 39.333, 39.733]), (0.5, 'Two. The 79Bike Falcon Pro.', [40.4, 41.2, 41.36, 42.4, 42.88]), (0.2, 'Seventy-two volts.', [43.68, 44.32]), (0.2, 'Fifty-six mile an hour.', [45.08, 45.84, 46, 46.24]), (0.2, 'Looks unreal.', [46.8, 47.2]), (0.4, 'Then you touch the throttle.', [48.48, 48.72, 48.88, 49.2, 49.32]), (0.4, "The bike's in Leeds.", [50.227, 50.36, 50.6, 50.72]), (0.5, "You're still on the fucking drive.", [51.493, 51.68, 51.8, 51.92, 52.12, 52.48]), (0.5, 'One. The Talaria XXX.', [53.44, 54.187, 54.28, 54.96]), (0.2, 'Over two grand.', [56.28, 56.4, 56.72]), (0.2, 'Sixty volts.', [57.6, 58]), (0.2, 'Want the battery out?', [58.8, 58.92, 59.12, 59.36]), (0.2, 'Take the back wheel off.', [59.867, 59.96, 60.08, 60.36, 60.68]), (0.2, 'Then undo the shock.', [60.96, 61.28, 61.56, 61.68]), (0.3, "You're not charging it.", [62.4, 62.48, 62.72, 63.12]), (0.2, "You're fucking operating on it.", [63.44, 63.56, 63.92, 64.56, 64.88]), (0.6, 'But none of them are the worst.', [65.268, 65.36, 65.52, 65.64, 65.72, 65.84, 66]), (0.3, 'The worst is the one you actually got.', [66.827, 66.96, 67.56, 67.68, 67.84, 68, 68.16, 68.64]), (0.4, 'Fifteen mile an hour.', [69.44, 69.84, 70.04, 70.16]), (0.2, 'Basket on the front. Little bell.', [70.8, 71.16, 71.28, 71.68, 72.16, 72.56]), (0.4, "And it's the only one here that's fucking legal.", [72.95, 73, 73.16, 73.28, 73.52, 73.68, 73.84, 74.12, 74.48])]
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
