"""python sheet.py OUT.jpg COLS WIDTH files..."""
import sys; from PIL import Image, ImageDraw
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F=sys.argv[4:]; h=w*16//9; s=Image.new('RGB',(c*w,-(-len(F)//c)*h))
for i,f in enumerate(F): im=Image.open(f).convert('RGB').resize((w,h)); ImageDraw.Draw(im).text((4,4),f.split('/')[-1][:5],fill='red'); s.paste(im,(i%c*w,i//c*h))
s.save(o,quality=88)
