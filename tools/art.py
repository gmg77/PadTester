"""Menu pictures for Pad Tester: logo.png (400 x 300) and boxFront.png (480 x 360), the sizes the manager's homebrew list uses.
Usage: python art.py <output folder> [screenshot.png]. The pad is the game's own drawing (draw.py) with some buttons held."""
import sys,os
import numpy as np
from PIL import Image,ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import draw as D
OUT=sys.argv[1];SHOT=sys.argv[2] if len(sys.argv)>2 else os.path.join(HERE,'..','screenshot.png')
INK=(8,8,24)
rgb=lambda p:[tuple(v*36 for v in c) for c in p]
GREEN=rgb(D.LIT1)[::-1];AMBER=rgb(D.LIT2)[::-1]          # brightest first

# ---- letters: 6 x 7, drawn three times larger, lit from the top
F={'P':('#####.','##..##','##..##','#####.','##....','##....','##....'),'A':('.####.','##..##','##..##','######','##..##','##..##','##..##'),
   'D':('#####.','##..##','##..##','##..##','##..##','##..##','#####.'),'T':('######','..##..','..##..','..##..','..##..','..##..','..##..'),
   'E':('######','##....','##....','#####.','##....','##....','######'),'S':('.#####','##....','##....','.####.','....##','....##','#####.'),
   'R':('#####.','##..##','##..##','#####.','##.##.','##..##','##..##')}
K=3
def word(t,ramp):
    """One word as a picture: each letter has a bright top, a middle and a dark foot."""
    w=len(t)*7*K-K;im=np.zeros((7*K,w,4),np.uint8)
    for n,ch in enumerate(t):
        for j,row in enumerate(F[ch]):
            for i,v in enumerate(row):
                if v=='#':
                    for y in range(K):
                        yy=j*K+y;c=ramp[0] if yy<6 else ramp[1] if yy<15 else ramp[2]
                        im[yy,(n*7+i)*K:(n*7+i+1)*K]=c+(255,)
    return Image.fromarray(im,'RGBA')
def rim(im,r,col=INK):
    """A rim of one colour round a picture, so it reads on any background."""
    big=Image.new('RGBA',(im.width+2*r,im.height+2*r),(0,0,0,0));big.alpha_composite(im,(r,r))
    a=big.getchannel('A').filter(ImageFilter.MaxFilter(2*r+1));o=Image.new('RGBA',big.size,col+(0,));o.putalpha(a);o.alpha_composite(big);return o
def shadow(im,d,col=INK):
    o=Image.new('RGBA',(im.width+d,im.height+d),(0,0,0,0));s=Image.new('RGBA',im.size,col+(0,));s.putalpha(im.getchannel('A'));o.alpha_composite(s,(d,d));o.alpha_composite(im);return o
def title():
    a=rim(shadow(word('PAD',GREEN),2),2);b=rim(shadow(word('TESTER',AMBER),2),2)
    o=Image.new('RGBA',(a.width+b.width+5,a.height),(0,0,0,0));o.alpha_composite(a);o.alpha_composite(b,(a.width+5,0));return o
def pad(lit,pal):
    ix=D.draw(lit);show=np.array(rgb(pal),np.uint8)[ix];a=np.where(ix>0,255,0).astype(np.uint8)
    return Image.fromarray(np.dstack([show,a]),'RGBA')
def fit(im,w,h): # pixel art: blow up with hard edges first, then scale down smoothly
    k=min(w/im.width,h/im.height);big=im.resize((im.width*4,im.height*4),Image.NEAREST)
    return big.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS)

T=title()
# ---- logo: the pad with a few buttons held, a pale rim so its black shell shows on a dark menu, and the name under it
p=rim(rim(pad(('UP','UR','RIGHT','A','B','Y','START'),D.PALS[0]),1,(150,168,200)),1)
native=Image.new('RGBA',(max(p.width,T.width),p.height+5+T.height),(0,0,0,0))
native.alpha_composite(p,((native.width-p.width)//2,0));native.alpha_composite(T,((native.width-T.width)//2,p.height+5))
logo=Image.new('RGBA',(400,300),(0,0,0,0));l=fit(native,372,272);logo.alpha_composite(l,((400-l.width)//2,(300-l.height)//2))
# ---- box: the game's screen in a dark frame, with the name across the foot
box=Image.new('RGBA',(480,360),(0,0,0,0));sh=Image.open(SHOT).convert('RGBA').resize((424,318),Image.LANCZOS)
fr=Image.new('RGBA',(430,324),INK+(255,));fr.alpha_composite(sh,(3,3));box.alpha_composite(fr,(25,0))
t=rim(fit(T,414,80),3);box.alpha_composite(t,((480-t.width)//2,360-t.height))
os.makedirs(OUT,exist_ok=True);native.save(os.path.join(OUT,'logo-native.png'));logo.save(os.path.join(OUT,'logo.png'));box.save(os.path.join(OUT,'boxFront.png'))
print('logo',native.size,'->',l.size,'| name on the box',t.size)
