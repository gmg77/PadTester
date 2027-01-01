// Pad Tester for the Mega Drive. Built with SGDK.
// Shows a picture of a six-button pad for each player; every button and all eight directions light up while held.
#include <genesis.h>
#include "gfx.h"

#define PADT0 TILE_USER_INDEX          // where the pad picture's tiles go
#define LITT0 (PADT0+N_PADT)           // the lit pieces
#define GRID0 (LITT0+N_LITT)           // the background grid
#define PADX 1                         // the pad picture's left edge, in tiles
#define PANX 28                        // the text beside it
#define HINTY 26
static const u8 PADY[2]={3,14};        // each player's top row, in tiles

// One bit per button, in the order of the pieces in gfx.h (after the four diagonals).
enum{UP=1,DOWN=2,LEFT=4,RIGHT=8,START=16,BA=32,BB=64,BC=128,BX=256,BY=512,BZ=1024,MODE=2048};
enum{NONE,PAD3,PAD6,OTHER};
typedef struct{u16 held,seen;u8 raw[4];u8 type,wait,gone;u16 hold;}Pad;   // raw sits on an even address: it is compared as one long
Pad pad[2];
static u16 shownHeld[2],shownSeen[2];static u8 shownRaw[2][4],shownType[2],beep;

// ------------------------------------------------------------------ reading a pad
// The pad answers differently each time the TH line (bit 6) changes. A six-button pad counts the changes
// and gives X, Y, Z and Mode on the seventh; it forgets the count about 1.5 ms after the last change.
#define SETTLE() __asm__ volatile("nop\n\tnop\n\tnop\n\tnop")
static void readPad(u16 port)
{
  Pad *p=&pad[port];vu8 *d=(vu8*)(0xA10003+port*2);u8 r1,r2,r6,r7,r8;u16 h;
  *d=0x40;SETTLE();r1=*d;              // 1  TH high: - 1 C B Right Left Down Up   (0 = pressed)
  *d=0x00;SETTLE();r2=*d;              // 2  TH low:  - 0 Start A 0 0 Down Up
  *d=0x40;SETTLE();                    // 3
  *d=0x00;SETTLE();                    // 4
  *d=0x40;SETTLE();                    // 5
  *d=0x00;SETTLE();r6=*d;              // 6  TH low:  - 0 Start A 0 0 0 0          (only a six-button pad)
  *d=0x40;SETTLE();r7=*d;              // 7  TH high: - 1 C B Mode X Y Z
  *d=0x00;SETTLE();r8=*d;              // 8  TH low:  - 0 Start A 1 1 1 1
  *d=0x40;
  p->raw[0]=r1&0x7F;p->raw[1]=r2&0x7F;p->raw[2]=r6&0x7F;p->raw[3]=r7&0x7F;
  h=(~r1&0x0F)|((~r1&0x10)?BB:0)|((~r1&0x20)?BC:0);   // the low four bits are already Up, Down, Left, Right
  if(!(r2&0x0C)){                      // a Mega Drive pad pulls Left and Right low while TH is low
    h|=((~r2&0x10)?BA:0)|((~r2&0x20)?START:0);
    if(!(r6&0x0F)&&(r8&0x0F)==0x0F){p->type=PAD6;h|=((~r7&1)?BZ:0)|((~r7&2)?BY:0)|((~r7&4)?BX:0)|((~r7&8)?MODE:0);}
    else p->type=PAD3;
    p->gone=0;
  }else if(h){p->type=OTHER;p->gone=0;}  // something else that pulls lines low, such as a two-button pad
  else if(p->type!=NONE&&++p->gone>(p->type==OTHER?180:2))p->type=NONE; // nothing answers: no pad (a two-button pad at rest looks the same)
  if(p->type==NONE)h=0;
  if(p->wait){if(!h)p->wait=0;}        // after clearing the list: nothing counts until every button is let go
  else p->seen|=h;
  if(h&~p->held)beep=4+port;
  p->held=h;
}
static void readPads(void)
{
  bool had=Z80_getAndRequestBus(TRUE);SYS_disableInts();
  readPad(0);readPad(1);
  SYS_enableInts();if(!had)Z80_releaseBus();
}

// ------------------------------------------------------------------ drawing
static u16 wanted(u8 type){return type==PAD6?0xFFF:type==PAD3?0x0FF:type==OTHER?0x0CF:0;}   // the buttons this kind of pad has
static u8 count(u16 v){u8 n=0;for(;v;v&=v-1)n++;return n;}
static void say(u16 pal,const char *s,u16 x,u16 y){VDP_setTextPalette(pal);VDP_drawText(s,x,y);}
static const char HEX[]="0123456789ABCDEF";
static const struct{u16 bit;char name[3];u8 x,y;}LIST[12]={
  {UP,"UP",0,3},{DOWN,"DN",3,3},{LEFT,"LT",6,3},{RIGHT,"RT",9,3},
  {BA,"A",0,4},{BB,"B",3,4},{BC,"C",6,4},{START,"ST",9,4},
  {BX,"X",0,5},{BY,"Y",3,5},{BZ,"Z",6,5},{MODE,"MD",9,5}};
static void panel(u16 n,bool all)
{
  Pad *p=&pad[n];u16 y=PADY[n]+1,i,ch=(p->held^shownHeld[n])|(p->seen^shownSeen[n]);char t[12];
  if(all||p->type!=shownType[n]){
    static const char *const T[4]={"NO PAD     ","3 BUTTONS  ","6 BUTTONS  ","OTHER PAD  "};
    say(p->type==NONE?PAL3:PAL0,T[p->type],PANX,y+1);ch=0xFFF;all=TRUE;
  }
  for(i=0;i<12;i++)if(all||(ch&LIST[i].bit)){       // white while held, green once it has been seen, dim before
    u16 b=LIST[i].bit;say(!(wanted(p->type)&b)?PAL3:(p->held&b)?PAL0:(p->seen&b)?PAL2:PAL3,LIST[i].name,PANX+LIST[i].x,y+LIST[i].y);
  }
  if(all||p->seen!=shownSeen[n]){
    u16 w=wanted(p->type);u8 a=count(p->seen&w),b=count(w);
    if(!w)say(PAL3,"           ",PANX,y+7);
    else if(a==b)say(PAL2,"ALL WORK!  ",PANX,y+7);
    else{strcpy(t,"SEEN  0/ 0 ");t[5]=a>9?'1':' ';t[6]='0'+a%10;t[8]=b>9?'1':'0'+b;t[9]=b>9?'0'+b%10:' ';say(PAL0,t,PANX,y+7);}
  }
  if(all||*(u32*)p->raw!=*(u32*)shownRaw[n]){
    for(i=0;i<4;i++){t[i*3]=HEX[p->raw[i]>>4];t[i*3+1]=HEX[p->raw[i]&15];t[i*3+2]=' ';}
    t[11]=0;say(PAL3,t,PANX,y+9);*(u32*)shownRaw[n]=*(u32*)p->raw;
  }
  shownHeld[n]=p->held;shownSeen[n]=p->seen;shownType[n]=p->type;
}
static void lights(void)
{
  u16 n,i,s=0;
  for(n=0;n<2;n++){
    u16 h=pad[n].held,lit=(h&15)|((h>>4)<<8);
    if((h&(UP|LEFT))==(UP|LEFT))lit|=1<<P_UL;       // a diagonal lights both arms and the arrow between them
    if((h&(UP|RIGHT))==(UP|RIGHT))lit|=1<<P_UR;
    if((h&(DOWN|LEFT))==(DOWN|LEFT))lit|=1<<P_DL;
    if((h&(DOWN|RIGHT))==(DOWN|RIGHT))lit|=1<<P_DR;
    for(i=0;i<N_PARTS;i++,s++){
      const Part *q=&PARTS[i];
      VDP_setSpriteFull(s,PADX*8+q->x,(lit>>i)&1?PADY[n]*8+q->y:-64,q->size,TILE_ATTR_FULL(n?PAL1:PAL0,1,0,0,LITT0+q->tile),s==N_PARTS*2-1?0:s+1);
    }
  }
  VDP_updateSprites(N_PARTS*2,DMA_QUEUE);
}
static void screen(void)
{
  u16 x,y,n;
  for(n=0;n<4;n++)PAL_setColors(n*16,PALS[n],16,CPU);
  VDP_setBackgroundColor(0);
  VDP_loadTileData(PADT,PADT0,N_PADT,DMA);VDP_loadTileData(LITT,LITT0,N_LITT,DMA);VDP_loadTileData(GRIDT,GRID0,4,DMA);
  for(y=0;y<28;y++)for(x=0;x<40;x++)VDP_setTileMapXY(BG_B,TILE_ATTR_FULL(PAL2,0,0,0,GRID0+((x&1)?((y&1)?0:2):((y&1)?3:1))),x,y);
  for(n=0;n<2;n++){
    for(y=0;y<PAD_H;y++)for(x=0;x<PAD_W;x++){u16 t=PADMAP[n][y*PAD_W+x];if(t)VDP_setTileMapXY(BG_A,TILE_ATTR_FULL(n?PAL1:PAL0,0,0,0,PADT0+t),PADX+x,PADY[n]+y);}
    say(n?PAL1:PAL2,n?"PLAYER 2":"PLAYER 1",PANX,PADY[n]+1);panel(n,TRUE);
  }
  say(PAL1,"SIX BUTTON PAD TESTER",9,1);
  say(PAL3,"HOLD START+A+B+C TO CLEAR THE LIST",3,HINTY);
}

int main(bool hard)
{
  u16 n;(void)hard;
  JOY_setSupport(PORT_1,JOY_SUPPORT_OFF);JOY_setSupport(PORT_2,JOY_SUPPORT_OFF);   // this program reads the pads itself
  {bool had=Z80_getAndRequestBus(TRUE);*(vu8*)0xA10009=0x40;*(vu8*)0xA1000B=0x40;*(vu8*)0xA10003=0x40;*(vu8*)0xA10005=0x40;if(!had)Z80_releaseBus();}
  memset(pad,0,sizeof(pad));PSG_reset();
  screen();
  while(TRUE){
    SYS_doVBlankProcess();
    readPads();
    for(n=0;n<2;n++){
      Pad *p=&pad[n];
      if((p->held&(START|BA|BB|BC))==(START|BA|BB|BC)){if(++p->hold==60){p->seen=0;p->wait=1;}}else p->hold=0;
      panel(n,FALSE);
    }
    lights();
    if(beep>=4){PSG_setFrequency(0,beep==4?988:740);PSG_setEnvelope(0,5);beep=3;}   // a short blip for each new press: higher for player 1
    else if(beep&&!--beep)PSG_setEnvelope(0,PSG_ENVELOPE_MIN);
  }
  return 0;
}
