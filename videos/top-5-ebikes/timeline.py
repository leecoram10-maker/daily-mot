"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.06; END_LAST=58.0; TOTAL=63.0; SR=44100
Q=[(0.12, 'Eighty horsepower.', [0.081, 0.481]), (0.12, 'On a fucking e-bike.', [1.361, 1.521, 1.761, 2.321]), (0.25, 'And you got socks.', [3.414, 3.481, 3.601, 3.921]), (0.12, "Top five e-bikes you could've had for Christmas.", [4.934, 5.121, 5.441, 6.001, 6.201, 6.481, 6.641, 6.801]), (0.25, 'Five. Talaria MX5.', [7.921, 8.761, 9.601]), (0.12, 'Thirteen and a half thousand watts.', [10.801, 11.201, 11.321, 11.441, 11.841, 12.401]), (0.12, 'Sixty miles an hour.', [13.121, 13.521, 13.721, 13.841]), (0.12, "Your mum thinks it's got fucking pedals.", [14.561, 14.801, 15.041, 15.281, 15.441, 15.681, 16.161]), (0.35, 'Four. Surron Light Bee Two.', [17.201, 18.001, 18.481, 18.801, 19.041]), (0.12, 'Twenty-four kilowatts.', [19.761, 20.561]), (0.12, 'Ninety kilometres an hour.', [21.441, 21.841, 22.281, 22.401]), (0.12, "That's fifty-six in English.", [23.174, 23.401, 24.001, 24.281]), (0.12, 'Still fucking illegal.', [24.881, 25.281, 25.601]), (0.35, 'Three. E Ride Pro SS.', [26.481, 27.201, 27.361, 27.761, 28.241]), (0.12, 'Nought to thirty in two seconds.', [29.041, 29.281, 29.441, 29.841, 30.161, 30.481]), (0.12, "You'd be in next door's fucking conservatory.", [31.361, 31.601, 31.721, 31.841, 32.161, 32.441, 32.801]), (0.35, 'Two. Talaria Komodo.', [34.001, 34.641, 35.281]), (0.12, 'Thirty-two kilowatts.', [36.241, 36.881]), (0.12, 'Sixty-five miles an hour.', [37.761, 38.561, 38.841, 38.961]), (0.12, "And it's got reverse.", [39.521, 39.761, 39.961, 40.081]), (0.12, 'So you can go back and get your fucking shoes.', [41.014, 41.121, 41.281, 41.481, 41.681, 41.841, 41.961, 42.081, 42.281, 42.721]), (0.4, 'One. Stark Varg.', [43.681, 44.401, 44.881]), (0.12, 'The king of e-motos.', [45.601, 45.921, 46.321, 46.561]), (0.12, 'Three hundred and sixty volts.', [47.761, 48.081, 48.481, 48.841, 49.121]), (0.12, "That's not a bike.", [49.841, 50.041, 50.161, 50.481]), (0.12, "That's a fucking power station with a seat.", [50.921, 51.121, 51.308, 51.601, 52.001, 52.361, 52.481, 52.641]), (0.4, 'And you got socks.', [53.428, 53.521, 53.721, 53.921]), (0.4, 'Then you hear something in the garden.', [54.881, 55.121, 55.281, 55.601, 55.801, 55.881, 56.001]), (0.2, "It's your dad.", [56.801, 57.041, 57.201]), (0.12, "He's on a fucking Varg.", [57.83, 58.001, 58.161, 58.321, 58.801]), (0.3, 'He looks at you.', [59.668, 59.761, 59.961, 60.081]), (0.3, 'He says, "Nice fucking socks."', [60.588, 60.761, 61.452, 61.601, 62.001])]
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
