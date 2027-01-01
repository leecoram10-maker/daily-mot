"""Cut the voice take into phrases, tighten to 63s, write vo.wav + timeline.json."""
import json,subprocess,numpy as np,soundfile as sf
R=1.0; END_LAST=60.2; TOTAL=62; SR=44100
Q=[(0.1, 'Police officer just ask fi a ride pon yuh e-bike.', [0.092, 0.412, 0.892, 1.212, 1.412, 1.532, 1.732, 1.932, 2.065, 2.252]), (0.1, 'And di ting do sixty.', [2.892, 3.012, 3.132, 3.412, 3.692]), (0.18, 'Him say, "Dis legal?"', [4.543, 4.652, 5.132, 5.452]), (0.15, 'Yuh say, "Yes, officer.', [6.241, 6.412, 6.732, 7.052]), (0.1, 'Fifteen mile an hour."', [7.692, 8.012, 8.252, 8.412]), (0.2, 'Lie.', [9.052]), (0.1, 'Pure lie.', [9.772, 10.252]), (0.25, 'Him say, "Hold mi hat."', [10.892, 11.052, 11.452, 11.772, 11.972]), (0.1, 'Him give yuh di hat.', [12.412, 12.652, 12.759, 12.892, 13.092]), (0.1, 'Him give yuh di jacket.', [13.452, 13.692, 13.799, 13.932, 14.052]), (0.1, 'Him give yuh di radio.', [14.572, 14.892, 14.999, 15.132, 15.452]), (0.25, 'Yuh say, "Officer, go easy pon di throttle."', [15.989, 16.092, 16.492, 17.292, 17.612, 17.932, 18.052, 18.172]), (0.35, 'Him nuh go easy.', [18.879, 19.212, 19.372, 19.692]), (0.3, 'Bomboclaat!', [20.612]), (0.1, 'Di man gone.', [21.425, 21.532, 21.852]), (0.3, "One shoe lef' inna di road.", [22.652, 22.892, 23.132, 23.265, 23.452, 23.612]), (0.25, 'Now yuh stand up deh, inna police hat,', [24.172, 24.292, 24.492, 24.732, 24.852, 25.132, 25.492, 25.892]), (0.1, 'a pray fi di battery dead.', [26.172, 26.332, 26.612, 26.732, 26.972, 27.252]), (0.3, 'Den di radio start talk.', [27.756, 27.852, 28.012, 28.412, 28.732]), (0.15, '"All units.', [29.588, 29.692]), (0.1, 'We have a madman pon a e-bike."', [30.305, 30.412, 30.572, 30.772, 31.172, 31.292, 31.452]), (0.2, 'Yuh say, "Lawd Jesus."', [32.245, 32.332, 32.625, 33.132]), (0.2, '"Him a do sixty.', [33.924, 34.052, 34.212, 34.412]), (0.1, 'Him have on one shoe."', [35.092, 35.212, 35.492, 35.772, 36.012]), (0.35, 'Yuh turn di radio down.', [36.686, 36.852, 37.012, 37.132, 37.612]), (0.35, 'Two minute later,', [38.225, 38.332, 38.572]), (0.1, 'three police car pull up.', [39.132, 39.452, 39.892, 40.092, 40.252]), (0.1, 'Dem have him inna handcuff.', [40.652, 40.812, 40.972, 41.092, 41.292]), (0.1, 'Him a bawl, "Mi a police!"', [41.985, 42.172, 42.292, 42.812, 42.972, 43.172]), (0.2, 'Dem say, "Yeah? Weh yuh hat deh?"', [44.138, 44.332, 44.865, 45.105, 45.172, 45.292, 45.532]), (0.4, 'Everybody turn round.', [46.385, 46.652, 46.972]), (0.1, 'Everybody look pon you.', [47.612, 48.252, 48.412, 48.812]), (0.3, 'Hat.', [49.479]), (0.2, 'Jacket.', [49.772]), (0.2, 'Radio.', [50.572]), (0.4, 'Yuh could tell di truth.', [51.352, 51.452, 51.692, 51.852, 52.252]), (0.45, 'Yuh say, "Tek him weh, boys."', [52.652, 52.972, 53.292, 53.412, 53.532, 53.692]), (0.25, 'Dem say, "Yes, Sarge.', [54.392, 54.492, 54.892, 55.185]), (0.1, 'And di bike?"', [55.825, 55.892, 56.012]), (0.35, 'Yuh say, "Evidence.', [56.696, 56.972, 57.319]), (0.1, 'Mi a ride it a fuckin\' station."', [58.092, 58.252, 58.412, 58.692, 58.812, 59.172, 59.532])]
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
for i,(b,e) in {31:(None,48.97),32:(48.98,49.36),33:(49.66,None)}.items():# quiet first or last sounds the loudness test misses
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
    lo=P[i-1][1] if i else 0; s0=max(0,s-{}.get(i,pre),(lo+s)/2 if i else 0); hi=P[i+1][0] if i+1<len(P) else 99; e0=min(e+post,(e+hi)/2 if hi<90 else e+.3,len(a)/SR)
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
print("missing",set(range(len(P)))-seen);assert len(seen)==len(P)
env=[float(np.sqrt((out[int(n/30*SR):int((n+1)/30*SR)]**2).mean())) for n in range(int(TOTAL*30))]
m=np.percentile(env,97); env=[round(min(1,x/m),3) for x in env]
json.dump(dict(total=TOTAL,phrases=ph,words=wo,env=env),open('timeline.json','w'))
for i,p in enumerate(ph): print(i,'%.2f-%.2f'%(p['s'],p['e']),' '.join(w['w'] for w in wo if w['p']==i))
