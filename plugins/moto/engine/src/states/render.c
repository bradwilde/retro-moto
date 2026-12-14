#pragma bank 255
#include "moto.h"
#include "terrain.inc"
#include "rivals.inc"

static const palette_color_t ui_colors[]={
    RGB(31,23,6),RGB(31,26,10),RGB(29,12,3),RGB(2,3,6),
    RGB(2,3,6),RGB(8,5,7),RGB(25,10,3),RGB(31,23,6),
    RGB(2,3,6),RGB(6,8,12),RGB(31,10,2),RGB(31,30,26),
    RGB(2,3,6),RGB(6,8,12),RGB(2,18,20),RGB(10,30,28)
};
// Both background palettes use the same loam and the same two slope
// colors. Only the fourth color changes at the edge of the racing surface.
#define TERRAIN_PALETTE(dirt,shadow,ink,light,grass) dirt,shadow,ink,light,dirt,grass,shadow,light
static const palette_color_t course_colors[]={
    TERRAIN_PALETTE(RGB(31,19,4),RGB(16,10,2),RGB(8,5,4),RGB(31,27,19),RGB(15,26,4)),
    TERRAIN_PALETTE(RGB(28,18,6),RGB(14,8,2),RGB(7,4,4),RGB(31,28,14),RGB(7,26,8)),
    TERRAIN_PALETTE(RGB(10,15,28),RGB(5,7,18),RGB(3,3,10),RGB(15,27,31),RGB(6,26,26)),
    TERRAIN_PALETTE(RGB(31,15,4),RGB(16,5,4),RGB(8,3,7),RGB(31,25,14),RGB(16,24,5)),
    TERRAIN_PALETTE(RGB(30,19,3),RGB(16,9,3),RGB(8,4,5),RGB(31,28,20),RGB(14,27,3))
};
static const uint8_t particles[]={
    0,0,0,0,0,0,0,0,0,0,126,0,255,0,126,0,
    0,0,0,0,0,0,0,0,0,0,126,0,255,0,126,0,
    0,0,0,0,20,20,2,34,9,15,2,2,4,4,0,0,
    0,0,0,0,2,2,24,28,7,31,12,12,0,0,0,0
};
// Sprite tile IDs 128-131 in VRAM bank 1. The top 64 tiles hold the font.
static const uint8_t signals[]={
    0x7e,0,0xc3,0x3c,0x81,0x7e,0x81,0x7e,0x81,0x7e,0x81,0x7e,0xc3,0x3c,0x7e,0,
    0x7e,0,0xff,0,0xff,0,0xff,0,0xff,0,0xff,0,0xff,0,0x7e,0,
    0x60,0,0xb0,0x40,0x98,0x60,0x8c,0x70,0x8c,0x70,0x98,0x60,0xb0,0x40,0x60,0,
    0x1c,0,0x22,0x1c,0x45,0x3a,0x42,0x3c,0x24,0x18,0x18,0,0,0,0,0
};
static const palette_color_t extras[]={
    RGB(0,0,0),RGB(1,2,5),RGB(31,5,1),RGB(31,26,8),
    RGB(0,0,0),RGB(1,2,5),RGB(9,31,20),RGB(29,31,28),
    RGB(0,0,0),RGB(9,5,6),RGB(31,22,7),RGB(31,28,18)
};
// The panoramas use tiles 0..153, the terrain starts at 160. These
// six spare tiles close the timer frame with the possible last digits of
// floor(100 * frames / 60), in order 0, 1, 3, 5, 6 and 8.
static const uint8_t end_digits[] = {
    0x00,0xff,0x3c,0x3d,0x6c,0x6d,0x6c,0x6d,0x6c,0x6d,0x3c,0x3d,0x00,0x01,0x00,0xff, // 154
    0x00,0xff,0x18,0x19,0x38,0x39,0x18,0x19,0x18,0x19,0x3c,0x3d,0x00,0x01,0x00,0xff, // 155
    0x00,0xff,0x7c,0x7d,0x0c,0x0d,0x1c,0x1d,0x0c,0x0d,0x7c,0x7d,0x00,0x01,0x00,0xff, // 156
    0x00,0xff,0x7c,0x7d,0x60,0x61,0x7c,0x7d,0x0c,0x0d,0x7c,0x7d,0x00,0x01,0x00,0xff, // 157
    0x00,0xff,0x3c,0x3d,0x60,0x61,0x7c,0x7d,0x6c,0x6d,0x3c,0x3d,0x00,0x01,0x00,0xff, // 158
    0x00,0xff,0x3c,0x3d,0x6c,0x6d,0x3c,0x3d,0x6c,0x6d,0x3c,0x3d,0x00,0x01,0x00,0xff, // 159
};
// Bank 1 uses the punctuation positions not needed for race messages.
// Tile 194 is a framed zero. Tile 195 is the bracket beside TEMP.
// 196..202 fill the gauge. The remaining tiles are the inset clock face.
static const uint8_t dash_tiles[] = {
    0x00,0xff,0x1e,0x9e,0x36,0xb6,0x36,0xb6,0x36,0xb6,0x1e,0x9e,0x00,0x80,0x00,0xff, // 194
    0x00,0x00,0x00,0x00,0x3f,0x00,0x20,0x00,0x20,0x00,0x20,0x00,0x20,0x00,0xe0,0x00, // 195
    0xff,0x00,0x01,0xfe,0x01,0xfe,0x01,0xfe,0x01,0xfe,0x01,0xfe,0x01,0xfe,0xff,0x00, // 196
    0xff,0x00,0x81,0xfe,0x81,0xfe,0x81,0xfe,0x81,0xfe,0x81,0xfe,0x81,0xfe,0xff,0x00, // 197
    0xff,0x00,0xc1,0xfe,0xc1,0xfe,0xc1,0xfe,0xc1,0xfe,0xc1,0xfe,0xc1,0xfe,0xff,0x00, // 198
    0xff,0x00,0xe1,0xfe,0xe1,0xfe,0xe1,0xfe,0xe1,0xfe,0xe1,0xfe,0xe1,0xfe,0xff,0x00, // 199
    0xff,0x00,0xf1,0xfe,0xf1,0xfe,0xf1,0xfe,0xf1,0xfe,0xf1,0xfe,0xf1,0xfe,0xff,0x00, // 200
    0xff,0x00,0xf9,0xfe,0xf9,0xfe,0xf9,0xfe,0xf9,0xfe,0xf9,0xfe,0xf9,0xfe,0xff,0x00, // 201
    0xff,0x00,0xff,0xfe,0xff,0xfe,0xff,0xfe,0xff,0xfe,0xff,0xfe,0xff,0xfe,0xff,0x00, // 202
    0x00,0xff,0x3c,0x3c,0x66,0x66,0x66,0x66,0x66,0x66,0x3c,0x3c,0x00,0x00,0x00,0xff, // 203
    0x00,0xff,0x18,0x18,0x38,0x38,0x18,0x18,0x18,0x18,0x3c,0x3c,0x00,0x00,0x00,0xff, // 204
    0x00,0xff,0x7c,0x7c,0x06,0x06,0x3c,0x3c,0x60,0x60,0x7e,0x7e,0x00,0x00,0x00,0xff, // 205
    0x00,0xff,0x7c,0x7c,0x06,0x06,0x1c,0x1c,0x06,0x06,0x7c,0x7c,0x00,0x00,0x00,0xff, // 219
    0x00,0xff,0x66,0x66,0x66,0x66,0x7e,0x7e,0x06,0x06,0x06,0x06,0x00,0x00,0x00,0xff, // 221
    0x00,0xff,0x7e,0x7e,0x60,0x60,0x7c,0x7c,0x06,0x06,0x7c,0x7c,0x00,0x00,0x00,0xff, // 223
    0x00,0xff,0x3e,0x3e,0x60,0x60,0x7c,0x7c,0x66,0x66,0x3c,0x3c,0x00,0x00,0x00,0xff, // 224
    0x00,0xff,0x7e,0x7e,0x06,0x06,0x0c,0x0c,0x18,0x18,0x18,0x18,0x00,0x00,0x00,0xff, // 251
    0x00,0xff,0x3c,0x3c,0x66,0x66,0x3c,0x3c,0x66,0x66,0x3c,0x3c,0x00,0x00,0x00,0xff, // 252
    0x00,0xff,0x3c,0x3c,0x66,0x66,0x3e,0x3e,0x06,0x06,0x7c,0x7c,0x00,0x00,0x00,0xff, // 253
    0x00,0xff,0x00,0x00,0x18,0x18,0x00,0x00,0x18,0x18,0x00,0x00,0x00,0x00,0x00,0xff, // 254
    0x00,0xff,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x00,0x18,0x18,0x00,0x00,0x00,0xff, // 255
};
// The two arrow glyphs become hollow and solid combo chevrons in a race.
static const uint8_t unlit[]={0,0,0x60,0,0x50,0,0x48,0,0x44,0,0x48,0,0x50,0,0x60,0};
static const uint8_t lit[]={0,0,0x60,0x60,0x70,0x70,0x78,0x78,0x7c,0x7c,0x78,0x78,0x70,0x70,0x60,0x60};
static const uint8_t dash_head[] = {
    GLYPH('3'),GLYPH('R'),GLYPH('D'),GLYPH(' '),220,220,220,
    195,GLYPH('T'),GLYPH('E'),GLYPH('M'),GLYPH('P'),195,
    GLYPH(' '),GLYPH(' '),GLYPH('T'),GLYPH('I'),GLYPH('M'),GLYPH('E'),GLYPH(' ')
};
static const palette_color_t dash_type[] = {
    RGB(1,2,4),RGB(4,6,10),RGB(12,18,23),RGB(31,31,31)
};
// Dark panel, steel trim, remaining capacity and accumulated heat.
static const palette_color_t dash_temp[][4] = {
    {RGB(1,2,4),RGB(10,15,20),RGB(4,30,7),RGB(31,9,3)},
    {RGB(9,1,2),RGB(15,14,18),RGB(4,30,7),RGB(31,11,5)},
    {RGB(26,2,3),RGB(18,9,11),RGB(4,30,7),RGB(31,24,13)},
};
static void clock_face(uint8_t x,uint16_t frames) {
    static const uint8_t digits[]={203,204,205,219,221,223,224,251,252,253};
    static const uint8_t ends[]={154,155,154,156,154,157,158,154,159,154};
    uint8_t cells[7];
    write_time(frames);
    // All qualification targets are whole seconds under a minute.
    cells[0]=x?digits[timebuf[0]-'0']:194;
    cells[1]=254;
    cells[2]=digits[timebuf[2]-'0'];
    cells[3]=digits[timebuf[3]-'0'];
    cells[4]=255;
    cells[5]=digits[timebuf[5]-'0'];
    cells[6]=x?ends[timebuf[6]-'0']:194;
    set_win_tiles(x,1,7,1,cells);
}
static uint16_t prevcol;
static uint8_t count, prevmsg, prevheat, prevsec, prevspeed, prevphase, pulse_start;
static uint8_t prevplace, prevcombo;
void load_art(void) BANKED {
    set_bkg_palette(4,4,ui_colors);
    VBK_REG=1;
    set_bkg_data(192,64,face);
    VBK_REG=0;
    if(state==RACE || state==GRID || state==EDIT) {
        uint8_t v=state==EDIT?0:venue;
        set_bkg_palette(4,2,course_colors+8*v);
        set_bkg_data(160,96,dirt);
        VBK_REG=1;
        set_bkg_data(112,(sizeof(dirt)/16)-96,dirt+1536);
        if(state==EDIT) set_bkg_data(16,sizeof(thumb)/16,thumb);
        set_sprite_data(108,4,particles);
        set_sprite_data(128,4,signals);
        set_sprite_palette(4,3,extras);
        VBK_REG=0;
    }
}
void patch_strip(uint8_t tile,uint8_t x,uint8_t y) BANKED {
    uint8_t i=tile<<4;
    set_bkg_tiles(x,y,8,2,terrain+i);
    VBK_REG=1;set_bkg_tiles(x,y,8,2,tint+i);VBK_REG=0;
}
static void road(uint16_t at) {
    uint8_t x=at&31, j=at>>3, off=at&7;
    while(j>=span) j-=span;
    // The whole surface rises in a single piece, including the three
    // dashed lane dividers, the back verge and the exposed front wall.
    uint8_t feature=track[0][j];
    uint8_t col[11],color[11];
    if(feature==KICK || feature==TABLE || feature==WHOOPS || feature==SPLIT) {
        if(feature==WHOOPS) feature=3; // Third heightfield after flat and the two jumps
        if(feature==SPLIT) feature=4;
        uint16_t idx=((feature<<3)+off)*11u;
        set_bkg_tiles(x,5,1,11,surface+idx);
        VBK_REG=1;set_bkg_tiles(x,5,1,11,shade+idx);VBK_REG=0;
        return;
    }
    uint8_t idx=off*11;
    memcpy(col,surface+idx,11);
    memcpy(color,shade+idx,11);
    for(uint8_t lane=0;lane!=4;lane++) {
        uint8_t t=track[lane][j];
        if(!t) continue;
        if(t==BUMPS && lane<3 && track[lane+1][j]==BUMPS) t=9;
        uint8_t k=(t<<4)+off;
        uint8_t y=(lane<<1)+3;
        // Extend the back of the ridge into the verge or an empty lane.
        if((t==BUMPS || t==9) && ((off&3)==1 || (off&3)==2) &&
           (!lane || track[lane-1][j]==FLAT)) {
            uint8_t cap=(lane?10*16:11*16)+8+off;
            col[y-1]=terrain[cap];
            color[y-1]=tint[cap];
        }
        col[y]=terrain[k];
        col[y+1]=terrain[k+8];
        color[y]=tint[k];
        color[y+1]=tint[k+8];
    }
    set_bkg_tiles(x,5,1,11,col);
    VBK_REG=1;set_bkg_tiles(x,5,1,11,color);VBK_REG=0;
}
static void window_text(uint8_t x,uint8_t y,const char *s) {
    uint8_t tmp[20],i=0;
    while(*s) tmp[i++]=GLYPH(*s++);
    set_win_tiles(x,y,i,1,tmp);
}
void race_view(void) BANKED {
    horizon(venue,0);
    riders_load();
    uint16_t cam=HUMAN.x+laplen-40;
    prevcol=cam>>3;
    for(uint8_t j=0;j<32;j++) road(prevcol+j);
    // The upper four landscape rows scroll independently. Use the last
    // four of each panorama, keeping the horizon and its foreground detail.
    SCY_REG=8;
    set_bkg_palette(6,1,dash_type);
    set_bkg_palette(7,1,dash_temp[0]);
    set_bkg_data(154,6,end_digits);
    VBK_REG=1;
    set_bkg_data(194,12,dash_tiles);
    set_bkg_data(219,1,dash_tiles+12*16);
    set_bkg_data(220,1,unlit);
    set_bkg_data(221,1,dash_tiles+13*16);
    set_bkg_data(222,1,lit);
    set_bkg_data(223,2,dash_tiles+14*16);
    set_bkg_data(251,5,dash_tiles+16*16);
    fill_win_rect(0,0,20,3,WHITE);
    fill_win_rect(0,0,20,1,MINT);
    fill_win_rect(7,1,6,1,MINT);
    set_win_tile_xy(12,0,MINT|0x20);
    set_win_tile_xy(6,1,WHITE|0x20);
    set_win_tile_xy(19,1,6);
    VBK_REG=0;
    set_win_tiles(0,0,20,1,dash_head);
    if(RIVALS) {
        window_text(0,0,"GOAL");
        window_text(0,2,"3/4 ");
    }
    clock_face(0,target);
    prevphase=0;
    prevsec=(uint8_t)(timer>>2)-1;
    prevmsg=prevheat=prevspeed=prevplace=prevcombo=255;
}
static const char *const messages[]={
    "","READY  3",">> GO >>","ENGINE COOLING","TAP A OR HOLD B!","HARD LANDING!",
    "CLEAN LANDING","ENGINE COOLED","FINAL LAP","IN MUD","LOOP BONUS","WHEELIE",
    "WHOOPS","SKIMMING WHOOPS","SPEED BOOST","BUMP!","RIVAL DOWN!",
    "DRAFT","DRAFT >","DRAFT READY","SLINGSHOT!","TRIPLE BOOST!"
};
enum { IN_DRAFT=RIVAL_DOWN+1, BUILDING, CHARGED, PASSING, TRIPLE };
// The first four columns are reserved for live position in traffic,
// including during jumps, countdown, cutout and crash recovery.
static void status_line(uint8_t msg) {
    uint8_t row[20], start=RIVALS?4:0;
    memset(row,GLYPH(' '),sizeof(row));
    if(!msg) {
        const char *laptext="LAP 1/2";
        uint8_t x=start?start:1;
        for(uint8_t i=0;i<7;i++) row[x+i]=GLYPH(laptext[i]);
        row[x+4]=GLYPH('0'+lap);
    } else if(msg==FINAL) {
        write_time(split);
        for(uint8_t i=0;i<(start?5:9);i++) row[start+i]=GLYPH("FINAL LAP"[i]);
        for(uint8_t i=0;i<7;i++) row[12+i]=GLYPH(timebuf[i]);
    } else {
        const char *s=messages[msg];
        uint8_t x=(msg==IN_DRAFT || msg==BUILDING)?start:(20+start-strlen(s))>>1;
        while(*s) row[x++]=GLYPH(*s++);
    }
    if(!msg || msg==IN_DRAFT || msg==BUILDING) {
        row[17]=GLYPH('K');row[18]=GLYPH('M');row[19]=GLYPH('H');
        prevspeed=255;
    }
    set_win_tiles(start,2,20-start,1,row+start);
}
void interface(void) BANKED {
    uint8_t tmp[6];
    uint8_t phase=0;
    if(stall || heat>=HEAT_WARNING) {
        // Pulse the bezel and the bar. TEMP is never hidden or replaced.
        if(!prevphase) pulse_start=tick;
        phase=((tick-pulse_start)&16)?1:2;
    }
    if(phase!=prevphase) {
        set_bkg_palette(7,1,dash_temp[phase]);
        prevphase=phase;
    }
    // Six cells with six fill steps each. Cold is solid green. The red
    // region grows from the left and drains as the engine cools.
    uint8_t h=heat/5;
    if(h!=prevheat) {
        prevheat=h;
        for(uint8_t j=0;j<6;j++) {
            tmp[j]=196+(h>6?6:h);
            h=h>6?h-6:0;
        }
        set_win_tiles(7,1,6,1,tmp);
    }
    if(prevsec!=(uint8_t)(timer>>2)) {
        prevsec=(uint8_t)(timer>>2);
        clock_face(13,timer);
    }
    if(RIVALS && prevplace!=place) {
        prevplace=place;
        set_win_tile_xy(0,2,GLYPH('0'+place));
    }
    uint8_t chain=free_boost?3:combo;
    if(chain!=prevcombo) {
        prevcombo=chain;
        for(uint8_t i=0;i<3;i++) tmp[i]=chain>i?222:220;
        set_win_tiles(4,0,3,1,tmp);
    }
    uint8_t msg=stall?ENGINE:ttl?notice:0;
    if(!msg || (msg!=ENGINE && msg!=FINAL && msg!=WRECK && msg!=BUMP && msg!=RIVAL_DOWN && msg!=READY)) {
        if(free_boost) msg=TRIPLE;
        else if(surge) msg=PASSING;
        else if(draft==DRAFT_TICKS) msg=CHARGED;
        else if(draft && (!msg || msg==GO)) msg=draft>=12?BUILDING:IN_DRAFT;
    }
    if(msg!=prevmsg) {
        prevmsg=msg;
        status_line(msg);
    }
    if((!msg || msg==IN_DRAFT || msg==BUILDING) && prevspeed!=HUMAN.v) {
        prevspeed=HUMAN.v;
        uint8_t kph=prevspeed<<1;
        tmp[0]=GLYPH(kph>=100?'1':' ');
        if(kph>=100) kph-=100;
        tmp[1]=GLYPH('0'+kph/10);
        tmp[2]=GLYPH('0'+kph%10);
        set_win_tiles(13,2,3,1,tmp);
    }
    if(state==GRID) set_win_tile_xy(RIVALS?15:13,2,GLYPH(lights>80?'3':lights>40?'2':'1'));
}
static void piece(uint8_t x,uint8_t y,uint8_t tile,uint8_t prop) {
    volatile struct OAM_item_t *p=shadow_OAM+count++;
    p->y=y;p->x=x;p->tile=tile;p->prop=prop|8;
}
static void rider(uint8_t x,uint8_t y,uint8_t pose,uint8_t prop) {
    const uint8_t *tile=rider_tiles[pose];
    // x and y denote the center of the contact patch in screen coordinates.
    uint8_t left=x-4, top=y-8;
    if(prop&S_FLIPX) left+=16;
    if(prop&S_FLIPY) top+=16;
    int8_t dy=(prop&S_FLIPY)?-8:8, dx=(prop&S_FLIPX)?-8:8;
    for(uint8_t row=0;row<3;row++) {
        piece(left,top,*tile++,prop);
        piece(left+dx,top,*tile++,prop);
        piece(left+dx+dx,top,*tile++,prop);
        top+=dy;
    }
}
void lineup(void) BANKED {
    riders_load();
    count=0;
    rider(22,55,12,JET);
    rider(22,87,14,VEX);
    rider(22,119,16,MOSS);
    SHOW_SPRITES;
}
static const uint8_t rotations[]={0,4,5,7,6,3,2,0,0,4,5,7,6,3,2,0};
static void show_bike(Bike *b,uint8_t i,uint8_t x) {
    uint8_t pose=(b->x>>2)&1, prop=i;
    uint8_t y=b->y-(b->z>>4)+1;
    if(!b->air && b->z && (b->angle>=13 || b->angle<=-13)) y+=4;
    if(b->fall) {
        rider(x,y,8,prop);
        if(!i) {
            if(b->fall>60) rider(x-(82-b->fall),y-6,11,0);
            else rider(x-2-(b->fall>>1),y,9+((b->fall>>2)&1),0);
        }
        return;
    }
    int8_t a=b->angle;
    if(b->spin) {
        uint8_t stage=b->spin>>1;
        pose=rotations[stage];
        if(stage>=4 && stage<12) prop|=S_FLIPX|S_FLIPY;
    } else if(a>=5) pose=a>22?6:a>12?3:2;
    else if(a<=-5) pose=a<-22?7:a<-12?5:4;
    if(b->thump && (tick&2)) --y;
    if(!i && stall && !b->air) y-=2;
    if(i && pose<2) pose+=10+(i<<1);
    if(b->guard && (tick&4)) prop=(prop&0xf8)|3;
    rider(x,y,pose,prop);
}
void draw_bikes(void) BANKED {
    uint16_t cam=HUMAN.x+laplen-40;
    uint16_t next=cam>>3;
    if(next!=prevcol) { road(next+31);prevcol=next; }
    roadscroll=(uint8_t)cam;
    skyscroll=(uint8_t)(HUMAN.x>>2);
    count=0;
    show_bike(&HUMAN,0,40);
    uint8_t ground=HUMAN.y-HUMAN.surface_h;
    if(!HUMAN.fall && (lights || (notice==GO && ttl))) {
        // Countdown visible in the player's peripheral vision.
        piece(76,27,128,lights?4:5);
        piece(84,27,lights>80?129:128,lights?4:5);
        piece(92,27,lights>40?129:128,lights?4:5);
        piece(22,ground+3,130,4);
    } else if(HUMAN.air) {
        piece(40,ground+10,108,0);
        piece(48,ground+10,109,0);
    } else if(stall) {
        piece(51,ground+4-((tick>>1)&15),131,6);
        piece(48,ground+4-(((tick>>1)+8)&15),131,6);
    } else if(HUMAN.v>15 && !HUMAN.fall && HUMAN.angle>=-4) {
        piece(28,ground+8,110+((tick>>2)&1),6);
        if(HUMAN.v>34) {
            piece(19,ground+5-(tick&3),110+((tick>>1)&1),6);
            piece(12,ground+6-(tick&7),111,4);
        }
    }
    if(RIVALS) {
        for(uint8_t i=1;i<=3;i++) {
            int16_t sx=40+(int16_t)(bike[i].x-HUMAN.x);
            if(sx>=-10 && sx<172 && count<=31 && bike[i].x<distance) show_bike(bike+i,i,(uint8_t)sx);
        }
    }
    while(count<40) shadow_OAM[count++].y=0;
}
