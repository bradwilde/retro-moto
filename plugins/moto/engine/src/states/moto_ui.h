#ifndef MOTO_UI_H
#define MOTO_UI_H
#include "moto.h"
static inline void ink(uint8_t x,uint8_t y,uint8_t attr,const char *s) {
    uint8_t line[20], i=0;
    while(*s && x+i<20) line[i++]=GLYPH(*s++);
    if(!i) return;
    VBK_REG=1;
    fill_bkg_rect(x,y,i,1,attr);
    VBK_REG=0;
    set_bkg_tiles(x,y,i,1,line);
}
static inline void mid(uint8_t y,uint8_t attr,const char *s) {
    ink((20u-(uint8_t)strlen(s))>>1,y,attr,s);
}
static inline void band(uint8_t y,uint8_t attr) {
    VBK_REG=1;
    fill_bkg_rect(0,y,20,1,attr);
    VBK_REG=0;
    fill_bkg_rect(0,y,20,1,GLYPH(' '));
}
static inline void num(uint8_t x,uint8_t y,uint8_t attr,uint8_t n) {
    char nn[3];
    nn[0]='0'+n/10u;nn[1]='0'+n%10u;nn[2]=0;
    ink(x,y,attr,nn);
}
#endif
