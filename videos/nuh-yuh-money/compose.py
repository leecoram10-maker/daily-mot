"""python compose.py FRAMES_DIR OUT.mp4 [--still t1,t2,.. OUTDIR] : 3D frames + captions + cards -> 1080x1920"""
import sys, os, math, random, subprocess, glob
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from functools import lru_cache
from timing import *
H_ = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920; FR = sys.argv[1]
GOLD, GRN, RED, BLK, WHT, CRM = (255,200,20), (0,150,64), (222,30,40), (14,14,16), (255,255,255), (255,249,232)
@lru_cache(None)
def F(z, b=False): return ImageFont.truetype(H_+('/fonts/Baloo.ttf' if b else '/fonts/Lilita.ttf'), z)
cl = lambda x: max(0., min(1., x))
def pop(t, d=.22):
    x = cl(t/d); return 1+2.70158*(x-1)**3+1.70158*(x-1)**2
def slam(t): return 1 if t > .14 else 2.4-1.4*(t/.14)**2
# ---- captions ----
SPLIT = []
for L in LINES:
    cur = []
    for w in L:
        if cur and sum(len(x[0])+1 for x in cur)+len(w[0]) > 23: SPLIT.append(cur); cur = []
        cur.append(w)
    SPLIT.append(cur)
CAPS = [(c[0][1]-.04, min(c[-1][2]+.35, SPLIT[i+1][0][1]-.04) if i+1 < len(SPLIT) else c[-1][2]+.3, c) for i, c in enumerate(SPLIT)]
REW = (30.28, 24.84, 6)  # rewind starts, footage it plays backwards from, speed
YS = {'ring':330, 'pig':300, 'wheel':None, 'chill':None, 'deny':1370, 'zip':1400, 'brum':1370}
def shot(t): i = round(t*FPS); return next((s for s in SHOTS if round(s[1]*FPS) <= i < round(s[2]*FPS)), SHOTS[-1])
def caption(im, t):
    y = YS.get(shot(t)[0], 1340)
    if y is None: return
    c = next((c for a, b, c in CAPS if a <= t < b), None)
    if not c: return
    z = 104; words = [w[0].upper() for w in c]; f = F(z); sp = 34
    rows, cur, x = [], [], 0
    for i, w in enumerate(words):
        l = f.getlength(w)
        if cur and x+l > 920: rows.append(cur); cur, x = [], 0
        cur.append((i, w, l)); x += l+sp
    rows.append(cur); d = ImageDraw.Draw(im); act = max([0]+[i for i, w in enumerate(c) if t >= w[1]-.03])
    for r, row in enumerate(rows):
        x = W/2-(sum(q[2] for q in row)+sp*(len(row)-1))/2; yy = y+(r-(len(rows)-1)/2)*122
        for i, w, l in row:
            on = i == act; k = 1+.14*math.sin(math.pi*cl((t-c[i][1]+.03)/.16)) if on else 1; g = F(int(z*k))
            d.text((x+l/2, yy+5), w, font=g, fill=BLK, anchor='mm', stroke_width=15, stroke_fill=BLK); d.text((x+l/2, yy), w, font=g, fill=GOLD if on else WHT, anchor='mm', stroke_width=9, stroke_fill=BLK); x += l+sp
# ---- cards ----
def card(w, h, bg, edge=None, rad=36):
    im = Image.new('RGBA', (w+40, h+40)); d = ImageDraw.Draw(im); d.rounded_rectangle((14,24,w+26,h+34), rad, fill=(0,0,0,110)); d.rounded_rectangle((10,10,w+10,h+10), rad, fill=bg, outline=edge, width=10 if edge else 0); return im, d
def put(im, c, cx, cy, k=1, rot=0, a=1):
    if k <= .02: return
    if rot: c = c.rotate(rot, Image.BICUBIC, expand=True)
    if k != 1: c = c.resize((max(1,int(c.width*k)), max(1,int(c.height*k))), Image.LANCZOS)
    if a < 1: c.putalpha(c.getchannel('A').point(lambda v: int(v*a)))
    im.paste(c, (int(cx-c.width/2), int(cy-c.height/2)), c)
def txt(d, x, y, s, z, c=BLK, b=False, an='mm', sw=0, sc=BLK): d.text((x+10, y+10), s, font=F(z,b), fill=c, anchor=an, stroke_width=sw, stroke_fill=sc)
def head(lines, t, im, cy, sizes, cols, slammed=False, rot=0, sub=None):
    w = int(max(F(z).getlength(s) for s, z in zip(lines, sizes)))+60; h = int(sum(z*1.08 for z in sizes))+40+(56 if sub else 0); w = max(w, int(F(38,True).getlength(sub))+60 if sub else 0); c = Image.new('RGBA', (w,h)); d = ImageDraw.Draw(c); y = 20
    for s, z, q in zip(lines, sizes, cols): d.text((w/2, y+z*.54+6), s, font=F(z), fill=BLK, anchor='mm', stroke_width=16, stroke_fill=BLK); d.text((w/2, y+z*.54), s, font=F(z), fill=q, anchor='mm', stroke_width=10, stroke_fill=BLK); y += z*1.08
    if sub: d.text((w/2, y+30), sub, font=F(38,True), fill=WHT, anchor='mm', stroke_width=6, stroke_fill=BLK)
    put(im, c, W/2, cy, slam(t) if slammed else pop(t), rot)
def cards(im, t, n):
    a = shot(t)[1]; u = t-a
    if t < 2.52: head(['£50,000','BY MISTAKE. KEEP IT?'], t+.3, im, 285, [190,84], [GOLD,WHT])
    if n in ('broke','rich') and t > 9.85:
        q = cl((t-13.3)/1.3); v = 11.40+50000*(1-(1-q)**3); c, d = card(760, 300, CRM, GOLD if q else (150,155,165)); txt(d, 380, 62, 'YOUR BALANCE', 54, (110,110,118)); txt(d, 380, 172, f'£{v:,.2f}', 138, GRN if q else RED)
        txt(d, 380, 262, '+£50,000 JUST LANDED' if t > 14.3 else ('ROUGH.' if not q else ' '), 42, GRN if q else (130,130,138)); k = pop(t-9.85)*(1+.05*math.sin(t*40)*(0 < q < 1)); put(im, c, W/2, 300, k)
    if n == 'clerk':
        s = '12345678'; m = int(cl((t-16.0)/1.1)*8); bad = t > 16.82; c, d = card(820, 250, CRM, RED if bad else (90,110,150)); txt(d, 410, 56, 'ACCOUNT NUMBER', 50, (110,110,118))
        for i in range(8): x = 70+i*97; d.rounded_rectangle((x-30,110,x+60,225), 14, fill=(255,205,205) if bad and i == 7 else (232,228,214)); m > i and d.text((x+15,168), '9' if i == 7 else s[i], font=F(88), fill=RED if i == 7 else BLK, anchor='mm')
        put(im, c, W/2+(14*math.sin(t*60) if 0 < t-16.85 < .3 else 0), 290, pop(u))
        if t > 17.04: head(['WRONG!'], t-17.04, im, 465, [120], [RED], True, -7)
    if n == 'wait':
        c, d = card(700, 230, CRM, GOLD); txt(d, 350, 72, 'DAY 1' if t < 19.2 else 'NEXT DAY', 78); txt(d, 350, 168, 'MISSED CALLS: 0', 68, RED if t > 19.3 else (110,110,118)); put(im, c, W/2, 255, pop(u))
    if n == 'shop':
        P = [(21.84,'HOT TUB',6500),(22.76,'MASSIVE TELLY',3800),(23.76,'JET SKI',14000)]; tot = sum(p for s, _, p in P if t > s+.2); c, d = card(820, 120+86*3, CRM, GOLD); txt(d, 410, 62, 'SHOPPING LIST', 66)
        for i, (s, nme, p) in enumerate(P):
            if t > s: y = 146+i*84; txt(d, 50, y, nme, 62, BLK, an='lm'); txt(d, 770, y, f'£{p:,}', 62, RED, an='rm')
        put(im, c, W/2, 262, .84*pop(u))
    if n == 'wheel': head(['WHEEL','AND COME AGAIN!'], t-29.3, im, 1420, [230,118], [GOLD,WHT], True, 4)
    if n == 'google':
        q = 'can i keep money sent by mistake'; c, d = card(940, 150, WHT, (190,200,220), 75); m = int(cl((t-33.25)/1.9)*len(q)); d.ellipse((50,50,96,96), outline=(90,100,120), width=9); d.line((92,92,112,112), fill=(90,100,120), width=10); txt(d, 130, 74, q[:m]+('|' if int(t*3)%2 or m < len(q) and m else ''), 48, BLK, an='lm')
        if t > 32.4: put(im, c, W/2, 330, pop(t-32.4))
        head(['3:00 AM'], u, im, 180 if t > 32.4 else 290, [110 if t > 32.4 else 190], [WHT])
    if n == 'save':
        nm = "DON'T ANSWER"; m = int(cl((t-39.3)/.75)*len(nm)); c, d = card(800, 300, CRM, GRN); d.ellipse((50,85,210,245), fill=(20,80,160)); d.text((130,168), '£', font=F(120), fill=WHT, anchor='mm'); txt(d, 250, 62, 'NEW CONTACT', 46, (110,110,118), an='lm'); d.text((255,172), nm[:m]+('|' if int(t*4)%2 and m < len(nm) else ''), font=F(74), fill=RED, anchor='lm'); d.text((255,258), 'DEFINITELY NOT DI BANK', font=F(34), fill=(130,130,138), anchor='lm') if m >= len(nm) else None
        put(im, c, W/2, 300, pop(u-.2))
    if n == 'court' and t > 46.0: head(['STILL','THEIRS'], t-46.0, im, 400, [200,200], [WHT,GOLD], True, 3, 'Theft Act 1968, section 5(4)')
    if n == 'cell':
        if 49.62 <= t < 50.34: head(['THEFT'], t-49.62, im, 330, [260], [RED], True, -4)
        if t >= 50.34: head(['UP TO','7 YEARS'], t-50.34, im, 360, [140,230], [WHT,RED], True, 0, 'Theft Act 1968, section 7')
    if n == 'wpc':
        c, d = card(620, 130, RED, WHT, 24); txt(d, 310, 64, 'REAL CASE', 100, WHT); put(im, c, W/2, 220, pop(u), -3)
        if t > 54.26: head(['£74 OVERPAID'], t-54.26, im, 375, [122], [GOLD], False, 0, "Attorney General's Reference (No 1 of 1983)")
    if n == 'gavel' and t > 59.84:
        c = Image.new('RGBA', (900,330)); d = ImageDraw.Draw(c); d.rounded_rectangle((12,12,888,318), 30, fill=(255,249,232,235), outline=RED, width=20); d.text((450,112), 'COULD BE', font=F(120), fill=RED, anchor='mm'); d.text((450,232), 'THEFT!', font=F(140), fill=RED, anchor='mm'); put(im, c, W/2, 340, slam(t-59.84), 7)
    if n == 'chill':
        head(['SO...'], u, im, 300, [170], [WHT]) if t < 64.1 else None
        for s, tt, x, bg in (('GUILTY',64.1,0,RED),('NOT GUILTY',65.1,0,GRN)):
            if t > tt: c, d = card(800, 170, bg, WHT, 85); txt(d, 400, 84, s, 128, WHT); i = bg == GRN; put(im, c, W/2, 210+i*265, pop(t-tt)*(1+.025*math.sin((t-tt)*7)))
        if t > 64.94: head(['OR'], t-64.94, im, 342, [76], [GOLD])
        if t > 65.7: head(['YUH DECIDE'], t-65.7, im, 1350, [140], [GOLD], False, 0, 'England & Wales. Not legal advice.')
HITS = [13.3,22.0,22.92,23.92,28.5,46.1,49.66,50.44,59.16,59.9]
def base(i):
    p = f'{FR}/{i:05d}.jpg'
    while not os.path.exists(p) and STILL and i > 0: i -= 1; p = f'{FR}/{i:05d}.jpg'
    return Image.open(p).convert('RGB')
def frame(i):
    t = i/FPS+1e-4; n = shot(t)[0]; i = min(i, round(SHOTS[-1][2]*FPS)-1)
    if n == 'REWIND':
        j = i-round(REW[0]*FPS); s = round(REW[1]*FPS)-1; im = base(s-j*REW[2]); im = im.resize((W,H), Image.LANCZOS); random.seed(j)
        for _ in range(9):
            y = random.randint(0,H-60); h = random.randint(12,60); dx = random.randint(-130,130); im.paste(ImageChops.offset(im.crop((0,y,W,y+h)), dx, 0), (0,y))
        r, g, b = im.split(); im = Image.merge('RGB', (ImageChops.offset(r,12,0),g,ImageChops.offset(b,-12,0))); d = ImageDraw.Draw(im, 'RGBA')
        for _ in range(5): y = (random.randint(0,H)); d.rectangle((0,y,W,y+6), fill=(255,255,255,120))
        for q in (0,1): x = 330+q*190; d.polygon([(x+190,800),(x+190,1060),(x,930)], fill=(255,255,255,235), outline=BLK)
        d.text((W/2,1180), 'REWIND', font=F(150), fill=WHT, anchor='mm', stroke_width=12, stroke_fill=BLK); return im
    im = base(i).resize((W,H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,45,2)); k = max([0]+[math.exp(-(t-h)*11) for h in HITS if t >= h])
    if k > .04: m = int(30*k); im = im.crop((m,int(m*16/9),W-m,H-int(m*16/9))).resize((W,H), Image.BICUBIC)
    im = post(im, t, n); cards(im, t, n); caption(im, t); return im
STILL = '--still' in sys.argv
def post(im, t, n): return im
def main():
    if STILL:
        o = sys.argv[-1]; os.makedirs(o, exist_ok=True)
        for t in sys.argv[sys.argv.index('--still')+1].split(','): i = int(float(t)*FPS); frame(i).save(f'{o}/{i:05d}.jpg', quality=92)
    else:
        N = int(DUR*FPS); p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf',os.environ.get('CRF','21'),'-pix_fmt','yuv420p',sys.argv[2]], stdin=subprocess.PIPE)
        with Pool(4) as P:
            for b in P.imap(lambda_ := frame, range(N), chunksize=4): p.stdin.write(b.tobytes())
        p.stdin.close(); p.wait()
if __name__ == '__main__': main()
