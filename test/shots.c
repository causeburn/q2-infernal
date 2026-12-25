/* One picture of every kind of screen, and how long each takes to draw. shots outdir */
#include "game.h"
#include "gen/assets5.h"
#include <stdio.h>
#include <string.h>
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
    game_init(&g, 77); g.sound_ok = 1; g.you = 3; g.demon = 7; g.dim = 1; g.clock = 3.1f; g.run_t = 10; g.lvl = 4; g.fps10 = 600; g.draw_ms10 = 52; g.lift = 0; g.song = 0; g.idle = 0;
    g.state = ST_TITLE; for (g.sound = 0; g.sound < 3; g.sound++) { snprintf(n, sizeof n, "title%d", g.sound); shot(&g, n); }
    g.sound = 0; g.state = ST_CITY; g.choice = 4; g.city = 3; shot(&g, "city"); g.choice = 0; shot(&g, "city0");
    g.state = ST_PLAY; g.out = .95f; g.lock = .62f; g.expose = .97f; g.vel = 240; g.combo = 3;
    for (int i = 0; i < 4; i++)
        for (int m = 0; m < 3; m++) { g.who = i; g.city = i; g.mood = m; g.swipe = m == 1 && i == 1 ? .8f : 0; g.flash = g.swipe * .6f; g.flash_c = 0xff1830; snprintf(n, sizeof n, "mood%d%d", i, m); shot(&g, n); }
    g.mood = 0; g.swipe = g.flash = 0; g.out = .74f;
    g.tension = .5f; shot(&g, "fast"); g.tension = 0; g.vel = 0; g.combo = 0; g.idle = 3; shot(&g, "spin"); g.idle = 0; g.mode = M_RED; g.slip = 1; shot(&g, "stop");
    g.mode = M_CAST; g.cast = .4f; shot(&g, "draw"); g.mode = M_PULL; g.cast = -1;
    k = g; k.state = ST_HURT; k.out = .95f; k.end_t = 2; k.you = 0; k.who = k.city = 1; shot(&k, "lose"); k.state = ST_CRACK; k.menu = 1; shot(&k, "crack");
    k.state = ST_WIN; k.mist = 1; k.gained = 1; k.you = 4; k.menu = 0; shot(&k, "win"); k.menu = 1; k.gained = 0; shot(&k, "win1");
    k = g; k.state = ST_MATCH; k.you = 2; for (int i = 0; i < 6; i++) k.order[i] = i;
    k.match_t = 5; k.set = 1; shot(&k, "match"); k.wrong_t = 1; shot(&k, "wrong");
    k = g; k.state = ST_SOLO; k.city = 0; k.left = 12;
    for (int i = 0; i < 4; i++) { k.hype = (float)i / 3; k.won = i == 3; k.over = i == 3 ? 1 : -1; k.clock = 3 + 1.7f * (float)i; snprintf(n, sizeof n, "solo%d", i); shot(&k, n); }
    k.won = 0; k.hype = .6f; k.left = 0; k.over = 1; shot(&k, "solo4");
    k = g; k.state = ST_DIG; k.lvl = 2; k.over = -1; k.left = 9; k.haunted = 9; for (int i = 0; i < COVERS; i++) k.order2[i] = (i * 7 + 3) % COVERS;
    static const float P[8] = {4, 4.4f, 8, 9.25f, 9.42f, 9.7f, 10, 9};
    for (int i = 0; i < 8; i++) { k.place = P[i]; k.at = (int)P[i]; k.run_t = 1.3f + 3.6f * (float)i; snprintf(n, sizeof n, "dig%d", i); shot(&k, n); }
    k.won = 1; k.over = 1; shot(&k, "dig8"); k.won = 0; k.over = -1; k.sorry = 1; k.place = 5; shot(&k, "dig9");
    g.paused = 1; g.row = 1; shot(&g, "pause"); return 0;
}
