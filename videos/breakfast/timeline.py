"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.08; END_LAST=58.3; TOTAL=63.0; SR=44100
Q=[(0.3, "There's a man in your kitchen.", [0.156, 0.294, 0.401, 0.601, 0.721, 0.881]), (0.4, "And he's making you breakfast.", [1.681, 1.801, 2.081, 2.321, 2.561]), (0.45, 'You live alone.', [3.654, 3.761, 4.081]), (0.3, "You've never seen him before.", [4.801, 5.081, 5.281, 5.481, 5.601]), (0.3, "He's in a dressing gown.", [6.401, 6.561, 6.641, 6.761, 7.161]), (0.4, "He's humming.", [7.841, 8.081]), (0.35, 'You should ring the police.', [8.961, 9.121, 9.281, 9.401, 9.521]), (0.35, 'But he says, one egg or two?', [10.361, 10.481, 10.721, 11.498, 11.601, 11.921, 12.081]), (0.45, 'Two, please.', [12.881, 13.201]), (0.3, 'So you sit down.', [14.081, 14.241, 14.401, 14.881]), (0.35, "You can't find the forks.", [15.281, 15.441, 15.761, 15.921, 16.081]), (0.4, 'He knows where they are.', [16.961, 17.281, 17.521, 17.681, 17.841]), (0.45, "He's burgled you, and he's learnt the drawers.", [18.552, 18.921, 19.281, 19.654, 19.721, 19.961, 20.161, 20.361]), (0.3, 'You need a weapon.', [21.201, 21.361, 21.481, 21.601]), (0.4, 'All you can find is a whisk.', [22.401, 22.601, 22.721, 22.961, 23.281, 23.521, 23.574]), (0.45, "You've never owned a whisk.", [24.388, 24.721, 24.961, 25.201, 25.321]), (0.35, 'Sleep well? he says.', [26.15, 26.521, 27.098, 27.281]), (0.45, "So he's been watching you sleep.", [27.841, 27.961, 28.161, 28.401, 28.801, 29.041]), (0.3, 'You go to run upstairs.', [29.841, 30.001, 30.161, 30.281, 30.401]), (0.4, "That's a cupboard.", [31.361, 31.601, 31.681]), (0.45, 'Your stairs have moved.', [32.601, 32.721, 33.121, 33.281]), (0.3, 'Then you see the photos on the wall.', [34.001, 34.241, 34.401, 34.561, 34.841, 35.121, 35.241, 35.361]), (0.3, "It's him.", [36.081, 36.321]), (0.3, 'On holiday.', [36.961, 37.481]), (0.35, 'At his wedding.', [37.921, 38.121, 38.321]), (0.45, "He's even put his own photos up.", [39.032, 39.281, 39.601, 39.801, 40.001, 40.441, 40.721]), (0.35, "You're about to say something.", [41.281, 41.441, 41.761, 41.961, 42.441]), (0.5, 'Then you look out of the window.', [42.881, 43.121, 43.281, 43.441, 43.561, 43.641, 43.761]), (0.6, 'And across the road, you can see your house.', [44.561, 44.761, 45.201, 45.641, 46.081, 46.241, 46.601, 46.801, 47.521]), (0.35, "You didn't wake up with a stranger in your kitchen.", [48.081, 48.281, 48.561, 48.721, 48.841, 49.041, 49.121, 49.481, 49.601, 49.761]), (0.5, 'He did.', [50.561, 50.881]), (0.3, 'He came down this morning, and you were asleep on his sofa.', [51.521, 51.721, 51.921, 52.081, 52.361, 52.908, 53.041, 53.161, 53.281, 53.681, 53.841, 54.001]), (0.4, 'In your shoes.', [54.721, 55.001, 55.201]), (0.35, 'And he was too awkward to say anything.', [55.974, 56.041, 56.161, 56.401, 56.561, 56.961, 57.121, 57.561]), (0.45, 'So he asked if you wanted eggs.', [58.001, 58.161, 58.321, 58.521, 58.641, 58.881, 59.121]), (0.3, 'Then his wife walks in.', [59.921, 60.321, 60.601, 60.801, 61.121]), (0.45, "Who's this?", [61.673, 62.001]), (0.35, 'He looks at you.', [62.881, 63.081, 63.281, 63.641]), (0.45, 'You look at him.', [64.161, 64.281, 64.401, 64.561]), (0.4, 'Er, Steve, he says.', [65.35, 66.401, 67.098, 67.281]), (0.4, 'And you go, yeah.', [67.921, 68.081, 68.241, 69.201])]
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
