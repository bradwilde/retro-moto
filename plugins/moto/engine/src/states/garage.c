#pragma bank 255

#include "system.h"
#include "moto_ui.h"

// Two independent battery-backed copies. Write the commit byte last, so
// losing power in the middle of a write leaves the previous copy readable.
typedef struct {
    uint8_t tag, version, serial;
    Profile data;
    uint16_t check;
} ProfileSlot;

static volatile ProfileSlot *const slots = (volatile ProfileSlot *)0xac00;
static uint8_t active_copy, serial;

static uint8_t owns_column(uint8_t piece) {
    return piece==KICK || piece==TABLE || piece==WHOOPS || piece==SPLIT;
}

static uint8_t fill_column(uint8_t x, uint8_t piece) {
    uint8_t changed=0;
    for (uint8_t lane=0; lane<4; ++lane) {
        uint8_t tile=(piece==SPLIT && lane>=2)?FLAT:piece;
        if (save.custom[lane][x]!=tile) changed=1;
        save.custom[lane][x]=tile;
    }
    return changed;
}

// Both lower lanes are flat bypasses, but erasing in either one removes
// the entire split. Show the same piece the edit will actually replace.
static uint8_t selected_piece(void) {
    return save.custom[0][edit_x]==SPLIT ? SPLIT : save.custom[edit_y][edit_x];
}

// Older tracks could mix ramps and lane features in the same section.
// Expand the first ramp from the top, without rewriting SRAM at boot.
static void align_jumps(void) {
    for (uint8_t x=1; x<=30; ++x) {
        for (uint8_t lane=0; lane<4; ++lane) {
            uint8_t piece=save.custom[lane][x];
            if (owns_column(piece)) {
                // A widened legacy jump changes the course. Keep valid
                // records if the saved layout already matches this format.
                if (fill_column(x,piece)) save.best[0][CUSTOM]=save.best[1][CUSTOM]=0;
                break;
            }
        }
    }
}

static uint16_t checksum(const volatile ProfileSlot *slot) {
    const volatile uint8_t *bytes = (const volatile uint8_t *)&slot->data;
    uint8_t a = slot->serial ^ 0x53, b = 0xad;
    for (uint16_t i=0; i<sizeof(Profile); ++i) {
        a += bytes[i];
        b += a;
    }
    return ((uint16_t)b << 8) | a;
}

static uint8_t valid(const volatile ProfileSlot *slot) {
    if (slot->tag != 0xb6 || slot->version != 1 ||
        slot->data.music > 2 || slot->data.traffic > 1 ||
        slot->check != checksum(slot)) return 0;
    for (uint8_t lane=0; lane<4; lane++) {
        const volatile uint8_t *road = slot->data.custom[lane];
        if (road[0]!=GATE || road[31]!=FLAT) return 0;
        for (uint8_t i=1; i<=30; ++i)
            if (road[i]==GATE || road[i]>SPLIT) return 0;
    }
    return 1;
}

void load_profile(void) BANKED {
    uint8_t old = _current_ram_bank;
    SWITCH_RAM_BANK(3, RAM_BANKS_ONLY);
    uint8_t a = valid(slots), b = valid(slots+1);
    if (a || b) {
        active_copy = b && (!a || (uint8_t)(slots[1].serial-slots[0].serial)==1);
        serial = slots[active_copy].serial;
        save = slots[active_copy].data;
        align_jumps();
    } else {
        active_copy = serial = 0;
        memset(&save,0,sizeof(Profile));
        save.music = 1;
        for (uint8_t lane=0; lane<4; ++lane) save.custom[lane][0]=GATE;
    }
    SWITCH_RAM_BANK(old, RAM_BANKS_AND_FLAGS);
}

void commit(void) BANKED {
    uint8_t old = _current_ram_bank;
    SWITCH_RAM_BANK(3, RAM_BANKS_ONLY);
    active_copy ^= 1;
    volatile ProfileSlot *slot = slots + active_copy;
    slot->tag = 0;
    slot->version = 1;
    slot->serial = ++serial;
    slot->data = save;
    slot->check = checksum(slot);
    slot->tag = 0xb6;
    SWITCH_RAM_BANK(old, RAM_BANKS_AND_FLAGS);
}

// The four lanes use two pages of 15 cells each. The grid icons live in
// VRAM page 1 below the race strips, which are shown at their actual size.
static uint8_t repeat_delay, option;
static const char names[][9] = {
    "  FLAT  ", " KICKER ", " TABLE  ", "  MUD   ", " COOLER ", " BUMPS  ", "LOOP PAD",
    "  GATE  ", " WHOOPS ", " SPLIT  "
};
static const uint8_t icons[] = {
    0,0, 0,0, 0,0, 0x18,0x18, 0x18,0x18, 0,0, 0,0, 0,0,
    2,2, 2,2, 6,6, 14,14, 30,30, 62,62, 126,126, 2,2,
    8,8, 8,8, 0x3c,0x3c, 0x3c,0x3c, 0x7e,0x7e, 0x7e,0x7e, 0xfe,0xfe, 8,8,
    0,0, 0,0, 0x32,0x32, 0x4c,0x4c, 0,0, 0x32,0x32, 0x4c,0x4c, 0,0,
    0,0, 0x48,0x48, 0x24,0x24, 0x12,0x12, 0x24,0x24, 0x48,0x48, 0,0, 0,0,
    0,0, 0,0, 0,0, 0x24,0x24, 0x24,0x24, 0x7e,0x7e, 0x7e,0x7e, 0,0,
    0,0, 0x3c,0x3c, 0x66,0x66, 0x42,0x42, 0x42,0x42, 0x66,0x66, 0x3c,0x3c, 0,0,
    0,0, 0,0, 0,0, 0,0, 0,0, 0,0, 0,0, 0,0, // Reserved for the gate
    0,0, 0x44,0x44, 0xee,0xee, 0xaa,0xaa, 0xbb,0xbb, 0x11,0x11, 0,0, 0,0,
    0x10,0x10, 0x38,0x38, 0x7c,0x7c, 0x10,0x10, 0,0, 0x7e,0x7e, 0,0, 0,0
};
enum { CURSOR=8, AMBER=9, FAINT=10, CORAL=11 };
static const palette_color_t workshop[] = {
    RGB(31,22,4),RGB(30,15,2),RGB(9,10,13),RGB(2,3,6),
    RGB(2,3,6),RGB(6,8,12),RGB(28,11,2),RGB(31,22,4),
    RGB(2,3,6),RGB(6,8,12),RGB(7,9,14),RGB(9,12,16),
    RGB(2,3,6),RGB(6,8,12),RGB(27,7,1),RGB(31,11,5)
};
static const uint8_t colors[] = {FAINT,WHITE,WHITE,CORAL,MINT,AMBER,MINT,WHITE,WHITE,AMBER};

static void heading(void) {
    set_bkg_palette(0,4,workshop);
    band(0,CURSOR);
    mid(0,CURSOR,"@@ TRACK BUILDER @@");
}

static void draw_cell(uint8_t x, uint8_t y, uint8_t focus) {
    uint8_t piece = save.custom[y][x];
    uint8_t col = x<=15 ? x+2 : x-13;
    VBK_REG = 1;
    set_bkg_tile_xy(col,4+y,focus ? CURSOR : colors[piece]);
    VBK_REG = 0;
    set_bkg_tile_xy(col,4+y,piece);
}

static void draw_page(void) {
    uint8_t first = edit_x<=15 ? 1 : 16;
    for (uint8_t y=0; y<4; ++y) {
        for (uint8_t x=first; x<first+15; ++x) draw_cell(x,y,x==edit_x && y==edit_y);
        ink(18,4+y,FAINT,first==1 ? ">" : "@");
    }
}

static void coordinates(void) {
    char lane[2] = {'1'+edit_y,0};
    ink(6,2,AMBER,lane);
    num(14,2,AMBER,edit_x);
}

static void preview(uint8_t x, uint8_t piece, uint8_t attr) {
    if (x==1) ink(1,9,AMBER,piece==SPLIT ? "TOP TWO " : owns_column(piece) ? "4 LANES " : " 1 LANE ");
    patch_strip(piece==SPLIT ? KICK : piece,x,10);
    ink(x,12,attr,names[piece]);
}

static const char choices[][14] = {
    "TEST SOLO    ", "TEST RIVALS  ", "SAVE + EXIT  ", "BACK TO EDIT "
};

static void draw_option(uint8_t row) {
    uint8_t shade = row==option ? CURSOR : WHITE;
    ink(2,4+2*row,shade,row==option?"> ":"  ");
    ink(4,4+2*row,shade,choices[row]);
}

static void best_time(uint8_t row, uint8_t category) {
    uint16_t frames = save.best[category][CUSTOM];
    if (frames) {
        write_time(frames);
        ink(11,row,WHITE,timebuf);
    } else ink(11,row,FAINT,"-:--.--");
}

void garage_show(void) BANKED {
    heading();
    if (state==OPTIONS) {
        option=save.traffic;
        mid(2,MINT,"CUSTOM CIRCUIT");
        for (uint8_t i=0; i<4; ++i) draw_option(i);
        ink(2,12,AMBER,"SOLO PB");
        ink(2,13,AMBER,"PACK PB");
        best_time(12,0);
        best_time(13,1);
        mid(15,MINT,"TESTING SAVES TRACK");
        mid(17,WHITE,"A OK    B EDIT");
        return;
    }
    repeat_delay=0;
    VBK_REG=1;
    set_bkg_data(0,sizeof(icons)/16,icons);
    VBK_REG=0;
    ink(1,2,WHITE,"LANE");
    ink(9,2,WHITE,"PART");
    ink(16,2,WHITE,"/30");
    coordinates();
    for (uint8_t y=0; y<4; ++y) {
        char lane[2]={'1'+y,0};
        ink(1,4+y,MINT,lane);
    }
    draw_page();
    ink(11,9,MINT,"ON TRACK");
    preview(1,tool,AMBER);
    preview(11,selected_piece(),MINT);
    ink(1,14,AMBER,"A");
    ink(3,14,WHITE,"PAINT");
    ink(11,14,AMBER,"B");
    ink(13,14,WHITE,"ERASE");
    ink(1,15,AMBER,"SELECT");
    ink(9,15,WHITE,"NEXT TOOL");
    ink(1,16,AMBER,"START");
    ink(9,16,WHITE,"TEST/SAVE");
}

static void options_tick(void) {
    if (tap & J_B) {
        effect=FX_NAV;
        scene(EDIT);
    } else if (tap & (J_A|J_START)) {
        effect=FX_OK;
        if (option==3) scene(EDIT);
        else if (option==2) {
            commit();
            selected=HOME_BUILDER;
            scene(HOME);
        } else {
            save.traffic=option;
            commit();
            course=CUSTOM;
            race_mode=DESIGN;
            player2=0;
            update_target();
            race_reset();
            scene(GRID);
        }
    } else if (tap & (J_UP|J_DOWN|J_SELECT)) {
        uint8_t old=option;
        option=(option+((tap & J_UP) ? 3 : 1))&3;
        draw_option(old);
        draw_option(option);
        effect=FX_NAV;
    }
}

void garage_tick(void) BANKED {
    if (state==OPTIONS) {
        options_tick();
        return;
    }
    if (tap & J_START) {
        effect=FX_OK;
        scene(OPTIONS);
        return;
    }
    if (tap & J_SELECT) {
        if (tool==LOOP) tool=WHOOPS;
        else if (tool==SPLIT) tool=KICK;
        else ++tool;
        preview(1,tool,AMBER);
        effect=FX_NAV;
    }
    uint8_t x=edit_x, y=edit_y;
    uint8_t before=selected_piece();
    uint8_t dir=held&(J_LEFT|J_RIGHT|J_UP|J_DOWN);
    if (!dir) repeat_delay=0;
    else if ((tap & dir) || !repeat_delay) {
        repeat_delay=(tap & dir) ? 15 : 4;
        if (dir & J_LEFT) edit_x=x==1 ? 30 : x-1;
        else if (dir & J_RIGHT) edit_x=x==30 ? 1 : x+1;
        if (dir & J_UP) edit_y=(y+3)&3;
        else if (dir & J_DOWN) edit_y=(y+1)&3;
    } else --repeat_delay;

    uint8_t moved=(x!=edit_x || y!=edit_y);
    uint8_t redraw_column=0;
    if (moved) effect=FX_NAV;
    if ((moved ? held : tap) & (J_A|J_B)) {
        uint8_t piece = (held & J_B) ? FLAT : tool;
        uint8_t old=selected_piece();
        if (old!=piece) {
            if (owns_column(piece)) {
                fill_column(edit_x,piece);
                redraw_column=1;
            } else {
                if (owns_column(old)) {
                    fill_column(edit_x,FLAT);
                    redraw_column=1;
                }
                save.custom[edit_y][edit_x]=piece;
            }
            save.best[0][CUSTOM]=save.best[1][CUSTOM]=0;
            effect=FX_OK;
        }
    } else if (!moved) return;

    if ((x<=15)!=(edit_x<=15)) draw_page();
    else {
        if (moved) draw_cell(x,y,0);
        if (redraw_column) {
            for (uint8_t i=0; i<4; ++i) draw_cell(edit_x,i,i==edit_y);
        } else draw_cell(edit_x,edit_y,1);
    }
    if (moved) coordinates();
    uint8_t after=selected_piece();
    if (before!=after) preview(11,after,MINT);
}
