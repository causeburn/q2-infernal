/* SPDX-License-Identifier: GPL-3.0-only */
#ifndef AUDIO_H
#define AUDIO_H
int audio_open(const char *device, const char *volume, int buffer_ms); /* real buffer ms, 0 on failure */
void audio_close(void);
void audio_wheel(int units);   /* + is anticlockwise: backwards */
void audio_scratch(int on);     /* 0: the wheel turns no record, as on the matching screen */
void audio_motor(int speed);   /* the record's own turning, 1/1024 of normal */
void audio_tempo(int speed);   /* the song's, whatever the hand does */
void audio_fx(int id);
void audio_mode(int m);        /* 0 everything, 1 effects and scratches, 2 nothing */
void audio_song(const short *data, int end, int from, int channels); /* samples; see audio.c */
void audio_song_ready(int n);  /* samples decoded so far */
void audio_rewind(void);       /* the song from the top */
int audio_song_pos(void);      /* place in the song, samples */
int audio_pos(void);           /* record position, samples */
void audio_mix(short *out, int frames); /* the worker's mixer; also used by tests */
#endif
