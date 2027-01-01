"""python compose.py FRAMES_DIR OUT.mp4 [--still t1,t2,.. OUTDIR]"""
import sys, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D+'/../nuh-yuh-money']
import importlib.util
sp = importlib.util.spec_from_file_location('base_compose', D+'/../nuh-yuh-money/compose.py'); C = importlib.util.module_from_spec(sp); sys.modules['base_compose'] = C; sp.loader.exec_module(C)
from base_compose import *
C.REW = (11.7, 3.84, 10); C.HITS = [1.58, 9.78, 10.4, 23.24, 27.0, 28.72, 32.48, 38.1, 43.36]
C.YS = {'wheel':None, 'end':None, 'law':1480, 'bush':1480, 'trap':1480, 'fine':1500, 'never':1480, 'argue':1540, 'guilty':1500, 'cost':1500, 'slow':1500, 'flick':1480, 'bat':1500, 'rass':1480, 'lorry':1500}
def post(im, t, n):
    if n == 'slow':
        k = max([math.exp(-(t-x)*11) if t > x else 0 for x in (18.86,19.14)]); return Image.blend(im, Image.new(im.mode, im.size, (255,252,225)), .8*k) if k > .02 else im
    if n == 'blue' and t > 22.94: k = .5+.5*math.sin((t-22.94)*22); return Image.blend(im, Image.new(im.mode, im.size, (30,90,255)), .26*k)
    return im
def panel(im, t, cy, w, h):  # solid board so the pub sign behind doesn't clash with the words
    c, d = card(w, h, (20,34,30), GOLD, 40); put(im, c, W/2, cy, pop(t))
def cards(im, t, n):
    u = t-shot(t)[1]
    if n == 'bush': head(['ARRESTED','FOR FLASHING YUH HEADLIGHTS?'], t+.3, im, 220, [176,66], [RED,WHT])
    if n == 'never':
        R = [(4.46,'SPEEDING','NO'),(5.54,'CRASHING','NO'),(6.7,'HELPING PEOPLE','YES')]; c, d = card(840, 330, CRM, GOLD)
        for i, (s, a, b) in enumerate(R):
            y = 66+i*100; txt(d, 50, y, a, 70, BLK, an='lm')
            if t > s: k = pop(t-s); d.text((800,y+10), b, font=F(max(8,int(82*k))), fill=GRN if b == 'YES' else RED, anchor='rm')
        put(im, c, W/2, 240, pop(u))
    if n == 'rass' and t > 9.74: head(['A CRIME?!'], t-9.74, im, 230, [190], [RED], True, -5)
    if n == 'wheel': head(['WHEEL','AND COME AGAIN!'], t-10.34, im, 1420, [230,118], [GOLD,WHT], True, 4)
    if n == 'trap' and t > 14.34: head(['SPEED TRAP'], t-14.34, im, 190, [170], [GOLD], True, -3)
    if n == 'flick' and t > 17.74: head(['FLASH! FLASH!'], t-17.74, im, 230, [140], [GOLD], True, -4)
    if n == 'slow':
        q = cl((t-19.85)/.45); v = int(round(47-17*q)); c, d = card(640, 250, CRM, GRN if q == 1 else RED); txt(d, 320, 62, 'DI NEXT CAR', 62, (110,110,118)); txt(d, 320, 164, f'{v} MPH', 128, GRN if q == 1 else RED); put(im, c, W/2, 250, pop(u)*(1+.05*math.sin(t*40)*(0 < q < 1)))
    if n == 'law':
        if 24.9 < t < 26.86: head(['WARNING DRIVERS','ABOUT A SPEED TRAP'], t-24.9, im, 200, [116,92], [WHT,GOLD])
        if t > 26.94: head(['OBSTRUCTING','DI POLICE?'], t-26.94, im, 230, [150,150], [RED,RED], True, -3, 'Police Act 1996, section 89')
    if n == 'fine' and t > 28.5: head(['UP TO','£1,000'], t-28.5, im, 230, [104,220], [WHT,RED], True)
    if n == 'guilty':
        if t < 32.4: head(['2011'], t-30.5, im, 220, [220], [GOLD], True) if t > 30.5 else None
        else: head(['GUILTY!'], t-32.42, im, 230, [240], [RED], True, -6)
    if n == 'cost':
        q = cl((t-33.3)/1.5); v = int(440*(1-(1-q)**2)); c, d = card(700, 270, CRM, RED); txt(d, 350, 62, 'FINE + COSTS', 62, (110,110,118)); txt(d, 350, 176, f'£{v}', 150, RED); put(im, c, W/2, 260, pop(u)*(1+.05*math.sin(t*40)*(0 < q < 1)))
    if n == 'lorry':
        if t < 38.04: head(['ONE LORRY DRIVER','SAME TING'], t-35.9, im, 190, [112,112], [WHT,GOLD]) if t > 35.9 else None
        else: head(['HIM WIN!'], t-38.04, im, 210, [220], [GOLD], True, -5)
    if n == 'prove' and t > 39.24: head(['PROOF DEM WAS SPEEDING?','ZERO.'], t-39.24, im, 220, [78,210], [WHT,RED], True)
    if n == 'argue':
        if t > 41.84: head(['DI DRIVER DEM: £0'], t-41.84, im, 190, [112], [WHT])
        if t > 43.3: head(['YUH: £1,000'], t-43.3, im, 340, [140], [RED], True)
    if n == 'end':
        panel(im, u, 342, 940, 560)
        if t < 44.76: head(['SO...'], u, im, 342, [200], [WHT])
        for s, tt, bg in (('GUILTY',44.76,RED),('NOT GUILTY',45.7,GRN)):
            if t > tt: c, d = card(800, 170, bg, WHT, 85); txt(d, 400, 84, s, 128, WHT); put(im, c, W/2, 210+(bg == GRN)*265, pop(t-tt)*(1+.025*math.sin((t-tt)*7)))
        if t > 45.52: head(['OR'], t-45.52, im, 342, [76], [GOLD])
        if t > 46.4: head(['YUH DECIDE'], t-46.4, im, 1420, [140], [GOLD], False, 0, 'England & Wales. Not legal advice.')
C.post, C.cards = post, cards
if __name__ == '__main__': C.main()
