"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.11; END_LAST=59.2; TOTAL=63.0; SR=44100
Q=[(0.05, "It's midnight on New Year's Eve,", [0.151, 0.32, 0.72, 0.88, 1.04, 1.28]), (0.12, "and there's a hundred kilos on your fucking neck.", [1.68, 1.76, 1.92, 2.08, 2.48, 2.92, 3.08, 3.24, 3.68]), (0.12, 'Everyone else is kissing someone.', [4.48, 4.88, 5.04, 5.24, 5.8]), (0.28, "You're kissing a barbell.", [6.4, 6.64, 6.96, 7.16]), (0.12, 'Two minutes ago, you had a great idea.', [8.133, 8.24, 8.56, 8.933, 9.04, 9.36, 9.573, 9.76]), (0.12, 'Last rep of the year.', [10.64, 10.96, 11.12, 11.24, 11.36]), (0.2, 'Make it a big one.', [11.92, 12.12, 12.4, 12.56, 12.72]), (0.2, 'It was fucking not.', [13.413, 13.56, 13.76, 14.24]), (0.12, "You can't tip the plates off.", [15.04, 15.16, 15.44, 15.68, 15.92, 16.16]), (0.12, 'You used the clips.', [16.667, 16.8, 17, 17.12]), (0.22, 'For safety.', [18.053, 18.16]), (0.12, 'You shout, "Help!"', [19.28, 19.52, 20.423]), (0.12, "The whole gym's outside, watching the fireworks.", [21.027, 21.16, 21.36, 21.68, 22.24, 22.56, 22.8]), (0.3, 'They shout back, "Happy New Year!"', [23.68, 23.88, 24.16, 24.82, 24.96, 25.2]), (0.12, 'Your phone rings.', [26.133, 26.24, 26.48]), (0.12, "It's your mum.", [27.24, 27.44, 27.56]), (0.18, 'You answer it with your fucking nose.', [28.28, 28.4, 28.72, 28.92, 29.04, 29.387, 29.68]), (0.12, 'You say, "Mum, I\'m stuck."', [30.64, 30.8, 31.504, 32.04, 32.32]), (0.12, 'She says, "Aw, love you too."', [33.32, 33.6, 34.4, 34.8, 35.04, 35.36]), (0.35, 'Then she puts your nan on.', [35.92, 36.08, 36.24, 36.52, 36.76, 36.96]), (0.12, 'Twelve minutes past.', [37.733, 37.92, 38.24]), (0.12, 'The cleaner comes in.', [38.96, 39.16, 39.48, 39.68]), (0.12, 'Thank fuck.', [40.24, 40.72]), (0.12, "He's got headphones on.", [41.509, 41.68, 41.84, 42.4]), (0.12, 'He hoovers round you.', [42.96, 43.08, 43.44, 43.76]), (0.12, 'He lifts your leg up.', [44.24, 44.44, 44.64, 44.8, 44.96]), (0.35, 'He does under that as well.', [45.52, 45.68, 45.88, 46.08, 46.36, 46.64]), (0.12, 'Half past twelve.', [47.406, 47.52, 47.76]), (0.12, "You've gone purple.", [48.613, 48.84, 49.04]), (0.12, "You've made peace with it.", [49.893, 50.08, 50.24, 50.48, 50.64]), (0.12, 'They\'ll put, "Died doing what he loved."', [51.2, 51.44, 51.96, 52.4, 52.68, 52.8, 53]), (0.35, "You don't even fucking like bench.", [53.68, 53.8, 54, 54.32, 54.8, 55.12]), (0.12, 'Then, a bloke walks over.', [56.206, 56.56, 56.64, 56.96, 57.28]), (0.12, 'He looks at the bar.', [57.92, 58.08, 58.24, 58.32, 58.56]), (0.12, 'He looks at you.', [59.08, 59.2, 59.44, 59.64]), (0.3, "You're saved.", [60.2, 60.48]), (0.3, 'He says, "How many sets you got left, mate?"', [61.36, 61.6, 62.217, 62.32, 62.48, 62.72, 62.88, 63.04, 63.2]), (0.2, 'And you panic.', [63.84, 64, 64.4]), (0.3, 'You say, "Just one."', [65.04, 65.2, 65.886, 66]), (0.35, 'He says, "No worries."', [66.697, 66.88, 67.36, 67.6]), (0.12, 'And he fucking waits.', [68.46, 68.64, 68.88, 69.44])]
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
