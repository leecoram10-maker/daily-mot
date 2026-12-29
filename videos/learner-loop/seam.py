import subprocess,numpy as np,sys
# seam.py video : biggest frame-to-frame change at the join, against ordinary neighbours
r=lambda ss,n:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-i',sys.argv[1],'-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(-1,1920,1080,3).astype(int)
a=r(62.7,40)[-6:];b=r(0,6);f=np.concatenate([a,b])
for i in range(len(f)-1):
    d=np.abs(f[i]-f[i+1]).max(2);print('JOIN' if i==len(a)-1 else '    ',round(d.mean(),3),int((d>50).sum()))
