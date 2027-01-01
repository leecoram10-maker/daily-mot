"""Composite the transparent render into a circle on a solid background. Usage: make_pfp.py RENDER.png OUT.png"""
import sys
from PIL import Image, ImageDraw
a = Image.open(sys.argv[1]).convert('RGBA'); n = a.size[0]
disc = Image.new('RGBA', (n,n), (255,196,0,255)); disc.alpha_composite(a)
m = Image.new('L', (n*4,n*4), 0); ImageDraw.Draw(m).ellipse((8,8,n*4-9,n*4-9), fill=255)
out = Image.new('RGB', (n,n), (0,90,45)); out.paste(disc.convert('RGB'), (0,0), m.resize((n,n), Image.LANCZOS)); out.save(sys.argv[2])
