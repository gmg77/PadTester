// Made by tools/draw.py. Do not edit by hand.
#include <genesis.h>
#define PAD_W 26
#define PAD_H 11
#define N_PADT 219
#define N_LITT 68
#define N_PARTS 16
enum{P_UP,P_DOWN,P_LEFT,P_RIGHT,P_UL,P_UR,P_DL,P_DR,P_START,P_A,P_B,P_C,P_X,P_Y,P_Z,P_MODE};
typedef struct{s16 x,y;u8 size;u8 tile;}Part;
extern const u16 PALS[4][16];
extern const u32 PADT[N_PADT*8],LITT[N_LITT*8],GRIDT[32];
extern const u16 PADMAP[2][PAD_W*PAD_H];
extern const Part PARTS[N_PARTS];
