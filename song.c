/* SPDX-License-Identifier: GPL-3.0-only
 * A song plays from its first second while the rest is still being decoded. */
#define _GNU_SOURCE
#define MINIMP3_IMPLEMENTATION
#define MINIMP3_ONLY_MP3
#define MINIMP3_NO_SIMD
#include "minimp3.h"
#include "song.h"
#include "audio.h"
#include "gen/songs.h"
#include <fcntl.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/syscall.h>
#include <sys/stat.h>
#include <unistd.h>
enum { XF = 1323 };                       /* the loop's crossfade, 30 ms */
static char dir[448];
static pthread_t th;
static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t cv = PTHREAD_COND_INITIALIZER;
static int want = -1, stop, up;
static short *pcm; static size_t pcm_len;
static int changed(void) { pthread_mutex_lock(&mu); int c = want >= 0 || stop; pthread_mutex_unlock(&mu); return c; }
static long free_kb(void)
{
    char b[2048]; int fd = open("/proc/meminfo", O_RDONLY | O_CLOEXEC);
    ssize_t n = fd >= 0 ? read(fd, b, sizeof b - 1) : 0;
    if (fd >= 0) close(fd);
    b[n > 0 ? n : 0] = 0;
    char *p = strstr(b, "MemAvailable:");
    return p ? atol(p + 13) : 1 << 20;
}
static void load(int i)
{
    static mp3dec_t dec; static short f[MINIMP3_MAX_SAMPLES_PER_FRAME];
    const int *t = song_tab[i]; int from = t[0], end = t[2] - from, a = t[1] - from;
    char p[480]; struct stat st;
    audio_song(0, 0, 0, 0);
    if (pcm) { munmap(pcm, pcm_len); pcm = 0; }
    snprintf(p, sizeof p, "%s/songs/%d.mp3", dir, i + 1);
    int fd = open(p, O_RDONLY | O_CLOEXEC);
    unsigned char *mp3 = MAP_FAILED;
    if (fd >= 0 && !fstat(fd, &st) && st.st_size > 0) mp3 = mmap(0, (size_t)st.st_size, PROT_READ, MAP_PRIVATE, fd, 0);
    if (fd >= 0) close(fd);
    if (mp3 == MAP_FAILED) { audio_song(0, -1, 0, 0); return; }      /* no file: the built-in loop */
    int ch = free_kb() > (long)end * 4 / 1024 + 20480 ? 2 : 1;       /* mono when memory is short */
    pcm_len = (size_t)end * 2 * (size_t)ch;
    pcm = mmap(0, pcm_len, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (pcm == MAP_FAILED) { pcm = 0; munmap(mp3, (size_t)st.st_size); audio_song(0, -1, 0, 0); return; }
    audio_song(pcm, end, a, ch);
    mp3dec_init(&dec);
    long at = 0; int n = -from;                                      /* the next sample's place in pcm */
    while (at < st.st_size && n < end) {
        if (changed()) break;
        mp3dec_frame_info_t info;
        int got = mp3dec_decode_frame(&dec, mp3 + at, (int)(st.st_size - at), f, &info);
        if (!info.frame_bytes) break;
        at += info.frame_bytes;
        for (int k = 0; k < got; k++, n++) {
            if (n < 0 || n >= end) continue;
            int l = f[k * info.channels], r = f[k * info.channels + info.channels - 1];
            if (ch == 1) { pcm[n] = (short)((l + r) / 2); continue; }
            pcm[2 * n] = (short)l; pcm[2 * n + 1] = (short)r;
        }
        audio_song_ready(n < end - XF ? n : end - XF);
    }
    if (n >= end) {
        for (int k = 0; k < XF; k++)
            for (int c = 0; c < ch; c++) {
                short *d = pcm + (end - XF + k) * ch + c;
                *d = (short)((*d * (XF - k) + pcm[(a - XF + k) * ch + c] * k) / XF);
            }
        audio_song_ready(end);
    }
    munmap(mp3, (size_t)st.st_size);
}
static void *run(void *unused)
{
    (void)unused;
    setpriority(PRIO_PROCESS, (id_t)syscall(SYS_gettid), 10);          /* the frames and the sound come first */
    for (;;) {
        pthread_mutex_lock(&mu);
        while (want < 0 && !stop) pthread_cond_wait(&cv, &mu);
        int i = want; want = -1;
        int end = stop;
        pthread_mutex_unlock(&mu);
        if (end) return 0;
        load(i);
    }
}
void song_init(const char *d) { snprintf(dir, sizeof dir, "%s", d); up = !pthread_create(&th, 0, run, 0); }
void song_want(int i) { pthread_mutex_lock(&mu); want = i & 3; pthread_cond_signal(&cv); pthread_mutex_unlock(&mu); }
void song_quit(void)
{
    if (!up) return;
    pthread_mutex_lock(&mu); stop = 1; pthread_cond_signal(&cv); pthread_mutex_unlock(&mu);
    pthread_join(th, 0); up = 0; audio_song(0, 0, 0, 0);
}
