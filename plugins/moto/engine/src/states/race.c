#pragma bank 255
#include "moto.h"
#include "elevation.inc"

static uint8_t direction, buffered, boost, last_pad, heat_warned;
static uint8_t cadence, pending_split;
static uint8_t touching, bump_delay;
uint8_t place, winner, combo, free_boost, draft, surge;
static uint8_t draft_id, grace, finished;
static uint16_t last_frame;
static uint8_t lane_y(uint8_t lane) {
    return 66+(lane<<4);
}
void race_reset(void) BANKED {
    update_target();
    if(course==CUSTOM) {
        span=32;
        for(uint8_t j=0;j<4;j++) memcpy(track[j],save.custom[j],32);
    } else layout(course);
    laplen=(uint16_t)span<<6;
    distance=laplen*2+8;
    memset(bike,0,sizeof(bike));
    for(uint8_t i=0;i<4;i++) {
        Bike *b=bike+i;
        b->lane=i? (i==3?3:i-1):2;
        b->x=i==1?24:i==2?16:i==3?2:8;
        b->y=lane_y(b->lane);
        b->goal=b->lane;
        b->lateral=(int16_t)b->y<<4;
    }
    split=timer=heat=stall=throttle=record=medal=boost=buffered=direction=0;
    heat_warned=cadence=pending_split=0;
    touching=bump_delay=0;
    combo=free_boost=draft=draft_id=grace=surge=finished=winner=0;
    place=RIVALS?3:1;
    lap=1;
    last_pad=255;
    lights=120;
    announce(READY,120,FX_BEEP);
}
static void wreck(Bike *b) {
    b->v=b->frac=b->lean=b->air=b->spin=b->skim=b->angle=0;
    b->z=(int16_t)b->surface_h<<4;
    b->goal=b->lane;
    b->side=0;
    b->fall=82;
    b->guard=135;
    if(b==bike) {
        combo=free_boost=draft=surge=grace=0;
        announce(WRECK,82,FX_FALL);
        boost=0;
    }
}
// Lateral positions use sixteenths of a pixel. Riders take six steps
// to reach 12/16 px per frame. The automatic engine cutout has to clear
// all four lanes and reach the shoulder before the cooling timer expires.
#define LANE_ACCEL 2
#define PULLOFF_ACCEL 4
static void glide(Bike *b,uint8_t dest,int8_t accel) {
    int16_t diff=((int16_t)dest<<4)-b->lateral;
    if(!diff) { b->side=0; return; }
    uint16_t dist=diff<0?-diff:diff;
    // Braking distances are the sums of the remaining speed steps.
    // Normalize distance so both acceleration rates use the same curve.
    if(accel==LANE_ACCEL) dist<<=1;
    int8_t speed=dist>60?24:dist>40?20:dist>24?16:dist>12?12:dist>4?8:4;
    if(accel==LANE_ACCEL) speed>>=1;
    if(diff<0) speed=-speed;
    int8_t change=speed-b->side;
    if(change>accel) b->side+=accel;
    else if(change<-accel) b->side-=accel;
    else b->side=speed;
    if((diff>0 && b->side>=diff) || (diff<0 && b->side<=diff)) {
        b->lateral=(int16_t)dest<<4;
        b->side=0;
    } else b->lateral+=b->side;
    b->y=(b->lateral+8)>>4;
    // Dirt and pad contacts switch at the line under the tires.
    b->lane=b->y<74?0:(b->y-58)>>4;
}
// Vex reads the next patch of dirt and takes a clear adjacent lane.
static uint8_t line_cost(uint8_t lane,uint8_t col) {
    uint8_t t=track[lane][col];
    return t==MUD?5:t==BUMPS?4:t==ICE?0:2;
}
static void choose_line(Bike *b,uint8_t id,uint8_t col) {
    if(b->goal!=b->lane) return;
    int16_t gap=(int16_t)(b->x-HUMAN.x);
    if(gap>-24 && gap<24) return;
    if(timer>=180) {
        if(id==VEX) {
            if((cadence&15) || (b->x&63)>40) return;
            if(++col>=span) col=0;
            uint8_t lane=b->lane, best=line_cost(lane,col);
            if(lane && line_cost(lane-1,col)<best) {
                --b->goal;
                best=line_cost(lane-1,col);
            }
            if(lane<3 && line_cost(lane+1,col)<best) b->goal=lane+1;
            else if(b->goal==lane && gap<0 && lane==HUMAN.lane && !(cadence&63)) {
                uint8_t pass=lane?lane-1:1;
                if(line_cost(pass,col)<=best) b->goal=pass;
            }
            return;
        }
        // Jet holds a straight line through sprints. Moss stays low,
        // using the split bypass to set up a run on the rollers.
        if(id==MOSS && b->goal<2 && !(cadence&31)) { ++b->goal;return; }
    }
    if(((cadence+(id<<4))&127u)==0) {
        if(b->goal==3 || (b->goal && (cadence&128))) --b->goal;
        else ++b->goal;
    }
}
static void steer(Bike *b,uint8_t id) {
    if(!id && stall) {
        // Finish any jump before pulling onto the grassy shoulder.
        if(!b->air && !b->surface_h) {
            b->goal=0;
            glide(b,45,PULLOFF_ACCEL);
        }
        return;
    }
    uint8_t col=b->x>>6;
    if(col>=span) col-=span;
    // Lock in the ramp or the bypass as we enter the split.
    if(col<span && track[0][col]==SPLIT && (b->x&63)<28) {
        if((b->goal<2)!=(b->lane<2)) {
            b->goal=b->lane;
            b->side=0;
        }
    } else if(!b->air && b->z<=48) {
        if(id) {
            choose_line(b,id,col);
        } else {
            // A tap requests one lane. A hold extends the target just
            // before braking, so the bike sails through intermediate lanes.
            uint8_t d=buffered?direction:held&(J_UP|J_DOWN);
            int16_t left=((int16_t)lane_y(b->goal)<<4)-b->lateral;
            if(buffered || (left>=-32 && left<=32)) {
                if(d==J_UP && b->goal) --b->goal;
                if(d==J_DOWN && b->goal<3) ++b->goal;
                buffered=0;
            }
        }
    }
    // Most frames have four centered bikes. Only integrate the lateral
    // acceleration for a bike that is actually changing lanes.
    if(b->side || b->y!=lane_y(b->goal)) glide(b,lane_y(b->goal),LANE_ACCEL);
}
static void engine(void) {
    if(tap&(J_UP|J_DOWN)) {
        buffered=17;
        direction=tap&(J_UP|J_DOWN);
    } else if(buffered) --buffered;
    if(free_boost) --free_boost;
    if(surge) --surge;
    boost=(held&J_B) && !free_boost && !stall && !HUMAN.fall;
    if(!boost && heat) --heat;
    if(stall) {
        --stall;
        if(heat && !(stall&1)) --heat;
        if(!stall) {
            heat=0;
            HUMAN.guard=18;
            effect=FX_GO;
        }
    } else if(boost && ++heat>=HEAT_LIMIT) {
        combo=draft=surge=grace=0;
        boost=0;
        stall=94;
        announce(ENGINE,94,FX_HOT);
    }
}
// Seed once from the hardware clock and retain across rematches.
static uint8_t roll_eight(void) {
    static uint16_t rolls;
    if(!rolls) {
        rolls=sys_time^((uint16_t)DIV_REG<<8);
        if(!rolls) rolls=1;
    }
    rolls^=rolls<<7;
    rolls^=rolls>>9;
    rolls^=rolls<<8;
    return rolls & 7u;
}
static uint8_t wheelie_crash(uint8_t error) {
    // Crash odds are 2, 3 or 4 in 8 as the nose rises farther from level.
    uint8_t risk=error>=30?4:error>=25?3:2;
    return roll_eight()<risk;
}
static void landing(Bike *b,uint8_t id,int8_t grade) {
    int8_t delta=b->angle-grade;
    uint8_t wheelie=b->angle>0 && delta>0;
    uint8_t error=delta<0?-delta:delta;
    uint8_t spun=b->spin;
    b->air=b->angle=b->lean=b->spin=0;
    if(!id) {
        if(stall) return;
        if(!spun && error>3) combo=0;
        if(spun) {
            b->v=52;
            heat=heat>40?heat-40:0;
            announce(SPEED,35,FX_PERFECT);
        } else if(error>=21 && !b->guard && (!wheelie || wheelie_crash(error))) {
            wreck(b);
        } else if(error>=9) {
            b->v>>=1;
            b->thump=10;
            announce(SOFT,28,FX_THUD);
        } else if(error<=3) {
            if(b->v<47) b->v+=5;
            heat=heat>10?heat-10:0;
            if(++combo==3) {
                combo=surge=draft=grace=0;
                free_boost=60;
                b->v=52;
                effect=FX_TRIPLE;
                ttl=0;
            } else announce(CLEAN,30,FX_PERFECT);
        } else effect=FX_THUD;
    }
    b->spin=0;
}
static void travel(Bike *b,uint8_t id) {
    if(b->guard) --b->guard;
    if(b->thump) --b->thump;
    if(b->fall) {
        uint8_t recovery=1;
        if(!id) {
            if(tap&J_A) recovery=6;
            else if(held&J_B) recovery=2;
        }
        b->fall=b->fall>recovery?b->fall-recovery:0;
        if(!id) ttl=b->fall;
        return;
    }
    steer(b,id);
    uint8_t cap;
    if(!id) {
        // Leave the slipstream with an actual steering input, never
        // by hitting a lane boundary, coasting, or going over a jump.
        if(grace && b->goal!=b->lane && !b->air && (held&(J_A|J_B))) {
            draft=grace=0;
            surge=42;
            effect=FX_PASS;
            if(b->v<48) b->v=48;
        }
        cap=free_boost?52:surge?(boost?56:48):boost?52:(held&J_A)?(draft>=12?36:32):0;
        // A cutout on a ridge needs enough rolling speed to clear the
        // raised surface. Brake to a stop only after reaching level dirt.
        if(stall) cap=(b->surface_h || b->air) ? 24 : 0;
    }
    else {
        // A short launch phase spreads the pack. Once clear of the gate,
        // the three riders each race their own line and pace.
        int16_t lead=(int16_t)(b->x-HUMAN.x);
        uint8_t pro=(course>=5 && course<CUSTOM)?3:0;
        if(timer<180) {
            cap=27+id*2+pro;
            if(((cadence+(id<<5))&127u)<28) cap+=8;
            if(lead>52+id*14) cap-=10;
            if(lead<-24) cap+=10;
            if(lead<-96) cap=51;
        } else {
            if(id==JET) cap=(cadence&127)<48 && !b->air && !b->surface_h?48:32;
            else if(id==VEX) cap=37;
            else cap=35;
            if(lead<-96) cap+=4;
            cap+=pro;
            if(cap>52) cap=52;
        }
    }
    if(b->v<cap) {
        if(!id && stall) b->v=cap;
        else if(id || boost || free_boost || surge || (cadence&1)) ++b->v;
    } else if(b->v>cap) {
        if(!id && stall) b->v=b->v>3?b->v-3:0;
        else if(cadence&1) --b->v;
    }
    b->frac+=b->v;
    uint8_t step=b->frac>>4;
    b->frac&=15;
    b->x+=step;
    uint8_t col=b->x>>6;
    if(col>=span) col-=span;
    if(col>=span) col=0;
    uint8_t t=track[b->lane][col];
    uint8_t x=b->x&63;
    int16_t g=(int16_t)hill[((uint16_t)t<<6)+x]<<4;
    // A slow bike can roll past the split lip without launching. Keep
    // its previous height and let gravity take over at the vertical edge.
    if(!b->air && t==SPLIT && x>=28 && x<28+step && b->surface_h) {
        b->air=1;
        b->dz=0;
        b->angle=4;
    }
    b->surface_h=g>>4;
    int8_t grade=slope[((uint16_t)t<<6)+x];
    if(b->air) {
        b->z+=b->dz;
        b->dz-=2;
        ++b->air;
        if(b->skim) {
            b->angle=b->dz;
        } else if(b->spin) {
            if(b->spin<31) ++b->spin;
        } else if(!id) {
            if((held&J_LEFT) && b->angle<32) b->angle+=2;
            else if((held&J_RIGHT) && b->angle>-32) b->angle-=2;
            else if(!(b->air&1) && b->angle>-32) --b->angle;
        } else if(!(b->air&1)) --b->angle;
        if(b->z>g || (b->dz>0 && grade<=0)) return;
        b->z=g;
        if(!b->skim) {
            landing(b,id,grade);
            if(!b->fall) b->angle=grade;
            return;
        }
        // A short skip can touch the next roller exactly on its crest.
        // Continue with this step so a fast bike can skim a whole line.
        b->air=b->skim=0;
    }
    b->z=g;
    if(!id && !stall && (held&J_LEFT) && b->v>=14) {
        if(++b->lean>48 && !b->guard) {
            wreck(b);
            return;
        }
        if(b->lean>50) b->lean=48;
    } else if(b->lean) --b->lean;
    b->angle=b->lean>4?6+(b->lean>>1):0;
    if(grade) b->angle=grade;
    if(!step || (!id && stall)) return;
    if(t==KICK || t==TABLE || t==SPLIT) {
        uint8_t lip=t==TABLE?16:24;
        if(x>=lip && x<lip+step && b->v>=15) {
            b->air=1;
            b->dz=(t==TABLE?19:t==SPLIT?17:13)+(b->v>>2);
            b->angle=(t==TABLE?14:15)+(b->lean>>2);
            if(!id) effect=FX_JUMP;
        }
    } else if(t==WHOOPS) {
        if(id==MOSS && b->v>=24 && b->v<46) b->v=46;
        // At cruising speed both wheels trace the rollers. A burst of
        // turbo carries the bike from crest to crest in short free flight.
        uint8_t crest=x<21?9:x<43?30:52;
        if(!id && x<step && (!col || track[b->lane][col-1]!=WHOOPS))
            announce(RHYTHM,55,0);
        if(x>=crest && x<crest+step && b->v>=40) {
            b->air=b->skim=1;
            b->dz=b->v>=48?5:b->v>=43?6:7;
            b->angle=6;
            if(!id && (notice!=SKIMMING || !ttl)) announce(SKIMMING,44,FX_JUMP);
        }
    } else if(t==LOOP && x>=18 && x<18+step && b->v>=28) {
        b->air=b->spin=1;
        b->dz=31;
        if(!id) announce(SPIN,32,FX_JUMP);
    } else if(t==MUD && x>=7 && x<57) {
        if(id==MOSS) { if(b->v>28) b->v-=2; }
        else if(b->v>12) b->v-=b->v>21?4:2;
        if(!id && !b->thump) { b->thump=18;announce(DIRT,20,FX_THUD); }
    } else if(t==ICE && !id && x>9 && x<55 && last_pad!=col) {
        last_pad=col;
        heat=0;
        announce(CHILL,32,FX_COOL);
    } else if(t==BUMPS) {
        uint8_t local=x&31;
        if(local>=14 && local<14+step) {
            if(id || b->lean>=6) {
                b->angle=12;
                if(!id && x<24) announce(WHEEL,32,FX_PERFECT);
            } else {
                if(b->v>16) b->v-=10;
                b->thump=6;
                announce(SOFT,20,FX_THUD);
            }
        }
    }
    if(!id && last_pad!=col) last_pad=255;
}
static void contact(Bike *b,int16_t dx) {
    draft=grace=0;
    // Only a fast, closing wheel-to-wheel hit can knock someone down.
    // A rider crossing alongside, peeling away or matching speed stays up.
    uint8_t closing=(dx>=7 && HUMAN.v>=b->v+8) || (dx<=-7 && b->v>=HUMAN.v+8);
    if(closing) {
        uint8_t roll=roll_eight();
        if(dx>0 && roll<3) {
            wreck(&HUMAN);
            return;
        }
        // If a rival runs into you from behind, you keep your line.
        if(roll<5) {
            wreck(b);
            if(notice!=FINAL || !ttl) announce(RIVAL_DOWN,36,FX_THUD);
            return;
        }
    }
    Bike *faster=HUMAN.v>b->v?&HUMAN:b;
    if(faster->v>4) faster->v-=4;
    faster->thump=6;
    // Don't cover a successful loop on the exact frame its wheels land.
    if(!ttl || (notice!=FINAL && notice!=SPEED)) announce(BUMP,18,FX_THUD);
}
static void slipstream(uint8_t follow) {
    if(HUMAN.fall || stall || free_boost || surge || !(held&(J_A|J_B))) {
        draft=grace=0;
    } else if(follow && HUMAN.goal==HUMAN.lane) {
        if(follow!=draft_id) {
            draft_id=follow;
            draft=grace=0;
        }
        if(draft<DRAFT_TICKS && ++draft==DRAFT_TICKS) effect=FX_DRAFT;
        if(draft==DRAFT_TICKS) grace=36;
    } else if(!grace || !--grace) draft=0;
}
static void opponents(void) {
    if(bump_delay) --bump_delay;
    uint8_t follow=0, nearest=65, rank=1;
    uint16_t best=0;
    for(uint8_t j=1;j<4;j++) {
        Bike *b=bike+j;
        uint8_t bit=1u<<j;
        // A previous finisher always ranks ahead, even if the player
        // rolls farther past the line on the last frame.
        if(finished&bit) { ++rank;continue; }
        travel(b,j);
        int16_t dx=(int16_t)(b->x-HUMAN.x);
        int8_t dy=(int8_t)(b->y-HUMAN.y);
        if(b->x>=distance) {
            // Compare fractional crossing times for same-frame finishes.
            // More of the last step beyond the line means an earlier finish.
            uint16_t over=((b->x-distance)<<4)+b->frac;
            if(HUMAN.x<distance || over*HUMAN.v >
                (((HUMAN.x-distance)<<4)+HUMAN.frac)*b->v) ++rank;
            if(!finished || (best && over*bike[winner].v>(best-1)*b->v)) {
                winner=j;
                best=over+1;
            }
            finished|=bit;
            continue;
        }
        if(dx>0 || (!dx && b->frac>HUMAN.frac)) ++rank;
        if(!b->air && !HUMAN.air && !b->fall && b->v>=20 && HUMAN.v>=20 &&
           dx>=16 && dx<nearest && dy>-5 && dy<5) {
            nearest=dx;
            follow=j;
        }
        // Latch each pair until the bikes separate. One long scrape gets
        // one result, even when another rider is already in the pack.
        if(dx<=-20 || dx>=20 || dy<=-9 || dy>=9) {
            touching&=~bit;
            continue;
        }
        if((touching&bit) || dx<=-13 || dx>=13 || dy<=-4 || dy>=4 ||
           b->air || HUMAN.air || b->x>=distance || HUMAN.x>=distance ||
           b->fall || HUMAN.fall || stall) continue;
        touching|=bit;
        if(bump_delay || b->guard || HUMAN.guard || timer<70) continue;
        bump_delay=30;
        contact(b,dx);
    }
    place=rank;
    if(HUMAN.x>=distance && rank==1) winner=0;
    slipstream(follow);
}
static void qualify(void) {
    uint16_t *pb=&save.best[RIVALS?1:0][course];
    if(timer<=target) {
        if(timer<=target-480) medal=3;
        else if(timer<=target-240) medal=2;
        else medal=1;
    }
    if(!*pb || timer<*pb) { *pb=timer;record=1; }
    if(race_mode==CUP && medal) {
        points+=medal;
        if(cup_round==4 && save.cups<255) ++save.cups;
    }
    if(record || race_mode==CUP) commit();
    scene(FINISH);
}
void ride(void) BANKED {
    if(tap&J_START) {
        selected=0;
        scene(PAUSE);
        return;
    }
    if(state==GRID) {
        if(--lights==80 || lights==40) effect=FX_BEEP;
        if(!lights) {
            state=RACE;
            announce(GO,36,FX_GO);
            last_frame=sys_time;
        }
        return;
    }
    uint16_t elapsed=sys_time-last_frame;
    last_frame=sys_time;
    if(elapsed>4) elapsed=1;
    // The one-digit minute clock saturates. Throttle, drag and opponents
    // must keep advancing even after a long idle on the course.
    cadence+=(uint8_t)elapsed;
    if(timer<35996) timer+=elapsed;
    if(ttl) --ttl;
    engine();
    travel(&HUMAN,0);
    if(RIVALS) opponents();
    throttle=stall||HUMAN.fall?0:HUMAN.v;
    if(HUMAN.x>=laplen+8u && lap==1) {
        lap=2;
        split=timer;
        pending_split=1;
    }
    // Take the split at the line, but let crash/cooling instructions and
    // the 40-frame restart banner finish before announcing the final lap.
    if(pending_split && !stall && !HUMAN.fall) {
        if(effect==FX_GO) pending_split=40;
        else if(!--pending_split) announce(FINAL,72,FX_LAP);
    }
    // Use the heat shown after landing bonuses and cooling strips. Feathering
    // turbo around the warning line should not replay the two-note chime.
    if(heat<HEAT_REARM) heat_warned=0;
    else if(heat>=HEAT_WARNING && !heat_warned && !stall) {
        heat_warned=1;
        effect=FX_WARNING;
    }
    if(HUMAN.x>=distance) qualify();
}
