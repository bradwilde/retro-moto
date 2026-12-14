#pragma bank 255
#include "moto.h"
#include "interrupts.h"

Profile save;
Bike bike[4];
uint8_t state,race_mode,course,venue,player2,selected,music,effect,throttle;
uint8_t held,tap,tick,track[4][48],span,lap,heat,stall,notice,ttl,lights;
uint8_t medal,record,points,cup_round;
uint16_t timer,split,first_time,target,distance,laplen;
volatile uint8_t roadscroll,skyscroll;
uint8_t edit_x,edit_y,tool;
char timebuf[8];

// The skyline scrolls independently. Save a single row before the LCD
// turns on, so a callout can cover it briefly without consuming sprites.
static uint8_t skyrow[32], skyattr[32], last_sign, last_col, cleared;
static void init_board(void) {
    VBK_REG=0;
    memcpy(skyrow,(const uint8_t*)0x9840,32);
    VBK_REG=1;
    memcpy(skyattr,(const uint8_t*)0x9840,32);
    VBK_REG=0;
    last_sign=0;
    if(state==GRID) cleared=0;
}
static void track_board(void) {
    uint8_t sign=0, len=0;
    uint8_t line[32], attr[32];
    const char *text="";
    if(stall) {
        sign=1; len=11; text=" OVER HEAT ";
        cleared=40;
    } else if(cleared) {
        --cleared;
        sign=2; len=6; text="  GO  ";
    } else if(notice==FINAL && ttl) {
        sign=3; len=9;
        write_time(split);
        text=timebuf;
    } else if(state==RACE && timer>=40 && timer<126 && save.best[RIVALS?1:0][course]) {
        sign=4; len=13;
        write_time(save.best[RIVALS?1:0][course]);
        text=" BEST ";
    }
    // Round to the nearest map column and allow the sign to wrap.
    uint8_t x=((skyscroll+4)>>3)+10-(len>>1);
    if(last_sign==sign && (!sign || last_col==x)) return;
    last_sign=sign; last_col=x;
    memcpy(line,skyrow,32);
    memcpy(attr,skyattr,32);
    for(uint8_t j=0;j<len;j++) {
        uint8_t k=(x+j)&31;
        char c=sign==4 && j>=6 ? timebuf[j-6] :
               sign==3 ? (j==0 || j==8 ? ' ' : timebuf[j-1]) : text[j];
        line[k]=GLYPH(c);
        attr[k]=WHITE;
    }
    set_bkg_tiles(0,2,32,1,line);
    VBK_REG=1;set_bkg_tiles(0,2,32,1,attr);VBK_REG=0;
}

// Switch the horizontal offset in HBlank after the skyline. Vertical
// blank switches it back, leaving the fixed instrument panel to the window.
static void scenery(void) NONBANKED {
    while (STAT_REG & STATF_BUSY) {}
    SCX_REG=roadscroll;
}
static void sky(void) NONBANKED {
    SCX_REG=skyscroll;
}
void clear_view(void) BANKED {
    IE_REG=VBL_IFLAG;
    DISPLAY_OFF;
    LCDC_REG=LCDCF_WIN9C00|LCDCF_BG8000|LCDCF_BGON|LCDCF_OBJ8;
    VBK_REG=0;
    skyscroll=roadscroll=SCX_REG=SCY_REG=0;
    WX_REG=7;
    WY_REG=120;
    for(uint8_t i=0;i<40;i++) shadow_OAM[i].y=0;
    fill_bkg_rect(0,0,32,18,GLYPH(' '));
    VBK_REG=1;
    fill_bkg_rect(0,0,32,18,WHITE);
    VBK_REG=0;
}

void scene(uint8_t s) BANKED {
    state=s;
    tick=0;
    throttle=0;
    clear_view();
    if(s==TITLE) {
        splash();
    } else {
        load_art();
        if(s==GRID || s==RACE) {
            race_view();
            init_board();
            draw_bikes();
            track_board();
            interface();
            LYC_REG=31;
            STAT_REG=STATF_LYC;
            IF_REG=0;
            IE_REG=VBL_IFLAG|LCD_IFLAG;
            SCX_REG=skyscroll;
            SHOW_WIN; SHOW_SPRITES;
        } else if(s==EDIT) {
            garage_show();
        } else menu_draw();
    }
    DISPLAY_ON;
}

void update_target(void) BANKED {
    // Whole race, two laps, indexed separately for each pro layout.
    static const uint8_t seconds[]={39,42,45,49,54,33,36,40,44,47,40};
    venue=course>=5?course-5:course;
    if(course==CUSTOM) venue=0;
    target=(uint16_t)seconds[course]*60u;
}
void write_time(uint16_t f) BANKED {
    uint16_t sec=f/60u;
    uint8_t cs=((uint16_t)(f%60u)*5u)/3u;
    timebuf[0]='0'+(uint8_t)(sec/60u);
    sec%=60;
    timebuf[1]=':';
    timebuf[2]='0'+sec/10;
    timebuf[3]='0'+sec%10;
    timebuf[4]='.';
    timebuf[5]='0'+cs/10;
    timebuf[6]='0'+cs%10;
    timebuf[7]=0;
}
void announce(uint8_t id,uint8_t duration,uint8_t sfx) BANKED {
    notice=id;ttl=duration;effect=sfx;
}
void moto_init(void) BANKED {
    remove_LCD_ISRs();
    CRITICAL {
        IE_REG=VBL_IFLAG;
        remove_VBL(VBL_isr);
        add_VBL(sky);
        add_LCD(scenery);
        ENABLE_OAM_DMA;
    }
    audio_init();
    load_profile();
    held=joypad();
    scene(TITLE);
    for(;;) {
        vsync();
        ++tick;
        uint8_t pad=joypad();
        tap=pad&~held;
        held=pad;
        effect=0;
        if(state==RACE || state==GRID) ride();
        else if(state==EDIT || state==OPTIONS) garage_tick();
        else menu_tick();
        if(state==GRID || state==RACE) {
            draw_bikes();
            track_board();
            interface();
        }
        music=(state==RACE || state==GRID)?2:
            ((state==FINISH && medal)||state==CUP_END)?3:state==PAUSE?0:1;
        if(!save.music && state!=PAUSE) music=4;
        audio_tick(save.music==2?0:music,throttle,effect);
    }
}
void moto_update(void) BANKED { /* The MOTO scene owns the synchronous frame loop. */ }
