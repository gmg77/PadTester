#include "genesis.h"

__attribute__((externally_visible))
const ROMHeader rom_header = {
    "SEGA MEGA DRIVE ",
    "(C)PADTEST 2026 ",
    "PAD TESTER                                      ",
    "PAD TESTER                                      ",
    "GM PADTEST1-00",
    0x000,
    "J6              ",   // 3-button and 6-button pads: emulators hand out a 6-button pad when they see the 6
    0x00000000,
    0x000FFFFF,
    0xE0FF0000,
    0xE0FFFFFF,
    "  ",
    0x2020,
    0x20202020,
    0x20202020,
    "            ",
    "TESTS BOTH PADS. LIGHTS EVERY BUTTON.   ",
    "JUE             "
};
