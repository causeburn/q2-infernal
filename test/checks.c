#include "game.h"
#include "audio.h"
#include "song.h"
#include "gen/assets5.h"
#include <stdio.h>
#include <math.h>
#include <string.h>
#include <time.h>
#include <stdlib.h>
static short p[512]; static u32 b[SW*SH];
static int rms(double sec){double s=0;int n=sec*44100/256;for(int i=0;i<n;i++){audio_mix(p,256);for(int j=0;j<512;j++)s+=p[j]*(double)p[j];}return sqrt(s/n/512);}
static void ppm(Game*g,const char*n){game_draw(g,b,audio_pos());FILE*f=fopen(n,"wb");fprintf(f,"P6 375 320 255\n");for(int y=0;y<SH;y++)for(int x=0;x<SW;x++){u32 c=b[x*SH+SH-1-y];fputc(c>>16,f);fputc(c>>8,f);fputc(c,f);}fclose(f);}
/* the codes q2-pod sends, as numbers on purpose: 222 is Prev, 223 is Next */
static void codes(void){static Game g;game_init(&g,1);int a=g.sound;game_key(&g,223,1);int b=g.sound;game_key(&g,222,1);printf("buttons: sound %d, next %d, prev %d",a,b,g.sound);
 for(int s=0;s<2;s++)for(int k=222;k<224;k++){g.state=ST_PLAY;g.you=5;g.claw=CLAW_UP;g.claw_s=s;g.blocks=0;g.out=.8f;game_key(&g,k,1);printf(", %s claw %d %s",s?"right":"left",k,g.blocks?"blocked":"not blocked");}
 g.you=1;g.state=ST_PLAY;g.snd2=0;g.claw=CLAW_UP;g.claw_s=0;game_key(&g,223,1);printf("; last heart: state %d sound %d",g.state,g.snd2);g.end_t=2;g.snd2=0;game_key(&g,218,1);printf(", again: state %d sound %d\n",g.state,g.snd2);

 g.state=ST_CRACK;g.end_t=0;g.snd2=0;for(int i=1;i<200;i++){game_tick(&g,1/60.f,0);if(g.snd2){printf("cracked: sound %d after %.2f s\n",g.snd2,i/60.);g.snd2=0;}}
 for(int l=0;l<3;l++)for(int z=0;z<2;z++){static Game q;game_init(&q,1);q.level=l;q.lvl=1;q.state=ST_PLAY;q.you=5;q.need=9;q.out=.8f;float t=0;for(;q.out>.4f&&t<99;t+=1/60.f){q.claw_t=q.attack_t=9;q.slow_t=(float)z;game_tick(&q,1/60.f,0);}printf("%s sinks %.3f/s%s",z?"after a hit":"normal",.4f/t,z?"\n":", ");}
 {static Game q;const char*N[4]={"symbol","block","slash","missed pink"};for(int m=0;m<4;m++){game_init(&q,1);q.level=1;q.lvl=1;q.state=ST_PLAY;q.you=5;q.need=9;q.out=.5f;q.claw_t=q.attack_t=9;q.slow_t=0;if(m==0){q.mode=M_CAST;q.mode_t=0;}if(m==1||m==2){q.claw=CLAW_UP;q.claw_p=1;q.claw_s=0;game_key(&q,m==1?222:223,1);}if(m==3){q.mode=M_PINK;q.mode_t=0;}
  float a=q.out;for(int i=0;i<40;i++){q.idle=0;q.ease_t=1;q.claw_t=q.attack_t=9;q.slow_t=1;float o=q.push;(void)o;game_tick(&q,1/60.f,0);}printf("%s %+.3f, ",N[m],q.out-a);}puts("");}
 audio_mode(0);audio_motor(0);audio_tempo(0);audio_scene(1);rms(1);audio_fx2(SND_DEATH);rms(1);printf("death sound:");for(int i=0;i<7;i++)printf(" %d",rms(1));audio_fx2(SND_DEATH);rms(1);audio_fx2(SND_STOP);rms(.03);printf(", cut off: %d\n",rms(1));}
int main(int c,char**v){
 song_init(v[1]); codes(); audio_mode(0); audio_motor(1024);audio_tempo(1024);
 for(int i=0;i<4;i++){song_want(i);struct timespec z={1,200000000};nanosleep(&z,0);printf("song %d rms:",i+1);int bad=0;for(int k=0;k<14;k++){int r=rms(10);if(r<300)bad++;if(k<3||k>11)printf(" %d",r);}printf("  quiet stretches %d pos %d\n",bad,audio_song_pos());}
 for(int m=0;m<3;m++){audio_mode(m);audio_wheel(0);rms(.5);audio_scene(0);
  int a0=audio_song_pos();rms(2);int a1=audio_song_pos();int q=rms(.5);a1=audio_song_pos();
  double s=0;for(int k=0;k<120;k++){audio_wheel(k/8&1?4:-4);s+=rms(1/60.);}int a2=audio_song_pos();rms(.3);a0=audio_song_pos();
  printf("mode %d: still %d scratching %d, song moved %d in 2 s of scratching\n",m,q,(int)s/120,a2-a1);
  audio_tempo(420);rms(.5);a0=audio_song_pos();rms(1);printf("  slowed: %d a second\n",audio_song_pos()-a0);audio_tempo(1024);(void)a0;}
 FILE*fw=fopen("scratch.raw","wb");audio_mode(1);
 for(int part=0;part<4;part++)for(int k=0;k<120;k++){static double acc;double v=part==0?120:part==1?240:part==2?350*sin(k*.35):60;acc+=v/60;int w=(int)acc;acc-=w;audio_wheel(-w);for(int i=0;i<3;i++){audio_mix(p,245);fwrite(p,4,245,fw);}}
 fclose(fw);
 /* the solo: the beat follows the hand both ways, the song is silent, and it all comes back after */
 {extern const unsigned char a_loop[];const short*lp=(const void*)a_loop;enum{T=79380};static short rec[T];
 audio_mode(0);audio_crowd(0);audio_scene(2);audio_motor(0);printf("solo: hand still %d",rms(1)?rms(1):0);
 for(int dir=-1;dir<2;dir+=2){double acc=0;int n=0,at=0;for(int k=0;n<T;k++){acc+=T/200.;(void)acc;static double u;u+=200/1.8*245/44100;int w=(int)u;u-=w;audio_wheel(w*dir);audio_mix(p,245);if(k==60)at=audio_pos();if(k>60)for(int i=0;i<245&&n<T;i++)rec[n++]=p[2*i];}
  double best=0,wrong=0;int off=0;for(int o=-600;o<=600;o+=3){double xy=0,xx=0,yy=0;for(int i=0;i<20000;i+=2){int q=((at+dir*i+o)%T+T)%T;double x=rec[i],y=lp[q];xy+=x*y;xx+=x*x;yy+=y*y;}double r=xy/sqrt(xx*yy+1);if(r>wrong)wrong=r;}for(int o=-600;o<=600;o+=3){double xy=0,xx=0,yy=0;for(int i=0;i<20000;i+=2){int q=((at-dir*i+o)%T+T)%T;double x=rec[i],y=lp[q];xy+=x*y;xx+=x*x;yy+=y*y;}double r=xy/sqrt(xx*yy+1);if(r>best){best=r;off=o;}}
  printf(", hand %s: like the beat %s %.2f, the other way %.2f",dir<0?"clockwise":"back",dir<0?"forwards":"backwards",best,wrong);(void)off;}
 audio_wheel(0);rms(.5);audio_motor(0);rms(1);audio_drums(1);rms(.3);printf(", drums %d",rms(3.6));audio_drums(2);printf(" nuts %d",rms(3.6));audio_drums(0);rms(.5);printf(" off %d",rms(1));audio_scene(5);rms(.5);{int p0=audio_pos();for(int k=0;k<60;k++){audio_wheel(5);rms(1/60.);}printf(", watching: wheel moves it %d",audio_pos()-p0);audio_motor(4000);rms(.5);p0=audio_pos();rms(.5);printf(" itself %d",audio_pos()-p0);audio_motor(-4000);rms(.5);p0=audio_pos();rms(.5);printf(" back %d",audio_pos()-p0);audio_motor(0);rms(1);}audio_scene(2);rms(.5);audio_crowd(256);rms(1);printf(", crowd %d",rms(2));audio_fx2(SND_ROAR);printf(", roar %d\n",rms(1.5));
 FILE*fs=fopen("solo.raw","wb");for(int k=0;k<1440;k++){double t=k/180.,v=t<1.5?0:t<4?330*sin(t*22):t<5?160:t<6?-200:380*sin(t*30);static double u;audio_motor(v==0?1024:0);u-=v/180;int w=(int)u;u-=w;audio_wheel(w);audio_crowd(40+(int)(t*24));if(k==1200)audio_fx2(SND_ROAR);audio_mix(p,245);fwrite(p,4,245,fs);}fclose(fs);
 audio_motor(1024);audio_scene(4);rms(1);printf("on hold %d",rms(1));audio_scene(3);rms(1);int lo=rms(4);for(int i=SND_FLIP;i<=SND_DEATH;i++){audio_fx(i);printf(", fx%d %d",i,rms(.2));rms(2.5);}audio_scene(0);rms(1);printf(", shop %d, back in the fight %d\n",lo,rms(4));}
 song_quit();
 Game g;game_init(&g,3);game_key(&g,KEY_CENTRE,1);g.choice=1;game_key(&g,KEY_CENTRE,1);
 for(int i=0;i<500;i++)game_tick(&g,1/60.f,4); printf("state %d spin5=%d\n",g.state,g.state==ST_PLAY);
 for(int i=0;i<400&&g.state==ST_PLAY;i++)game_tick(&g,1/60.f,9); for(int i=0;i<100;i++)game_tick(&g,1/60.f,0); ppm(&g,"u0.ppm");
 for(int i=0;i<5;i++)game_tick(&g,1/60.f,-8); printf("menu %d ",g.menu); game_key(&g,KEY_CENTRE,1); printf("after back: state %d (0 title)\n",g.state);
 for(int w=0;w<4;w++){g.state=ST_BANISH;g.city=3-w;g.who=w;g.out=.86f;g.end_t=.1f;g.dim=1;g.cast=-1;char n[9];sprintf(n,"u%d.ppm",w+1);ppm(&g,n);}
 g.state=ST_PLAY;g.out=.5f;g.paused=0;
 game_key(&g,KEY_RETURN,0);for(int i=0;i<40;i++)game_tick(&g,1/60.f,-5);printf("row %d ",g.row);game_key(&g,KEY_CENTRE,1);printf("back: state %d paused %d\n",g.state,g.paused);
 int same=0,seen=0,last=-1;g.choice=0;for(int i=0;i<40;i++){g.state=ST_WIN;g.end_t=2;g.menu=0;g.lvl=i+1;game_key(&g,KEY_CENTRE,1);g.won=1;g.over=9;for(int j=0;j<3&&g.state!=ST_INTRO;j++)game_tick(&g,1/60.f,0);if(g.city==last)same++;last=g.city;seen|=1<<g.city;}
 printf("random cities: seen %x repeats %d\n",seen,same);
 g.state=ST_HURT;g.end_t=2;ppm(&g,"u5.ppm"); return 0;}
