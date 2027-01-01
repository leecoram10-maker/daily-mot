"""python compose.py FRAMES_DIR OUT.mp4 [--still t1,t2,.. OUTDIR]"""
import sys, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D+'/../nuh-yuh-money']
import importlib.util
sp = importlib.util.spec_from_file_location('base_compose', D+'/../nuh-yuh-money/compose.py'); C = importlib.util.module_from_spec(sp); sys.modules['base_compose'] = C; sp.loader.exec_module(C)
from base_compose import *
C.REW = (9.5, 4.0, 10); C.HITS = [.55, 1.02, 7.64, 8.3, 13.45, 18.06, 18.98, 24.46, 28.5, 31.05, 31.95, 33.88, 34.92, 37.36, 39.2, 40.86, 43.36]
C.YS = {'wheel':None, 'end':None, 'wave':1480, 'nick':1480, 'likkle':1500, 'rass':1500, 'rain':1480, 'mobay':1480, 'smile':1480, 'splosh':None, 'hit':None, 'granny':1500, 'drip':1500, 'dead':1480, 'law':1480, 'fine':1500, 'court':1500, 'mumma':1500, 'guilty':1500, 'harsh':1500}
def post(im, t, n):
    if n == 'dead' and t > 24.46: k = .5+.5*math.sin((t-24.46)*22); return Image.blend(im, Image.new(im.mode, im.size, (30,90,255)), .24*k)
    if n in ('wave','hit'):
        a = {'wave':.84,'hit':19.22}[n]
        if t > a: return Image.blend(im, Image.new(im.mode, im.size, (240,250,255)), cl((t-a)/.13)*.9)
    return im
def panel(im, t, cy, w, h):
    c, d = card(w, h, (20,34,30), GOLD, 40); put(im, c, W/2, cy, pop(t))
def cards(im, t, n):
    u = t-shot(t)[1]
    if n in ('wave','nick') and t < 2.06: head(['ARRESTED','FOR A PUDDLE?!'], t+.3, im, 230, [176,112], [RED,WHT])
    if n == 'nick' and t >= 2.06:
        c, d = card(840, 240, CRM, GOLD)
        for i, (s, a) in enumerate(((2.62,'CRASHING'),(3.7,'SPEEDING'))):
            y = 68+i*104; txt(d, 50, y, a, 76, BLK, an='lm')
            if t > s: d.text((800,y+10), 'NO', font=F(max(8,int(86*pop(t-s)))), fill=RED, anchor='rm')
        put(im, c, W/2, 220, pop(t-2.06))
    if n == 'likkle' and t > 4.75: head(['LIKKLE WATER'], t-4.75, im, 210, [140], [(120,220,255)], False, -3)
    if n == 'rass' and t > 7.6: head(['A CRIME?!'], t-7.6, im, 200, [180], [RED], True, -5)
    if n == 'wheel': head(['WHEEL','AND COME AGAIN!'], t-8.24, im, 1420, [230,118], [GOLD,WHT], True, 4)
    if n == 'mobay' and t > 14.15: head(['DEPTH: YES'], t-14.15, im, 210, [150], [GOLD], False, -3)
    if n == 'smile' and 15.55 < t:
        ev = t > 17.3; c, d = card(760, 250, CRM, RED if ev else GRN); txt(d, 380, 62, 'SLOW DOWN?' , 70, (110,110,118)); txt(d, 380, 166, 'NAH.' if ev else 'HMM...', 130, RED if ev else GRN); put(im, c, W/2, 235, pop(t-(17.3 if ev else 15.55)))
    if n in ('splosh','hit'): head(['SPLASH!'], t-18.1, im, 1480, [250], [(120,225,255)], True, -6) if t > 18.1 else None
    if n == 'granny' and t > 19.5: head(['GRANNY: 1ST PLACE'], t-19.5, im, 200, [108], [GOLD], True, -3)
    if n == 'law':
        if 27.0 < t < 28.44: head(['SPLASHING PEOPLE','WITH YUH CAR'], t-27.0, im, 190, [112,112], [WHT,(120,220,255)])
        if t > 28.44: head(['CAN BE','CARELESS DRIVING'], t-28.44, im, 205, [92,108], [WHT,RED], True, 0, 'Road Traffic Act 1988, section 3')
    if n == 'fine':
        if t < 31.0: head(['USUALLY...'], u, im, 200, [130], [WHT])
        else: head(['£100']+(['+ 3 POINTS'] if t > 31.9 else []), t-(31.9 if t > 31.9 else 31.0), im, 210, [170,130][:2 if t > 31.9 else 1], [RED,GOLD][:2 if t > 31.9 else 1], True)
    if n == 'court':
        L_ = ['£100','£1,000','£5,000','£50,000']; nl = t > 34.86; i = min(3, int(max(0,t-33.85)/.25)); c, d = card(760, 270, CRM, RED); txt(d, 380, 62, 'MAXIMUM FINE', 66, (110,110,118)); txt(d, 380, 178, 'NO LIMIT' if nl else L_[i] if t > 33.85 else '...', 150, RED); put(im, c, W/2, 250, pop(t-34.86) if nl else pop(u)*(1+.05*math.sin(t*40)*(t > 33.85)))
    if n == 'mumma' and t > 35.8: head(['REAL CASE','2014'], t-35.8, im, 215, [100,170], [WHT,GOLD], True, -3)
    if n == 'guilty':
        c, d = card(760, 300, CRM, RED)
        if t > 39.15: d.text((390,94), '£500 FINE', font=F(max(8,int(124*pop(t-39.15)))), fill=RED, anchor='mm')
        if t > 40.8: d.text((390,226), '6 POINTS', font=F(max(8,int(124*pop(t-40.8)))), fill=BLK, anchor='mm')
        put(im, c, W/2, 255, pop(u))
    if n == 'harsh' and t > 42.7: head(['TOO HARSH?'], t-42.7, im, 205, [160], [GOLD], True, -4)
    if n == 'end':
        panel(im, u, 342, 940, 560)
        if t < 44.84: head(['SO...'], u, im, 342, [200], [WHT])
        for s, tt, bg in (('GUILTY',44.84,RED),('NOT GUILTY',45.74,GRN)):
            if t > tt: c, d = card(800, 170, bg, WHT, 85); txt(d, 400, 84, s, 128, WHT); put(im, c, W/2, 210+(bg == GRN)*265, pop(t-tt)*(1+.025*math.sin((t-tt)*7)))
        if t > 45.56: head(['OR'], t-45.56, im, 342, [76], [GOLD])
        if t > 46.45: head(['YUH DECIDE'], t-46.45, im, 1500, [140], [GOLD], False, 0, 'England & Wales. Not legal advice.')
C.post, C.cards = post, cards
if __name__ == '__main__': C.main()
