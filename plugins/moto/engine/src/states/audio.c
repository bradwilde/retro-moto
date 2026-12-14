// Retro Moto. One sixteenth note every 6 (race) or 7 (menu) video frames.
// Pulse 1 is reserved for motor and stings. Pulse 2 carries the hook,
// wave plays a muted bass, and noise alternates between kit and tyres.
#pragma bank 255
#include "moto.h"

enum {
    rest,
    nC3,nCs3,nD3,nDs3,nE3,nF3,nFs3,nG3,nGs3,nA3,nAs3,nB3,
    nC4,nCs4,nD4,nDs4,nE4,nF4,nFs4,nG4,nGs4,nA4,nAs4,nB4,
    nC5,nCs5,nD5,nDs5,nE5,nF5,nFs5,nG5,nGs5,nA5,nAs5,nB5,
    nC6,nCs6,nD6,nDs6,nE6,nF6,nFs6,nG6,nGs6,nA6,nAs6,nB6
};

// Wave uses the same index but plays one octave below pulse.
static const uint16_t period[] = {
    0,
    1046,1102,1155,1205,1253,1297,1339,1379,1417,1452,1486,1517,
    1547,1575,1602,1627,1650,1673,1694,1714,1732,1750,1767,1783,
    1798,1812,1825,1837,1849,1860,1871,1881,1890,1899,1907,1915,
    1923,1930,1936,1943,1949,1954,1959,1964,1969,1974,1978,1982
};
static const uint8_t bass_wave[16] = {
    0x89,0xbc,0xde,0xed,0xcb,0xba,0xaa,0x98,
    0x76,0x55,0x54,0x43,0x21,0x12,0x34,0x67
};

typedef struct {
    uint8_t root;
    uint8_t notes[16];
} bar_t;

// Gate Call. D major, bars 9-12 move the hook to the relative minor.
static const bar_t gate[] = {
    {nD3,{nD5,0,0,nFs5, 0,0,nA5,0, 0,nFs5,0,nE5, nD5,0,0,0}},
    {nA3,{nCs5,0,nE5,0, 0,0,nA4,0, 0,0,0,nA4, nCs5,0,nE5,0}},
    {nB3,{nD5,0,0,nFs5, 0,0,nB5,0, 0,nA5,0,nFs5, 0,0,nD5,0}},
    {nG3,{nE5,0,0,0, nD5,0,nB4,0, 0,0,0,0, 0,nA4,nB4,nCs5}},
    {nD3,{nD5,0,0,nFs5, 0,0,nA5,0, 0,nFs5,0,nE5, nD5,0,0,0}},
    {nA3,{nCs5,0,nE5,0, 0,0,nA5,0, 0,0,0,nA5, nB5,0,nA5,0}},
    {nG3,{nG5,0,0,nD5, 0,0,nB4,0, nG4,0,0,nA4, 0,0,nB4,0}},
    {nA3,{nCs5,0,0,0, 0,0,nE5,0, 0,0,nCs5,0, nA4,0,0,0}},
    {nB3,{nB4,0,0,nD5, 0,nFs5,0,0, nE5,0,0,nD5, 0,0,0,0}},
    {nG3,{0,0,nG4,0, nB4,0,nD5,0, 0,nB4,0,0, nG4,0,nB4,0}},
    {nD3,{nA4,0,0,nD5, 0,nFs5,0,0, nE5,0,0,nD5, 0,0,0,0}},
    {nA3,{0,0,nCs5,0, nE5,0,nA5,0, 0,nE5,0,0, nCs5,0,nA4,0}}
};
static const uint8_t gate_order[16] = {0,1,2,3,4,5,6,7,8,9,10,11,2,3,6,7};

// Slipstream. Low E minor ostinato, then a higher answering line.
static const bar_t dirt[] = {
    {nE3,{nE4,0,nE4,nG4, 0,0,nB4,0, 0,nA4,0,nG4, 0,nE4,0,0}},
    {nC3,{nC4,0,nG4,0, 0,nE4,0,0, nC5,0,0,nB4, 0,nG4,0,0}},
    {nG3,{nD4,0,nD4,nG4, 0,0,nB4,0, 0,nD5,0,nB4, 0,nG4,0,0}},
    {nD3,{nA4,0,0,nA4, 0,nFs4,0,0, nD4,0,0,0, 0,nD4,nE4,nFs4}},
    {nA3,{nA4,0,nA4,nC5, 0,0,nE5,0, 0,nD5,0,nC5, 0,nA4,0,0}},
    {nB3,{nFs4,0,0,nB4, 0,0,nD5,0, 0,nB4,0,0, nFs4,0,0,0}},
    {nE3,{nE5,0,0,0, 0,nB4,0,0, nG5,0,0,0, 0,nE5,0,0}},
    {nD3,{nFs5,0,0,nD5, 0,0,nA4,0, 0,0,nD5,0, 0,0,nFs5,0}},
    {nC3,{nE5,0,0,0, 0,nG4,0,0, nC5,0,0,0, 0,nE5,0,0}},
    {nB3,{nD5,0,0,nB4, 0,0,nFs4,0, 0,0,0,0, 0,nFs4,nG4,nB4}},
    {nG3,{nG5,0,0,0, 0,nD5,0,0, nB4,0,0,0, 0,nG4,0,0}},
    {nD3,{nA4,0,0,nD5, 0,0,nFs5,0, 0,nD5,0,0, 0,0,nA4,0}}
};
static const uint8_t dirt_order[16] = {0,1,2,3,0,1,4,5,6,7,8,9,10,11,4,5};

// High Line. Four-bar fanfare with a quieter second ending.
static const bar_t podium[] = {
    {nD3,{nD5,0,nD5,0, nFs5,0,nA5,0, 0,0,0,nFs5, nA5,0,0,0}},
    {nG3,{nB5,0,0,0, nA5,0,nG5,0, 0,0,nD5,0, 0,0,nB4,0}},
    {nA3,{nCs5,0,nE5,0, nA5,0,0,nCs6, 0,0,nA5,0, nB5,0,nCs6,0}},
    {nD3,{nD6,0,0,0, 0,0,nA5,0, nD5,0,0,0, 0,0,0,0}},
    {nD3,{nA4,0,0,0, 0,0,nFs4,0, 0,0,nD4,0, 0,0,0,0}},
    {nG3,{nG4,0,0,nB4, 0,0,nD5,0, 0,0,0,0, 0,0,nE5,0}},
    {nA3,{nE5,0,0,0, nCs5,0,nA4,0, 0,0,0,0, 0,0,0,0}},
    {nD3,{nD5,0,0,0, 0,0,0,0, 0,0,0,0, 0,0,0,0}}
};


// One row is a note, noise burst or both. Leave time for hardware decays.
typedef struct {
    uint8_t ticks, note, envelope, noise, grit;
} cue_t;
static const cue_t cues[] = {
    {0,0,0,0,0},
    // 1. Cursor
    {4,nA5,0x61,0,0}, {0,0,0,0,0},
    // 3. Confirm
    {4,nD5,0x61,0,0},{7,nA5,0x71,0,0},{0,0,0,0,0},
    // 6. Grid light
    {10,nA4,0x92,0,0},{0,0,0,0,0},
    // 8. Green
    {4,nA5,0x91,0x26,0x41},{4,nCs6,0x81,0,0},{10,nE6,0x82,0,0},{0,0,0,0,0},
    // 12. Spill
    {4,nD4,0x71,0x35,0xa2},{5,nG3,0x61,0x45,0x71},{12,0,0,0x56,0x63},{0,0,0,0,0},
    // 16. Tyre contact
    {5,0,0,0x65,0x51},{0,0,0,0,0},
    // 18. Thermal cutout
    {6,nB4,0x71,0x43,0x41},{6,nF4,0x71,0,0},{12,nB3,0x73,0x55,0x42},{0,0,0,0,0},
    // 22. Coolant
    {3,nE5,0x51,0x24,0x31},{3,nA5,0x61,0,0},{7,nE6,0x51,0,0},{0,0,0,0,0},
    // 26. Lap
    {4,nE5,0x71,0,0},{4,nG5,0x71,0,0},{4,nB5,0x71,0,0},{9,nE6,0x72,0,0},{0,0,0,0,0},
    // 31. Clean landing
    {4,nB5,0x61,0x64,0x41},{7,nE6,0x61,0,0},{0,0,0,0,0},
    // 34. Takeoff
    {3,nB3,0x31,0x46,0x41},{4,nE4,0x31,0x33,0x21},{0,0,0,0,0},
    // 37. Rising heat. A bright falling fourth above the race melody.
    {5,nG6,0x81,0,0},{7,nD6,0x81,0,0},{0,0,0,0,0},
    // 40. Slipstream ready, 43. Pull out, 47. Triple landing.
    {3,nE5,0x61,0,0},{5,nB5,0x61,0,0},{0,0,0,0,0},
    {3,nD5,0x61,0x24,0x41},{3,nA5,0x71,0,0},{7,nD6,0x62,0,0},{0,0,0,0,0},
    {3,nE5,0x71,0x24,0x41},{3,nG5,0x71,0,0},{3,nB5,0x72,0,0},{10,nE6,0x82,0,0},{0,0,0,0,0}
};
static const uint8_t starts[] = {0,1,3,6,8,12,16,18,22,26,31,34,37,40,43,47};

static uint8_t tune_id, audio_step, hold, cue, cue_timer, hiss, running, rev;
static const int8_t flutter[8] = {0,9,3,-4,2,6,0,-6};

static void burst(uint8_t filter, uint8_t strength) {
    NR41_REG = 14;
    NR42_REG = strength;
    NR43_REG = filter;
    NR44_REG = 0xc0;
}

static void advance_cue(void) {
    const cue_t *p = &cues[cue];
    uint16_t value;
    if (!p->ticks) {
        cue = 0;
        return;
    }
    cue_timer = p->ticks;
    if (p->note) {
        value = period[p->note];
        NR11_REG = 0x88;
        NR12_REG = p->envelope;
        NR13_REG = (uint8_t)value;
        NR14_REG = 0xc0 | (uint8_t)(value >> 8);
        running = 0;
    }
    if (p->noise) {
        burst(p->noise, p->grit);
        hiss = cue_timer;
    }
    ++cue;
}

static void motor(uint8_t speed) {
    uint16_t value;
    if (!speed) {
        if (running) NR12_REG = 0;
        running = 0;
        return;
    }
    // Vary the live period without resetting pulse phase every video frame.
    // A small drop at each shift keeps acceleration audible.
    value = 240u + ((uint16_t)speed << 4) + ((speed & 15u) << 3) + flutter[rev++ & 7u];
    if (!running) {
        NR11_REG = 0x40;
        NR12_REG = 0x20;
        NR13_REG = (uint8_t)value;
        NR14_REG = 0x80 | (uint8_t)(value >> 8);
        running = 1;
    } else {
        NR13_REG = (uint8_t)value;
        NR14_REG = (uint8_t)(value >> 8);
    }
}

static void play_step(void) {
    uint8_t count = audio_step & 15u, bar = audio_step >> 4, pitch;
    uint16_t value;
    const bar_t *pattern;
    if (tune_id == 1) pattern = &gate[gate_order[bar]];
    else if (tune_id == 2) pattern = &dirt[dirt_order[bar]];
    else pattern = &podium[bar & 7u];

    pitch = pattern->notes[count];
    if (pitch) {
        value = period[pitch];
        NR21_REG = (tune_id == 2) ? 0x80 : 0x40;
        NR22_REG = (tune_id == 2) ? 0x42 : 0x63;
        NR23_REG = (uint8_t)value;
        NR24_REG = 0xc0 | (uint8_t)(value >> 8);
    }

    // Root, fifth and octave. Muted passing notes anticipate beats 2 and 4.
    pitch = 0;
    switch (count) {
        case 0: case 8: pitch = pattern->root; break;
        case 3: case 11: if (tune_id != 3) pitch = pattern->root + 12u; break;
        case 6: case 14: pitch = pattern->root + 7u; break;
        case 2: case 10: if (tune_id == 2) pitch = pattern->root; break;
    }
    if (pitch) {
        value = period[pitch];
        NR31_REG = (count & 1u) ? 232u : 210u;
        NR32_REG = 0x40;
        NR33_REG = (uint8_t)value;
        NR34_REG = 0xc0 | (uint8_t)(value >> 8);
    }
    if (!hiss) {
        if (count == 0 || count == 8 || (count == 6 && tune_id == 2))
            burst(0x66, 0x61);
        else if (count == 4 || count == 12)
            burst(0x35, 0x52);
        else if (count >= 13 && (bar & 3u) == 3)
            burst(0x34, count == 15 ? 0x51 : 0x31);
        else if ((count & 3u) == 2)
            burst(0x15, 0x21);
    }
    ++audio_step;
}

void audio_init(void) BANKED {
    uint8_t i;
    volatile uint8_t *wave = (volatile uint8_t *)0xff30;
    NR52_REG = 0;
    NR52_REG = 0x80;
    NR50_REG = 0x55;
    NR51_REG = 0xff;
    NR10_REG = 0;
    NR30_REG = 0;
    for (i = 0; i != 16; ++i) wave[i] = bass_wave[i];
    NR30_REG = 0x80;
    NR32_REG = 0;
    tune_id = audio_step = hold = cue = cue_timer = hiss = running = rev = 0;
}

void audio_tick(uint8_t song, uint8_t throttle, uint8_t fx) BANKED {
    if (song != tune_id) {
        NR22_REG = NR32_REG = NR42_REG = 0;
        tune_id = song;
        audio_step = hold = hiss = 0;
        if (!song) {
            NR12_REG = 0;
            running = cue = cue_timer = 0;
        }
    }
    if (!song) return;
    if (hiss) --hiss;
    if (fx && fx < sizeof(starts)) {
        // Preserve both warning notes over incidental course sounds. A crash,
        // cutout or cooling strip may replace the warning immediately.
        uint8_t warning = cue > starts[FX_WARNING] && cue <= starts[FX_WARNING]+2;
        uint8_t minor = fx == FX_THUD || fx == FX_JUMP ||
                        (warning && (fx == FX_PERFECT || fx == FX_LAP || fx >= FX_DRAFT));
        if (!cue || !minor) {
            cue = starts[fx];
            cue_timer = 0;
        }
    }
    if (cue_timer) --cue_timer;
    if (!cue_timer && cue) advance_cue();
    if (!cue || running) motor(throttle);
    if (tune_id < 4) {
        if (!hold) {
            play_step();
            hold = (tune_id == 1) ? 7u : 6u;
        }
        --hold;
    }
}
