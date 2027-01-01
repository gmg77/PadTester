"""Draws the six-button pad and its lit buttons, and writes them as Mega Drive tiles: src/gfx.c and src/gfx.h.
Usage: python draw.py [preview.png]. The drawing is code: change the shapes below and run it again."""
import sys,os
import numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));SRC=os.path.join(HERE,'..','src')
W,H,Z=208,88,4                      # the pad picture in pixels, and how many times finer it is drawn before shrinking
Y,X=np.mgrid[0:H*Z,0:W*Z];X=(X+.5)/Z;Y=(Y+.5)/Z

# ---------------------------------------------------------------- palette (Mega Drive levels 0..7 per channel)
GREY=[(0,0,0),(1,1,1),(2,2,2),(3,3,3),(4,4,4),(5,5,5),(6,6,6),(7,7,7)]       # numbers 1..8
LIT1=[(0,2,1),(0,4,1),(1,6,2),(5,7,4)]                                       # numbers 9..12: player 1 glows green
LIT2=[(3,1,0),(5,3,0),(7,5,0),(7,7,3)]                                       # player 2 glows amber
def pal(lit,text):return [(0,0,1)]+GREY+lit+[(0,0,0),(0,0,0),text]
PALS=[pal(LIT1,(7,7,7)),pal(LIT2,(7,6,1)),[(0,0,1),(0,0,2),(0,1,3)]+[(0,0,0)]*12+[(2,7,2)],[(0,0,1)]*15+[(3,3,4)]]
md=lambda c:c[2]<<9|c[1]<<5|c[0]<<1
RGB=np.array([[v*36 for v in c] for c in PALS[0]],float)

# ---------------------------------------------------------------- shapes
def ell(x,y,rx,ry):return ((X-x)/rx)**2+((Y-y)/ry)**2<=1
def box(x0,y0,x1,y1):return (X>=x0)&(X<x1)&(Y>=y0)&(Y<y1)
def pill(x,y,w,h):r=h/2;return (np.hypot(np.clip(np.abs(X-x)-(w/2-r),0,None),Y-y)<=r)
def shift(m,dx,dy):
    dx=int(round(dx*Z));dy=int(round(dy*Z));o=np.zeros_like(m);h,w=m.shape
    o[max(0,dy):h+min(0,dy),max(0,dx):w+min(0,dx)]=m[max(0,-dy):h+min(0,-dy),max(0,-dx):w+min(0,-dx)];return o
def tri(x,y,r,a): # a small arrow head at x,y pointing along angle a (degrees, 0 = right, 90 = down)
    a=np.radians(a);u=(X-x)*np.cos(a)+(Y-y)*np.sin(a);v=-(X-x)*np.sin(a)+(Y-y)*np.cos(a);return (u>=-r)&(u<=r)&(np.abs(v)<=(r-u)*.62)
class Art:
    def __init__(s):s.c=np.zeros((H*Z,W*Z,3));s.a=np.zeros((H*Z,W*Z),bool);s.px=[]
    def fill(s,m,c):s.c[m]=c;s.a|=m
    def solid(s,m,c,up=40,dn=28,k=1.2,dent=False):
        """A raised shape lit from the top left (dent=True: a hollow, lit the other way)."""
        c=np.array(c,float);hi=m&~shift(m,k,k);lo=m&~shift(m,-k,-k)
        if dent:hi,lo=lo,hi
        s.fill(m,c);s.c[lo&~hi]=np.clip(c-dn,0,255);s.c[hi&~lo]=np.clip(c+up,0,255)
    def text(s,t,x,y,c,font):s.px.append((t,x,y,c,font))
    def image(s):
        c=s.c.reshape(H,Z,W,Z,3).mean((1,3));a=s.a.reshape(H,Z,W,Z).mean((1,3))>=.5
        for t,x,y,col,font in s.px:                      # letters are set pixel by pixel after shrinking, so they stay sharp
            for ch in t:
                g=font[ch]
                for j,row in enumerate(g):
                    for i,v in enumerate(row):
                        if v=='#':c[y+j,x+i]=col
                x+=len(g[0])+1
        d=((c[:,:,None,:]-RGB[None,None,1:13,:])**2*np.array([3,4,2])).sum(3);ix=d.argmin(2)+1;ix[~a]=0;return ix
F5={'A':('.###.','#...#','#...#','#####','#...#','#...#','#...#'),'B':('####.','#...#','#...#','####.','#...#','#...#','####.'),'C':('.####','#....','#....','#....','#....','#....','.####'),
    'X':('#...#','#...#','.#.#.','..#..','.#.#.','#...#','#...#'),'Y':('#...#','#...#','.#.#.','..#..','..#..','..#..','..#..'),'Z':('#####','....#','...#.','..#..','.#...','#....','#####')}
F3={'S':('###','#..','###','..#','###'),'T':('###','.#.','.#.','.#.','.#.'),'A':('###','#.#','###','#.#','#.#'),'R':('##.','#.#','##.','#.#','#.#'),
    'M':('#.#','###','###','#.#','#.#'),'O':('###','#.#','#.#','#.#','###'),'D':('##.','#.#','#.#','#.#','##.'),'E':('###','#..','##.','#..','###')}

# The SRA badge: heavy letters leaning to the right, kept as one wide letter so the lean can run from one into the next.
F6={'P':('#####.','##..##','##..##','#####.','##....','##....','##....'),'1':('..##..','.###..','####..','..##..','..##..','..##..','######'),'2':('.####.','##..##','....##','...##.','..##..','.##...','######'),
    'S':('.#####','##....','##....','.####.','....##','....##','#####.'),'R':('#####.','##..##','##..##','#####.','####..','##.##.','##..##'),'A':('..##..','.####.','##..##','##..##','######','##..##','##..##')}
def lean(t):return tuple('.'*o+'.'.join(F6[c][j] for c in t)+'.'*(2-o) for j,o in enumerate((2,2,1,1,1,0,0)))
FB={'*':lean('SRA'),'1':lean('P1'),'2':lean('P2')}
BADGE=(99,28,30,12)                                        # middle, width and height of the room kept for the SRA letters, above Start

# ---------------------------------------------------------------- where everything sits (pixels in the 208 x 88 picture)
DX,DY=50,46                                                # middle of the direction pad
BTN={'A':(133,62,10),'B':(154,54,10),'C':(175,47,10),'X':(126,40,7),'Y':(145,32,7),'Z':(164,26,7)}
START=(99,48,20,9);MODE=(183,13,20,8)
# The lit pieces, in the order the game uses: name, left, top, width and height in tiles.
PARTS=[('UP',DX-8,DY-23,2,2),('DOWN',DX-8,DY+7,2,2),('LEFT',DX-23,DY-8,2,2),('RIGHT',DX+7,DY-8,2,2),
       ('UL',DX-15,DY-15,1,1),('UR',DX+7,DY-15,1,1),('DL',DX-15,DY+7,1,1),('DR',DX+7,DY+7,1,1),
       ('START',START[0]-12,START[1]-8,3,2),('A',133-12,62-12,3,3),('B',154-12,54-12,3,3),('C',175-12,47-12,3,3),
       ('X',126-8,40-8,2,2),('Y',145-8,32-8,2,2),('Z',164-8,26-8,2,2),('MODE',MODE[0]-12,MODE[1]-4,3,1)]
G=lambda v:(v,v,v+4)
def glow(i):return RGB[9+i]
def draw(lit=(),player=1):
    a=Art()
    # cable
    cab=box(98,0,110,10);a.solid(cab,G(34),30,20)
    for y in(2,5):a.fill(box(98,y,110,y+1),G(8))
    # mode button: a tab on the right shoulder, drawn first so the shell overlaps its foot
    m=pill(*MODE);on='MODE' in lit;a.fill(pill(MODE[0],MODE[1],MODE[2]+2.4,MODE[3]+2.4),G(0));a.solid(m,glow(2) if on else G(160),50,50,1)
    # shell: two round grips joined by an arched bridge, with a bite out of the bottom
    body=(ell(50,46,44,38)|ell(154,45,48,40)|(ell(104,60,86,54)&box(46,0,160,70)))&~ell(102,97,42,31)
    a.fill(body,G(0));inner=body&shift(body,1,1)&shift(body,-1,-1)&shift(body,1,-1)&shift(body,-1,1);a.solid(inner,G(46),52,26,2.2)
    a.c[inner&shift(inner,2.2,2.2)&shift(inner,-2.2,-2.2)&(Y<DY-4)&~ell(104,70,96,56)]=G(58)   # a soft sheen along the top
    seam=ell(104,58,60,50)&~ell(104,59.2,60,50)&box(72,0,136,16)&inner;a.c[seam]=G(18)
    # left: a hollow dish with the direction disc in it
    a.solid(ell(DX,DY,31,29),G(30),34,24,1.4,dent=True);a.fill(ell(DX,DY,25,24),G(0));a.solid(ell(DX,DY,24,23),G(70),40,30,1.3)
    cross=(box(DX-7,DY-22,DX+7,DY+22)|box(DX-22,DY-7,DX+22,DY+7))&ell(DX,DY,22.5,21.5)
    a.fill((shift(cross,0,1)|shift(cross,1,0)|shift(cross,-1,0)|shift(cross,0,-1))&ell(DX,DY,24,23),G(22));a.solid(cross,G(104),50,34,1.2)
    arm={'UP':cross&(Y<DY-7.5),'DOWN':cross&(Y>DY+7.5),'LEFT':cross&(X<DX-7.5),'RIGHT':cross&(X>DX+7.5)}
    for n,(ux,uy,ang) in {'UP':(0,-1,270),'DOWN':(0,1,90),'LEFT':(-1,0,180),'RIGHT':(1,0,0)}.items():
        on=n in lit
        if on:a.solid(arm[n],glow(2),70,60,1.2)
        a.fill(tri(DX+ux*15.5,DY+uy*15.5,3.4,ang),glow(0) if on else G(40))
    a.solid(ell(DX,DY,4.5,4.5),G(84),30,40,1,dent=True)
    for n,(ux,uy,ang) in {'UL':(-1,-1,225),'UR':(1,-1,315),'DL':(-1,1,135),'DR':(1,1,45)}.items():
        on=n in lit;t=tri(DX+ux*12.6,DY+uy*12.6,3.2,ang)
        if on:px,py=[(q[1],q[2]) for q in PARTS if q[0]==n][0];a.fill(tri(DX+ux*12.4,DY+uy*12.4,4.6,ang)&ell(DX,DY,23,22)&~cross&box(px,py,px+8,py+8),glow(0))
        a.fill(t,glow(3) if on else G(34))
    # middle: SRA in silver letters printed straight on the shell: no plate or frame, so it cannot be taken for a button
    bx,by,bw,bh=BADGE;a.text('*',bx-11,by-3,G(214),FB)
    a.text(str(player),bx-7,by-16,glow(2),FB)                # P1 or P2 above the badge, in the player's own glow colour
    # middle: start
    s=pill(*START);on='START' in lit;a.fill(pill(START[0],START[1],START[2]+2.6,START[3]+2.6),G(8));a.solid(s,glow(2) if on else G(150),60,50,1.2)
    a.text('START',START[0]-9,START[1]+7,G(214),F3)
    # right: a glossy plate with the six buttons
    a.solid(ell(156,44,40,35),G(22),30,22,1.4,dent=True)
    for n,(x,y,r) in BTN.items():
        on=n in lit;big=r>8;a.fill(ell(x,y,r+1.4,r+1.4),G(0))
        if on:a.solid(ell(x,y,r,r),glow(1),0,70,1.6);a.solid(ell(x,y,r-2,r-2),glow(2),80,40,1.4);a.text(n,x-2,y-3,glow(0)*.4,F5)
        elif big:a.solid(ell(x,y,r,r),G(40),70,30,1.6);a.solid(ell(x,y,r-2.5,r-2.5),G(26),10,30,1.3,dent=True);a.text(n,x-2,y-3,G(150),F5)
        else:a.solid(ell(x,y,r,r),G(128),70,56,1.4);a.text(n,x-2,y-3,G(40),F5)
    a.text('MODE',MODE[0]-7,MODE[1]-2,glow(0)*.4 if 'MODE' in lit else G(10),F3)
    return a.image()

# ---------------------------------------------------------------- tiles
def tile(t):return [int(''.join('%x'%v for v in r),16) for r in t]
def main():
    base=draw();base2=draw(player=2);assert base.shape==(H,W)
    tiles=[[0]*8];seen={tuple(tiles[0]):0};tmaps=[]       # one set of tiles, and a map per player: only the P1 / P2 label differs
    for b in(base,base2):
        tmap=[];tmaps.append(tmap)
        for ty in range(H//8):
            for tx in range(W//8):
                t=tuple(tile(b[ty*8:ty*8+8,tx*8:tx*8+8]))
                if t not in seen:seen[t]=len(tiles);tiles.append(list(t))
                tmap.append(seen[t])
    parts=[];st=[];allon=base.copy();allon2=base2.copy()
    for n,x,y,w,h in PARTS:
        on=draw((n,));d=on!=base;cut=np.where(d,on,0)[y:y+h*8,x:x+w*8];allon[d]=on[d];allon2[d]=on[d]
        assert (base2[d]==base[d]).all(),(n,'a lit piece touches the player label')
        out=d.copy();out[y:y+h*8,x:x+w*8]=False;assert not out.any(),(n,'lights pixels outside its piece',np.argwhere(out)[:4])
        assert d.any(),n
        parts.append((n,x,y,w,h,len(st)))
        for cx in range(w):                             # sprite tiles run down each column
            for cy in range(h):st.append(tile(cut[cy*8:cy*8+8,cx*8:cx*8+8]))
    gt=lambda f:tile(np.array([[2 if f(x,y) else 1 for x in range(8)] for y in range(8)]));grid=[gt(lambda x,y:0),gt(lambda x,y:x==0 or y==0),gt(lambda x,y:y==0),gt(lambda x,y:x==0)] # a 16-pixel grid: plain, corner, top line, left line
    hx=lambda L:','.join('0x%08X'%v for t in L for v in t)
    with open(os.path.join(SRC,'gfx.h'),'w') as f:
        f.write('// Made by tools/draw.py. Do not edit by hand.\n#include <genesis.h>\n#define PAD_W %d\n#define PAD_H %d\n#define N_PADT %d\n#define N_LITT %d\n#define N_PARTS %d\n'%(W//8,H//8,len(tiles),len(st),len(PARTS)))
        f.write('enum{'+','.join('P_'+p[0] for p in PARTS)+'};\ntypedef struct{s16 x,y;u8 size;u8 tile;}Part;\n')
        f.write('extern const u16 PALS[4][16];\nextern const u32 PADT[N_PADT*8],LITT[N_LITT*8],GRIDT[32];\nextern const u16 PADMAP[2][PAD_W*PAD_H];\nextern const Part PARTS[N_PARTS];\n')
    with open(os.path.join(SRC,'gfx.c'),'w') as f:
        f.write('// Made by tools/draw.py. Do not edit by hand.\n#include "gfx.h"\n')
        f.write('const u16 PALS[4][16]={'+','.join('{'+','.join('0x%04X'%md(c) for c in p)+'}' for p in PALS)+'};\n')
        f.write('const u32 PADT[N_PADT*8]={'+hx(tiles)+'};\nconst u32 LITT[N_LITT*8]={'+hx(st)+'};\nconst u32 GRIDT[32]={'+hx(grid)+'};\n')
        f.write('const u16 PADMAP[2][PAD_W*PAD_H]={'+','.join('{'+','.join(map(str,m))+'}' for m in tmaps)+'};\n')
        f.write('const Part PARTS[N_PARTS]={'+','.join('{%d,%d,SPRITE_SIZE(%d,%d),%d}'%(x,y,w,h,o) for n,x,y,w,h,o in parts)+'};\n')
    print(len(tiles),'pad tiles,',len(st),'lit tiles')
    if len(sys.argv)>1:
        show=np.array([[v*36 for v in c] for c in PALS[0]],np.uint8);show2=np.array([[v*36 for v in c] for c in PALS[1]],np.uint8)
        o=np.concatenate([show[base],show[allon],show2[allon2]],0);Image.fromarray(o).resize((W*4,H*12),0).save(sys.argv[1])
if __name__=='__main__':main()
