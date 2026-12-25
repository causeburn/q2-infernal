/* One picture of every kind of screen, and how long each takes to draw. shots outdir */
#include "game.h"
#include "gen/assets5.h"
#include <stdio.h>
#include <string.h>
#include <math.h>
#include <time.h>
static u32 b[SW * SH]; static const char *dir;
static double now(void) { struct timespec p; clock_gettime(CLOCK_MONOTONIC, &p); return p.tv_sec * 1e3 + p.tv_nsec / 1e6; }
static void shot(const Game *g, const char *n)
{
    char p[200];
    double a = now(); for (int i = 0; i < 40; i++) game_draw(g, b, 30000 + i * 900);
    printf("%-10s %.2f ms\n", n, (now() - a) / 40);
    snprintf(p, sizeof p, "%s/%s.ppm", dir, n); FILE *f = fopen(p, "wb"); fprintf(f, "P6 %d %d 255\n", SW, SH);
    for (int y = 0; y < SH; y++) for (int x = 0; x < SW; x++) { u32 c = b[x * SH + SH - 1 - y]; if (c >> 24 != 255) puts("see-through pixel"); fputc(c >> 16, f); fputc(c >> 8, f); fputc(c, f); }
    fclose(f);
}
int main(int c, char **v)
{
    static Game g, k; char n[24]; dir = c > 1 ? v[1] : ".";
    game_init(&g, 77); g.sound_ok = 1; g.you = 3; g.dim = 1; g.clock = 3.1f; g.run_t = 10; g.lvl = 4; g.fps10 = 600; g.draw_ms10 = 52; g.lift = 0; g.song = 0; g.idle = 0;
    g.state = ST_TITLE; for (g.sound = 0; g.sound < 3; g.sound++) { snprintf(n, sizeof n, "title%d", g.sound); shot(&g, n); }
    g.sound = 0; g.state = ST_CITY; g.choice = 4; g.city = 3; shot(&g, "city"); g.choice = 0; shot(&g, "city0");
    g.state = ST_PLAY; g.out = .95f; g.need = 9; g.vel = 240; g.combo = 3;
    for (int i = 0; i < 4; i++)
        for (int m = 0; m < 3; m++) { g.who = i; g.city = i; g.mood = m; g.swipe = m == 1 && i == 1 ? .8f : 0; g.flash = g.swipe * .6f; g.flash_c = 0xff1830; snprintf(n, sizeof n, "mood%d%d", i, m); shot(&g, n); }
    g.mood = 0; g.swipe = g.flash = 0; g.out = .74f;
    g.tension = .5f; shot(&g, "fast"); g.tension = 0; g.vel = 0; g.combo = 0; g.idle = 3; shot(&g, "spin"); g.idle = 0; g.mode = M_RED; g.slow_t = 2; shot(&g, "stop");
    g.mode = M_CAST; g.cast = .4f; shot(&g, "draw"); g.mode = M_PULL; g.cast = -1;
    k = g; k.state = ST_HURT; k.out = .95f; k.end_t = 2; k.you = 0; k.who = k.city = 1; shot(&k, "lose"); k.state = ST_CRACK; k.menu = 1; shot(&k, "crack");
    k.state = ST_WIN; k.mist = 1; k.gained = 1; k.you = 4; k.menu = 0; shot(&k, "win"); k.menu = 1; k.gained = 0; shot(&k, "win1");
    k = g; k.state = ST_MATCH; k.you = 2; for (int i = 0; i < 6; i++) k.order[i] = i;
    k.match_t = 5; k.set = 1; shot(&k, "match"); k.wrong_t = 1; shot(&k, "wrong");
    /* claws, blocks, the last stand, the dark */
    k = g; k.mode = M_PULL; k.out = .93f; k.vel = 200; k.combo = 3; k.lvl = 1;
    for (int i = 0; i < 4; i++) for (int s = 0; s < 2; s++) {
        k.who = i; k.city = i; k.out = .35f + .08f * (float)(i * 2 + s); k.dark = .7f * k.out; k.claw_s = s; k.blocks = i ? 3 : 0;
        k.claw = CLAW_UP; k.mood = 0; k.clock = 3.1f + .06f * (float)i; k.bub_t = k.burst_t = 0; snprintf(n, sizeof n, "claw%d%d", i, s); shot(&k, n);
        k.claw = CLAW_OFF; k.mood = 2; k.bub_t = 1.4f; k.burst_t = .2f; k.bub_s = s; for (int j = 0; j < 3; j++) k.swear[j] = (i * 6 + s * 3 + j) % 12; snprintf(n, sizeof n, "block%d%d", i, s); shot(&k, n);
    }
    k.claw = 0; k.bub_t = k.burst_t = 0;
    for (int i = 0; i < 4; i++) {
        k.who = k.city = i; k.out = .42f; k.dark = .3f; k.mood = 0; k.slow_t = 0; snprintf(n, sizeof n, "bar%da", i); shot(&k, n);
        k.out = .62f; k.from = .47f; k.jump_t = .5f; k.slow_t = 3; k.mood = 2; k.dark = .47f; snprintf(n, sizeof n, "bar%db", i); shot(&k, n);
        k.jump_t = 0; k.slow_t = 0; k.out = .93f; k.mood = 0; k.dark = .8f; k.claw = CLAW_UP; snprintf(n, sizeof n, "bar%dc", i); shot(&k, n); k.claw = 0;
    }
    for (int i = 0; i < 8; i++) { static const float O[8] = {.15f, .28f, .4f, .52f, .64f, .76f, .88f, .96f}; k.out = O[i]; k.dark = .88f * powf(O[i], 1.3f); k.who = k.city = i % 4; k.clock = 3.1f + 1.7f * (float)i; snprintf(n, sizeof n, "omen%d", i); shot(&k, n); }
    k.clock = 3.28f; k.out = 0; k.mood = 1; k.dark = 0; shot(&k, "bar0"); k.out = .3f; k.mood = 0; k.claw = CLAW_UP; shot(&k, "low");
    k.claw = 0; k.state = ST_BANISH; k.out = 1; k.dark = 1; k.mood = 2; for (int i = 0; i < 4; i++) { k.who = i; k.city = i; k.end_t = .3f + .5f * (float)i; snprintf(n, sizeof n, "banish%d", i); shot(&k, n); }
    k.state = ST_FINISH; k.sym = 4; k.cast = k.end_t = .5f; shot(&k, "finish0"); k.end_t = 1.6f; k.cast = 1.6f; k.dark = .2f; k.mist = .25f; shot(&k, "finish1");
    k = g; k.state = ST_SOLO; k.city = 0; k.lvl = 3; k.total = 19; k.left = 4; k.over = -1; k.ph = SO_INTRO; k.run_t = 1; shot(&k, "solo0");
    { static const int P[7] = {1, -1, -1, 1, -1, 1, 1}; for (int i = 0; i < 7; i++) { k.pat[i] = P[i]; k.at_b[i] = .5f * (float)i; k.res[i] = 0; } }
    k.ph = SO_WATCH; k.n = 4; k.b0 = 4; k.run_t = 1.8f + .6f; k.hype = .1f; shot(&k, "solo1");
    k.ph = SO_TURN; k.n = 5; k.round = 2; k.limit = 4; k.got = 2; k.res[0] = 1; k.res[1] = 2; k.done_t[0] = 2; k.done_t[1] = 2.35f; k.hype = .4f; shot(&k, "solo2");
    k.ph = SO_RESULT; k.n = 7; k.round = 3; k.got = 7; for (int i = 0; i < 7; i++) { k.res[i] = 1; k.done_t[i] = 1.5f; } k.hype = .66f; shot(&k, "solo3");
    k.ph = SO_NUTS; k.hype = .8f; k.left = 2.4f; shot(&k, "solo4"); k.won = 1; k.over = 1; shot(&k, "solo5"); k.won = 0; k.left = 0; shot(&k, "solo6");
    k = g; k.state = ST_DIG; k.lvl = 2; k.over = -1; k.left = 9; k.haunted = 9; for (int i = 0; i < COVERS; i++) k.order2[i] = (i * 7 + 3) % COVERS;
    static const float P[8] = {4, 4.4f, 8, 9.25f, 9.42f, 9.7f, 10, 9};
    for (int i = 0; i < 8; i++) { k.place = P[i]; k.at = (int)P[i]; k.run_t = 1.3f + 3.6f * (float)i; snprintf(n, sizeof n, "dig%d", i); shot(&k, n); }
    k.won = 1; k.over = 1; shot(&k, "dig8"); k.won = 0; k.over = -1; k.sorry = 1; k.place = 5; shot(&k, "dig9");
    g.paused = 1; g.row = 1; shot(&g, "pause"); return 0;
}
