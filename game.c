/* SPDX-License-Identifier: GPL-3.0-only
 * Infernal Rhythms: rules and drawing. The buffer is the panel's own order:
 * view (x, y) is buf[x * 320 + 319 - y]. */
#include "game.h"
#include "gen/assets.h"
#include "gen/assets2.h"
#include "gen/assets3.h"
#include "gen/assets5.h"
#include "gen/songs.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
const int delay_ms[4] = {6, 12, 23, 46};
static const char *const LEVEL[3] = {"Easy", "Normal", "Hard"}, *const SOUND[3] = {"On", "Effects only", "None"};
static const char *const CITY[5] = {"Surprise me", "Neon Alley", "City Hall", "Sunset Rooftop", "Riverfront"};
/* by difficulty: seconds the demon stays pink, seconds of warning before red, slide back a second */
static const float PINK_T[3] = {1.5f, 1.15f, .8f}, WARN_T[3] = {.85f, .7f, .55f}, SLIDE[3] = {.07f, .1f, .12f};
static const float CLIMB[3] = {.000018f, .000014f, .000013f}, PULL[3] = {.000125f, .000101f, .000092f}, GAP[3] = {1.2f, 1.f, .8f};
/* how long the claws wiggle; how long it sinks slowly after a hit */
static const float CLAW_T[3] = {1.3f, 1.f, .78f}, SLOW_T[3] = {5, 4, 3};
#define OUT_CLAW .32f                    /* its hands are over the edge from here */
#define FREE .985f                       /* all the way out */
#define ZONE .85f                        /* nearly out: the end of the bar is pink, and the claws come fastest */
/* what moves the bar besides spinning: a symbol, more of it for each combo step, a block, a hit on you, a missed pink */
#define UP_HIT .12f
#define UP_COMBO .004f
#define UP_BLOCK .03f
#define DOWN_HURT .05f
#define DOWN_MISS .05f
#define BEAT .45f                        /* of the solo's drums */
#define HIDDEN -.55f                     /* out: nothing shows above the hole */
enum { STEP = 24 };                      /* wheel units to the next symbol */
enum { SAFE_SPEED = 280, NEAR = 205, STILL = 35, COMBO = 5 };   /* wheel units a second; a turn is 200 */
#define DRAW_T .6f                       /* the finger's time over the symbol */
#define TRAIL_T 1.3f                     /* each bit of trail fades over this */
#define CRACK_T .9f                      /* the crack is heard out, then the death sound */
enum { NUTS = 12 };                      /* beats of anything goes */
static float clampf(float v, float a, float b) { return v < a ? a : v > b ? b : v; }
static float rnd(Game *g, float a, float b)
{
    g->seed = g->seed * 1664525u + 1013904223u;
    return a + (b - a) * (float)(g->seed >> 12) / 1048576.f;
}
static void flash(Game *g, u32 c) { g->flash = 1; g->flash_c = c; }
static void hurt(Game *g, int n);
static void block(Game *g, int s);
static void next_pink(Game *g) { g->charge = 0; g->need = rnd(g, .16f, .2f); }
/* Each level is a little harder than the last, down to a floor. */
static float harder(const Game *g, float v, float each, float least)
{
    float k = powf(each, (float)(g->lvl - 1));
    if (k > 2) k = 2;
    return v * (k < least ? least : k);
}
static float match_time(const Game *g) { return harder(g, 8, .95f, .6f); }
static void song(Game *g, int i) { if (g->song != i) { g->song = i; g->song_changed = 1; } else g->rewind = 1; }
/* hearts: how many to begin with */
/* the death sound plays from here until it ends or a new game cuts it off */
static void dead(Game *g) { g->state = ST_HURT; g->end_t = 0; g->menu = 0; g->wheel_acc = 0; g->snd2 = SND_DEATH; }
static void start(Game *g, int lvl, int hearts)
{
    g->snd2 = SND_STOP;
    g->lvl = lvl; g->who = (lvl - 1) % 4;
    if (g->choice) g->city = g->choice - 1;
    else { int old = g->city; do g->city = (int)rnd(g, 0, 3.99f); while (g->city == old); }
    song(g, g->city);
    g->state = ST_INTRO; g->mode = M_PULL; g->t = g->tension = g->end_t = g->run_t = g->dim = 0; g->out = HIDDEN;
    g->you = g->hearts0 = hearts; g->gained = 0; g->combo = 0; g->zone_t = g->mood_t = 0; g->mood = 0; g->swipe = 0; g->cast = -1; g->safe_t = g->fizzle = 0; g->sym = (int)rnd(g, 0, 2.99f);
    g->hits = g->misses = g->burns = 0; g->menu = 0; g->wheel_acc = 0;
    g->slow_t = g->ease_t = g->rest_t = g->claw_p = g->bub_t = g->burst_t = g->push = g->jump_t = g->dark = 0; g->claw = g->chain = g->chained = 0; g->claw_t = 1.5f;
    g->attack_t = rnd(g, 7, 10); g->mist = 0; g->set = -1; next_pink(g);
}
/* The solo, a part at a time; each begins on a beat. */
static int moves(const Game *g, int round)
{
    static const int N[ROUNDS] = {4, 4, 5, 6};
    int n = N[round] + (g->lvl >= 5) + (g->lvl >= 9);
    return n > MOVES ? MOVES : n;
}
static void part(Game *g, int ph, int beat)
{
    g->ph = ph; g->b0 = beat; g->travel = 0; g->dir = 0;
    if (ph == SO_WATCH) {
        float at = 0;
        g->n = moves(g, g->round); g->got = 0;
        for (int i = 0; i < g->n; i++) {                    /* never three the same way running; quicker every round */
            int d = rnd(g, 0, 1) < .5f ? -1 : 1;
            if (i > 1 && g->pat[i - 1] == g->pat[i - 2]) d = -g->pat[i - 1];
            else if (i == g->n - 1 && i > 2 && rnd(g, 0, 1) < .6f) d = -g->pat[i - 1];
            g->pat[i] = d; g->res[i] = 0; g->at_b[i] = at; at += g->round + (i & 1) >= (g->lvl >= 5 ? 1 : 2) ? .5f : 1;
        }
    }
    if (ph == SO_TURN) { static const float K[3] = {1.25f, 1, .85f}; g->limit = harder(g, ((float)g->n * .62f + .9f) * K[g->level], .97f, .75f); }
    if (ph == SO_NUTS) g->left = NUTS * BEAT;
}
/* Between records: a crate to dig through before the even ones, a scratch solo before the odd. */
static void between(Game *g)
{
    g->lvl++; g->hearts0 = g->you; g->over = -1; g->run_t = g->dim = 0; g->flash = g->swipe = g->shake = 0; g->cast = -1; g->wheel_acc = 0; g->won = 0; g->end_t = 0;
    if (g->lvl & 1) {
        g->state = ST_SOLO; g->solos++; g->left = NUTS * BEAT; g->hype = g->cheer = 0; g->round = g->total = 0; g->drums = 0;
        for (int i = 0; i < ROUNDS; i++) g->total += moves(g, i);
        g->ph = SO_INTRO; g->b0 = 0; g->n = 0;
        return;
    }
    g->state = ST_DIG; g->digs++; g->left = harder(g, 15, .94f, .6f); g->at = 0; g->place = 0; g->sorry = 0; g->idle = 9;
    for (int i = 0; i < COVERS; i++) g->order2[i] = i;
    for (int i = COVERS - 1; i > 0; i--) { int j = (int)rnd(g, 0, (float)i + .99f), t = g->order2[i]; g->order2[i] = g->order2[j]; g->order2[j] = t; }
    g->haunted = (int)rnd(g, 5, (float)COVERS - 3.01f);
}
static float intro_time(const Game *g) { return g->sound == 0 ? 6.f : 3.f; }
static void title(Game *g) { g->state = ST_TITLE; g->snd2 = SND_STOP; g->paused = 0; g->mist = 0; g->cast = -1; g->swipe = g->flash = g->shake = 0; }
/* the haunted cover shows its face only while it is on its way over, and hides it better every time */
static float face(const Game *g)
{
    float u = g->place - (float)g->haunted, w = harder(g, .2f, .94f, .55f);
    if (g->won) return clampf(g->over / .55f, 0, 1);
    return u > .04f && u < .97f ? harder(g, 1, .95f, .5f) * expf(-(u - .42f) * (u - .42f) / (w * w)) : 0;
}
static void dig_key(Game *g)
{
    if (g->over >= 0 || g->sorry > 0 || fabsf(g->place - (float)g->at) > .3f) return;
    if (g->at == g->haunted) { g->won = 1; g->over = 0; g->snd = SND_GRAB; return; }
    g->sorry = 1.4f; g->wrong++; g->you--; g->shake = 0; g->snd = SND_HURT;
    if (g->you <= 0) { g->you = 0; g->over = 0; }
}
void game_init(Game *g, u32 seed)
{
    memset(g, 0, sizeof *g);
    g->seed = seed | 1; g->level = 1; g->delay = 2; g->idle = 9; g->motor = g->tempo = 1024; g->cast = -1; g->lvl = 1; g->song = -1;
}
/* left and right on the pad */
static void side(Game *g, int by)
{
    if (g->paused) {
        if (g->row == 1) g->sound = (g->sound + 3 + by) % 3;
        else if (g->row == 2) { g->delay = (g->delay + by) & 3; g->delay_changed = 1; }
        else if (g->row == 3) g->level = (g->level + 3 + by) % 3;
        else return;
        g->save = 1;
    } else if (g->state == ST_TITLE) { g->sound = (g->sound + 3 + by) % 3; g->save = 1; g->snd = SND_TICK; }
    else if (g->state == ST_CITY) { g->choice = (g->choice + 5 + by) % 5; g->settle = 0; g->snd = SND_TICK; }
}
void game_key(Game *g, int code, int down)
{
    if (code == KEY_RETURN && !down) {
        if (g->state == ST_CITY && !g->paused) { title(g); return; }
        g->paused = !g->paused; g->row = 0; g->wheel_row = 0; return;
    }
    if ((code == KEY_NEXT || code == KEY_PREV) && down) { if (g->state == ST_PLAY && !g->paused) block(g, code == KEY_NEXT); else side(g, code == KEY_NEXT ? 1 : -1); return; }
    if (code != KEY_CENTRE || !down) return;
    if (!g->paused) {
        if (g->state == ST_TITLE) { g->state = ST_CITY; g->settle = 0; g->wheel_acc = 0; }
        else if (g->state == ST_CITY) { g->save = 1; start(g, 1, HEARTS); }
        else if (g->state == ST_DIG) dig_key(g);
        else if (g->state >= ST_WIN && g->state <= ST_CRACK && g->end_t > .9f) {
            if (g->menu) title(g);
            else if (g->state == ST_WIN) between(g);
            else start(g, g->lvl, HEARTS);
        }
        else if (g->state == ST_MATCH && g->wrong_t <= 0) {
            if (g->order[g->pick] == g->target) {
                g->state = ST_FINISH; g->end_t = 0; g->cast = 0; g->sym = 3 + g->set * SET_N + g->target; g->snd = SND_CAST;
            } else { g->wrong++; g->wrong_t = 1.1f; g->late = 0; hurt(g, 2); }
        }
        else if (g->state == ST_PLAY && g->mode != M_CAST) {
            if (g->mode == M_PINK && g->fizzle <= 0) { g->mode = M_CAST; g->mode_t = DRAW_T; g->cast = 0; g->snd = SND_CAST; }
            else g->fizzle = .5f;        /* pressed too soon: mashing never lands */
        }
        return;
    }
    if (g->row == 0) g->paused = 0;
    else if (g->row < 4) side(g, 1);
    else if (g->row == 4) { g->paused = 0; start(g, g->state < ST_INTRO ? 1 : g->lvl, g->state < ST_INTRO || g->state == ST_HURT || g->state == ST_CRACK ? HEARTS : g->hearts0); }
    else title(g);
}
static void hurt(Game *g, int n);
static void banish(Game *g) { g->state = ST_BANISH; g->end_t = 0; g->claw = 0; g->push = 0; g->bub_t = 0; g->snd = SND_BANISH; g->mood = 2; g->mood_t = 9; }
static float claw_gap(Game *g)                              /* the higher it is, the more it swipes */
{
    float k = clampf((g->out - OUT_CLAW) / (1 - OUT_CLAW), 0, 1);
    return harder(g, (3.4f - 1.6f * k) * GAP[g->level] * rnd(g, .85f, 1.15f), .97f, .7f) * (g->out >= ZONE ? .65f : 1);
}
static void missed_claw(Game *g) { g->claw = g->chain = g->chained = 0; g->claw_t = claw_gap(g); g->swiped++; hurt(g, 1); }
/* left or right in a fight: knock that claw away. The wrong side is no defence at all. */
static void block(Game *g, int s)
{
    if (g->claw != CLAW_UP) return;
    if (s != g->claw_s) { missed_claw(g); return; }
    g->blocks++; g->claw = CLAW_OFF; g->claw_p = g->chain ? .34f : .55f; g->burst_t = .28f; g->mood = 2; g->mood_t = 1.7f; g->shake = .5f; g->snd = SND_BLOCK; g->snd2 = SND_MURMUR;
    g->bub_t = 1.6f; g->bub_s = s; g->push += UP_BLOCK;
    for (int i = 0; i < 3; i++) { int m, again; do { m = (int)rnd(g, 0, MARKS - .01f); again = 0; for (int j = 0; j < i; j++) again |= g->swear[j] == m; } while (again); g->swear[i] = m; }
    if (g->chain) { g->chain--; g->claw_t = .02f; }
    else { g->claw_t = claw_gap(g); if (g->chained && rnd(g, 0, 1) < .5f) g->attack_t = .3f; g->chained = 0; }
}
static int under(int pos) { long p = pos % TURN; if (p < 0) p += TURN; return (int)(p * 1024 / TURN) + NEEDLE; }
static void deal(Game *g)
{
    int old = g->set;
    do g->set = (int)rnd(g, 0, SETS - .01f); while (g->set == old);
    for (int i = 0; i < SET_N; i++) g->order[i] = i;
    for (int i = SET_N - 1; i > 0; i--) { int j = (int)rnd(g, 0, (float)i + .99f), t = g->order[i]; g->order[i] = g->order[j]; g->order[j] = t; }
    g->target = (int)rnd(g, 0, SET_N - .01f);
    int at = 0;
    while (g->order[at] != g->target) at++;
    g->pick = (at + 2 + (int)rnd(g, 0, SET_N - 3.01f)) % SET_N;     /* never starts on the answer or beside it */
    g->scroll = 0; g->wheel_acc = 0; g->match_t = match_time(g);
}
static void hurt(Game *g, int n)
{
    if (g->state == ST_PLAY) g->push -= DOWN_HURT;
    g->you -= n; g->swipe = 1; g->shake = 1; flash(g, 0xff1830); g->snd = SND_HURT; g->safe_t = 1.1f; g->combo = 0; g->zone_t = 0; g->mood = 1; g->mood_t = 1.7f;
    if (g->you <= 0) { g->you = 0; dead(g); }
}
/* After a pink: a moment's peace, unless it is desperate, when red can come straight after. */
static void recover(Game *g)
{
    if (g->out > .5f && rnd(g, 0, 1) < .4f) { g->attack_t = .25f; g->desperate_red++; }
    else if (g->attack_t < 1.5f) g->attack_t = 1.5f;
}
/* One stroke is one move: ten units or so one way. The same way again takes a pause, or a good deal more. Only the order counts, not the time. */
static void stroke(Game *g, int wheel)
{
    if (!wheel) { if (g->idle > .08f) { g->travel = 0; g->dir = 0; } return; }
    int way = wheel > 0 ? -1 : 1;
    if (way != g->dir) { g->dir = way; g->travel = 0; }
    g->travel += (float)abs(wheel);
    if (g->travel < 10) return;
    g->travel = -60; g->done_t[g->got] = g->run_t;
    if (way == g->pat[g->got]) { g->res[g->got] = 1; g->right_moves++; g->hype = clampf(g->hype + .68f / (float)g->total, 0, 1); }
    else { g->res[g->got] = 2; g->snd = SND_TOCK; }
    g->got++;
}
static int missed(const Game *g) { int m = 0; for (int i = 0; i < g->n; i++) m += g->res[i] != 1; return m; }
static void solo(Game *g, float dt, int wheel, int touch)
{
    float speed = fabsf(g->vel);
    int old = (int)(g->run_t / BEAT), beat = (int)((g->run_t += dt) / BEAT), fresh = beat != old;
    float t = g->run_t - (float)g->b0 * BEAT;
    g->tempo = 1024; g->motor = 0; g->drums = 1; g->cheer *= expf(-dt * 1.6f);
    if (g->over >= 0) { g->motor = touch ? 0 : 1024; g->drums = 0; if ((g->over += dt) > 3) start(g, g->lvl, g->you); return; }
    switch (g->ph) {
    case SO_INTRO: g->motor = 1024; g->drums = 0; if (beat >= 4) part(g, SO_WATCH, beat); break;
    case SO_WATCH: {
        float q = t / BEAT, end = ceilf(g->at_b[g->n - 1] + 1);
        for (int i = 0; i < g->n; i++) { float u = (q - g->at_b[i]) / .42f; if (u > 0 && u < 1) g->motor = (int)((float)g->pat[i] * 4300 * powf(sinf(3.1416f * u), .8f)); }
        if (fresh && q >= (end < 4 ? 4 : end) - .1f) part(g, SO_TURN, beat);
        break; }
    case SO_TURN:
        stroke(g, wheel);
        if (g->got < g->n && t < g->limit) break;
        for (int i = g->got; i < g->n; i++) { g->res[i] = 2; g->done_t[i] = g->run_t; }
        if (!missed(g)) g->cheer = 1; else if (missed(g) == 1) g->cheer = .4f;
        g->ph = SO_RESULT; g->sorry = 0;
        break;
    case SO_RESULT:
        g->sorry += dt;
        if (fresh && g->sorry > .75f) { if (++g->round < ROUNDS) part(g, SO_WATCH, beat); else part(g, SO_NUTS, beat); }
        break;
    default:                                                    /* strokes back and forth count for more than spinning, and all of it double */
        g->motor = touch ? 0 : 1024; g->drums = 2;
        if (wheel) {
            int way = wheel > 0 ? -1 : 1;
            if (way != g->dir) { if (g->travel > 10 && speed > 60) g->hype += .011f; g->dir = way; g->travel = 0; }
            g->travel += (float)abs(wheel);
        }
        if (touch && speed > 60) g->hype += .02f * (speed > 320 ? 1 : speed / 320) * dt;
        g->hype = clampf(g->hype, 0, 1); g->left -= dt;
        if (g->hype >= 1) { g->won = 1; g->over = 0; g->gained = g->you < HEARTS; g->you += g->gained; g->snd2 = SND_ROAR; }
        else if (g->left <= 0) { g->left = 0; g->over = 0; }
    }
}
static void dig(Game *g, float dt, int wheel)
{
    g->run_t += dt; g->motor = g->tempo = 1024; g->sorry -= dt;
    if (g->over >= 0) {
        g->over += dt;
        if (g->you <= 0) { if (g->over > 1.4f) dead(g); }
        else if (g->over > (g->won ? 2.6f : 1.8f)) start(g, g->lvl, g->you);
        return;
    }
    g->wheel_acc -= wheel;
    if (g->sorry > 0) g->wheel_acc = 0;
    while (g->wheel_acc >= STEP) { g->wheel_acc -= STEP; if (g->at < COVERS - 1) g->at++; }
    while (g->wheel_acc <= -STEP) { g->wheel_acc += STEP; if (g->at) g->at--; }
    float was = face(g), d = (float)g->at - g->place, step = (3.2f + 3 * fabsf(d)) * dt; int leaf = (int)floorf(g->place + .5f);
    g->place = fabsf(d) <= step ? (float)g->at : g->place + (d > 0 ? step : -step);
    if ((int)floorf(g->place + .5f) != leaf) g->snd = SND_FLIP;
    if (was < .1f && face(g) >= .1f) g->snd2 = SND_MURMUR;
    float before = g->left; g->left -= dt;
    if (g->left < 4 && ceilf(g->left) != ceilf(before) && !g->snd) g->snd = SND_TOCK;
    if (g->left <= 0) { g->left = 0; g->lates++; g->over = 0; g->you--; g->sorry = 1.8f; g->snd = SND_HURT; if (g->you < 0) g->you = 0; }
}
int game_audio(const Game *g) { return g->state == ST_SOLO ? g->paused ? 4 : g->over < 0 && g->ph < SO_TURN ? 5 : 2 : g->state == ST_DIG ? 3 : g->paused || g->state == ST_CITY || g->state == ST_MATCH || g->state >= ST_FINISH; }
void game_tick(Game *g, float dt, int wheel)
{
    g->clock += dt;
    if (g->paused) {
        g->wheel_row -= wheel;
        while (g->wheel_row > 24) { g->wheel_row -= 24; if (g->row < 5) g->row++; }
        while (g->wheel_row < -24) { g->wheel_row += 24; if (g->row) g->row--; }
        g->motor = g->tempo = 0; g->vel = 0;
        return;
    }
    g->idle = wheel ? 0 : g->idle + dt;
    g->vel += ((float)wheel / dt - g->vel) * (1 - expf(-dt / .07f));
    float speed = fabsf(g->vel);
    int touch = g->idle < .14f, d = g->level;
    /* the hand strokes with the record and re-grabs */
    g->hand += (float)wheel * .3f;
    if (g->hand > 16) g->hand = -16;
    if (g->hand < -16) g->hand = 16;
    if (!touch) g->hand *= expf(-dt * 6);
    g->hand_d += (g->hand - g->hand_d) * (1 - expf(-dt * 22));
    g->lift += ((touch ? 0.f : 1.f) - g->lift) * (1 - expf(-dt * (touch ? 25 : 7)));
    g->flash = clampf(g->flash - dt * 2.5f, 0, 1);
    g->swipe = clampf(g->swipe - dt * 1.45f, 0, 1);
    g->shake = clampf(g->shake - dt * 2.f, 0, 1);
    if (g->cast >= 0 && (g->cast += dt) > DRAW_T + TRAIL_T) g->cast = -1;
    if (g->state == ST_TITLE) { g->tempo = 1024; g->motor = touch ? 0 : 1024; return; }
    if (g->state == ST_CITY) {
        g->motor = g->tempo = 1024; g->run_t += dt; g->wheel_acc -= wheel;
        while (g->wheel_acc >= STEP) { g->wheel_acc -= STEP; side(g, 1); }
        while (g->wheel_acc <= -STEP) { g->wheel_acc += STEP; side(g, -1); }
        float was = g->settle;
        g->settle += dt;
        if (was < .4f && g->settle >= .4f && g->choice && g->song != g->choice - 1) song(g, g->choice - 1);   /* hear it */
        g->dim = 0; g->city = g->choice ? g->choice - 1 : (int)(g->clock / 1.3f) & 3;
        return;
    }
    if (g->mood_t > 0 && (g->mood_t -= dt) <= 0) g->mood = 0;
    if (g->state == ST_SOLO) { solo(g, dt, wheel, touch); return; }
    if (g->state == ST_DIG) { dig(g, dt, wheel); return; }
    g->run_t += dt;
    float dark = g->state == ST_WIN || (g->state == ST_INTRO && g->end_t < intro_time(g) - 2) ? 0.f : 1.f;
    g->dim += (dark - g->dim) * (1 - expf(-dt * 2));
    {   /* and out, a little with every hit, all the way for the banishing; its scream brings them back */
        float want = g->state == ST_FINISH ? g->end_t < DRAW_T + .15f : g->state == ST_BANISH || g->state == ST_MATCH ? 1 : g->state == ST_WIN || g->state == ST_INTRO ? 0 : .88f * powf(clampf(g->out, 0, 1), 1.3f);
        g->dark += (want - g->dark) * (1 - expf(-dt * (g->state == ST_BANISH ? 9.f : 3.6f)));
        if (want >= 1 && g->dark > .985f) g->dark = 1;
        if (want <= 0 && g->dark < .01f) g->dark = 0;
    }
    if (g->state == ST_INTRO) {          /* just the music, then something is wrong with it */
        float left = intro_time(g) - (g->end_t += dt), odd = clampf((2 - left) / 2, 0, 1);
        g->tempo = (int)(1024 * (1 - odd * (.12f + .16f * sinf(g->clock * 9) + .07f * sinf(g->clock * 23))));
        g->motor = touch ? 0 : g->tempo;
        g->out = HIDDEN * (1 - odd * odd * (3 - 2 * odd));
        if (left <= 0) { g->state = ST_PLAY; g->out = 0; g->end_t = 0; g->idle = 9; }
        return;
    }
    if (g->state >= ST_WIN) {
        g->wheel_acc -= wheel;
        if (g->wheel_acc > STEP) { g->wheel_acc = 0; g->menu = 1; }
        if (g->wheel_acc < -STEP) { g->wheel_acc = 0; g->menu = 0; }
        g->end_t += dt; g->motor = g->tempo = g->state == ST_WIN && g->end_t > 4.2f ? 1024 : 0;     /* the success sound has the room to itself */
        if (g->state == ST_CRACK && g->end_t >= CRACK_T && g->end_t - dt < CRACK_T) g->snd2 = SND_DEATH;
        if (g->state == ST_CRACK) g->out = clampf(g->out - dt * .7f, 0, 1);
        return;
    }
    g->t += dt;
    if (g->state == ST_BANISH) {
        g->motor = g->tempo = 0; g->end_t += dt; g->out += (1 - g->out) * (1 - expf(-dt * 7));
        if (g->end_t > 2.1f) { g->state = ST_MATCH; g->out = 1; g->wrong_t = 0; g->wheel_acc = 0; deal(g); }
        return;
    }
    if (g->state == ST_MATCH) {
        g->motor = g->tempo = 300; g->scroll *= expf(-dt * 16);
        if (g->wrong_t > 0) { if ((g->wrong_t -= dt) <= 0) deal(g); return; }
        g->wheel_acc -= wheel;                                  /* clockwise goes right */
        while (g->wheel_acc >= STEP) { g->wheel_acc -= STEP; g->pick = (g->pick + 1) % SET_N; g->scroll += 1; g->snd = SND_TICK; }
        while (g->wheel_acc <= -STEP) { g->wheel_acc += STEP; g->pick = (g->pick + SET_N - 1) % SET_N; g->scroll -= 1; g->snd = SND_TICK; }
        g->scroll = clampf(g->scroll, -1.5f, 1.5f);
        float was = g->match_t;
        g->match_t -= dt;
        if (g->match_t < 3 && ceilf(g->match_t) != ceilf(was)) g->snd = SND_TOCK;
        if (g->match_t <= 0) { g->lates++; g->wrong_t = 1.1f; g->late = 1; hurt(g, 1); }
        return;
    }
    if (g->state == ST_FINISH) {
        float was = g->end_t;
        g->end_t += dt; g->motor = g->tempo = 0;
        if (g->cast < 0) g->cast = -1;
        if (was < DRAW_T && g->end_t >= DRAW_T) { g->snd = SND_SCREAM; flash(g, 0xff1830); }
        if (was < DRAW_T + .5f && g->end_t >= DRAW_T + .5f) g->snd2 = SND_SUCCESS;
        if (g->end_t > DRAW_T) { g->shake = clampf(1.2f - g->mist, 0, 1); if (g->end_t > DRAW_T + .5f) g->mist += dt / 2.3f; }
        if (g->mist >= 1) { g->state = ST_WIN; g->end_t = 0; g->mist = 1; g->menu = 0; g->wheel_acc = 0; g->gained = g->you < HEARTS; g->you += g->gained; if (g->lvl > g->best) { g->best = g->lvl; g->save = 1; } }
        return;
    }
    g->mode_t -= dt; g->safe_t -= dt; g->fizzle -= dt; g->slow_t -= dt; g->ease_t -= dt; g->rest_t -= dt; g->bub_t -= dt; g->burst_t -= dt; g->jump_t -= dt;
    g->tempo = g->mode == M_RED || g->mode == M_WARN ? 420 : 1024;    /* the music sags as it attacks */
    g->motor = touch ? 0 : g->tempo;
    /* pull: either way counts, the same */
    float sink = harder(g, SLIDE[d], 1.04f, 0);
    if (sink > SLIDE[d] * 1.3f) sink = SLIDE[d] * 1.3f;
    if (g->slow_t > 0) sink *= .25f;
    float gentle = SLIDE[d] * (g->slow_t > 0 ? .15f : .25f);       /* when it makes you stop, and for a moment after */
    if (g->mode != M_RED && g->mode != M_CAST) {
        /* close to the limit it comes up faster, and staying there builds a combo; past it there is no more to gain */
        float pull = speed < NEAR ? speed : NEAR + ((speed > SAFE_SPEED ? SAFE_SPEED : speed) - NEAR) * 1.8f;
        if (speed > NEAR && touch && (g->zone_t += dt) > 1.6f) { g->zone_t = 0; if (g->combo < COMBO) g->combo++; }
        pull *= (1 + .12f * (float)g->combo) * dt;
        g->out += pull * harder(g, CLIMB[d], .97f, .9f); g->charge += pull * harder(g, PULL[d], .97f, .9f);
        if (g->mode == M_PULL && speed < 25) g->out -= (g->ease_t > 0 ? gentle : sink) * dt;
    } else if (g->mode == M_RED) g->out -= gentle * dt;
    float move = g->push * (1 - expf(-dt * 11));
    g->push -= move; g->out = clampf(g->out + move, 0, 1);
    if (speed > SAFE_SPEED) g->tension += (.35f + (speed - SAFE_SPEED) / 260) * dt;
    else g->tension -= .45f * dt;
    g->tension = clampf(g->tension, 0, 1);
    if (g->tension >= 1) { g->state = ST_CRACK; g->end_t = 0; g->menu = 0; g->wheel_acc = 0; g->snd = SND_CRACK; flash(g, 0xffffff); return; }
    if (g->claw && (g->claw_p -= dt) <= (g->claw == CLAW_UP ? -.1f : 0)) { if (g->claw == CLAW_OFF) g->claw = CLAW_NONE; else { missed_claw(g); if (g->state != ST_PLAY) return; } }
    switch (g->mode) {
    case M_PULL:
        if (g->out >= FREE && g->claw != CLAW_UP) { banish(g); break; }
        if (g->chained && !g->claw && g->out < OUT_CLAW) g->chain = g->chained = 0;
        if (g->claw) break;                                   /* one thing at a time */
        if (g->out >= OUT_CLAW && (g->claw_t -= dt) <= 0 && (g->chained || g->charge < g->need || g->rest_t > 0)) {
            if (!g->chained && g->lvl >= 3 && rnd(g, 0, 1) < clampf(.35f + .06f * (float)(g->lvl - 3), 0, .7f)) { g->chain = 1 + (g->lvl >= 5 && rnd(g, 0, 1) < .5f); g->claw_s = rnd(g, 0, 1) < .5f; g->chained = 1; }
            else if (g->chained) g->claw_s = !g->claw_s;
            else g->claw_s = rnd(g, 0, 1) < .5f;
            g->claw = CLAW_UP; g->claw_p = harder(g, CLAW_T[d], .97f, .72f); g->snd = SND_CLAW;
            break;
        }
        if (g->chained) break;
        g->attack_t -= dt;
        if (g->charge >= g->need && g->rest_t <= 0) { g->mode = M_PINK; g->mode_t = harder(g, PINK_T[d], .95f, .65f); g->snd = SND_GROWL; }
        else if (g->attack_t <= 0) { g->mode = M_WARN; g->mode_t = harder(g, WARN_T[d], .97f, .85f); g->snd = SND_WARN; }
        break;
    case M_PINK:
        if (g->mode_t <= 0) {
            g->misses++; g->mode = M_PULL; g->push -= DOWN_MISS; g->rest_t = 1;
            next_pink(g); hurt(g, 1); recover(g);
        }
        break;
    case M_CAST:
        if (g->mode_t <= 0) {
            g->hits++; g->from = g->out; g->jump_t = .7f; g->push += UP_HIT + UP_COMBO * (float)g->combo; g->slow_t = harder(g, SLOW_T[d], .96f, 0); if (g->slow_t < 2) g->slow_t = 2;
            g->rest_t = 1; g->mood = 2; g->mood_t = 1.7f; g->sym = (g->sym + 1) % 3; g->mode = M_PULL;
            g->shake = 1; flash(g, 0xff1830); g->snd = SND_HIT; next_pink(g);
            recover(g);
            if (g->claw_t > 1) g->claw_t = 1;                       /* it hits right back */
        }
        break;
    case M_WARN:
        if (g->mode_t <= 0) { g->mode = M_RED; g->mode_t = rnd(g, 1.2f, 2.1f); if (g->safe_t < .15f) g->safe_t = .15f; }
        break;
    case M_RED:
        if (speed > STILL && touch && g->safe_t <= 0) { g->burns++; hurt(g, 1); }
        if (g->mode_t <= 0) { g->mode = M_PULL; g->ease_t = .5f; g->attack_t = harder(g, rnd(g, 8, 14) * GAP[d] * (1.12f - .3f * g->out), .94f, .5f); if (g->out > .5f) { g->attack_t *= .5f; if (g->attack_t < 5.5f) g->attack_t = 5.5f; } }
        break;
    }
}
/* ---------------------------------------------------------------- drawing */
static inline u32 mul(u32 c, unsigned a) /* a 0..256 */
{
    return (((c & 0xff00ff) * a >> 8) & 0xff00ff) | (((c >> 8 & 0xff) * a) & 0xff00);
}
static inline u32 adds(u32 a, u32 b) /* saturating per channel, 24 bit */
{
    u32 rb = (a & 0xff00ff) + (b & 0xff00ff), gg = (a & 0xff00) + (b & 0xff00);
    u32 o = rb & 0x1000100; rb = (rb | (o - (o >> 8))) & 0xff00ff;
    if (gg & 0x10000) gg = 0xff00;
    return 0xff000000 | rb | gg;
}
static inline u32 over(u32 d, u32 s) { return adds(mul(d, 256 - (s >> 24) - (s >> 31)), s & 0xffffff); }
static void rect(u32 *b, int x, int y, int w, int h, u32 c, int al)
{
    int x1 = x + w, y1 = y + h;
    if (x < 0) x = 0;
    if (y < 0) y = 0;
    if (x1 > SW) x1 = SW;
    if (y1 > SH) y1 = SH;
    u32 s = mul(c, (unsigned)al);
    for (; x < x1; x++)
        for (int p = SH - y1; p < SH - y; p++) { u32 *q = b + x * SH + p; *q = al >= 256 ? c | 0xff000000 : adds(mul(*q, 256u - (unsigned)al), s); }
}
static void sprite(u32 *b, const void *data, int X, int P, int W, int N, int dx, int dy)
{
    const u32 *s = data;
    for (int i = 0; i < W; i++) {
        int x = X + i + dx;
        if (x < 0 || x >= SW) continue;
        for (int j = 0; j < N; j++) {
            u32 c = s[i * N + j]; int p = P + j - dy;
            if (c && p >= 0 && p < SH) { u32 *q = b + x * SH + p; *q = over(*q, c); }
        }
    }
}
/* Each letter is stored twice, plain and with an outline round it, so words stay readable over anything. */
typedef struct { const unsigned char *px; const int *tab; int h, mid; } Font;
#define F(n) {a_##n, (const int *)(const void *)a_##n##_t, n##_H, n##_MID}
static const Font HUGE_ = F(fhuge), BIG = F(fbig), MID = F(fmid), SM = F(fsm), TINY = F(ftiny);
static int width(const Font *f, const char *s) { int w = 0; for (; *s; s++) w += f->tab[(*s - 32) * 3 + 2]; return w >> 6; }
static void letters(u32 *b, const Font *f, int x, int y, const char *s, u32 c, int outline)
{
    int fx = x << 6;
    for (; *s; s++) {
        const int *t = f->tab + (*s - 32) * 3; const unsigned char *g = f->px + t[0] + (outline ? t[1] * f->h : 0);
        for (int i = 0; i < t[1]; i++) {
            int X = (fx >> 6) - 4 + i;
            if (X < 0 || X >= SW) continue;
            for (int j = 0; j < f->h; j++) {
                unsigned a = g[i * f->h + j]; int p = SH - y - f->h + j;
                if (a && p >= 0 && p < SH) { u32 *q = b + X * SH + p; a += a >> 7; *q = adds(mul(*q, 256 - a), mul(c, a)); }
            }
        }
        fx += t[2];
    }
}
/* y is the middle of the line */
static void plain(u32 *b, const Font *f, int x, int y, const char *s, u32 c) { letters(b, f, x, y - f->mid, s, c, 0); }
static void text(u32 *b, const Font *f, int x, int y, const char *s, u32 c) { letters(b, f, x, y - f->mid, s, 0x06030c, 1); plain(b, f, x, y, s, c); }
static void right(u32 *b, const Font *f, int x, int y, const char *s, u32 c) { text(b, f, x - width(f, s), y, s, c); }
static void centre(u32 *b, const Font *f, int y, const char *s, u32 c) { text(b, f, (SW - width(f, s)) / 2, y, s, c); }
static void centred(u32 *b, const Font *f, int y, const char *s, u32 c) { plain(b, f, (SW - width(f, s)) / 2, y, s, c); }
/* small pictures were drawn round (100, 100) */
#define AT(b, n, x, y) sprite(b, a_##n, n##_X, n##_P, n##_W, n##_N, (x) - 100, (y) - 100)
static const struct { const unsigned char *bg, *thumb; } CITIES[4] = {{a_bg0, a_thumb0}, {a_bg1, a_thumb1}, {a_bg2, a_thumb2}, {a_bg3, a_thumb3}};
#define D(i) {a_dem##i, a_ext##i, dem##i##_X, dem##i##_P, dem##i##_W, dem##i##_N}
static const struct { const unsigned char *px, *ext; int X, P, W, N; } DEMONS[4][3] = {{D(00), D(01), D(02)}, {D(10), D(11), D(12)}, {D(20), D(21), D(22)}, {D(30), D(31), D(32)}};
static void record(const Game *g, u32 *b, const u32 *base, int pos)
{
    const u32 *t = (const void *)a_disc;
    int rot = under(pos) - NEEDLE, cr = 256;                /* cracks show from here up */
    if (g->state == ST_CRACK) cr = 0;
    else if (g->state == ST_PLAY && g->tension > .15f) cr = 138 - (int)(g->tension * 110);
    int red = g->state == ST_PLAY && (g->mode == M_RED || (g->mode == M_WARN && ((int)(g->clock * 12) & 1)));
    for (int i = 0; i < DISC_N; i++) {
        u32 o = t[2 * i], ar = t[2 * i + 1]; int a = (int)(ar & 1023) + rot, r = (int)(ar >> 16);
        u32 c = base[o];
        if (r == 255) c = ((a & 63) < 14) ? (red ? 0xff1830 : (a & 1023) < 64 ? 0xb6ff28 : 0x9650dc) : 0x140a20;
        else {
            unsigned e = a_envl[a & 1023];
            c = adds(mul(c, 110 + (e * 146u >> 8)), mul(c, e >> 1));
            if (red) {
                unsigned x = c >> 16 & 255, y = c & 255, z = c >> 8 & 255, m = x > y ? x : y;
                if (z > m) m = z;
                m = m * 2 > 255 ? 255 : m * 2;
                c = m << 16 | (m >> 4) << 8 | m >> 3;
            }
            if (a_crack[r * 1024 + (a & 1023)] > cr) c = 0xf4ecff;
        }
        b[o] = c | 0xff000000;
    }
}
typedef struct { const unsigned char *px; short X, P, W, N; } Pic;
#define A(i) {a_arm##i, arm##i##_X, arm##i##_P, arm##i##_W, arm##i##_N}
#define ARM(i) {A(i##0), A(i##1), A(i##2), A(i##3), A(i##4), A(i##5), A(i##6), A(i##7)}
static const Pic ARMS[4][2][WIG + 2] = {{ARM(00), ARM(01)}, {ARM(10), ARM(11)}, {ARM(20), ARM(21)}, {ARM(30), ARM(31)}};
enum { DEM_P = 60, DEM_N = SH - DEM_P };
/* All four channels of one picture over another; the demon is put together here whenever an arm moves. */
static void lay(u32 *to, const unsigned char *px, int X, int P, int W, int N)
{
    const u32 *s = (const void *)px;
    for (int i = 0; i < W; i++)
        for (int j = 0; j < N; j++) {
            u32 c = s[i * N + j]; int p = P + j - DEM_P;
            if (!c || p < 0 || p >= DEM_N) continue;
            u32 *q = to + (X + i) * DEM_N + p, d = *q; unsigned k = 256 - (c >> 24) - (c >> 31);
            if (!d) { *q = c; continue; }
            u32 rgb = adds(mul(d, k), c & 0xffffff) & 0xffffff, al = ((d >> 24) * k >> 8) + (c >> 24);
            *q = (al > 255 ? 255 : al) << 24 | rgb;
        }
}
static const u32 *whole(const Game *g, int md)
{
    static u32 px[SW * DEM_N]; static int have = -1;
    int a[2] = {0, 0}, up = g->state == ST_PLAY;
    if (up && g->claw == CLAW_UP) a[g->claw_s] = 1 + (int)(g->clock * 17) % WIG;
    if (up && g->claw == CLAW_OFF) a[g->claw_s] = WIG + 1;
    int key = ((g->who * 3 + md) * 16 + a[0]) * 16 + a[1];
    if (key == have) return px;
    have = key; memset(px, 0, sizeof px);
    for (int s = 0; s < 2; s++) { const Pic *p = &ARMS[g->who][s][a[s]]; lay(px, p->px, p->X, p->P, p->W, p->N); }
    lay(px, DEMONS[g->who][md].px, DEMONS[g->who][md].X, DEMONS[g->who][md].P, DEMONS[g->who][md].W, DEMONS[g->who][md].N);
    return px;
}
/* How far down in the hole it is. The first bit of climbing shows the most, so its hands are out early. */
static int drop(const Game *g) { float o = g->out; return (int)((o <= 0 ? 1 - o : powf(1 - (o > 1 ? 1 : o), 1.7f)) * 160); }
static void demon(const Game *g, u32 *b)
{
    int md = g->state == ST_HURT ? 1 : g->mood;
    const int *ext = (const void *)DEMONS[g->who][md].ext, *pmax = (const void *)a_pmax;
    static int inv[SH], sway[SH];
    float out = g->out;
    enum { demon_X = 0, demon_P = DEM_P, demon_W = SW, demon_N = DEM_N };
    if (out <= HIDDEN + .01f) return;
    int up = 0, mist = (int)(g->mist * 330);
    if (mist >= 330) return;
    const u32 *s = whole(g, md);
    const unsigned char *noise = a_noise; int drift = (int)(g->clock * 26);
    int hot = g->state == ST_PLAY && (g->mode == M_PINK || g->mode == M_CAST);
    int dy = drop(g) - up + (int)(2 * sinf(g->clock * 2.3f)), jx = 0;
    if (g->shake > 0) { jx = (int)(g->shake * 6 * sinf(g->clock * 71)); dy += (int)(g->shake * 5 * sinf(g->clock * 53)); }
    float amp = g->mode == M_RED ? 4.f : 1.6f;
    for (int y = 0; y < SH; y++) {
        int sy = y - dy; float d = (float)(PORTAL_Y - y);
        inv[y] = 0;
        if (sy < 0 || sy >= SH || d < 0) continue;
        float k = up ? 1 : (24 + d * 1.25f + d * d * .02f) / (float)ext[sy];
        k += clampf((out - .65f) * 3.5f, 0, 1);              /* squeezed by the hole until it is nearly free */
        if (k > 1) k = 1;
        inv[y] = (int)(65536 / k);
        sway[y] = PORTAL_X + jx + (mist ? (int)(g->mist * 16 * sinf((float)y * .045f - g->clock * 3)) : 0) + (int)(amp * sinf((float)y * .055f + g->clock * 4) * (d > 60 ? 1 : d / 60));
    }
    for (int x = 0; x < SW; x++) {
        int bottom = up ? SH - 1 : pmax[x];
        for (int y = 0; y <= bottom; y++) {
            if (!inv[y]) continue;
            int sx = PORTAL_X + ((x - sway[y]) * inv[y] >> 16) - demon_X, sp = SH - 1 - (y - dy) - demon_P;
            if (sx < 0 || sx >= demon_W || sp < 0 || sp >= demon_N) continue;
            u32 c = s[sx * demon_N + sp];
            if (!c) continue;
            if (mist) {                                          /* eaten away, paler and thinner as it goes */
                int a = (noise[(sx & 63) * 64 + ((sp - drift) & 63)] + 40 - mist) * 5 + 200 - mist / 2;
                if (a <= 0) continue;
                if (a > 256) a = 256;
                u32 l = (c >> 8 & 255) * 3 / 4;
                c = ((c >> 24) * (unsigned)a >> 8) << 24 | ((mul(c, 256 - (unsigned)mist * 2 / 3) + mul(l << 16 | (l + l / 4 > 255 ? 255 : l + l / 4) << 8 | l, (unsigned)mist * 2 / 3)) & 0xffffff);
                c = (c & 0xff000000) | mul(c, (unsigned)a);
            }
            if (hot) c = (c & 0xff000000) | (c >> 8 & 0xff) << 16 | (c & 0xff) << 8 | (c >> 16 & 0xff); /* acid to pink */
            u32 *q = b + x * SH + SH - 1 - y; *q = over(*q, c);
        }
    }
}
static void stamp(u32 *b, int x, int y, u32 c, unsigned al)
{
    for (int i = 0; i < 15; i++) {
        int X = x + i - 7;
        if (X < 0 || X >= SW) continue;
        for (int j = 0; j < 15; j++) {
            unsigned a = a_stamp[i * 15 + j] * al >> 8; int p = SH - 1 - y + j - 7;
            if (a && p >= 0 && p < SH) { u32 *q = b + X * SH + p; *q = adds(*q, mul(c, a)); }
        }
    }
}
/* The symbol in the air, and the finger that draws it. */
static void symbol(const Game *g, u32 *b)
{
    int id = g->state == ST_PLAY && g->mode != M_CAST ? (g->sym + 2) % 3 : g->sym, r = 108;
    if (g->state == ST_BANISH) id = (g->sym + 2) % 3;
    const signed char *s = id < 3 ? (const signed char *)a_sym + id * SYM_N * 2 : (const signed char *)a_path + (id - 3) * SYM_N * 2;
    float head = g->cast / DRAW_T * SYM_N;
    int n = head > SYM_N ? SYM_N : (int)head, tx = 0, ty = 0;
    for (int i = 0; i < n; i++) {
        float age = g->cast - (float)i / SYM_N * DRAW_T, k = 1 - age / TRAIL_T;
        tx = 187 + s[2 * i] * r / 120; ty = 161 + s[2 * i + 1] * r / 120;
        if (k <= 0) continue;
        stamp(b, tx, ty, 0xff1626, (unsigned)(k * 200));
        if (age < .12f) stamp(b, tx, ty, 0xffc0a0, (unsigned)((.12f - age) * 1400));
        b[(tx) * SH + SH - 1 - ty] = adds(b[tx * SH + SH - 1 - ty], mul(0xff9080, (unsigned)(k * 255)));
    }
    if (g->cast < DRAW_T + .25f) {
        float away = g->cast > DRAW_T ? (g->cast - DRAW_T) * 4 : 0;
        if (!n) { tx = 187 + s[0] * r / 120; ty = 161 + s[1] * r / 120; }
        sprite(b, a_point, point_X, point_P, point_W, point_N, tx - TIP_X - (int)(away * 40), ty - TIP_Y + (int)(away * away * 190));
    }
}
static void hearts(const Game *g, u32 *b, int big)       /* the matching round has its symbol close by */
{
    if (!big) { for (int i = 0; i < HEARTS; i++) { if (i < g->you) AT(b, heart1, 55 + i * 23, 23); else AT(b, heart0, 55 + i * 23, 23); } return; }
    for (int i = 0; i < HEARTS; i++) { if (i < g->you) AT(b, big1, 66 + i * 30, 24); else AT(b, big0, 66 + i * 30, 24); }
}
static void bar(u32 *b, const char *m, u32 c) { rect(b, 0, 270, SW, 50, 0x06030c, 184); centre(b, &BIG, 293, m, c); }
#define FACE(i) {a_face##i, face##i##_P, face##i##_W, face##i##_N}
static const struct { const unsigned char *px; int P, W, N; } FACES[4][3] = {{FACE(00), FACE(01), FACE(02)}, {FACE(10), FACE(11), FACE(12)}, {FACE(20), FACE(21), FACE(22)}, {FACE(30), FACE(31), FACE(32)}};
#undef FACE
/* Everything sits clear of the glass's round corners: the meters on the straight part of the sides. */
static void hud(const Game *g, u32 *b)
{
    char s[24];
    hearts(g, b, 1);
    /* how far out, with its face on top; icy while a hit is slowing it down, pink when it's nearly out */
    int h = (int)(clampf(g->out, 0, 1) * 136), zone = (int)((1 - ZONE) * 136); unsigned ice = (unsigned)(clampf(g->slow_t * 1.2f, 0, 1) * 256);
    int close = g->out >= ZONE;
    if (close) for (int i = 1; i < 6; i++) rect(b, 11 - i, 84 - i, 18 + 2 * i, 140 + 2 * i, 0xff3c96, 40 + (int)(14 * sinf(g->clock * 9)));
    rect(b, 11, 84, 18, 140, 0xf4ecff, 256); rect(b, 13, 86, 14, 136, 0x0e0618, 256); rect(b, 13, 86, 14, zone, 0x78184c, 256);
    rect(b, 14, 222 - h, 12, h, close ? 0xff3c96 : adds(mul(0xb6ff28, 256 - ice), mul(0x7ce4ff, ice)) & 0xffffff, 256);
    rect(b, 13, 86 + zone, 14, 1, 0xf4ecff, 256);
    if (g->jump_t > 0) {                                     /* what a symbol gained */
        int f = (int)(clampf(g->from, 0, 1) * 136), al = (int)(clampf(g->jump_t * 3, 0, 1) * 256);
        if (h > f) rect(b, 14, 222 - h, 12, h - f, 0xffffff, al);
        for (int k = 0; k < 3; k++) for (int p = 0; p < 2; p++) for (int x = -6; x < 7; x++)
            rect(b, 50 + x - !p, 222 - h - 24 + k * 8 + abs(x) * 4 / 5 - !p, 1 + 2 * !p, 3 + 2 * !p, p ? 0xffffff : 0x06030c, al * (3 - k) / 3);
    }
    { const int w = FACES[g->who][g->mood].W, x = 20 - w / 2; sprite(b, FACES[g->who][g->mood].px, x < 0 ? 0 : x, FACES[g->who][g->mood].P, w, FACES[g->who][g->mood].N, 0, 222 - h - 96); }
    /* the green half is the speed, up to the limit; past it the rest fills, and at the top the record cracks */
    float speed = fabsf(g->vel) / SAFE_SPEED, full = .5f * (speed > 1 ? 1 : speed) + .5f * g->tension;
    if (g->tension > 0 && full < .5f + .5f * g->tension) full = .5f + .5f * g->tension;
    int n = (int)(full * 16 + .5f);
    rect(b, 348, 84, 18, 140, 0xf4ecff, 256); rect(b, 350, 86, 14, 136, 0x0e0618, 256);
    for (int i = 0; i < 16; i++) { u32 c = i < 8 ? 0xb6ff28 : i < 13 ? 0xffbe1e : 0xff3c3c; rect(b, 352, 213 - i * 42 / 5, 10, 7, i < n ? c : mul(c, 52), 256); }
    right(b, &TINY, 366, 70, "CRACK", g->tension > .05f ? 0xffbe1e : 0xf4ecff);
    if (g->combo > 1) { snprintf(s, sizeof s, "Combo x%d", g->combo); text(b, &SM, 42, 54, s, 0xffc832); }
    static const char *const SIDE[2] = {"Press left!", "Press right!"};
    if (g->claw == CLAW_UP && g->lvl == 1 && g->blocks < 2) bar(b, SIDE[g->claw_s], 0xffc832);      /* until you have the idea */
    else if (g->mode == M_PINK) bar(b, "Press Centre!", 0xff50b4);
    else if (g->mode == M_WARN || g->mode == M_RED) bar(b, "Stop turning!", 0xff3c46);
    else if (g->tension > .1f) bar(b, "Too fast!", 0xffb428);
    else if (g->mode == M_PULL && g->idle > .6f) bar(b, "Spin the record!", 0xb6ff28);
}
/* Four rips across the whole screen, top to bottom, then gone. */
static void claws(const Game *g, u32 *b)
{
    const u32 *s = (const void *)a_claws; int low = claws_N - (int)((1 - g->swipe) * 5.5f * claws_N); unsigned al = g->swipe > .45f ? 256 : (unsigned)(g->swipe * 568);
    if (low < 0) low = 0;
    for (int i = 0; i < claws_W; i++)
        for (int j = low; j < claws_N; j++) { u32 c = s[i * claws_N + j]; if (c) { u32 *q = b + (claws_X + i) * SH + claws_P + j; *q = over(*q, al > 255 ? c : ((c & 0xff00ff) * al >> 8 & 0xff00ff) | ((c >> 8 & 0xff00ff) * al & 0xff00ff00)); } }
}
/* One symbol, scaled about its middle: k is 256 for full size. */
static void glyph(u32 *b, int id, int cx, int cy, int k, u32 c, int glow, int y0)
{
    const unsigned char *m = a_glyph + id * GLYPH_N * GLYPH_N * 2;
    int half = GLYPH_N / 2 * k >> 8, step = 65536 / k;
    for (int i = -half; i < half; i++) {
        int x = cx + i, u = (i + half) * step;
        if (x < 0 || x >= SW || (u >> 8) >= GLYPH_N - 1) continue;
        for (int j = -half; j < half; j++) {
            int p = SH - 1 - cy + j, v = (j + half) * step;
            if (p < 0 || p > SH - 1 - y0 || (v >> 8) >= GLYPH_N - 1) continue;
            const unsigned char *q = m + ((u >> 8) * GLYPH_N + (v >> 8)) * 2, *n = q + GLYPH_N * 2;
            if (!(q[1] | n[3])) continue;
            unsigned fu = u & 255, fv = v & 255;
            unsigned a = ((q[0] * (256 - fv) + q[2] * fv) * (256 - fu) + (n[0] * (256 - fv) + n[2] * fv) * fu) >> 16;
            unsigned l = q[1] * (unsigned)glow >> 8;
            u32 *d = b + x * SH + p;
            a += a >> 7;
            *d = adds(adds(mul(*d, 256 - a), mul(c, a)), mul(c, l * (256 - a) >> 8));
        }
    }
}
static void match(const Game *g, u32 *b)
{
    enum { MID_Y = 243, LINE = 164 };
    int base = g->set * SET_N, wrong = g->wrong_t > 0;
    rect(b, 0, 0, SW, LINE, 0x050209, 188);
    rect(b, 0, LINE, SW, SH - LINE, 0x0c0208, 256);
    glyph(b, base + g->target, 187, 93, 256, 0xffffff, 130, 0);
    for (int i = -2; i <= 2; i++) {
        float at = (float)i + g->scroll, far = fabsf(at);
        if (far > 1.7f) continue;
        int k = (int)(256 - 88 * (far > 1 ? 1 : far)), lit = (int)(256 - 136 * (far > 1 ? 1 : far));
        u32 c = mul(wrong && !i ? 0x80505a : 0xff2230, (unsigned)lit);
        glyph(b, base + g->order[(g->pick + i + SET_N * 2) % SET_N], 187 + (int)(at * 137), MID_Y, k, c, wrong ? 40 : lit * 200 >> 8, LINE + 4);
    }
    /* the timer burns in from both ends of the line */
    float f = wrong ? 0 : g->match_t / match_time(g);
    int w = (int)(f * SW), hurry = g->match_t < 3 && ((int)(g->clock * 8) & 1);
    rect(b, 0, LINE - 3, SW, 6, 0x3a0a14, 256);
    rect(b, (SW - w) / 2, LINE - 3, w, 6, hurry ? 0xff2230 : 0xffffff, 256);
    hearts(g, b, 0);
    if (wrong) { rect(b, 0, 208, SW, 60, 0x06030c, 200); centre(b, &BIG, 238, g->late ? "Too slow!" : "Wrong one!", 0xff3c96); }
}
static void puffs(const Game *g, u32 *b)
{
    for (int i = 0; i < 26; i++) {
        float born = (float)(i % 13) * .055f, age = g->mist * 1.5f - born;
        if (age <= 0 || age > .95f) continue;
        int x = PORTAL_X + (i * 53 % 190 - 95) + (int)(18 * sinf(age * 5 + (float)i)), y = 200 - i * 37 % 150 - (int)(age * 110);
        unsigned al = (unsigned)(90 * sinf(age / .95f * 3.14f));
        for (int u = 0; u < 48; u++) {
            int X = x + u - 24;
            if (X < 0 || X >= SW) continue;
            for (int v = 0; v < 48; v++) {
                unsigned a = a_puff[u * 48 + v] * al >> 8; int p = SH - 1 - y + v - 24;
                if (a && p >= 0 && p < SH) { u32 *q = b + X * SH + p; *q = adds(mul(*q, 256 - a), mul(0xa8d890, a)); }
            }
        }
    }
}
/* ---------------------------------------------------------------- behind the deck */
static unsigned hash(unsigned v) { v ^= v >> 15; v *= 0x2c1b3c6d; v ^= v >> 12; v *= 0x297a2d39; return v ^ v >> 15; }
static float unit(unsigned v) { return (float)(hash(v) & 0xffff) / 65535.f; }
static inline u32 mix4(u32 a, u32 b, unsigned f) /* all four channels, f 0..256 */
{
    u32 rb = ((a & 0xff00ff) * (256 - f) + (b & 0xff00ff) * f) >> 8 & 0xff00ff, ag = (a >> 8 & 0xff00ff) * (256 - f) + (b >> 8 & 0xff00ff) * f;
    return rb | (ag & 0xff00ff00);
}
static inline u32 scale4(u32 c, unsigned a) { return ((c & 0xff00ff) * a >> 8 & 0xff00ff) | ((c >> 8 & 0xff00ff) * a & 0xff00ff00); }
/* one symbol behind the deck, n of the sheet, k its size, v how bright */
static void mark(u32 *b, int n, int cx, int cy, float k, float v, u32 c)
{
    const int *edge = (const void *)a_sedge; int half = (int)(MARK_N / 2 * k), step = (int)(65536 / k);
    const unsigned char *m = a_marks + n * MARK_N * MARK_N; unsigned a = (unsigned)(v * 256);
    for (int x = -half; x < half; x++) {
        int px = cx + x, su = (x + half) * step >> 16;
        if (px < 0 || px >= SW || su >= MARK_N) continue;
        const unsigned char *col = m + su * MARK_N;
        for (int y = -half; y < half; y++) {
            int p = SH - 1 - cy + y, sv = (y + half) * step >> 16;
            if (p <= SH - 1 - edge[px] || p < 0 || p >= SH || sv >= MARK_N || !col[sv]) continue;
            u32 *q = b + px * SH + p; *q = adds(*q, mul(c, col[sv] * a >> 8));
        }
    }
}
static void marks(const Game *g, u32 *b, float t, float al) /* yellow and pink, up and away behind the demon */
{
    static const short X[13] = {46, 330, 120, 262, 190, 66, 310, 150, 235, 28, 345, 100, 280};
    for (int i = (int)((t - .8f) / .24f) < 0 ? 0 : (int)((t - .8f) / .24f); i < 400 && (float)i * .24f - 2.2f < t; i++) {
        unsigned h = hash((unsigned)i * 7 + (unsigned)g->lvl * 131 + 9); float u = (t - (float)i * .24f + 2.2f) / (2.2f + .8f * unit(h));
        if (u <= 0 || u >= 1) continue;
        mark(b, (int)((h >> 5) % MARKS), X[i % 13] + (int)(18 * unit(h + 2) - 9 + 7 * sinf(u * 5 + (float)i)), (int)((i % 3 ? 52 + 134 * unit(h + 3) : 150 + 50 * unit(h + 3)) - 52 * u),
             .72f + .48f * unit(h + 1), powf(sinf(3.1416f * u), .8f) * al, i & 1 ? 0xffd628 : 0xff3ca0);
    }
}
/* The same, during the fight: one when it starts to get dark, another at each step darker, and brighter as they go. */
static void omens(const Game *g, u32 *b, float al)
{
    static const short X[6] = {292, 82, 330, 128, 250, 50}; static const float FROM[6] = {.13f, .26f, .38f, .5f, .6f, .69f};
    for (int i = 0; i < 6; i++) {
        float on = clampf((g->dark - FROM[i]) / .07f, 0, 1) * (.55f + .45f * g->dark) * al, t = g->clock / (5.2f + .5f * (float)i) + (float)i * .37f, u = t - floorf(t);
        if (on <= .01f) continue;
        unsigned h = hash((unsigned)(int)t * 41 + (unsigned)i * 7 + (unsigned)g->lvl * 131);
        mark(b, ((int)t * 5 + i * 7 + g->lvl * 3) % MARKS, X[i] + (int)(24 * unit(h + 2) - 12 + 8 * sinf(u * 6 + (float)i)), (int)((i == 5 ? 62 : 98) + (i == 5 ? 30 : 60) * unit(h + 3) - 56 * u), .7f + .35f * unit(h + 1), powf(sinf(3.1416f * u), .6f) * on, i & 1 ? 0xff3ca0 : 0xffd628);
    }
}
/* The city goes dark; the deck and everything on it stays lit. */
static void darken(const Game *g, u32 *b)
{
    const int *edge = (const void *)a_sedge; unsigned k = 256 - (unsigned)(g->dark * 256);
    if (k > 252) return;
    for (int x = 0; x < SW; x++) for (u32 *q = b + x * SH + SH - edge[x], *e = b + x * SH + SH; q < e; q++) *q = mul(*q, k) | 0xff000000;
}
static void blocked(const Game *g, u32 *b)
{
    int dy = drop(g);
    if (g->burst_t > 0) AT(b, burst, hit_at[g->who][g->claw_s][0], hit_at[g->who][g->claw_s][1] + dy);
    if (g->bub_t <= 0 || g->state != ST_PLAY) return;
    /* on the side away from the claw; three symbols, and none of them polite */
    int left = g->bub_s, dx = g->who == 3 && !left ? 16 : g->who == 2 && left ? -4 : 0, x0 = (left ? 28 + 55 : 209 + 51) + dx;
    dy += g->bub_t > 1.5f ? (int)((g->bub_t - 1.5f) * 80) : 0;
    if (left) sprite(b, a_bubble1, bubble1_X, bubble1_P, bubble1_W, bubble1_N, dx, dy); else sprite(b, a_bubble0, bubble0_X, bubble0_P, bubble0_W, bubble0_N, dx, dy);
    for (int i = 0; i < 3; i++) {
        const unsigned char *m = a_swear + g->swear[i] * TINY_N * TINY_N; int X = x0 + (i - 1) * 32 - TINY_N / 2, P = SH - 1 - (left ? 68 : 72) - dy - TINY_N / 2 + (i & 1 ? 1 : -1);
        for (int u = 0; u < TINY_N; u++)
            for (int v = 0; v < TINY_N; v++) { unsigned a = m[u * TINY_N + v]; int p = P + v; if (a && p >= 0 && p < SH) { a += a >> 7; u32 *q = b + (X + u) * SH + p; *q = adds(mul(*q, 256 - a), mul(i & 1 ? 0xc40a34 : 0x160824, a)); } }
    }
}
/* The red stick man, a pose a beat of the record, forwards or backwards as it turns. */
static void dancer(const Game *g, u32 *b)
{
    const int *t = song_tab[0];
    float at = (float)(g->song_pos + t[0] - t[3]) * 256.f / (float)t[4] + 600;
    if (at < 0) at = 0;
    int beat = (int)at, in = (int)((at - (float)beat) * 1.9f * 8);
    const unsigned char *s = a_dance + ((beat % 6) * 8 + (in > 7 ? 7 : in)) * DANCE_W * DANCE_N;
    for (int i = 0; i < DANCE_W; i++)
        for (int j = 0; j < DANCE_N; j++) {
            unsigned a = s[i * DANCE_N + j];
            if (!a) continue;
            u32 *q = b + (4 + i) * SH + SH - 10 - DANCE_N + j;
            a = a * 2; if (a > 256) a = 256;
            *q = adds(*q, mul(0xff2e38, a));
        }
}
static void dot(u32 *b, const unsigned char *mask, int x, int y, unsigned a)
{
    static const unsigned char K[3][3] = {{40, 120, 40}, {120, 256 - 1, 120}, {40, 120, 40}};
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++) {
            int X = x + i - 1, p = SH - 1 - y + j - 1;
            if (X < 0 || X >= SW || p < 0 || p >= SH) continue;
            u32 *q = b + X * SH + p; *q = adds(*q, mul(0xbeecff, (a * K[i][j] >> 8) * mask[X * SH + p] >> 8));
        }
}
/* The whale jumps over the stage, once a level. */
static void whale(const Game *g, u32 *b)
{
    const float T0 = .8f, LONG = 2.8f; float u = (g->run_t - T0) / LONG;
    const u32 *s = (const void *)a_whale; const unsigned char *mask = a_mask1;
    if (u > 0 && u < 1) {
        float cx = 134 + 112 * u, cy = 222 - 584 * u * (1 - u), vx = 112, vy = -584 * (1 - 2 * u), l = sqrtf(vx * vx + vy * vy);
        int c = (int)(vx / l / .9f * 65536), n = (int)(vy / l / .9f * 65536), r = 84;
        int x0 = (int)cx - r, y0 = (int)cy - r, ox = (187 - whale_X) << 16, op = (SH - 1 - 120 - whale_P) << 16;
        for (int x = x0 < 0 ? 0 : x0; x < x0 + 2 * r && x < SW; x++)
            for (int y = y0 < 0 ? 0 : y0; y < y0 + 2 * r && y < 160; y++) {
                unsigned m = mask[x * SH + SH - 1 - y];
                if (!m) continue;
                int dx = x - (int)cx, dy = y - (int)cy, sx = ox + dx * c + dy * n, sp = op - (dy * c - dx * n), i = sx >> 16, j = sp >> 16;
                if (i < 0 || j < 0 || i >= whale_W - 1 || j >= whale_N - 1) continue;
                const u32 *q = s + i * whale_N + j;
                if (!(q[0] | q[1] | q[whale_N] | q[whale_N + 1])) continue;
                unsigned fi = sx >> 8 & 255, fj = sp >> 8 & 255;
                u32 v = mix4(mix4(q[0], q[1], fj), mix4(q[whale_N], q[whale_N + 1], fj), fi), *d = b + x * SH + SH - 1 - y;
                *d = over(*d, m > 250 ? v : scale4(v, m));
            }
    }
    for (int w = 0; w < 2; w++)
        for (unsigned i = 0; i < 130; i++) {
            unsigned k = i * 7 + (unsigned)w * 5000;
            float q = g->run_t - T0 - (w ? 2.05f : .5f) - unit(k) * .55f;
            if (q <= 0 || q > 1.6f) continue;
            float vx = (unit(k + 1) + unit(k + 2) + unit(k + 3) - 1.5f) * 48, vy = 50 + 100 * unit(k + 4), y = 150 - vy * q + 95 * q * q;
            if (y < 152) dot(b, mask, (int)((w ? 222 : 158) + vx * (q * 1.5f + .25f)), (int)y, (unsigned)(255 * (1 - q / 1.7f)));
        }
}
/* Two birds at most, each with its own round trip; some lights are on their last legs. */
static void birds(const Game *g, u32 *b)
{
    for (unsigned w = 0; w < 2; w++) {
        float every = w ? 15.f : 11.f, at = g->run_t + (w ? 9.f : 10.2f); unsigned k = (unsigned)(at / every), h = k * 31 + w * 977 + 5;
        float t = at - (float)k * every - unit(h) * 3, LONG = 6 + unit(h + 1) * 1.5f;
        if (t < 0 || t > LONG) continue;
        int left = hash(h + 2) & 1; float u = t / LONG, ph = t * 2.7f + unit(h + 3), tri = fabsf(2 * (ph - floorf(ph)) - 1);
        int f = sinf(t * 1.5f + 6 * unit(h + 4)) > .75f ? 5 : (int)(tri * 8.99f);
        int x = (int)(left ? 400 - 425 * u : -25 + 425 * u), y = (int)(24 + 60 * unit(h + 5) + 5 * sinf(u * 7));
        const unsigned char *s = a_bird + f * BIRD_W * BIRD_N;
        for (int i = 0; i < BIRD_W; i++) {
            int X = x + i - BIRD_W / 2, c = left ? BIRD_W - 1 - i : i;
            if (X < 0 || X >= SW) continue;
            for (int j = 0; j < BIRD_N; j++) {
                unsigned a = s[c * BIRD_N + j], over_ = j + 1 < BIRD_N ? s[c * BIRD_N + j + 1] : 0; int p = SH - 1 - y - BIRD_N / 2 + j;
                if (!a || p < 0 || p >= SH) continue;
                a += a >> 7;
                u32 *q = b + X * SH + p; *q = adds(mul(*q, 256 - a), mul(over_ < 100 && a > 100 ? 0x8c4260 : 0x0e0518, a));
            }
        }
    }
}
static int off(float t, float hold) { return (t > 0 && t < .07f) || (t > .15f && t < .21f) || (t > .3f && t < .3f + hold) || (t > .38f + hold && t < .44f + hold); }
static void lights(const Game *g, u32 *b)
{
    static const short sign[2][4] = {{79, 95, 26, 12}, {259, 30, 20, 17}};
    for (unsigned i = 0; i < 20; i++) {
        float every = 13 + 17 * unit(i * 3 + 1), at = fmodf(g->run_t + every * unit(i * 3 + 2), every);
        if (!off(at, i < 18 ? .4f + 2 * unit(i * 3) : .12f)) continue;
        const short *r = i < 18 ? flick[i] : sign[i - 18];
        if (i < 18) rect(b, r[0], r[1], r[2], r[3], 0x0f0e26, 256); else rect(b, r[0], r[1], r[2], r[3], 0x0f0e26, 176);
    }
}
/* Something large walks behind the far shore, right to left, once a level. */
static void kaiju(const Game *g, u32 *b)
{
    float t = g->run_t - 7;
    if (t < 0 || t > 27) return;
    const u32 *s = (const u32 *)(const void *)a_kaiju + (int)(t * 4.4f) % 12 * KJ_W * KJ_N; const unsigned char *mask = a_mask3;
    int x0 = (int)(386 - t * 21.5f);
    for (int i = 0; i < KJ_W; i++) {
        int x = x0 + i;
        if (x < 0 || x >= SW) continue;
        for (int j = 0; j < KJ_N; j++) {
            u32 c = s[i * KJ_N + j]; int p = SH - 1 - KJ_N + j; unsigned m = mask[x * SH + p];
            if (c && m) { u32 *q = b + x * SH + p; *q = over(*q, m > 250 ? c : scale4(c, m)); }
        }
    }
    for (int k = 0; k < 46; k++) {                     /* and on the water */
        int y = 134 + k, sway_ = (int)(1.6f * sinf((float)k * .9f + t * 3) + .8f * sinf((float)k * 2.2f - t * 2)), j = 4 + k * 5 / 2;
        unsigned a = (unsigned)(105 - k * 2);
        if (j >= KJ_N) break;
        for (int i = 0; i < KJ_W; i++) {
            int x = x0 + i + sway_;
            if (x < 0 || x >= SW) continue;
            u32 c = s[i * KJ_N + j];
            if (c) { u32 *q = b + x * SH + SH - 1 - y; *q = over(*q, scale4(c, a)); }
        }
    }
}
static void scenery(const Game *g, u32 *b)
{
    if (g->city == 0) dancer(g, b);
    else if (g->city == 1) whale(g, b);
    else if (g->city == 2) { birds(g, b); lights(g, b); }
    else kaiju(g, b);
    unsigned d = (unsigned)(g->dim * 256);
    if (d < 4) return;
    for (int x = 0; x < SW; x++)                        /* the lights go down for the demon */
        for (int p = SH - 182; p < SH; p++) { u32 *q = b + x * SH + p; *q = mul(*q, 256 - (a_dim[x * SH + p] * d >> 8)) | 0xff000000; }
}
static void picture(u32 *b, const unsigned char *px, int x, int y, int w, int h, unsigned a) /* opaque, columns of h from the bottom */
{
    const u32 *s = (const void *)px;
    for (int i = 0; i < w; i++) for (int j = 0; j < h; j++) b[(x + i) * SH + SH - y - h + j] = mul(s[i * h + j], a) | 0xff000000;
}
static void frame(u32 *b, int x, int y, int w, int h, int t, u32 c)
{
    rect(b, x - t, y - t, w + 2 * t, t, c, 256); rect(b, x - t, y + h, w + 2 * t, t, c, 256); rect(b, x - t, y, t, h, c, 256); rect(b, x + w, y, t, h, c, 256);
}
static void city_page(const Game *g, u32 *b)
{
    rect(b, 0, 0, SW, 58, 0x06030c, 184); centre(b, &BIG, 33, "Pick your city", 0xb6ff28);
    rect(b, 0, 196, SW, 124, 0x06030c, 230);
    for (int i = 0; i < 5; i++) {
        int x = 12 + i * 71, on = i == g->choice;
        if (i) picture(b, CITIES[i - 1].thumb, x, 208, 67, 42, on ? 256 : 140);
        else { rect(b, x, 208, 67, 42, on ? 0x34185a : 0x1e0e30, 256); text(b, &BIG, x + 33 - width(&BIG, "?") / 2, 228, "?", on ? 0xd08cff : 0xaa60e6); }
        frame(b, x, 208, 67, 42, on ? 3 : 1, on ? 0xb6ff28 : 0x5c3682);
    }
    centre(b, &MID, 269, CITY[g->choice], 0xb6ff28);
    centre(b, &SM, 298, "Press Centre to play", 0xf4ecff);
}
/* ---------------------------------------------------------------- the scratch solo */
static void person(u32 *b, const int *t, int up) /* cut off by the front of the deck */
{
    const u32 *s = (const u32 *)(const void *)a_crowd + t[0]; const int *edge = (const void *)a_sedge;
    for (int i = 0; i < t[1]; i++) {
        int x = t[3] + i;
        if (x < 0 || x >= SW) continue;
        int p0 = SH - (t[4] - up) - t[2];
        for (int j = SH - edge[x] - p0 > 0 ? SH - edge[x] - p0 : 0; j < t[2]; j++) { u32 c = s[i * t[2] + j]; if (c && p0 + j < SH) { u32 *q = b + x * SH + p0 + j; *q = over(*q, c); } }
    }
}
static void crowd(const Game *g, u32 *b, float hype)
{
    const int *t = (const void *)a_crowd_t; const float beat = g->clock / .45f, all = fabsf(sinf(3.1416f * beat));
    for (int i = 0; i < CROWD_N; i++, t += CROWD_COLS) {
        float ph = (float)t[5] / 256; int up = (int)((all * .55f + fabsf(sinf(3.1416f * (beat + ph))) * .45f) * (2.2f + 5 * hype) + .5f);
        if (t[7] && (float)t[6] < (.3f + .7f * hype) * 256) { int f = (int)(2 + 2 * sinf(g->clock * 4.6f + ph * 6)); person(b, t + 8 + (f > 3 ? 3 : f) * 5, up); }
        person(b, t, up);
    }
}
/* One beam from a point on the edge: a bright thread with a glow round it. */
static void beam(u32 *b, float x0, float y0, float a, u32 colour)
{
    enum { R = 11 };
    u32 lut[R * 4 + 1]; float c = cosf(a), n = sinf(a); int flat = c > -.004f && c < .004f;
    if (flat) c = .004f;
    for (int i = 0; i <= R * 4; i++) {
        float d = (float)i / 4, core = clampf(1.7f - d, 0, 1), white = clampf(1 - d, 0, 1), k = core * .85f + .3f * expf(-d * d / 30);
        lut[i] = adds(mul(colour, (unsigned)(clampf(k, 0, 1) * 255)), mul(0xffffff, (unsigned)(white * 90))) & 0xffffff;
    }
    lut[R * 4] = 0;
    int x1 = c > 0 ? 0 : (int)x0, x2 = c > 0 ? SW - 1 : (int)x0;
    if (x1 < 0) x1 = 0;
    if (x2 >= SW) x2 = SW - 1;
    if (fabsf(c) < .2f) { x1 = 0; x2 = SW - 1; }
    float half = R / fabsf(c); int dc = (int)(c * 1024);
    for (int x = x1; x <= x2; x++) {
        float dx = (float)x - x0, mid = y0 + dx * n / c, lo = mid - half, hi = mid + half;
        if (hi < 0 || lo > SH - 1) continue;
        int top = lo < 0 ? 0 : (int)lo, low = hi > SH - 1 ? SH - 1 : (int)hi, d = (int)((((float)low - y0) * c - dx * n) * 1024);
        for (u32 *q = b + x * SH + SH - 1 - low, *e = b + x * SH + SH - 1 - top; q <= e; q++, d -= dc) { int k = (d < 0 ? -d : d) >> 8; if (k < R * 4) *q = adds(*q, lut[k]); }
    }
}
static void lasers(const Game *g, u32 *b, float hype)
{
    static const u32 C[3] = {0xff1a30, 0x28ff54, 0xb038ff};
    static const struct { float x, y, a; int c; } E[5] = {{-4, -4, 40, 0}, {SW + 4, -4, 140, 1}, {SW / 2, -8, 90, 2}, {-6, 196, -24, 1}, {SW + 6, 196, 204, 0}};
    float t = g->clock; int n = 2 + (int)(2 * hype + .5f), turn = (int)(t / 3.6f);
    for (int e = 0; e < 5; e++)
        for (int i = 0; i < n; i++) {
            float fan = (16 + 7 * sinf(t * 1.7f + (float)e)) * (e == 2 ? 1.5f : 1);
            beam(b, E[e].x, E[e].y, (E[e].a + ((float)i - (float)(n - 1) / 2) * fan * 1.15f + 24 * sinf(t * 1.35f + (float)e * 1.9f)) * .0174533f, C[(E[e].c + turn) % 3]);
        }
}
/* an arrow k times its size, pointing right or left */
static void arrow(u32 *b, float cx, float cy, float k, int way, u32 c, u32 rim)
{
    int half = (int)(ARROW_N / 2 * k), step = (int)(65536 / k);
    for (int i = -half; i < half; i++) {
        int x = (int)cx + i, u = ((way > 0 ? i + half : half - 1 - i)) * step;
        if (x < 0 || x >= SW || (u >> 16) >= ARROW_N - 1) continue;
        for (int j = -half; j < half; j++) {
            int p = SH - 1 - (int)cy + j, v = (j + half) * step;
            if (p < 0 || p >= SH || (v >> 16) >= ARROW_N - 1) continue;
            const unsigned char *q = a_arrow + ((u >> 16) * ARROW_N + (v >> 16)) * 2, *n = q + ARROW_N * 2;
            unsigned fu = u >> 8 & 255, fv = v >> 8 & 255, e = ((q[1] * (256 - fv) + q[3] * fv) * (256 - fu) + (n[1] * (256 - fv) + n[3] * fv) * fu) >> 16;
            if (!e) continue;
            unsigned a = ((q[0] * (256 - fv) + q[2] * fv) * (256 - fu) + (n[0] * (256 - fv) + n[2] * fv) * fu) >> 16;
            u32 *d = b + x * SH + p; e += e >> 7; a += a >> 7;
            *d = adds(mul(adds(mul(*d, 256 - e), mul(rim, e)), 256 - a), mul(c, a));
        }
    }
}
static void copycat(const Game *g, u32 *b)
{
    static const char *const GOOD[ROUNDS] = {"Nice!", "Smooth!", "Killer!", "Perfect!"};
    int me = g->ph != SO_WATCH, done = g->ph == SO_RESULT, bad = done ? missed(g) : 0, gap = g->n < 6 ? 45 : 43, wide = g->n * gap + 14, x0 = 187 - (g->n - 1) * gap / 2, X = 187 - wide / 2;
    float t = g->run_t - (float)g->b0 * BEAT, q = t / BEAT;
    const char *m = !me ? "Watch..." : !done ? "Your turn!" : !bad ? GOOD[g->round & 3] : bad == 1 ? "Close one!" : "Oof!";
    text(b, &MID, 170 - width(&MID, m) / 2, 54, m, !me ? 0xff50b4 : !bad ? 0xb6ff28 : bad == 1 ? 0xffbe28 : 0xff3c46);
    rect(b, X + 4, 70, wide - 8, 50, 0x0a0514, 214); rect(b, X, 74, 4, 42, 0x0a0514, 214); rect(b, X + wide - 4, 74, 4, 42, 0x0a0514, 214);
    for (int i = 0; i < g->n; i++) {
        int x = x0 + i * gap, d = g->pat[i]; float age = me ? g->run_t - g->done_t[i] : (q - g->at_b[i]) * BEAT, k = age >= 0 ? 1 + .3f * expf(-age * 14) : 1;
        if (!me) { if (age < 0) rect(b, x - 3, 91, 6, 6, 0x604882, 256); else arrow(b, (float)x, 94, k, d, age < .22f ? 0xff50b4 : 0xbe3c8c, 0x06030c); }
        else if (i >= g->got && !done) arrow(b, (float)x, 94, 1, d, i == g->got ? 0xaa82d7 : 0x5c467c, i == g->got ? 0xf4ecff : 0x06030c);
        else if (g->res[i] == 1) arrow(b, (float)x, 94, k, d, 0xb6ff28, 0x06030c);
        else { arrow(b, (float)x, 94, k, d, 0xff323c, 0x06030c); for (int j = -9; j <= 9; j++) { rect(b, x + j - 1, 94 + j - 1, 3, 3, 0xf4ecff, 256); rect(b, x + j - 1, 94 - j - 1, 3, 3, 0xf4ecff, 256); } }
    }
    if (g->ph == SO_TURN) { float f = clampf(1 - t / g->limit, 0, 1); int w = (int)((float)(wide - 24) * f); rect(b, 187 - w / 2, 114, w, 3, f > .3f ? 0xb6ff28 : 0xff3c46, 256); }
}
static void solo_draw(const Game *g, u32 *b, int pos)
{
    static u32 stage[SW * SH]; static int built = -1;
    float hype = g->won ? 1 : g->hype; char s[16];
    if (built != g->city) {                                 /* the same city with the lights down, and a plain record */
        const u32 *c = (const void *)CITIES[g->city].bg, *d = (const void *)a_sdeck; const int *edge = (const void *)a_sedge;
        for (int x = 0; x < SW; x++)
            for (int p = 0; p < SH; p++) stage[x * SH + p] = SH - 1 - p >= edge[x] && p < SDECK_N ? d[x * SDECK_N + p] : mul(c[x * SH + p], 108) | 0xff000000;
        built = g->city;
    }
    memcpy(b, stage, sizeof stage);
    crowd(g, b, hype);
    record(g, b, stage, pos);
    int rot = under(pos) - NEEDLE;
    for (const u32 *l = (const void *)a_slabel, *e = l + 2 * SLABEL_N; l < e; l += 2) {
        int kind = (int)(l[1] >> 16), a = (int)(l[1] & 1023) + rot;
        if (kind < 3) b[l[0]] = 0xff000000 | (kind == 2 ? 0x050309 : kind ? 0xf4ecff : a >> 7 & 1 ? 0xb03cff : 0xff3c96);
    }
    sprite(b, a_tarm, tarm_X, tarm_P, tarm_W, tarm_N, 0, 0);
    float t = g->run_t - (float)g->b0 * BEAT, off = g->over < 0 && g->ph == SO_WATCH ? clampf(t * 5, 0, 1) : g->over < 0 && g->ph == SO_TURN ? clampf(1 - t * 6, 0, 1) : 0;   /* hands off while it plays */
    off = off > g->lift ? off : g->lift;
    sprite(b, a_hand, hand_X, hand_P, hand_W, hand_N, -HAND_DX + (int)(g->hand_d * (1 - off)) - (int)(off * 14), -HAND_DY + (int)(fabsf(g->hand_d) * .12f) + (int)(off * 26));
    int nuts = g->ph == SO_NUTS; lasers(g, b, nuts ? 1.5f : g->ph == SO_WATCH ? 0 : hype);
    rect(b, 63, 13, 236, 24, 0xf4ecff, 256); rect(b, 65, 15, 232, 20, 0x0e0618, 256);
    for (int i = 0; i < HYPE; i++) { u32 c = i < 8 ? 0xff3c96 : i < 16 ? 0xffbe28 : 0xb6ff28; rect(b, 67 + i * 10, 17, 8, 16, (float)i < hype * HYPE ? c : mul(c, 46), 256); }
    if (g->won) AT(b, heart2, 319, 24); else AT(b, heart0, 319, 24);
    if (nuts || g->ph == SO_INTRO) text(b, &SM, 62, 54, nuts && g->over < 0 ? "HYPE x2" : "HYPE", nuts && g->over < 0 ? 0xffc832 : 0xf4ecff);
    if (nuts) snprintf(s, sizeof s, "0:%02d", (int)ceilf(g->left)); else snprintf(s, sizeof s, "%d/%d", g->round + 1, ROUNDS);
    if (g->ph != SO_INTRO) right(b, &SM, 318, 54, s, nuts && g->left < 3 && !g->won && ((int)(g->clock * 4) & 1) ? 0xff3c46 : 0xf4ecff);
    const char *m = g->won ? "They love you!" : g->over >= 0 ? "Tough crowd!" : g->ph == SO_INTRO ? "Scratch solo!" : nuts ? "Go nuts!" : 0;
    if (!m) copycat(g, b);
    if (m) centre(b, &HUGE_, 96, m, g->over >= 0 && !g->won ? 0xff50b4 : 0xb6ff28);
}
/* ---------------------------------------------------------------- the crate dig */
/* One sleeve standing on its bottom edge at y, w by h, some rows of it from the top; ghost: how much of the other face shows. */
static void sleeve(u32 *b, int id, float w, float h, float y, float cx, unsigned dim, unsigned ghost, int rows)
{
    const u32 *s = (const u32 *)(const void *)a_covers + id * 2 * COVER * COVER, *o = s + COVER * COVER;
    int x0 = (int)(cx - w / 2 + .5f), x1 = (int)(cx + w / 2 + .5f), p0 = SH - (int)(y + .5f), n = (int)(h + .5f);
    if (n < 1) n = 1;
    int sx = (int)(COVER * 65536.f / w), sy = COVER * 65536 / n, plainly = x1 - x0 == COVER && n == COVER, many = sy > 85000 ? sy > 196608 ? 4 : 2 : 1;
    for (int x = x0; x < x1; x++) {
        if (x < 0 || x >= SW) continue;
        int u = (int)(((float)(x - x0) + .5f) * (float)sx) - 32768, iu, fu;
        if (u < 0) u = 0;
        iu = u >> 16; fu = u >> 8 & 255;
        if (iu > COVER - 2) { iu = COVER - 2; fu = 255; }
        for (int j = rows && rows < n ? n - rows : 0; j < n; j++) {
            int p = p0 + j; u32 c;
            if (p < 0 || p >= SH) continue;
            if (plainly) { c = s[(x - x0) * COVER + j]; if (ghost) c = mix4(c, o[(x - x0) * COVER + j], ghost); }
            else {
                u32 rb = 0, gg = 0;
                for (int k = 0; k < many; k++) {
                    int v = (int)((unsigned)sy * (unsigned)j) + sy * (2 * k + 1) / (2 * many) - 32768, iv, fv;
                    if (v < 0) v = 0;
                    iv = v >> 16; fv = v >> 8 & 255;
                    if (iv > COVER - 2) { iv = COVER - 2; fv = 255; }
                    const u32 *q = s + iu * COVER + iv; u32 e = mix4(mix4(q[0], q[1], (unsigned)fv), mix4(q[COVER], q[COVER + 1], (unsigned)fv), (unsigned)fu);
                    if (ghost) { q = o + iu * COVER + iv; e = mix4(e, mix4(mix4(q[0], q[1], (unsigned)fv), mix4(q[COVER], q[COVER + 1], (unsigned)fv), (unsigned)fu), ghost); }
                    rb += e & 0xff00ff; gg += e >> 8 & 0xff;
                }
                int sh = many == 4 ? 2 : many == 2 ? 1 : 0; c = (rb >> sh & 0xff00ff) | (gg >> sh) << 8;
            }
            b[x * SH + p] = (dim > 255 ? c : mul(c, dim)) | 0xff000000;
        }
    }
}
static void glow_led(u32 *b, int x, int y, u32 c, unsigned v) /* v 0..256 */
{
    for (int i = 0; i < 57; i++)
        for (int j = 0; j < 57; j++) {
            const unsigned char *m = a_led + (i * 57 + j) * 2; int X = x + i - 28, p = SH - 1 - y + j - 28;
            if (X < 0 || X >= SW || p < 0 || p >= SH || !(m[0] | m[1])) continue;
            u32 *q = b + X * SH + p; unsigned lens = m[0] * v >> 8;
            if (lens) *q = adds(mul(*q, 256 - lens), adds(mul(c, lens * 140 >> 8), mul(0xffffff, lens * 115 >> 8)) & 0xffffff);
            *q = adds(*q, mul(c, m[1] * v * 164 >> 15));
        }
}
/* Two lights in the straps at a time, slowly up and slowly down, then another two. Close to the haunted record they turn red. */
static void leds(const Game *g, u32 *b)
{
    static const u32 C[4] = {0x32ff50, 0xb03eff, 0xfffaf0, 0x28e8ff};
    int n = (int)(g->run_t / 3.6f); float u = g->run_t - (float)n * 3.6f, v = u < 1.55f ? .5f - .5f * cosf(3.1416f * clampf(u / 1.4f, 0, 1)) : .5f + .5f * cosf(3.1416f * clampf((u - 1.55f) / 1.95f, 0, 1)), near = fabsf(g->place - (float)g->haunted);
    int a = 0, two = 0;
    for (int k = 0; k <= n; k++) {                          /* never the same ones twice running */
        int a1 = (int)(hash((unsigned)k * 3 + (unsigned)g->haunted * 91) % 12), b1 = (a1 + 1 + (int)(hash((unsigned)k * 3 + 1) % 11)) % 12;
        if (k) while (a1 == a || a1 == two) a1 = (a1 + 1) % 12;
        if (k) while (b1 == a || b1 == two || b1 == a1) b1 = (b1 + 1) % 12;
        a = a1; two = b1;
    }
    for (int i = 0; i < 2; i++) {
        int id = i ? two : a, hot = near < (i ? 1.3f : 2.3f); float w = hot && v < .6f ? .6f : v;
        if (w > .01f) glow_led(b, led_at[id][0], led_at[id][1], hot ? 0xff2430 : C[(hash((unsigned)n * 5 + 2) + (unsigned)i * (1 + hash((unsigned)n * 5 + 3) % 3)) & 3], (unsigned)(w * 256));
    }
}
static void dig_draw(const Game *g, u32 *b)
{
    static const u32 EDGE[6] = {0xf0e1c8, 0xc878ff, 0xff78b4, 0xe6d2aa, 0xaa96dc, 0xffaa5a};
    char s[16]; int first = (int)floorf(g->place + 1e-4f); float fr = g->place - (float)first, up = g->won ? clampf(g->over / .55f, 0, 1) : 0, f = face(g);
    if (fr < 1e-3f) fr = 0;
    up = up * up * (3 - 2 * up);
    memcpy(b, a_shop, SW * SH * 4);
    if (g->won) { unsigned a = (unsigned)(up * (.8f + .2f * sinf(g->clock * 8)) * 256); for (int i = 0; i < SW * SH; i++) if (a_aura[i] > 1) b[i] = adds(b[i], mul(0xb6ff28, a_aura[i] * a >> 8)); }
    for (int i = first + 7; i > first; i--) {
        if (i >= COVERS) continue;
        float z = (float)i - g->place, w = COVER - 3 * z, y = COVER_Y2 / 2.f - 3.8f * z, k = .92f - .1f * z;
        unsigned dim = z < .02f ? 256 : (unsigned)((k < .25f ? .25f : k) * 256);
        sleeve(b, g->order2[i], w, w, y, 187, dim, i == g->haunted ? (unsigned)(f * 256) : 0, fr > 0 && i == first + 1 ? 0 : 5);
        rect(b, (int)(187 - w / 2 + .5f), SH - (SH - (int)(y + .5f) + (int)(w + .5f)), (int)(w + .5f), 1, mul(EDGE[i % 6], dim), 256);
    }
    if (first < COVERS) {
        float big = 1 + .04f * up + .1f * sinf(fr * 1.5708f), q = cosf(fr * 1.5708f);
        sleeve(b, g->order2[first], COVER * big, COVER * big * (q < .03f ? .03f : q), COVER_Y2 / 2.f + 10 * fr - 12 * up, 187, (unsigned)(256 - 64 * fr), first == g->haunted ? (unsigned)(f * 256) : 0, 0);
    }
    sprite(b, a_stand, stand_X, stand_P, stand_W, stand_N, 0, 0);
    leds(g, b);
    int bad = g->sorry > 0;
    if (bad) rect(b, 0, 0, SW, SH, 0xff1830, 44);
    hearts(g, b, 1);
    if (!g->won) { snprintf(s, sizeof s, "0:%02d", (int)ceilf(g->left)); right(b, &SM, 330, 24, s, g->left < 4 && ((int)(g->clock * 4) & 1) ? 0xff3c46 : 0xf4ecff); }
    if (!bad && !g->won) { rect(b, 0, 272, SW, 48, 0x06030c, 184); centre(b, &SM, 293, "Turn to flip, Centre to grab", 0xb6ff28); return; }
    rect(b, 0, 254, SW, 66, 0x06030c, 204);
    centre(b, &BIG, 270, g->won ? "Got it!" : g->left <= 0 ? "Too slow!" : "Wrong record!", g->won ? 0xb6ff28 : 0xff3c46);
    centre(b, &SM, 300, g->won ? "Now go get that demon" : "You lose a heart", 0xf4ecff);
}
/* ---------------------------------------------------------------- the lot */
static void row(u32 *b, int y, int h, int x, const char *l, const char *v, int on)
{
    if (on) rect(b, x, y - h / 2 + 1, SW - 2 * x, h - 2, 0xb6ff28, 256);
    if (!v) { centred(b, &SM, y, l, on ? 0x0a0512 : 0xb6ff28); return; }
    plain(b, &SM, x + 14, y, l, on ? 0x0a0512 : 0xf4ecff); plain(b, &SM, SW - x - 14 - width(&SM, v), y, v, on ? 0x0a0512 : 0xb6ff28);
}
static void ending(const Game *g, u32 *b)
{
    if (g->state != ST_WIN) {
        for (int y = 0; y < SH; y++) {                              /* the scene goes dark, more so further down */
            unsigned k = y < 200 ? 108 - (unsigned)y * 77 / 200 : 31;
            for (int x = 0; x < SW; x++) { u32 *p = b + x * SH + SH - 1 - y; *p = mul(*p, k) | 0xff000000; }
        }
        sprite(b, a_over, over_X, over_P, over_W, over_N, 0, 0);
        centre(b, &BIG, 180, g->state == ST_CRACK ? "It cracked!" : "Ya dead fool!", 0xff50b4);
        row(b, 228, 36, 30, "Press Centre to try again", 0, !g->menu); row(b, 264, 36, 30, "Back to title", 0, g->menu);
        return;
    }
    rect(b, 0, 64, SW, 190, 0x06030c, 226);
    centre(b, &HUGE_, 90, "Exorcised!", 0xb6ff28);
    for (int i = 0; i < HEARTS; i++) {
        int x = 133 + i * 27;
        if (i >= g->you) AT(b, heart0, x, 130); else if (g->gained && i == g->you - 1) AT(b, heart2, x, 130); else AT(b, heart1, x, 130);
    }
    if (g->gained) text(b, &SM, 268, 130, "+1", 0xb6ff28);
    int on = !g->menu;
    if (on) rect(b, 40, 150, SW - 80, 62, 0xb6ff28, 256); else rect(b, 40, 217, SW - 80, 32, 0xb6ff28, 256);
    centred(b, &SM, 167, "Press Centre for the", on ? 0x0a0512 : 0xb6ff28); centred(b, &SM, 194, "next haunted record", on ? 0x0a0512 : 0xb6ff28);
    centred(b, &SM, 232, "Back to title", on ? 0xb6ff28 : 0x0a0512);
}
void game_draw(const Game *g, u32 *b, int pos)
{
    char s[80];
    if (g->state == ST_TITLE) {
        memcpy(b, a_title, SW * SH * 4);
        picture(b, a_pills + g->sound * SW * PILL_H * 4, 0, PILL_Y, SW, PILL_H, 256);
    } else if (g->state == ST_SOLO) solo_draw(g, b, pos);
    else if (g->state == ST_DIG) dig_draw(g, b);
    else {
        memcpy(b, CITIES[g->city].bg, SW * SH * 4);
        if (g->state != ST_CITY) {
            scenery(g, b); darken(g, b);
            if (g->state == ST_PLAY || g->state == ST_HURT || g->state == ST_CRACK) omens(g, b, 1);
            if (g->state == ST_BANISH && g->end_t < .5f) omens(g, b, 1 - g->end_t * 2);
            if (g->state == ST_BANISH) marks(g, b, g->end_t, clampf(g->end_t * 2, 0, 1));
            if (g->state == ST_FINISH && g->end_t < DRAW_T + .3f) marks(g, b, g->end_t + 4, clampf((DRAW_T + .3f - g->end_t) / .3f, 0, 1));
        }
        else if (g->city == 0) dancer(g, b);
        record(g, b, (const void *)CITIES[g->city].bg, pos);
        if (g->state != ST_CITY) demon(g, b);
        sprite(b, a_front, front_X, front_P, front_W, front_N, 0, 0);
    }
    if (g->state == ST_CITY) city_page(g, b);
    if (g->state >= ST_INTRO && g->state <= ST_CRACK) {
        if (g->mist > 0 && g->mist < 1) puffs(g, b);
        if (g->state == ST_MATCH) match(g, b);
        if (g->state == ST_FINISH && g->end_t < DRAW_T + .5f) rect(b, 0, 0, SW, SH, 0x050209, (int)(90 * clampf((DRAW_T + .5f - g->end_t) * 3, 0, 1)));   /* so the red reads as red */
        if (g->cast >= 0) symbol(g, b);
        if (g->state != ST_MATCH && (g->cast < 0 || g->cast > DRAW_T + .15f))
            sprite(b, a_hand, hand_X, hand_P, hand_W, hand_N, -HAND_DX + (int)g->hand_d - (int)(g->lift * 5), -HAND_DY + (int)(fabsf(g->hand_d) * .12f) + (int)(g->lift * 8));
    }
    if (g->swipe > 0 && g->state <= ST_CRACK) claws(g, b);
    if (g->state == ST_PLAY) { hud(g, b); blocked(g, b); }
    if (g->state == ST_BANISH && g->end_t > .35f) {
        float in = (g->end_t - .35f) / .16f, away = g->end_t > 1.9f ? (g->end_t - 1.9f) / .2f : 0;
        int x = in < 1 ? (int)((1 - in) * SW) : (int)(-away * SW);
        if (in > 1 && in < 2.2f) x += (int)(4 * sinf(in * 30));
        sprite(b, a_banner, banner_X, banner_P, banner_W, banner_N, x, 0);
    }
    if (g->flash > 0) rect(b, 0, 0, SW, SH, g->flash_c, (int)(g->flash * g->flash * 120));
    if (g->state >= ST_WIN && g->state <= ST_CRACK && g->end_t > .7f) ending(g, b);
    if (g->paused) {
        static const char *const l[6] = {"Keep playing", "Sound", "Sound delay", "Difficulty", "Start this level over", "Back to title"};
        rect(b, 0, 0, SW, SH, 0x06030c, 238);
        centre(b, &BIG, 36, "Paused", 0xf4ecff);
        for (int i = 0; i < 6; i++) {
            const char *v = i == 1 ? SOUND[g->sound] : i == 2 ? s : i == 3 ? LEVEL[g->level] : 0;
            if (g->sound_ok) snprintf(s, sizeof s, "%d ms", delay_ms[g->delay]); else snprintf(s, sizeof s, "no output");
            row(b, 78 + i * 34, 34, 22, l[i], v, i == g->row);
        }
        snprintf(s, sizeof s, "Level %d    %d.%d fps    draw %d.%d ms", g->lvl, g->fps10 / 10, g->fps10 % 10, g->draw_ms10 / 10, g->draw_ms10 % 10);
        centred(b, &TINY, 288, s, 0xa890c8);
    }
}
