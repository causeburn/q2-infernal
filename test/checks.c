#include "game.h"
#include "audio.h"
#include "song.h"
#include <stdio.h>
#include <math.h>
#include <string.h>
#include <time.h>
#include <stdlib.h>
static short p[512]; static u32 b[SW*SH];
static int rms(double sec){double s=0;int n=sec*44100/256;for(int i=0;i<n;i++){audio_mix(p,256);for(int j=0;j<512;j++)s+=p[j]*(double)p[j];}return sqrt(s/n/512);}
static void ppm(Game*g,const char*n){game_draw(g,b,audio_pos());FILE*f=fopen(n,"wb");fprintf(f,"P6 375 320 255\n");for(int y=0;y<SH;y++)for(int x=0;x<SW;x++){u32 c=b[x*SH+SH-1-y];fputc(c>>16,f);fputc(c>>8,f);fputc(c,f);}fclose(f);}
int main(int c,char**v){
 song_init(v[1]); audio_motor(1024);audio_tempo(1024);
 for(int i=0;i<4;i++){song_want(i);struct timespec z={1,200000000};nanosleep(&z,0);printf("song %d rms:",i+1);int bad=0;for(int k=0;k<14;k++){int r=rms(10);if(r<300)bad++;if(k<3||k>11)printf(" %d",r);}printf("  quiet stretches %d pos %d\n",bad,audio_song_pos());}
 for(int m=0;m<3;m++){audio_mode(m);audio_wheel(0);rms(.5);audio_scratch(1);
  int a0=audio_song_pos();rms(2);int a1=audio_song_pos();int q=rms(.5);a1=audio_song_pos();
  double s=0;for(int k=0;k<120;k++){audio_wheel(k/8&1?4:-4);s+=rms(1/60.);}int a2=audio_song_pos();rms(.3);a0=audio_song_pos();
  printf("mode %d: still %d scratching %d, song moved %d in 2 s of scratching\n",m,q,(int)s/120,a2-a1);
  audio_tempo(420);rms(.5);a0=audio_song_pos();rms(1);printf("  slowed: %d a second\n",audio_song_pos()-a0);audio_tempo(1024);(void)a0;}
 FILE*fw=fopen("scratch.raw","wb");audio_mode(1);
 for(int part=0;part<4;part++)for(int k=0;k<120;k++){static double acc;double v=part==0?120:part==1?240:part==2?350*sin(k*.35):60;acc+=v/60;int w=(int)acc;acc-=w;audio_wheel(-w);for(int i=0;i<3;i++){audio_mix(p,245);fwrite(p,4,245,fw);}}
 fclose(fw);
 song_quit();
 Game g;game_init(&g,3);game_key(&g,KEY_CENTRE,1);g.choice=1;game_key(&g,KEY_CENTRE,1);
 for(int i=0;i<500;i++)game_tick(&g,1/60.f,4); printf("state %d spin5=%d\n",g.state,g.state==ST_PLAY);
 for(int i=0;i<400&&g.state==ST_PLAY;i++)game_tick(&g,1/60.f,9); for(int i=0;i<100;i++)game_tick(&g,1/60.f,0); ppm(&g,"u0.ppm");
 for(int i=0;i<5;i++)game_tick(&g,1/60.f,-8); printf("menu %d ",g.menu); game_key(&g,KEY_CENTRE,1); printf("after back: state %d (0 title)\n",g.state);
 for(int w=0;w<4;w++){g.state=ST_BANISH;g.city=3-w;g.who=w;g.out=.86f;g.end_t=.1f;g.dim=1;g.cast=-1;char n[9];sprintf(n,"u%d.ppm",w+1);ppm(&g,n);}
 g.state=ST_PLAY;g.out=.5f;g.paused=0;
 game_key(&g,KEY_RETURN,0);for(int i=0;i<40;i++)game_tick(&g,1/60.f,-5);printf("row %d ",g.row);game_key(&g,KEY_CENTRE,1);printf("back: state %d paused %d\n",g.state,g.paused);
 int same=0,seen=0,last=-1;g.choice=0;for(int i=0;i<40;i++){g.state=ST_WIN;g.end_t=2;g.menu=0;g.lvl=i+1;game_key(&g,KEY_CENTRE,1);if(g.city==last)same++;last=g.city;seen|=1<<g.city;}
 printf("random cities: seen %x repeats %d\n",seen,same);
 g.state=ST_HURT;g.end_t=2;ppm(&g,"u5.ppm"); return 0;}
