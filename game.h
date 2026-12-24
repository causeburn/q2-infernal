/* SPDX-License-Identifier: GPL-3.0-only */
#ifndef GAME_H
#define GAME_H
#include <stdint.h>
enum { SW=375, SH=320, KEY_RETURN=170, KEY_CENTRE=218, KEY_NEXT=163, KEY_PREV=165, HEARTS=8, DEMON=10 };
typedef uint32_t u32;
enum { ST_TITLE, ST_CITY, ST_INTRO, ST_PLAY, ST_BANISH, ST_MATCH, ST_FINISH, ST_WIN, ST_HURT, ST_CRACK };
enum { M_PULL, M_PINK, M_CAST, M_WARN, M_RED };   /* what the demon is up to */
enum { SND_GROWL=1, SND_CAST, SND_HIT, SND_HURT, SND_WARN, SND_CRACK, SND_WIN, SND_SCREAM, SND_TICK, SND_TOCK, SND_BANISH };
typedef struct {
    int state, mode, paused, row, wheel_row;
    float t, clock, end_t, mode_t;
    float out, lock, expose;          /* how far out, the last symbol's hold, where it is next exposed */
    float tension, vel, idle;         /* vel: wheel units/s, + is anticlockwise */
    float attack_t, safe_t, fizzle;   /* until the next red attack, no more damage, a mistimed press */
    int you, demon, sym;
    float cast;                       /* seconds since the symbol was begun, < 0 for none */
    int set, order[6], target, pick, wheel_acc, late;   /* the matching round */
    float scroll, match_t, wrong_t, mist;
    float flash, swipe, shake, hand, hand_d, lift;
    u32 flash_c, seed;
    int level;                        /* 0 easy 1 normal 2 hard */
    int lvl, best, city, choice, who, menu, told;  /* choice: 0 random, 1..4; menu: the end screen's row */
    int sound;                        /* 0 on, 1 effects only, 2 none */
    float run_t, dim, settle;         /* seconds in this level; the lights; since the city choice moved */
    int song, song_pos;               /* the one asked for; its place, from the platform */
    int song_changed, rewind, save;   /* outputs */
    int delay, delay_ms;              /* sound delay choice, real buffer */
    int fps10, draw_ms10, sound_ok;
    int snd, motor, tempo, delay_changed;    /* outputs, taken by the platform; motor, tempo: 1/1024 of normal */
    int hits, misses, burns, wrong, lates;          /* for the checks */
} Game;
extern const int delay_ms[4];
void game_init(Game *, u32 seed);
void game_key(Game *, int code, int down);
/* wheel: units turned since the last frame, + anticlockwise */
void game_tick(Game *, float dt, int wheel);
void game_draw(const Game *, u32 *buf, int pos);
#endif
