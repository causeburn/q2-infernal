/* SPDX-License-Identifier: GPL-3.0-only
 * The song keeps its own time. In a solo it makes way for the beat, which is on the record itself: the hand
 * plays it forwards and backwards. The scratch is a second record, read back at the hand's speed,
 * so it is heard at the buffer's delay.
 * Device handoff, DAC mute and volume follow Diamond Bond's Q2 Groovebox (GPL-3.0-only)
 * by way of q2-flappybird. */
#define _GNU_SOURCE
#include "audio.h"
#include "gen/assets.h"
#include "gen/assets2.h"
#include "gen/assets4.h"
#include "gen/assets5.h"
#include <math.h>
#include <pthread.h>
#include <stdint.h>
#ifndef NO_ALSA
#include <alsa/asoundlib.h>
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <unistd.h>
#endif
enum { RATE = 44100 };
static int scene, crowd_in, drums_in, fx2_in, wheel_in, motor_in = 1024, tempo_in = 1024, fx_in, pos_out, gain = 65536;
static double pos, pending, rate_w, rate_m, rate_s;
/* the song on the record: plays from 0, then goes round from `from` to `end` */
static pthread_mutex_t song_mu = PTHREAD_MUTEX_INITIALIZER;
static struct { const short *data; int end, from, ch; } song = {0, TURN, 0, 1};
static int ready, rewind_in, song_out, mode, vol = 256;
static int64_t sp, cp;     /* where the song is, where the scratch is */
static const short *fx_at, *fb_at;
static int fx_left, fb_left, fb_fade, beat_v, crowd_v, cheer_at, drum_v, drum_at, drum_k;
#define FX(n) {a_fx, FX_##n, FX_##n##_N}
#define FX2(n) {a_fx2, FX2_##n, FX2_##n##_N}
#define FX3(n) {a_fx3, FX3_##n, FX3_##n##_N}
static const struct { const unsigned char *data; int at, n; } fx_tab[] = {FX(GROWL), FX(CAST), FX(HIT), FX(HURT), FX(WARN), FX(CRACK), FX(WIN), FX2(SCREAM), FX2(TICK), FX2(TOCK), FX2(BANISH), FX3(FLIP), FX3(GRAB), FX3(MURMUR), FX3(ROAR), FX3(CLAW), FX3(BLOCK), FX3(SUCCESS), FX3(DEATH)};
enum { FX_COUNT = sizeof fx_tab / sizeof *fx_tab };
void audio_scene(int v) { __atomic_store_n(&scene, v, __ATOMIC_RELAXED); }
void audio_drums(int v) { __atomic_store_n(&drums_in, v, __ATOMIC_RELAXED); }
void audio_crowd(int v) { __atomic_store_n(&crowd_in, v, __ATOMIC_RELAXED); }
void audio_wheel(int u) { int v = __atomic_load_n(&scene, __ATOMIC_RELAXED); if (v == 0 || v == 2) __atomic_fetch_add(&wheel_in, u, __ATOMIC_RELAXED); }
void audio_motor(int s) { __atomic_store_n(&motor_in, s, __ATOMIC_RELAXED); }
void audio_tempo(int s) { __atomic_store_n(&tempo_in, s, __ATOMIC_RELAXED); }
void audio_fx(int id) { __atomic_store_n(&fx_in, id, __ATOMIC_RELAXED); }
void audio_fx2(int id) { __atomic_store_n(&fx2_in, id, __ATOMIC_RELAXED); }
int audio_pos(void) { return __atomic_load_n(&pos_out, __ATOMIC_RELAXED); }
void audio_mode(int m) { __atomic_store_n(&mode, m, __ATOMIC_RELAXED); }
/* data 0: end 0 is silence (a song on its way), end -1 the built-in loop */
void audio_song(const short *data, int end, int from, int channels)
{
    pthread_mutex_lock(&song_mu);
    song.data = data; song.end = data ? end : TURN; song.from = data ? from : 0; song.ch = data ? channels : 1; ready = 0; sp = 0;
    if (!data && end < 0) { song.data = (const void *)a_loop; ready = TURN; }
    pthread_mutex_unlock(&song_mu);
}
void audio_song_ready(int n) { __atomic_store_n(&ready, n < 0 ? 0 : n, __ATOMIC_RELEASE); }
void audio_rewind(void) { __atomic_store_n(&rewind_in, 1, __ATOMIC_RELAXED); }
int audio_song_pos(void) { return __atomic_load_n(&song_out, __ATOMIC_RELAXED); }
void audio_mix(short *out, int n)
{
    pending -= __atomic_exchange_n(&wheel_in, 0, __ATOMIC_RELAXED) * (TURN / 200.0);
    double motor = __atomic_load_n(&motor_in, __ATOMIC_RELAXED) / 1024.0, tempo = __atomic_load_n(&tempo_in, __ATOMIC_RELAXED) / 1024.0;
    int id = __atomic_exchange_n(&fx_in, 0, __ATOMIC_RELAXED), md = __atomic_load_n(&mode, __ATOMIC_RELAXED);
    if (id >= 1 && id <= FX_COUNT) { fx_at = (const short *)(const void *)fx_tab[id - 1].data + fx_tab[id - 1].at; fx_left = fx_tab[id - 1].n; }
    int at = __atomic_load_n(&scene, __ATOMIC_RELAXED), solo = at == 2 || at == 4 || at == 5, on = at == 2 || at == 5, drums = __atomic_load_n(&drums_in, __ATOMIC_RELAXED);
    id = __atomic_exchange_n(&fx2_in, 0, __ATOMIC_RELAXED);
    if (id >= 1 && id <= FX_COUNT) { fb_at = (const short *)(const void *)fx_tab[id - 1].data + fx_tab[id - 1].at; fb_left = fx_tab[id - 1].n; fb_fade = 0; }
    else if (id < 0 && fb_left > 1024) { fb_left = 1024; fb_fade = 1; }     /* cut it short, without a click */
    /* Wheel travel comes in lumps, one a UI pass; let it out over about 15 ms, smoothed again. */
    double dt = n / (double)RATE, want = pending / (.015 * RATE);
    double w1 = rate_w + (want - rate_w) * (1 - exp(-dt / .006));
    double m1 = rate_m + (motor - rate_m) * (1 - exp(-dt / .07));
    double s1 = rate_s + (tempo - rate_s) * (1 - exp(-dt / .07));
    double r = rate_w + rate_m, dr = (w1 + m1 - r) / n, st = rate_s, dst = (s1 - st) / n, w = rate_w, dw = (w1 - w) / n;
    pending -= (rate_w + w1) * .5 * n;
    rate_w = w1; rate_m = m1; rate_s = s1;
    double beat_at = pos - floor(pos / TURN) * TURN;
    pos += (r + dr * (n + 1) * .5) * n;
    /* the song sits a little under an effect */
    int to = md || solo ? 0 : at == 3 ? 120 : 256;
    if (fx_left) to = to * 5 / 8;
    int v0 = vol; vol += (to - vol) * n / (n + 400);
    if (vol == v0 && to != vol) vol += to > vol ? 1 : -1;
    int b0 = beat_v, c0 = crowd_v;
    beat_v += ((on && md < 2 ? 256 : 0) - beat_v) * n / (n + 600); if (beat_v < 3 && !on) beat_v = 0;
    crowd_v += ((on && md < 2 ? __atomic_load_n(&crowd_in, __ATOMIC_RELAXED) : 0) - crowd_v) * n / (n + 3000); if (crowd_v < 12 && !on) crowd_v = 0;
    /* the drums keep count from the start of the solo, heard or not, so they come in on the beat */
    if (!solo) drum_at = 0;
    int d0 = drum_v; if (drums) drum_k = drums > 1;
    drum_v += ((on && drums && md < 2 ? 256 : 0) - drum_v) * n / (n + 200); if (drum_v < 3 && !(on && drums)) drum_v = 0;
    const short *drum = (const short *)(const void *)a_drums + drum_k * TURN;
    pthread_mutex_lock(&song_mu);
    if (__atomic_exchange_n(&rewind_in, 0, __ATOMIC_RELAXED)) sp = 0;
    /* Fixed point inside the loop: the position is 16.16 of a sample. */
    const short *d = song.data; int ch = song.ch, got = __atomic_load_n(&ready, __ATOMIC_ACQUIRE);
    int64_t p = sp, end = (int64_t)song.end << 16, back = (int64_t)(song.end - song.from) << 16, q = cp;
    const int64_t whole = (int64_t)SCRATCH_N << 16; const short *sc = (const void *)a_scratch;
    int32_t ri = (int32_t)(st * 65536 * 16), di = (int32_t)(dst * 65536 * 16), wi = (int32_t)(w * 65536 * 16), dwi = (int32_t)(dw * 65536 * 16);
    int32_t bi = (int32_t)(r * 65536 * 16), dbi = (int32_t)(dr * 65536 * 16); int64_t bp = (int64_t)(beat_at * 65536); const int64_t round_ = (int64_t)TURN << 16;
    const short *beat = (const void *)a_loop, *cheer = (const void *)a_cheer;
    int under = md == 0 ? 3 : 6;                             /* the scratch, behind the song or alone */
    if (fx_left) under = under * 3 / 4;
    for (int i = 0; i < n; i++) {
        ri += di; p += ri >> 4;
        if (p >= end) p -= back;
        int k = (int)(p >> 16), f = (int)(p & 65535) >> 1, k1 = k + 1 < song.end ? k + 1 : song.from, L = 0, R = 0;
        if (d && k < got && k1 < got) {
            L = d[k * ch]; L += (d[k1 * ch] - L) * f >> 15;
            R = L;
            if (ch == 2) { R = d[k * 2 + 1]; R += (d[k1 * 2 + 1] - R) * f >> 15; }
        }
        int s = ri >> 4, g = v0 + (vol - v0) * i / n;
        if (s < 16384) g = g * (s >> 2) >> 12;               /* fade out as the record stops */
        L = L * g * 5 >> 11; R = R * g * 5 >> 11;            /* room for the effects */
        wi += dwi; q += wi >> 4;
        int hs = wi < 0 ? -(wi >> 4) : wi >> 4;               /* the hand's speed, 65536 the song's own */
        if (md < 2 && !solo && hs > 300) {
            while (q >= whole) q -= whole;
            while (q < 0) q += whole;
            int a = (int)(q >> 16), b = (int)(q & 65535) >> 1, x = sc[a];
            x += (sc[a + 1 < SCRATCH_N ? a + 1 : 0] - x) * b >> 15;
            x = x * under >> 3;
            if (hs < 40960) x = x * (hs >> 4) / 2560;         /* a slow hand is a quiet one */
            L += x; R += x;
        }
        if (b0 | beat_v) {
            bi += dbi; bp += bi >> 4;
            while (bp >= round_) bp -= round_;
            while (bp < 0) bp += round_;
            int a = (int)(bp >> 16), b = (int)(bp & 65535) >> 1, x = beat[a], v = bi < 0 ? -(bi >> 4) : bi >> 4, hs_ = v;
            x += (beat[a + 1 < TURN ? a + 1 : 0] - x) * b >> 15;
            x = x * (b0 + (beat_v - b0) * i / n) * 5 >> 11;
            if (v < 16384) x = x * (v >> 2) >> 12;            /* a record standing still makes no sound */
            if (md == 1) x = x * 3 >> 2;
            L += x; R += x;
            if (hs_ > 78643) {                                /* fast enough and the needle squeals over it */
                int64_t z = (bp * 9 / 10) % whole; int a2 = (int)(z >> 16), y = sc[a2]; y += (sc[a2 + 1 < SCRATCH_N ? a2 + 1 : 0] - y) * ((int)(z & 65535) >> 1) >> 15;
                int over = hs_ - 78643; if (over > 65536) over = 65536;
                y = y * (over >> 4) / 4096 * (b0 + (beat_v - b0) * i / n) * 7 >> 12; L += y; R += y;
            }
        }
        if (d0 | drum_v) { int x = drum[drum_at] * (d0 + (drum_v - d0) * i / n) * 7 >> 11; L += x; R += x; }
        if (on && ++drum_at >= TURN) drum_at = 0;
        if (c0 | crowd_v) {
            int x = cheer[cheer_at] * (c0 + (crowd_v - c0) * i / n) >> 9;
            if (++cheer_at >= CHEER_N) cheer_at = 0;
            L += x; R += x;
        }
        if (fb_left) { int x = *fb_at++; if (fb_fade) x = x * fb_left / 1024; fb_left--; if (md < 2) { L += x; R += x; } }
        if (fx_left) { int x = *fx_at++; fx_left--; if (md < 2) { L += x; R += x; } }
        if (L > 32767) L = 32767;
        if (L < -32768) L = -32768;
        if (R > 32767) R = 32767;
        if (R < -32768) R = -32768;
        out[2 * i] = (short)((int64_t)L * gain >> 16); out[2 * i + 1] = (short)((int64_t)R * gain >> 16);
    }
    sp = p; cp = q;
    pthread_mutex_unlock(&song_mu);
    __atomic_store_n(&song_out, (int)(p >> 16), __ATOMIC_RELAXED);
    if (pos > 1e9) pos -= floor(pos / TURN) * TURN;
    if (pos < -1e9) pos -= ceil(pos / TURN) * TURN;
    __atomic_store_n(&pos_out, (int)pos, __ATOMIC_RELAXED);
}
#ifndef NO_ALSA
#define DAC "/dev/shanling_dac"
static snd_pcm_t *pcm;
static pthread_t worker;
static int running, jack, period;
static void dac_set(unsigned long request, int v)
{
    int fd = open(DAC, O_RDWR | O_CLOEXEC);
    if (fd >= 0) { ioctl(fd, request, &v); close(fd); }
}
static const char *usb_pcm(char *name)
{
    char data[1024];
    int fd = open("/proc/asound/cards", O_RDONLY | O_CLOEXEC), n = fd >= 0 ? (int)read(fd, data, sizeof data - 1) : -1;
    if (fd >= 0) close(fd);
    data[n > 0 ? n : 0] = 0;
    char *p = strstr(data, ": USB-Audio - ");
    if (!p) return "plughw:1,0";
    while (p > data && p[-1] != '\n') --p;
    int card = 0;
    while (*p == ' ') ++p;
    while (*p >= '0' && *p <= '9') card = card * 10 + *p++ - '0';
    snprintf(name, 24, "plughw:%d,0", card);
    return name;
}
static int soft_gain(const char *s)
{
    if (!s || *s < '0' || *s > '9') return 65536;
    int v = 0;
    while (*s >= '0' && *s <= '9' && v < 1000) v = v * 10 + *s++ - '0';
    if (v > 100) v = 100;
    return 65536 / 1000 * (v < 50 ? 2 * v : 18 * v - 800);
}
static void *run(void *unused)
{
    static short out[4096];
    (void)unused;
    while (__atomic_load_n(&running, __ATOMIC_ACQUIRE)) {
        audio_mix(out, period);
        snd_pcm_sframes_t n = snd_pcm_writei(pcm, out, (snd_pcm_uframes_t)period);
        if (n < 0 && snd_pcm_recover(pcm, (int)n, 1) < 0) break;
    }
    return 0;
}
int audio_open(const char *device, const char *volume, int ms)
{
    char usb[24];
    const char *dev = device && *device ? device : "plughw:0,0";
    if (!strcmp(dev, "-")) return 0;
    if (!strcmp(dev, "usb")) dev = usb_pcm(usb);
    jack = !strcmp(dev, "plughw:0,0");
    gain = soft_gain(volume);
    setenv("LIBASOUND_THREAD_SAFE", "0", 1);
    int err = -1;
    for (int i = 0; i < 20; i++) {
        err = snd_pcm_open(&pcm, dev, SND_PCM_STREAM_PLAYBACK, 0);
        if (!err) break;
        pcm = 0; usleep(100000);
    }
    if (err) return 0;
    err = snd_pcm_set_params(pcm, SND_PCM_FORMAT_S16_LE, SND_PCM_ACCESS_RW_INTERLEAVED, 2, RATE, 1, (unsigned)ms * 1000);
    snd_pcm_uframes_t buf = 0, per = 0;
    if (!err) err = snd_pcm_get_params(pcm, &buf, &per);
    if (err || !buf) { snd_pcm_close(pcm); pcm = 0; return 0; }
    period = (int)buf / 4;
    if (per && (int)per < period) period = (int)per;
    if (period < 32) period = 32;
    if (period > 512) period = 512;
    if (jack) { dac_set(0xc0044d1bu, 0); dac_set(0xc0044d1fu, 0); }
    running = 1;
    if (pthread_create(&worker, 0, run, 0)) { running = 0; snd_pcm_close(pcm); pcm = 0; return 0; }
    int real = (int)((buf * 1000 + RATE / 2) / RATE);
    return real ? real : 1;
}
void audio_close(void)
{
    if (!pcm) return;
    __atomic_store_n(&running, 0, __ATOMIC_RELEASE);
    pthread_join(worker, 0);
    snd_pcm_drop(pcm); snd_pcm_close(pcm); pcm = 0;
    if (jack) dac_set(0xc0044d1fu, 1);
}
#endif
