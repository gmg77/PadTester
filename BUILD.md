# Pad Tester for the Mega Drive

`Pad Tester.bin` is the ready ROM. It shows a six-button pad for each player; every button and all eight directions light up while held.

On the screen, next to each pad:

- The kind of pad in that port: 6 buttons, 3 buttons, another pad (such as a two-button one), or none. It follows the pad as you plug and unplug.
- A list of the twelve buttons. A name is white while held and green once it has been pressed, so one pass over the pad shows what works. `ALL WORK!` appears when every button of that pad has been seen. Hold Start + A + B + C for a second to clear the list.
- Four raw readings from the port, in hex: TH high, TH low, the sixth step (low half 0 on a six-button pad) and the seventh (Mode, X, Y, Z). At rest a six-button pad shows `7F 33 30 7F`, a three-button pad `7F 33 33 7F`, an empty port `7F 3F 3F 7F`.

A short blip plays for each new press, higher for player 1.

The header says `J6`, so emulators that choose the pad by the header hand out six-button pads. In RetroArch (Genesis Plus GX) Mode is Select.

To build it again you need SGDK 2.11, Java, and Python 3 with numpy and pillow.

1. Artwork: `python tools/draw.py` (add a file name to also get a preview picture). It writes `src/gfx.c` and `src/gfx.h`. The pad is drawn by code in that file.
2. The ROM: `<SGDK>/bin/make -f <SGDK>/makefile.gen` in this folder. The result is `out/rom.bin`.
3. `python tools/finish.py out/rom.bin "Pad Tester.bin"`

Menu pictures: `python tools/art.py <output folder>` draws `logo.png` (400 x 300) and `boxFront.png` (480 x 360) from the same pad drawing and `screenshot.png`. The manager's copies are in `manager/app/homebrew/Pad Tester`; its list, `manager/app/homebrew/index.json`, holds the ROM's size and sha256, so update both there after a new build.

The program is `src/main.c`. It reads the two ports itself (SGDK's own pad reading is switched off), once per picture.
