/* SPDX-License-Identifier: GPL-3.0-only
 * Infernal Rhythms: rules and drawing. The buffer is the panel's own order:
 * view (x, y) is buf[x * 320 + 319 - y]. */
#include "game.h"
#include "gen/assets.h"
#include "gen/assets2.h"
#include "gen/assets3.h"
#include "gen/songs.h"
#include <math.h>
#include <stdio.h>
#include <string.h>
const int delay_ms[4] = {6, 12, 23, 46};
static const char *const LEVEL[3] = {"Easy", "Normal", "Hard"}, *const SOUND[3] = {"On", "Effects only", "None"};
static const char *const CITY[5] = {"Surprise me", "Neon Alley", "City Hall", "Sunset Rooftop", "Riverfront"};
/* by difficulty: seconds the demon stays pink, seconds of warning before red, slide back a second */
static const float PINK_T[3] = {1.5f, 1.15f, .8f}, WARN_T[3] = {.85f, .7f, .55f}, SLIDE[3] = {.012f, .02f, .022f};
static const float PULL[3] = {.000174f, .000144f, .000129f}, GAP[3] = {1.2f, 1.f, .8f};
#define HIDDEN -.55f                     /* out: nothing shows above the hole */
enum { STEP = 24 };                      /* wheel units to the next symbol */
enum { SAFE_SPEED = 380, STILL = 35 };   /* wheel units a second; a turn is 200 */
#define DRAW_T .6f                       /* the finger's time over the symbol */
#define TRAIL_T 1.3f                     /* each bit of trail fades over this */
static float clampf(float v, float a, float b) { return v < a ? a : v > b ? b : v; }
static float rnd(Game *g, float a, float b)
{
    g->seed = g->seed * 1664525u + 1013904223u;
    return a + (b - a) * (float)(g->seed >> 12) / 1048576.f;
}
static void flash(Game *g, u32 c) { g->flash = 1; g->flash_c = c; }
static void hurt(Game *g, int n);
static void expose_at(Game *g, float from) { g->expose = clampf(from + rnd(g, .085f, .11f), 0, .97f); }
/* Each level is a little harder than the last, down to a floor. */
static float harder(const Game *g, float v, float each, float least)
{
    float k = powf(each, (float)(g->lvl - 1));
    if (k > 2) k = 2;
    return v * (k < least ? least : k);
}
static float match_time(const Game *g) { return harder(g, 8, .95f, .6f); }
static void song(Game *g, int i) { if (g->song != i) { g->song = i; g->song_changed = 1; } else g->rewind = 1; }
static void start(Game *g, int lvl)
{
    g->lvl = lvl; g->who = (lvl - 1) % 4;
    if (g->choice) g->city = g->choice - 1;
    else { int old = g->city; do g->city = (int)rnd(g, 0, 3.99f); while (g->city == old); }
    song(g, g->city);
    g->state = ST_INTRO; g->mode = M_PULL; g->t = g->lock = g->tension = g->end_t = g->run_t = g->dim = 0; g->out = HIDDEN;
    g->you = HEARTS; g->demon = DEMON; g->cast = -1; g->safe_t = g->fizzle = 0; g->sym = (int)rnd(g, 0, 2.99f);
    g->hits = g->misses = g->burns = 0; g->menu = 0; g->wheel_acc = 0;
    g->attack_t = rnd(g, 7, 10); g->mist = 0; g->set = -1; expose_at(g, 0);
}
static float intro_time(const Game *g) { return g->sound == 0 ? 6.f : g->told ? 2.6f : 4.5f; }
static void title(Game *g) { g->state = ST_TITLE; g->paused = 0; g->mist = 0; g->cast = -1; g->swipe = g->flash = g->shake = 0; }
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
    if ((code == KEY_NEXT || code == KEY_PREV) && down) { side(g, code == KEY_NEXT ? 1 : -1); return; }
    if (code != KEY_CENTRE || !down) return;
    if (!g->paused) {
        if (g->state == ST_TITLE) { g->state = ST_CITY; g->settle = 0; g->wheel_acc = 0; }
        else if (g->state == ST_CITY) { g->save = 1; start(g, 1); }
        else if (g->state >= ST_WIN && g->end_t > .9f) {
            if (g->menu) title(g);
            else start(g, g->lvl + (g->state == ST_WIN));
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
    else if (g->row == 4) { g->paused = 0; start(g, g->state < ST_INTRO ? 1 : g->lvl); }
    else title(g);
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
    g->you -= n; g->swipe = 1; g->shake = 1; flash(g, 0xff1830); g->snd = SND_HURT; g->safe_t = 1.1f;
    if (g->you <= 0) { g->you = 0; g->state = ST_HURT; g->end_t = 0; g->menu = 0; g->wheel_acc = 0; }
}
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
    g->swipe = clampf(g->swipe - dt * 2.2f, 0, 1);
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
    g->run_t += dt;
    float dark = g->state == ST_WIN || (g->state == ST_INTRO && g->end_t < intro_time(g) - 2) ? 0.f : 1.f;
    g->dim += (dark - g->dim) * (1 - expf(-dt * 2));
    if (g->state == ST_INTRO) {          /* just the music, then something is wrong with it */
        float left = intro_time(g) - (g->end_t += dt), odd = clampf((2 - left) / 2, 0, 1);
        g->tempo = (int)(1024 * (1 - odd * (.12f + .16f * sinf(g->clock * 9) + .07f * sinf(g->clock * 23))));
        g->motor = touch ? 0 : g->tempo;
        g->out = HIDDEN * (1 - odd * odd * (3 - 2 * odd));
        if (left <= 0) { g->state = ST_PLAY; g->out = 0; g->end_t = 0; g->told = 1; g->idle = 9; }
        return;
    }
    if (g->state >= ST_WIN) {
        g->wheel_acc -= wheel;
        if (g->wheel_acc > STEP) { g->wheel_acc = 0; g->menu = 1; }
        if (g->wheel_acc < -STEP) { g->wheel_acc = 0; g->menu = 0; }
        g->end_t += dt; g->motor = g->tempo = g->state == ST_WIN ? 1024 : 0;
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
        if (was < DRAW_T && g->end_t >= DRAW_T) { g->snd = SND_SCREAM; flash(g, 0xff1830); g->demon = 0; }
        if (g->end_t > DRAW_T) { g->shake = clampf(1.2f - g->mist, 0, 1); if (g->end_t > DRAW_T + .5f) g->mist += dt / 2.3f; }
        if (g->mist >= 1) { g->state = ST_WIN; g->end_t = 0; g->mist = 1; g->snd = SND_WIN; g->menu = 0; g->wheel_acc = 0; if (g->lvl > g->best) { g->best = g->lvl; g->save = 1; } }
        return;
    }
    g->mode_t -= dt; g->safe_t -= dt; g->fizzle -= dt;
    g->tempo = g->mode == M_RED || g->mode == M_WARN ? 420 : 1024;    /* the music sags as it attacks */
    g->motor = touch ? 0 : g->tempo;
    /* pull: either way counts, the same */
    if (g->mode != M_RED && g->mode != M_CAST) {
        float pull = speed > 280 ? 280 : speed;
        g->out += pull * harder(g, PULL[d], .97f, .75f) * dt;
        if (g->mode == M_PULL && speed < 25) g->out -= harder(g, SLIDE[d], 1.08f, 0) * dt;
    } else if (g->mode == M_RED) g->out -= harder(g, SLIDE[d], 1.08f, 0) * dt;
    g->out = clampf(g->out, g->lock, 1);
    if (speed > SAFE_SPEED) g->tension += (.25f + (speed - SAFE_SPEED) / 420) * dt;
    else g->tension -= .45f * dt;
    g->tension = clampf(g->tension, 0, 1);
    if (g->tension >= 1) { g->state = ST_CRACK; g->end_t = 0; g->menu = 0; g->wheel_acc = 0; g->snd = SND_CRACK; flash(g, 0xffffff); return; }
    switch (g->mode) {
    case M_PULL:
        g->attack_t -= dt;
        if (g->out >= g->expose) { g->mode = M_PINK; g->mode_t = harder(g, PINK_T[d], .95f, .65f); g->snd = SND_GROWL; }
        else if (g->attack_t <= 0) { g->mode = M_WARN; g->mode_t = harder(g, WARN_T[d], .96f, .75f); g->snd = SND_WARN; }
        break;
    case M_PINK:
        if (g->mode_t <= 0) {
            g->misses++; g->mode = M_PULL; g->out = clampf(g->out - .05f, g->lock, 1);
            expose_at(g, g->out - .03f); hurt(g, 1);
            if (g->attack_t < 1.5f) g->attack_t = 1.5f;
        }
        break;
    case M_CAST:
        if (g->mode_t <= 0) {
            g->hits++; g->demon--; g->lock = g->out; g->sym = (g->sym + 1) % 3; g->mode = M_PULL;
            g->shake = 1; flash(g, 0xff1830); g->snd = SND_HIT; expose_at(g, g->out);
            if (g->attack_t < 1.5f) g->attack_t = 1.5f;
            if (g->demon <= 0) { g->state = ST_BANISH; g->end_t = 0; g->demon = 1; g->snd = SND_BANISH; }
        }
        break;
    case M_WARN:
        if (g->mode_t <= 0) { g->mode = M_RED; g->mode_t = rnd(g, 1.2f, 2.1f); }
        break;
    case M_RED:
        if (speed > STILL && touch && g->safe_t <= 0) { g->burns++; hurt(g, 1); }
        if (g->mode_t <= 0) { g->mode = M_PULL; g->attack_t = harder(g, rnd(g, 8, 14) * GAP[d], .94f, .5f); }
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
typedef struct { const unsigned char *px; const int *tab; int h; } Font;
static const Font BIG = {a_fbig, (const int *)(const void *)a_fbig_t, fbig_H},
                  SM = {a_fsm, (const int *)(const void *)a_fsm_t, fsm_H};
static int width(const Font *f, const char *s) { int w = 0; for (; *s; s++) w += f->tab[(*s - 32) * 3 + 2]; return w >> 6; }
static void text(u32 *b, const Font *f, int x, int y, const char *s, u32 c)
{
    int fx = x << 6;
    for (; *s; s++) {
        const int *t = f->tab + (*s - 32) * 3; const unsigned char *g = f->px + t[0];
        for (int i = 0; i < t[1]; i++) {
            int X = (fx >> 6) - 2 + i;
            if (X < 0 || X >= SW) continue;
            for (int j = 0; j < f->h; j++) {
                unsigned a = g[i * f->h + j]; int p = SH - y - f->h + j;
                if (a && p >= 0 && p < SH) { u32 *q = b + X * SH + p; a += a >> 7; *q = adds(mul(*q, 256 - a), mul(c, a)); }
            }
        }
        fx += t[2];
    }
}
static void centre(u32 *b, const Font *f, int y, const char *s, u32 c) { text(b, f, (SW - width(f, s)) / 2, y, s, c); }
static const struct { const unsigned char *bg, *thumb; } CITIES[4] = {{a_bg0, a_thumb0}, {a_bg1, a_thumb1}, {a_bg2, a_thumb2}, {a_bg3, a_thumb3}};
#define D(i) {a_demon##i, a_ext##i, demon##i##_X, demon##i##_P, demon##i##_W, demon##i##_N}
static const struct { const unsigned char *px, *ext; int X, P, W, N; } DEMONS[4] = {D(0), D(1), D(2), D(3)};
static const struct { const unsigned char *px; int X, P, W, N; } PILLS[3] = {{a_pill0, pill0_X, pill0_P, pill0_W, pill0_N}, {a_pill1, pill1_X, pill1_P, pill1_W, pill1_N}, {a_pill2, pill2_X, pill2_P, pill2_W, pill2_N}};
static void record(const Game *g, u32 *b, int pos)
{
    const u32 *t = (const void *)a_disc, *base = (const void *)CITIES[g->city].bg;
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
static void demon(const Game *g, u32 *b)
{
    const u32 *s = (const void *)DEMONS[g->who].px; const int *ext = (const void *)DEMONS[g->who].ext, *pmax = (const void *)a_pmax;
    static int inv[SH], sway[SH];
    float out = g->out;
    const int demon_X = DEMONS[g->who].X, demon_P = DEMONS[g->who].P, demon_W = DEMONS[g->who].W, demon_N = DEMONS[g->who].N;
    if (out <= HIDDEN + .01f) return;
    int up = 0, mist = (int)(g->mist * 330);
    if (mist >= 330) return;
    const unsigned char *noise = a_noise; int drift = (int)(g->clock * 26);
    int hot = g->state == ST_PLAY && (g->mode == M_PINK || g->mode == M_CAST);
    int dy = (int)((1 - out) * 160) - up + (int)(2 * sinf(g->clock * 2.3f)), jx = 0;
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
static void pips(u32 *b, int y, const char *name, int n, int of, u32 c)
{
    text(b, &SM, 10, y, name, 0xf4ecff);
    for (int i = 0; i < of; i++) {
        rect(b, 57 + i * 8, y + 5, 8, 12, 0x06030c, 256);
        rect(b, 58 + i * 8, y + 6, 6, 10, i < n ? c : mul(c, 60), 256);
    }
}
static void hud(const Game *g, u32 *b)
{
    pips(b, 4, "You", g->you, HEARTS, 0xb6ff28); pips(b, 24, "Demon", g->demon, DEMON, 0xff3c96);
    /* how far out, with the last symbol's hold in red */
    int h = (int)(clampf(g->out, 0, 1) * 128), k = (int)(g->lock * 128);
    rect(b, 10, 52, 12, 132, 0xd6c4ee, 256); rect(b, 11, 53, 10, 130, 0x0e0618, 256);
    rect(b, 12, 182 - h, 8, h, 0xb6ff28, 256); rect(b, 12, 182 - k, 8, k, 0x7a1024, 256);
    if (k) rect(b, 8, 181 - k, 16, 3, 0xff1830, 256);
    int n = (int)(g->tension * 16 + .5f);
    rect(b, 345, 28, 18, 136, 0xd6c4ee, 256); rect(b, 347, 30, 14, 132, 0x0e0618, 256);
    for (int i = 0; i < 16; i++) { u32 c = i >= 9 ? 0xff3c96 : 0xb6ff28; rect(b, 349, 153 - i * 8, 10, 6, i < n ? c : mul(c, 50), 256); }
    text(b, &SM, 350 - width(&SM, "CRACK") / 2, 4, "CRACK", 0xff3c96);
    const char *m = 0; u32 c = 0xb6ff28;
    if (g->mode == M_PINK) { m = "Press Centre!"; c = 0xff50b4; }
    else if (g->mode == M_WARN || g->mode == M_RED) { m = "Stop turning!"; c = 0xff3040; }
    else if (g->tension > .3f) { m = "Too fast!"; c = 0xffb428; }
    else if (g->mode == M_PULL && g->idle > .6f) m = "Spin the record!";
    if (m) { rect(b, 0, 278, SW, 42, 0x06030c, 150); centre(b, &BIG, 272, m, c); }
}
static void claws(const Game *g, u32 *b)
{
    for (int k = 0; k < 4; k++)
        for (int i = 0; i < 46; i++) {
            float u = (float)i / 45; if (u > (1 - g->swipe) * 5) break;
            stamp(b, 120 + k * 42 + (int)(u * 70), 60 + k * 6 + (int)(u * 190 - 26 * sinf(u * 3.1f)), 0xff2838, (unsigned)(g->swipe * 255 * (1 - fabsf(u - .5f))));
        }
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
    glyph(b, base + g->target, 187, 84, 256, 0xffffff, 130, 0);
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
    pips(b, 4, "You", g->you, HEARTS, 0xb6ff28);
    if (wrong) { rect(b, 0, 208, SW, 60, 0x06030c, 200); centre(b, &BIG, 210, g->late ? "Too slow!" : "Wrong one!", 0xff3c96); }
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
    rect(b, 0, 0, SW, 44, 0x06030c, 180); centre(b, &BIG, -3, "Pick your city", 0xb6ff28);
    rect(b, 0, 212, SW, 108, 0x06030c, 226);
    for (int i = 0; i < 5; i++) {
        int x = 12 + i * 71, on = i == g->choice;
        if (i) picture(b, CITIES[i - 1].thumb, x, 224, 67, 38, on ? 256 : 140);
        else { rect(b, x, 224, 67, 38, on ? 0x34185a : 0x1e0e30, 256); text(b, &BIG, x + 33 - width(&BIG, "?") / 2, 216, "?", on ? 0xd08cff : 0x8a46c8); }
        frame(b, x, 224, 67, 38, on ? 3 : 1, on ? 0xb6ff28 : 0x5c3682);
    }
    centre(b, &SM, 269, CITY[g->choice], 0xb6ff28);
    centre(b, &SM, 293, "Left, right or wheel, then Centre to play", 0xf4ecff);
}
void game_draw(const Game *g, u32 *b, int pos)
{
    char s[80];
    if (g->state == ST_TITLE) {
        memcpy(b, a_title, SW * SH * 4);
        sprite(b, PILLS[g->sound].px, PILLS[g->sound].X, PILLS[g->sound].P, PILLS[g->sound].W, PILLS[g->sound].N, 0, 0);
    } else {
        memcpy(b, CITIES[g->city].bg, SW * SH * 4);
        if (g->state != ST_CITY) scenery(g, b);
        else if (g->city == 0) dancer(g, b);
        record(g, b, pos);
        if (g->state != ST_CITY) demon(g, b);
        sprite(b, a_front, front_X, front_P, front_W, front_N, 0, 0);
    }
    if (g->state == ST_CITY) city_page(g, b);
    if (g->state >= ST_INTRO) {
        if (g->mist > 0 && g->mist < 1) puffs(g, b);
        if (g->state == ST_MATCH) match(g, b);
        if (g->state == ST_FINISH && g->end_t < DRAW_T + .5f) rect(b, 0, 0, SW, SH, 0x050209, (int)(170 * clampf((DRAW_T + .5f - g->end_t) * 3, 0, 1)));   /* so the red reads as red */
        if (g->cast >= 0) symbol(g, b);
        if (g->state != ST_MATCH && (g->cast < 0 || g->cast > DRAW_T + .15f))
            sprite(b, a_hand, hand_X, hand_P, hand_W, hand_N, -HAND_DX + (int)g->hand_d - (int)(g->lift * 5), -HAND_DY + (int)(fabsf(g->hand_d) * .12f) + (int)(g->lift * 8));
    }
    if (g->swipe > 0) claws(g, b);
    if (g->state == ST_PLAY) hud(g, b);
    if (g->state == ST_INTRO) {
        float show = clampf(g->end_t * 3, 0, 1) * clampf((intro_time(g) - 2.1f - g->end_t) * 3, 0, 1);
        if (show > 0) {
            snprintf(s, sizeof s, "Level %d: %s", g->lvl, CITY[g->city + 1]);
            rect(b, 0, 0, SW, 28, 0x06030c, (int)(170 * show)); centre(b, &SM, 2, s, mul(0xf4ecff, (unsigned)(show * 256)));
        }
        if (g->lvl == 1 && !g->told) {
            rect(b, 0, 244, SW, 76, 0x06030c, 200);
            centre(b, &SM, 246, "Demon turns pink: press Centre", 0xff50b4);
            centre(b, &SM, 270, "Record turns red: stop turning", 0xff3040);
            centre(b, &SM, 294, "Too fast and the record cracks", 0xffb428);
        }
    }
    if (g->state == ST_BANISH && g->end_t > .35f) {
        float in = (g->end_t - .35f) / .16f, away = g->end_t > 1.9f ? (g->end_t - 1.9f) / .2f : 0;
        int x = in < 1 ? (int)((1 - in) * SW) : (int)(-away * SW);
        if (in > 1 && in < 2.2f) x += (int)(4 * sinf(in * 30));
        sprite(b, a_banner, banner_X, banner_P, banner_W, banner_N, x, 0);
    }
    if (g->flash > 0) rect(b, 0, 0, SW, SH, g->flash_c, (int)(g->flash * g->flash * 120));
    if (g->state >= ST_WIN && g->end_t > .7f) {
        int w = g->state == ST_WIN, k = g->state == ST_CRACK;
        rect(b, 0, 84, SW, 138, 0x06030c, 222);
        centre(b, &BIG, 84, w ? "Exorcised!" : k ? "It cracked!" : "It got you!", w ? 0xb6ff28 : 0xff3c96);
        if (w) snprintf(s, sizeof s, "Level %d in %d:%02d, %d of %d health left", g->lvl, (int)g->t / 60, (int)g->t % 60, g->you, HEARTS);
        else if (k) snprintf(s, sizeof s, "Level %d. Spin a little slower", g->lvl);
        else snprintf(s, sizeof s, "Level %d. The demon had %d of %d health left", g->lvl, g->demon, DEMON);
        centre(b, &SM, 134, s, 0xf4ecff);
        const char *l[2] = {w ? "Press Centre for the next haunted record" : "Press Centre to try again", "Back to title"};
        for (int i = 0; i < 2; i++) {
            int y = 162 + i * 28, on = i == g->menu;
            if (on) rect(b, 24, y, SW - 48, 26, 0xb6ff28, 256);
            centre(b, &SM, y + 1, l[i], on ? 0x0a0512 : 0xb6ff28);
        }
    }
    if (g->paused) {
        rect(b, 0, 0, SW, SH, 0x06030c, 236);
        centre(b, &BIG, 2, "Paused", 0xf4ecff);
        for (int i = 0; i < 6; i++) {
            static const char *const l[6] = {"Keep playing", "Sound", "Sound delay", "Difficulty", "Start this level over", "Back to title"};
            int y = 52 + i * 31, on = i == g->row;
            if (on) rect(b, 40, y - 2, 295, 28, 0xb6ff28, 256);
            text(b, &SM, 54, y + 1, l[i], on ? 0x0a0512 : 0xf4ecff);
            s[0] = 0;
            if (i == 1) snprintf(s, sizeof s, "%s", SOUND[g->sound]);
            if (i == 2) { if (g->sound_ok) snprintf(s, sizeof s, "%d ms", delay_ms[g->delay]); else snprintf(s, sizeof s, "no output"); }
            if (i == 3) snprintf(s, sizeof s, "%s", LEVEL[g->level]);
            text(b, &SM, 321 - width(&SM, s), y + 1, s, on ? 0x0a0512 : 0xb6ff28);
        }
        snprintf(s, sizeof s, "%d.%d fps    draw %d.%d ms    sound buffer %d ms", g->fps10 / 10, g->fps10 % 10, g->draw_ms10 / 10, g->draw_ms10 % 10, g->delay_ms);
        centre(b, &SM, 242, s, 0xa890c8);
        if (g->best) snprintf(s, sizeof s, "Level %d now, best level cleared %d", g->lvl, g->best); else snprintf(s, sizeof s, "Wheel to move, Centre to change");
        centre(b, &SM, 266, s, 0xa890c8);
        centre(b, &SM, 290, "Hold Return to quit", 0xa890c8);
    }
}
