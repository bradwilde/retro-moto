#pragma bank 255
#include "moto_ui.h"

// Only the first guide page can edit audio. The mixer previews the RAM
// value immediately. No other command can save a profile during a preview.
static uint8_t editing_sound, original_sound;
static void sound_row(void) {
    const char *name=save.music==2?"SOUND OFF":save.music?"MUSIC + FX":"FX ONLY";
    band(13,WHITE);
    band(14,WHITE);
    band(16,WHITE);
    if(editing_sound) {
        ink(1,13,BAND,"<                >");
        mid(13,BAND,name);
        mid(14,MINT,"LEFT/RIGHT CHANGE");
        mid(16,GOLD,"A SAVE    B CANCEL");
    } else {
        ink(1,13,MINT,"AUDIO");
        ink(8,13,WHITE,name);
        mid(14,GOLD,"DOWN TO EDIT SOUND");
        mid(16,GOLD,"A NEXT    B BACK");
    }
}

uint8_t guide_sound_input(void) BANKED {
    if(!editing_sound) {
        if(!(tap&J_DOWN) || (tap&(J_B|J_A|J_START))) return 0;
        original_sound=save.music;
        editing_sound=1;
    } else if(tap&(J_B|J_UP)) {
        save.music=original_sound;
        editing_sound=0;
    } else if(tap&J_A) {
        editing_sound=0;
        if(save.music!=original_sound) commit();
    } else if(tap&J_RIGHT) {
        save.music=save.music?save.music-1:2;
    } else if(tap&J_LEFT) {
        save.music=save.music==2?0:save.music+1;
    } else return 1;
    sound_row();
    return 1;
}

void guide_draw(uint8_t guidepage) BANKED {
    if(!guidepage) {
        mid(2,GOLD,"01 / THROTTLE");
        ink(1,4,MINT,"A");
        ink(4,4,WHITE,"ACCELERATE");
        ink(1,5,MINT,"B");
        ink(4,5,WHITE,"TURBO");
        ink(1,7,WHITE,"UP/DOWN  MOVE LANE");
        ink(1,8,WHITE,"START    PAUSE");
        ink(1,10,WHITE,"B OFF OR ARROWS");
        ink(1,11,WHITE,"TO COOL THE BIKE.");
        sound_row();
        return;
    } else if(guidepage==1) {
        mid(2,GOLD,"02 / BALANCE");
        ink(1,4,WHITE,"LEFT   NOSE UP");
        ink(1,5,WHITE,"RIGHT  NOSE DOWN");
        ink(1,7,MINT,"MATCH THE SLOPE");
        ink(1,8,WHITE,"3 CLEAN LANDINGS");
        ink(1,9,WHITE,"EARN FREE TURBO.");
        ink(1,11,MINT,"TAP LEFT FOR BUMPS");
        ink(1,12,WHITE,"HOLD TOO LONG AND");
        ink(1,13,WHITE,"YOU FLIP. TAP A OR");
        ink(1,14,WHITE,"HOLD B TO RECOVER.");
    } else if(guidepage==2) {
        mid(2,GOLD,"03 / RACE LINE");
        ink(1,4,MINT,"DRAFT TO PASS");
        ink(1,5,WHITE,"FOLLOW ONE RIDER.");
        ink(1,6,WHITE,"AT DRAFT READY");
        ink(1,7,WHITE,"SWITCH LANES FOR");
        ink(1,8,WHITE,"A SLINGSHOT.");
        ink(1,10,MINT,"LIGHT HITS ARE OK");
        ink(1,11,WHITE,"AVOID HARD HITS.");
        ink(1,12,MINT,"HIT LOOP PADS FAST");
        ink(1,13,WHITE,"TO FLIP AND BOOST.");
        ink(1,14,MINT,"TURBO SKIMS WHOOPS");
    } else if(guidepage==3) {
        mid(2,GOLD,"04 / DASH");
        ink(1,4,MINT,"1/4   RACE PLACE");
        ink(1,5,MINT,"GOAL  BRONZE TIME");
        ink(1,7,WHITE,"TEMP  RED IS HEAT");
        ink(1,8,WHITE,"FLASH? RELEASE B");
        ink(1,10,GOLD,">>>   CLEAN JUMPS");
        ink(1,11,WHITE,"FILL ALL THREE FOR");
        ink(1,12,WHITE,"A 1 SECOND BOOST.");
        ink(1,14,MINT,"SPLIT  1-2 LAUNCH");
    } else {
        mid(2,GOLD,"05 / RIVALS");
        lineup();
        ink(6,4,MINT,"JET");
        ink(6,5,WHITE,"SPRINTS ON");
        ink(6,6,WHITE,"STRAIGHTS");
        ink(6,8,MINT,"VEX");
        ink(6,9,WHITE,"DODGES MUD");
        ink(6,10,WHITE,"AND BUMPS");
        ink(6,12,MINT,"MOSS");
        ink(6,13,WHITE,"FLIES OVER");
        ink(6,14,WHITE,"THE WHOOPS");
    }
    mid(16,GOLD,"A NEXT    B BACK");
}
