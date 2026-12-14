#ifndef RETRO_MOTO_H
#define RETRO_MOTO_H
#include <gb/gb.h>
#include <gb/cgb.h>
#include <stdint.h>
#include <string.h>

enum { TITLE, HOME, CHOOSE, HELP, GRID, RACE, PAUSE, FINISH, HANDOFF, EDIT, OPTIONS, CUP_END, MODES };
enum { SOLO, PACK, CUP, VERSUS, DESIGN, GUIDE };
enum { HOME_RACE, HOME_BUILDER, HOME_GUIDE };
enum { FLAT, KICK, TABLE, MUD, ICE, BUMPS, LOOP, GATE, WHOOPS, SPLIT };
enum { FX_NAV=1, FX_OK, FX_BEEP, FX_GO, FX_FALL, FX_THUD, FX_HOT, FX_COOL, FX_LAP, FX_PERFECT, FX_JUMP, FX_WARNING, FX_DRAFT, FX_PASS, FX_TRIPLE };
enum { JET=1, VEX, MOSS };
#define DRAFT_TICKS 24
enum { READY=1, GO, ENGINE, WRECK, SOFT, CLEAN, CHILL, FINAL, DIRT, SPIN, WHEEL, RHYTHM, SKIMMING, SPEED, BUMP, RIVAL_DOWN };
// One heat unit per turbo frame. Warn one second before cutout.
#define HEAT_LIMIT 180
#define HEAT_WARNING (HEAT_LIMIT-60)
#define HEAT_REARM (HEAT_WARNING-24)
#define CUSTOM 10
#define HUMAN (bike[0])
#define RIVALS (race_mode==PACK || race_mode==CUP || (race_mode==DESIGN && save.traffic))
#define GLYPH(c) ((uint8_t)((c)+160u))
#define WHITE 14
#define MINT 15
#define GOLD 13
#define BAND 12

typedef struct {
    uint16_t best[2][11];
    uint8_t music, traffic, custom[4][32], cups;
} Profile;
typedef struct {
    uint16_t x;
    uint8_t frac,v,lane,y,air,spin,skim,fall,guard,lean,thump,surface_h;
    int16_t z, lateral;
    int8_t dz,angle,side;
    uint8_t goal;
} Bike;

extern Profile save;
extern Bike bike[4];
extern uint8_t state, race_mode, course, venue, player2, selected, music, effect, throttle;
extern uint8_t held, tap, tick, track[4][48], span, lap, heat, stall, notice, ttl, lights;
extern uint8_t medal, record, points, cup_round;
extern uint8_t place, winner, combo, free_boost, draft, surge;
extern uint16_t timer, split, first_time, target, distance, laplen;
extern volatile uint8_t roadscroll, skyscroll;
extern uint8_t edit_x, edit_y, tool;
extern char timebuf[8];

void splash(void) BANKED;
void title_wheels(uint8_t frame) BANKED;
void riders_load(void) BANKED;
void lineup(void) BANKED;
void horizon(uint8_t course, uint8_t y) BANKED;
void audio_init(void) BANKED;
void audio_tick(uint8_t song, uint8_t speed, uint8_t fx) BANKED;
void layout(uint8_t index) BANKED;
void load_profile(void) BANKED;
void commit(void) BANKED;
void garage_tick(void) BANKED;
void garage_show(void) BANKED;
void race_reset(void) BANKED;
void ride(void) BANKED;
void race_view(void) BANKED;
void draw_bikes(void) BANKED;
void interface(void) BANKED;
void scene(uint8_t s) BANKED;
void menu_tick(void) BANKED;
void menu_draw(void) BANKED;
void guide_draw(uint8_t guidepage) BANKED;
uint8_t guide_sound_input(void) BANKED;
void load_art(void) BANKED;
void clear_view(void) BANKED;
void write_time(uint16_t frames) BANKED;
void patch_strip(uint8_t tile,uint8_t x,uint8_t y) BANKED;
void update_target(void) BANKED;
void announce(uint8_t id,uint8_t duration,uint8_t sfx) BANKED;
#endif
