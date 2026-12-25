/* SPDX-License-Identifier: GPL-3.0-only */
#ifndef AUDIO_H
#define AUDIO_H
int audio_open(const char *device, const char *volume, int buffer_ms); /* real buffer ms, 0 on failure */
void audio_close(void);
void audio_wheel(int units);   /* + is anticlockwise: backwards */
void audio_scene(int s);       /* 0 the song, and scratches from the wheel; 1 the song alone; 2 the solo: the beat on
                                * the record, moved by the wheel, and a crowd; 3 the song turned down; 4 a solo on hold;
                                * 5 a solo the record plays by itself, whatever the wheel does */
void audio_drums(int v);       /* under a solo: 0 none, 1 steady, 2 going nuts */
void audio_crowd(int v);       /* how loud the crowd is in a solo, 0..256 */
void audio_fx2(int id);        /* an effect that plays under another */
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
