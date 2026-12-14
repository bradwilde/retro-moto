#pragma bank 255
#include "moto_ui.h"

static const char *const venue_names[]={"SUNSPOKE","PINECREST","NEON PIER","EMBER PASS","SKYWAY"};
static const char *const mode_names[]={"TIME TRIAL","RIVAL RACE","MOTO CUP","TWO PLAYER"};
static const char *const home_names[]={"RACE","TRACK BUILDER","RIDER GUIDE"};
static const char *const pause_items[]={"RESUME","RESTART","LEAVE RACE"};
static const char *const medallist[]={"NO MEDAL","3RD  BRONZE","2ND  SILVER","1ST  GOLD"};
static const char *const podium[]={"","1ST PLACE","2ND PLACE","3RD PLACE","4TH PLACE"};
static const char *const awards[]={"NO MEDAL","BRONZE MEDAL","SILVER MEDAL","GOLD MEDAL"};
static const char *const winners[]={"YOU WIN!","JET WINS","VEX WINS","MOSS WINS"};
static uint8_t guidepage, wait_for_result;
static void head(const char *title) {
    band(0,BAND);
    ink(0,0,BAND,"@@");
    ink(18,0,BAND,"@@");
    mid(0,BAND,title);
}
static void line_time(uint8_t row,const char *title,uint16_t f,uint8_t attr) {
    ink(1,row,attr,title);
    write_time(f);
    // Only an empty record is missing. The countdown clock starts at zero.
    ink(12,row,WHITE,!f && state==CHOOSE?"-:--.--":timebuf);
}
static void item(uint8_t i) {
    uint8_t y=(state==HOME?8:state==MODES?7:6)+i*2;
    const char *label=state==HOME?home_names[i]:state==MODES?mode_names[i]:pause_items[i];
    uint8_t color=selected==i?BAND:WHITE;
    // Leave a dark margin around the highlighted line.
    VBK_REG=1;
    fill_bkg_rect(1,y,18,1,color);
    VBK_REG=0;
    fill_bkg_rect(1,y,18,1,GLYPH(' '));
    if(selected==i) ink(1,y,color,">");
    mid(y,color,label);
}
static void home_hint(void) {
    band(16,WHITE);
    mid(16,MINT,selected==HOME_RACE?"A MODES   START GO":
        selected==HOME_GUIDE?"A GUIDE + SOUND":"A OPEN    B BACK");
}
static void home(void) {
    head("RETRO MOTO");
    horizon(0,1);
    for(uint8_t i=0;i<3;i++) item(i);
    if(save.music==2) mid(14,GOLD,"SOUND OFF");
    home_hint();
}
static void modes(void) {
    head("RACE");
    horizon(4,1);
    for(uint8_t i=0;i<4;i++) item(i);
    mid(16,MINT,"A PICK    B BACK");
}
static void choose(void) {
    head(mode_names[race_mode]);
    horizon(venue,1);
    uint8_t cup=race_mode==CUP;
    mid(7,WHITE,venue_names[venue]);
    // The two arrow pairs show which direction changes each value.
    ink(2,cup?9:7,MINT,"<");
    ink(17,cup?9:7,MINT,">");
    if(cup) {
        mid(9,GOLD,course>=5?"PRO CUP":"OPEN CUP");
        mid(12,WHITE,"5 ROUNDS");
    } else {
        ink(2,9,MINT,"[");
        ink(17,9,MINT,"]");
        mid(9,GOLD,course>=5?"PRO":"OPEN");
        line_time(11,"TARGET",target,MINT);
        uint16_t best=save.best[RIVALS?1:0][course];
        line_time(12,"BEST",best,MINT);
        if(best && best<=target) {
            ink(6,12,GOLD,best<=target-480?"GOLD":best<=target-240?"SILV":"BRNZ");
        }
    }
    if(race_mode==PACK || cup) mid(14,GOLD,"DRAFT THEN SWITCH");
    mid(16,MINT,race_mode==VERSUS?"A PLAYER 1  B BACK":"A RACE    B BACK");
}
static void result(void) {
    head(race_mode==DESIGN?"CUSTOM":venue_names[venue]);
    horizon(venue,1);
    if(race_mode==VERSUS && player2) {
        mid(7,GOLD,first_time==timer?"DRAW":timer<first_time?"PLAYER 2 WINS":"PLAYER 1 WINS");
        line_time(9,"PLAYER 1",first_time,MINT);
        line_time(10,"PLAYER 2",timer,MINT);
        line_time(12,"QUALIFY",target,GOLD);
    } else {
        if(RIVALS) {
            if(race_mode==PACK) {
                mid(6,MINT,winners[winner]);
                mid(7,GOLD,podium[place]);
                mid(8,WHITE,awards[medal]);
            } else {
                mid(6,MINT,podium[place]);
                mid(7,GOLD,awards[medal]);
            }
        } else mid(7,GOLD,race_mode==VERSUS?"PLAYER 1":medallist[medal]);
        line_time(race_mode==PACK?10:9,"TIME",timer,WHITE);
        line_time(race_mode==PACK?11:10,"QUALIFY",target,MINT);
        line_time(race_mode==PACK?12:11,"LAP 1",split,MINT);
        line_time(race_mode==PACK?13:12,"LAP 2",timer-split,MINT);
    }
    if(record) mid(14,GOLD,"* PERSONAL BEST *");
    else if(race_mode==CUP) { ink(3,14,MINT,"CUP ROUND");num(13,14,WHITE,cup_round+1); }
    if(race_mode==VERSUS && !player2) mid(16,WHITE,"A PASS TO PLAYER 2");
    else if(race_mode==CUP && medal) mid(16,WHITE,"A NEXT    B EXIT");
    else mid(16,WHITE,race_mode==DESIGN?"A AGAIN    B EDIT":"A AGAIN    B BACK");
}
void menu_draw(void) BANKED {
    switch(state) {
    case HOME: home();break;
    case MODES: modes();break;
    case CHOOSE: choose();break;
    case HELP:
        head("RIDER GUIDE");
        guide_draw(guidepage);
        break;
    case OPTIONS: garage_show();break;
    case PAUSE:
        head("PAUSED");
        mid(3,GOLD,course==CUSTOM?"CUSTOM":venue_names[venue]);
        for(uint8_t j=0;j<3;j++) item(j);
        line_time(13,"TIME",timer,MINT);
        mid(16,WHITE,"A PICK    B RESUME");
        break;
    case FINISH: wait_for_result=16;result();break;
    case HANDOFF:
        head("TWO PLAYER");
        horizon(venue,1);
        mid(8,GOLD,"PASS TO PLAYER 2");
        line_time(11,"TO BEAT",first_time,MINT);
        mid(15,WHITE,"A READY");
        break;
    case CUP_END:
        head("CUP COMPLETE");
        horizon(4,1);
        mid(7,GOLD,points>=13?"*** CHAMPION ***":"* FINISHER *");
        mid(9,WHITE,"5 ROUNDS CLEARED");
        ink(3,11,MINT,"POINTS");
        num(11,11,GOLD,points);
        ink(13,11,WHITE,"/15");
        ink(3,13,MINT,"CUPS WON");
        num(12,13,GOLD,save.cups>99?99:save.cups);
        mid(15,MINT,"A RACE MODES");
        break;
    }
}
static void start_race(void) {
    race_reset();
    scene(GRID);
    effect=FX_BEEP;
}
static void exit_race(void) {
    selected=race_mode;
    player2=0;
    if(race_mode==DESIGN) scene(EDIT);
    else if(race_mode==CUP) { course=course>=5?5:0;update_target();scene(CHOOSE); }
    else scene(CHOOSE);
}
static void browse(uint8_t n) {
    uint8_t old=selected;
    if(tap&J_UP) selected=selected?selected-1:n-1;
    if(tap&J_DOWN) selected=(selected+1==n)?0:selected+1;
    if(old!=selected) {
        item(old);item(selected);effect=FX_NAV;
        if(state==HOME) home_hint();
    }
}
void menu_tick(void) BANKED {
    uint8_t ok=tap&(J_A|J_START);
    if(ok) effect=FX_OK;
    else if(tap & (J_UP|J_DOWN|J_LEFT|J_RIGHT|J_B)) effect=FX_NAV;
    switch(state) {
    case TITLE:
        if (!(tick & 3u)) title_wheels(tick);
        if(ok) {selected=0;scene(HOME);}
        break;
    case HOME:
        browse(3);
        if(tap&J_B) scene(TITLE);
        else if(ok) {
            if(selected==HOME_RACE) {
                if(tap&J_START) {
                    // One-button shortcut from the default home selection.
                    race_mode=SOLO;
                    course=cup_round=points=player2=0;
                    start_race();
                } else { selected=SOLO;scene(MODES); }
            } else if(selected==HOME_BUILDER) {
                race_mode=DESIGN;
                edit_x=1;edit_y=2;tool=1;
                scene(EDIT);
            } else {
                race_mode=GUIDE;
                guidepage=0;
                scene(HELP);
            }
        }
        break;
    case MODES:
        browse(4);
        if(tap&J_B) {selected=HOME_RACE;scene(HOME);}
        else if(ok) {
            race_mode=selected;
            player2=course=0;
            update_target();
            scene(CHOOSE);
        }
        break;
    case HELP:
        if(!guidepage && guide_sound_input()) break;
        if(tap&J_B) scene(HOME);
        else if(ok || tap&(J_RIGHT|J_DOWN)) {
            if(++guidepage==5) scene(HOME); else scene(HELP);
        } else if(tap&(J_LEFT|J_UP)) {guidepage=guidepage?guidepage-1:4;scene(HELP);}
        break;
    case CHOOSE:
        if(tap&J_B) {selected=race_mode;scene(MODES);}
        else if(ok) {cup_round=points=player2=0;start_race();}
        else if(tap&(J_LEFT|J_RIGHT|J_UP|J_DOWN|J_SELECT)) {
            effect=FX_NAV;
            if((tap&(J_UP|J_DOWN|J_SELECT)) || race_mode==CUP) course=course>=5?course-5:course+5;
            else {
                uint8_t base=course>=5?5:0;
                if(tap&J_RIGHT) course=venue==4?base:course+1;
                else course=venue?course-1:base+4;
            }
            update_target();scene(CHOOSE);
        }
        break;
    case PAUSE:
        browse(3);
        if((tap&J_B) || (ok && !selected)) scene(lights?GRID:RACE);
        else if(ok && selected==1) start_race();
        else if(ok) exit_race();
        break;
    case FINISH:
        // A last-second turbo press must not dismiss the results.
        if(wait_for_result) { --wait_for_result;break; }
        if(tap&J_B) exit_race();
        else if(ok) {
            if(race_mode==CUP && medal) {
                if(++cup_round==5) scene(CUP_END);
                else {++course;start_race();}
            } else if(race_mode==VERSUS && !player2) {
                player2=1;first_time=timer;scene(HANDOFF);
            } else {player2=0;start_race();}
        }
        break;
    case HANDOFF:
        if(ok) start_race();
        else if(tap&J_B) exit_race();
        break;
    case CUP_END:
        if(ok || tap&J_B) {selected=CUP;scene(MODES);}
        break;
    }
}
