/* SPDX-License-Identifier: GPL-3.0-only */
#ifndef SONG_H
#define SONG_H
/* The four songs: MP3s in the app's folder, decoded into memory on a thread of their own. */
void song_init(const char *dir);
void song_want(int i);      /* start on song i (0..3) from the top; returns at once */
void song_quit(void);
#endif
