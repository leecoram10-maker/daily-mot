"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.03; END_LAST=59.9; TOTAL=63.0; SR=44100
Q=[(0.35, "You're doing curls.", [0.08, 0.32, 0.64]), (0.3, 'Badly.', [1.84]), (0.45, 'But happily.', [2.96, 3.12]), (0.25, 'A bloke walks over.', [4.16, 4.32, 4.64, 4.96]), (0.55, 'He takes one earphone out.', [5.76, 6.0, 6.24, 6.48, 6.96]), (0.5, 'Yours.', [7.76]), (0.45, 'Can I give you a tip?', [8.711, 8.88, 8.96, 9.12, 9.2, 9.36]), (0.3, 'You say yeah.', [10.213, 10.32, 10.72]), (0.5, 'You have never wanted anything less.', [11.36, 11.6, 11.84, 12.16, 12.56, 13.04]), (0.25, 'Elbows out.', [13.83, 14.24]), (0.25, 'Lean back.', [14.8, 15.04]), (0.45, 'Swing it.', [15.68, 16.08]), (0.25, "That's wrong.", [16.72, 17.04]), (0.25, "You know it's wrong.", [17.84, 18.04, 18.24, 18.48]), (0.4, "There's a poster behind him saying it's wrong.", [19.08, 19.2, 19.36, 19.76, 20.2, 20.36, 20.72, 21.0]), (0.3, "But he's watching.", [21.56, 21.68, 21.96]), (0.45, 'So you do it.', [22.72, 22.88, 23.04, 23.2]), (0.2, 'There you go!', [23.89, 24.0, 24.16]), (0.4, 'Feel that?', [24.8, 24.96]), (0.35, 'You do feel that.', [25.68, 26.0, 26.32, 26.56]), (0.6, "It's your spine.", [27.28, 27.44, 27.68]), (0.5, "You'll just do it his way until he leaves.", [28.68, 28.88, 29.08, 29.2, 29.48, 29.68, 29.84, 30.16, 30.32]), (0.6, 'He sits down.', [31.333, 31.44, 31.68]), (0.3, 'Ten more reps.', [32.606, 32.72, 32.96]), (0.6, 'Something clicks.', [34.04, 34.32]), (0.45, "It wasn't meant to.", [35.257, 35.36, 35.6, 35.96]), (0.5, 'Better already.', [36.48, 36.88]), (0.4, 'You move to the squat rack.', [37.897, 38.04, 38.24, 38.36, 38.48, 38.8]), (0.4, "He's at the squat rack.", [39.52, 39.92, 40.04, 40.16, 40.56]), (0.2, 'Heels up, mate.', [41.189, 41.44, 41.6]), (0.5, 'Eyes shut.', [42.12, 42.48]), (0.4, 'You go to the water fountain.', [43.337, 43.44, 43.6, 43.76, 43.96, 44.16]), (0.5, "You're drinking from your neck.", [45.029, 45.24, 45.68, 45.84, 46.08]), (0.35, 'Now people are looking.', [46.88, 47.28, 47.6, 48.08]), (0.5, "One of them's nodding.", [48.56, 48.68, 48.8, 49.12]), (0.2, 'By Thursday,', [49.84, 50.36]), (0.35, "the whole gym's doing it.", [50.827, 50.96, 51.28, 51.72, 52.08]), (0.25, 'Elbows out.', [52.4, 52.8]), (0.25, 'Eyes shut.', [53.36, 53.68]), (0.6, 'Swinging.', [54.36]), (0.3, 'Then a new lad walks in.', [55.627, 55.76, 55.92, 56.2, 56.44, 56.92]), (0.35, "He's doing curls.", [57.307, 57.52, 57.96]), (0.6, 'Perfect ones.', [58.72, 59.2]), (1.3, 'You try to leave it.', [60.14, 60.28, 60.48, 60.68, 61.16]), (0.3, 'You walk over.', [61.662, 61.8, 62.0]), (0.45, 'You take his earphone out.', [62.747, 62.92, 63.12, 63.28, 63.96]), (0.0, 'Can I give you a tip?', [64.32, 64.56, 64.667, 64.76, 64.84, 64.96])]
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/vo.mp3','-ar','16000','-ac','1','v16.wav'],check=True)
v16,_=sf.read('v16.wav',dtype='float32'); en=np.array([np.sqrt((v16[i:i+160]**2).mean()) for i in range(0,len(v16)-160,160)]); en=np.convolve(en,np.ones(3)/3,'same'); TH=np.percentile(en,95)*.045
P=[]
for i,(g,tx,w) in enumerate(Q):# true edges of each phrase from the loudness of the take
    q=en>TH; k=int((w[0]+.12)*100)
    while k<len(en)-1 and not q[k]:k+=1
    while k>0 and q[max(0,k-6):k].any():k-=1
    s0=k; k=int((w[-1]+.12)*100)
    while k<len(en)-1 and q[k:k+9].any():k+=1
    if i+1<len(Q):k=min(k,int((Q[i+1][2][0]-.02)*100))
    e0=k
    P.append((s0/100,e0/100+.02,g,tx))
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
