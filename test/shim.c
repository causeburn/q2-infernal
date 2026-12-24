/* emulator only: fake /dev/fb0, vblank and sound card */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <fcntl.h>
#include <stdarg.h>
#include <string.h>
#include <stdio.h>
#include <unistd.h>
#include <time.h>
#include <linux/fb.h>
#include <sys/mman.h>
static int fbfd=-1,yoff; static double nextv,nexta; static int bufms=23; static FILE*au;
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec/1e9;}
static void until(double t){double d=t-now();if(d>0)usleep(d*1e6);}
int open(const char*p,int f,...){int m=0;if(f&O_CREAT){va_list a;va_start(a,f);m=va_arg(a,int);va_end(a);}
 static int(*r)(const char*,int,...);if(!r)r=dlsym(RTLD_NEXT,"open");
 if(!strcmp(p,"/dev/fb0")){fbfd=r("/tmp/emu/fb",O_RDWR);return fbfd;}return r(p,f,m);}
int ioctl(int fd,unsigned long q,...){va_list a;va_start(a,q);void*p=va_arg(a,void*);va_end(a);
 if(fd!=fbfd)return -1;
 if(q==FBIOGET_VSCREENINFO){struct fb_var_screeninfo*v=p;memset(v,0,sizeof*v);v->xres=v->xres_virtual=320;v->yres=375;v->yres_virtual=750;v->bits_per_pixel=32;v->red.offset=16;v->yoffset=yoff;return 0;}
 if(q==FBIOGET_FSCREENINFO){struct fb_fix_screeninfo*v=p;memset(v,0,sizeof*v);v->line_length=1280;v->smem_len=1280*750;return 0;}
 if(q==FBIOPAN_DISPLAY){yoff=((struct fb_var_screeninfo*)p)->yoffset;double n=now();nextv=nextv+1/60.>n?nextv+1/60.:n;until(nextv);FILE*f=fopen("/tmp/emu/off","w");fprintf(f,"%d",yoff);fclose(f);return 0;}
 return -1;}
int snd_pcm_open(void**p,const char*n,int s,int m){*p=(void*)1;fprintf(stderr,"open %s\n",n);if(!au)au=fopen("/tmp/emu/a.raw","wb");nexta=now();return 0;}
int snd_pcm_set_params(void*p,int f,int a,unsigned c,unsigned r,int s,unsigned us){bufms=us/1000;fprintf(stderr,"params %u ch %u Hz %u us\n",c,r,us);return 0;}
int snd_pcm_get_params(void*p,unsigned long*b,unsigned long*e){*b=44100*bufms/1000;*e=*b/4;return 0;}
long snd_pcm_writei(void*p,const void*d,unsigned long n){double t=now();if(nexta<t)nexta=t;nexta+=n/44100.;until(nexta-bufms/1000.);fwrite(d,4,n,au);return n;}
int snd_pcm_drop(void*p){return 0;} int snd_pcm_close(void*p){fflush(au);fprintf(stderr,"close\n");return 0;}
