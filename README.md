# Pad Tester

A controller tester for the Sega Mega Drive / Genesis.
It draws a six-button pad for each player, and every button and all eight directions light up while you hold them.

[`Pad Tester.bin`](Pad%20Tester.bin) is the ready program. It runs in any Mega Drive / Genesis emulator (made and checked with Genesis Plus GX). It has not been tried on a real console.

![Two pads with some buttons held](screenshot.png)

## What it shows

- The kind of pad in each port: 6 buttons, 3 buttons, another pad, or none. It follows the pad as you plug and unplug.
- A list of the twelve buttons. A name is white while held and green once it has been pressed, so one pass over the pad shows what works. `ALL WORK!` appears when every button of that pad has been seen.
- Four raw readings from the port, in hex. [BUILD.md](BUILD.md) says what they mean.

Hold Start + A + B + C for a second to clear the list.

## Build it yourself

See [BUILD.md](BUILD.md). You need SGDK 2.11, Java, and Python 3 with numpy and pillow.

## License

Pad Tester is free for **non-commercial use only**, under the [PolyForm Noncommercial License 1.0.0](LICENSE.md). Use it, share it and change it, but don't sell it or anything made from it.

That license does not cover other people's work: SGDK keeps its own license, and names and trademarks belong to their owners.
