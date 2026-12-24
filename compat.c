/* SPDX-License-Identifier: GPL-3.0-only
 * The Q2 has glibc 2.28; newer headers name calls it does not have. */
#include <stddef.h>
int __xstat(int, const char *, void *);
int __fxstat(int, int, void *);
long q2_strtol(const char *, char **, int) __asm__("strtol");
int stat(const char *p, void *s) { return __xstat(3, p, s); }
int fstat(int f, void *s) { return __fxstat(3, f, s); }
long __isoc23_strtol(const char *s, char **e, int b) { return q2_strtol(s, e, b); }
