/* SPDX-License-Identifier: GPL-3.0-only */
#ifndef GAME_H
#define GAME_H
#include <stdint.h>
enum { SW=375, SH=320, KEY_RETURN=170, KEY_CENTRE=218, KEY_NEXT=223, KEY_PREV=222, HEARTS=5, HYPE=23 };
typedef uint32_t u32;
enum { ST_TITLE, ST_CITY, ST_INTRO, ST_PLAY, ST_BANISH, ST_MATCH, ST_FINISH, ST_WIN, ST_HURT, ST_CRACK, ST_SOLO, ST_DIG };   /* the last two: the games between records */
enum { M_PULL, M_PINK, M_CAST, M_WARN, M_RED };   /* what the demon is up to */
enum { SND_GROWL=1, SND_CAST, SND_HIT, SND_HURT, SND_WARN, SND_CRACK, SND_WIN, SND_SCREAM, SND_TICK, SND_TOCK, SND_BANISH,
    SND_FLIP, SND_GRAB, SND_MURMUR, SND_ROAR, SND_CLAW, SND_BLOCK, SND_SUCCESS, SND_DEATH, SND_STOP=-1 };
enum { CLAW_NONE, CLAW_UP, CLAW_OFF };             /* an arm: at rest, wiggling its claws, knocked away */
enum { SO_INTRO, SO_WATCH, SO_TURN, SO_RESULT, SO_NUTS };   /* the solo: the record plays a pattern, you play it back, four times, then anything goes */
enum { MOVES=7, ROUNDS=4 };
typedef struct {
    int state, mode, paused, row, wheel_row;
    float t, clock, end_t, mode_t;
    float out, push, charge, need;    /* how far out; a jump or a drop on its way; spinning since the last pink, and how much brings the next */
    float from, jump_t;               /* the bar flashes from here, for this long */
    float slow_t, ease_t, rest_t;     /* a hit makes it sink slowly for this long; just after a red; no pink for this long */
    int claw, claw_s, chain, chained; /* the arm that is up to something, 0 left 1 right; how many more follow */
    float claw_t, claw_p;             /* until the next claw; what is left of this one */
    int swear[3], bub_s; float bub_t, burst_t;
    float dark;                       /* the city, 1 is black */
    float tension, vel, idle;         /* vel: wheel units/s, + is anticlockwise */
    float attack_t, safe_t, fizzle;   /* until the next red attack, no more damage, a mistimed press */
    int you, sym;
    float cast;                       /* seconds since the symbol was begun, < 0 for none */
    int set, order[6], target, pick, wheel_acc, late;   /* the matching round */
    float scroll, match_t, wrong_t, mist;
    float flash, swipe, shake, hand, hand_d, lift;
    u32 flash_c, seed;
    int level;                        /* 0 easy 1 normal 2 hard */
    int lvl, best, city, choice, who, menu;  /* choice: 0 random, 1..4; menu: the end screen's row */
    int sound;                        /* 0 on, 1 effects only, 2 none */
    int hearts0, gained;              /* hearts as this record began; the last banishing gave one */
    int combo, mood, desperate_red;   /* mood: 0 itself, 1 pleased, 2 furious */
    float zone_t, mood_t;             /* time spent near the limit */
    float left, hype, over;           /* the games between records: seconds left, 0..1, seconds since it ended (< 0: not yet) */
    float travel; int dir;            /* the solo: how far this stroke has gone, and which way, 1 is clockwise */
    int ph, b0, round, n, got, pat[MOVES], res[MOVES], total, drums;   /* its part, the beat it began on, the pattern: 1 right -1 left; 1 a match 2 a miss */
    float at_b[MOVES], done_t[MOVES], limit, cheer;
    int haunted, at, won;             /* the dig: the record to find, the one in front */
    float place, sorry;               /* the dig: at, on its way; a wrong grab */
    int order2[32];
    float run_t, dim, settle;         /* seconds in this level; the lights; since the city choice moved */
    int song, song_pos;               /* the one asked for; its place, from the platform */
    int song_changed, rewind, save;   /* outputs */
    int delay, delay_ms;              /* sound delay choice, real buffer */
    int fps10, draw_ms10, sound_ok;
    int snd, snd2, motor, tempo, delay_changed;    /* outputs, taken by the platform; motor, tempo: 1/1024 of normal */
    int hits, misses, burns, wrong, lates, blocks, swiped, digs, solos, right_moves;   /* for the checks */
} Game;
extern const int delay_ms[4];
void game_init(Game *, u32 seed);
void game_key(Game *, int code, int down);
/* wheel: units turned since the last frame, + anticlockwise */
void game_tick(Game *, float dt, int wheel);
/* what the sound should be: 0 the song and scratches, 1 the song alone, 2 a solo, 3 the record shop, 4 a solo on hold, 5 a solo playing itself */
int game_audio(const Game *);
void game_draw(const Game *, u32 *buf, int pos);
#endif
