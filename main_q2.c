/* SPDX-License-Identifier: GPL-3.0-only
 * Q2 runtime: framebuffer page flips, the input socket on its own thread, and the frame loop.
 * Framebuffer checks follow lampsonlnguyen/q2-flappybird. */
#define _GNU_SOURCE
#include "game.h"
#include "audio.h"
#include "song.h"
#define Q2_APP_ID "infernal"
#include "q2_app_dir.h"
#include <errno.h>
#include <fcntl.h>
#include <linux/fb.h>
#include <poll.h>
#include <pthread.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <time.h>
#include <unistd.h>
#define SOCK "/tmp/q2-infernal.input.sock"
static volatile sig_atomic_t stopping;
static int input = -1, wheel, done;
static int keys[32], key_w, key_r;
static u32 buf[SW * SH];
static void on_term(int s) { (void)s; stopping = 1; }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (double)t.tv_sec + (double)t.tv_nsec / 1e9; }
static int number(const char *s)
{
    int sign = 1, v = 0;
    while (*s == ' ') s++;
    if (*s == '-') { sign = -1; s++; }
    while (*s >= '0' && *s <= '9' && v < 100000) v = v * 10 + *s++ - '0';
    return sign * v;
}
/* The wheel goes straight to the sound from here, so a scratch never waits for a frame. */
static void *listen_input(void *unused)
{
    (void)unused;
    while (!__atomic_load_n(&done, __ATOMIC_ACQUIRE)) {
        struct pollfd p = {input, POLLIN, 0};
        if (poll(&p, 1, 100) <= 0) continue;
        char m[64];
        ssize_t n = recv(input, m, sizeof m - 1, MSG_DONTWAIT);
        if (n <= 0) continue;
        m[n] = 0;
        if (m[0] == 'w') {
            int d = number(m + 1);
            audio_wheel(d);
            __atomic_fetch_add(&wheel, d, __ATOMIC_RELAXED);
        } else if (m[0] == 'k' && m[1] == ' ' && (m[2] == 'd' || m[2] == 'u')) {
            int w = key_w;
            if (w - __atomic_load_n(&key_r, __ATOMIC_ACQUIRE) < 32) {
                keys[w & 31] = number(m + 3) * 2 + (m[2] == 'd');
                __atomic_store_n(&key_w, w + 1, __ATOMIC_RELEASE);
            }
        }
    }
    return 0;
}
/* Sound, difficulty, sound delay, city and the best level, kept beside the app. */
static void settings(Game *g, int save)
{
    char p[480], q[490];
    snprintf(p, sizeof p, "%s/userdata", q2_app_dir());
    if (save) mkdir(p, 0777);
    snprintf(p, sizeof p, "%s/userdata/settings", q2_app_dir()); snprintf(q, sizeof q, "%s.new", p);
    FILE *f = fopen(save ? q : p, save ? "w" : "r");
    if (!f) return;
    if (save) {
        fprintf(f, "%d %d %d %d %d\n", g->sound, g->level, g->delay, g->choice, g->best);
        if (!fclose(f)) rename(q, p);
        return;
    }
    char t[80]; int v[5] = {0, 1, 2, 0, 0}, i = 0;
    if (fgets(t, sizeof t, f))
        for (char *s = t; i < 5 && *s; i++) { v[i] = number(s); while (*s == ' ') s++; while (*s && *s != ' ') s++; }
    fclose(f);
    if (v[0] >= 0 && v[0] < 3) g->sound = v[0];
    if (v[1] >= 0 && v[1] < 3) g->level = v[1];
    g->delay = v[2] & 3;
    if (v[3] >= 0 && v[3] < 5) g->choice = v[3];
    if (v[4] > 0) g->best = v[4];
}
int main(int argc, char **argv)
{
    struct sigaction sa = {.sa_handler = on_term};
    sigaction(SIGTERM, &sa, 0); sigaction(SIGINT, &sa, 0);
    int fb = open("/dev/fb0", O_RDWR | O_CLOEXEC);
    struct fb_var_screeninfo var; struct fb_fix_screeninfo fix;
    if (fb < 0 || ioctl(fb, FBIOGET_VSCREENINFO, &var) || ioctl(fb, FBIOGET_FSCREENINFO, &fix)) return 1;
    unsigned stride = fix.line_length / 4, front = var.yoffset;
    if (var.xres != SH || var.yres != SW || var.bits_per_pixel != 32 || var.red.offset != 16 || stride < SH) return 1;
    unsigned rows = fix.smem_len / fix.line_length;
    if (rows > var.yres_virtual) rows = var.yres_virtual;
    if (rows < SW || front > rows - SW) return 1;
    u32 *px = mmap(0, fix.smem_len, PROT_READ | PROT_WRITE, MAP_SHARED, fb, 0);
    if (px == MAP_FAILED) return 1;
    struct sockaddr_un addr = {.sun_family = AF_UNIX, .sun_path = SOCK};
    input = socket(AF_UNIX, SOCK_DGRAM | SOCK_CLOEXEC, 0);
    unlink(SOCK);
    if (input < 0 || bind(input, (struct sockaddr *)&addr, sizeof addr)) return 1;
    static Game g;
    game_init(&g, (u32)(now() * 1000));
    settings(&g, 0); audio_mode(g.sound); song_init(q2_app_dir());
    g.song = g.choice ? g.choice - 1 : 0; song_want(g.song);
    const char *dev = argc > 1 ? argv[1] : 0, *vol = argc > 2 ? argv[2] : 0;
    g.delay_ms = audio_open(dev, vol, delay_ms[g.delay]); g.sound_ok = g.delay_ms > 0;
    pthread_t th;
    if (pthread_create(&th, 0, listen_input, 0)) { audio_close(); song_quit(); unlink(SOCK); return 1; }
    unsigned shown = front; int pan = rows >= 2 * SW && (front == 0 || front == SW);
    double last = now(), stat = last, draw = 0, still = 0; int frames = 0;
    while (!stopping) {
        double t = now(), dt = t - last;
        last = t;
        if (dt > .05) dt = .05;
        if (dt < .001) dt = .001;
        int r = key_r;
        while (r != __atomic_load_n(&key_w, __ATOMIC_ACQUIRE)) { int k = keys[r & 31]; __atomic_store_n(&key_r, ++r, __ATOMIC_RELEASE); game_key(&g, k >> 1, k & 1); }
        int w = __atomic_exchange_n(&wheel, 0, __ATOMIC_RELAXED);
        /* With no sound there is no worker to move the record, so mix into nothing. */
        if (!g.sound_ok) { static short waste[4410 * 2]; int n = (int)(dt * 44100); audio_mix(waste, n > 4410 ? 4410 : n); }
        g.song_pos = audio_song_pos();
        game_tick(&g, (float)dt, w);
        audio_motor(g.motor); audio_tempo(g.tempo); audio_scene(game_audio(&g)); audio_drums(g.drums); audio_crowd(g.won ? 256 : 30 + (int)(g.hype * 130 + g.cheer * 95)); audio_mode(g.sound);
        if (g.song_changed) { g.song_changed = 0; song_want(g.song); }
        if (g.rewind) { g.rewind = 0; audio_rewind(); }
        if (g.save) { g.save = 0; settings(&g, 1); }
        if (g.snd) { audio_fx(g.snd); g.snd = 0; }
        if (g.snd2) { audio_fx2(g.snd2); g.snd2 = 0; }
        if (g.delay_changed) {
            g.delay_changed = 0; audio_close();
            g.delay_ms = audio_open(dev, vol, delay_ms[g.delay]); g.sound_ok = g.delay_ms > 0;
            last = now();
        }
        double a = now();
        game_draw(&g, buf, audio_pos());
        unsigned target = pan ? (shown ? 0 : SW) : shown;
        for (int y = 0; y < SW; y++) memcpy(px + (target + (unsigned)y) * stride, buf + y * SH, SH * 4);
        draw += now() - a; frames++;
        if (pan) {
            var.yoffset = target;
            if (!ioctl(fb, FBIOPAN_DISPLAY, &var)) shown = target;
            else pan = 0;
        }
        still = now() - t;                        /* the flip normally waits for the screen */
        if (still < .008) usleep((useconds_t)((.0166 - still) * 1e6));
        t = now();
        if (t - stat >= 1) {
            if (!g.paused || !g.fps10) { g.fps10 = (int)(frames / (t - stat) * 10 + .5); g.draw_ms10 = (int)(draw / frames * 10000 + .5); }
            frames = 0; draw = 0; stat = t;
        }
    }
    __atomic_store_n(&done, 1, __ATOMIC_RELEASE);
    pthread_join(th, 0);
    audio_close(); song_quit();
    if (shown != front) { var.yoffset = front; ioctl(fb, FBIOPAN_DISPLAY, &var); }
    close(input); unlink(SOCK);
    return 0;
}
