/* PC check: a bot plays; frames go out as PPM, sound as raw s16.
 * sim speed react mode difficulty seed level city records [outdir]; mode 0 plays right, 1 never presses, 2 never stops, 3 mashes, 4 both ways, 7 unsteadily, 8 never blocks, 9 always blocks left
 * records: how many in a row, with the solo or the dig between them */
#include "game.h"
#include "audio.h"
#include "song.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
static u32 buf[SW*SH]; static const char*out; static double dr; static int nd;
static double now(void){struct timespec p;clock_gettime(CLOCK_MONOTONIC,&p);return p.tv_sec*1e3+p.tv_nsec/1e6;}
static void ppm(const Game*g,const char *n){char p[200];double a=now();game_draw(g,buf,audio_pos());dr+=now()-a;nd++;snprintf(p,200,"%s/%s.ppm",out,n);FILE*f=fopen(p,"wb");fprintf(f,"P6 %d %d 255\n",SW,SH);for(int y=0;y<SH;y++)for(int x=0;x<SW;x++){u32 c=buf[x*SH+SH-1-y];fputc(c>>16,f);fputc(c>>8,f);fputc(c,f);}fclose(f);}
int main(int c,char**v){
  float speed=atof(v[1]),react=atof(v[2]);int mode=atoi(v[3]),level=atoi(v[4]),seed=atoi(v[5]);int lvl=atoi(v[6]),city=atoi(v[7]);int more=c>8?atoi(v[8]):1;out=c>9?v[9]:0;
  Game g;game_init(&g,seed*7919);g.level=level;g.sound_ok=1;char n[200];FILE*a=0;if(out){snprintf(n,200,"%s/a.raw",out);a=fopen(n,"wb");}
  float acc=0,mt=0;short pcm[512];int have=0,last=-1,pressed=0,f=0;
  if(out){for(int i=0;i<20;i++)game_tick(&g,1/60.f,0);ppm(&g,"title");}
  for(;g.clock<2;)game_tick(&g,1/60.f,0);
  if(out){song_init(".");}
  g.choice=city;game_key(&g,KEY_CENTRE,1);
  for(int i=0;i<60;i++)game_tick(&g,1/60.f,0);
  if(out)ppm(&g,"city");
  game_key(&g,KEY_CENTRE,1);
  while(g.lvl<lvl){int s=g.lvl;g.state=ST_WIN;g.end_t=2;g.menu=0;game_key(&g,KEY_CENTRE,1);if(g.lvl!=s+1)return 1;}
  if(lvl>1){g.you=HEARTS;g.won=1;g.over=9;for(int i=0;i<3&&g.state!=ST_INTRO;i++)game_tick(&g,1/60.f,0);if(g.state!=ST_INTRO)return 2;}
  float total=0;const int limit=60*400*more;int solos=0,digs=0,flips=0,combo=0;(void)flips;
  if(out){song_want(g.song);struct timespec z={1,500000000};nanosleep(&z,0);}
  for(;f<limit;f++){float s=speed;
    int k=g.state*10+g.mode; mt=k==last?mt+1/60.f:0; if(k!=last)pressed=0; last=k;
    if(g.state==ST_INTRO?1:mode!=2&&(g.mode==M_WARN||g.mode==M_RED)&&(g.mode==M_RED||mt>react))s=0;
    if(mode==7)s*=1+.12f*sinf(g.clock*5)+.1f*sinf(g.clock*13+1);   /* an unsteady hand */
    if(mode==4&&(f/40)&1)s=-s;
    if(mode==3?f%9==0:mode!=1&&g.mode==M_PINK&&mt>react&&!pressed){game_key(&g,KEY_CENTRE,1);pressed=1;}
    {static float up;static int was;if(g.state==ST_PLAY&&g.claw==CLAW_UP){if(!was)up=0;up+=1/60.f;was=1;if(mode!=1&&mode!=8&&up>react){game_key(&g,mode==9||!g.claw_s?KEY_PREV:KEY_NEXT,1);was=0;}}else was=0;}
    if(g.state==ST_MATCH){ /* look, turn, press; mode 5 picks the first, mode 6 waits */
      s=0; if(g.wrong_t<=0&&mode!=6){int ok=g.order[g.pick]==g.target;if(mode==5){if(g.match_t<4.5f)game_key(&g,KEY_CENTRE,1);}
        else if(1){if(!ok)s=-60;else if(fabsf(g.scroll)<.1f)game_key(&g,KEY_CENTRE,1);}}}
    if(g.state==ST_SOLO){s=0;                                                          /* copies the moves, every fifth one wrong in mode 8 */
      if(g.ph==SO_TURN&&g.got<g.n){int d=g.pat[g.got];if(mode==8&&g.right_moves%5==4)d=-d;static int k;k++;s=k%16<7?-d*240.f:0;}
      if(g.ph==SO_NUTS)s=mode==1?speed:(f%17<8?1:-1)*(speed>300?300:speed*1.3f);}
    if(g.state==ST_DIG){static int seen;s=0;                                       /* turns until a face goes by, then turns back */
      if(g.run_t<.05f)seen=0;
      if(g.sorry<=0&&g.over<0){float u=g.place-g.haunted;if(u>.3f&&u<.6f)seen=1;
        if(mode==5){if(g.run_t>2)game_key(&g,KEY_CENTRE,1);}
        else if(!seen)s=-95;else if(g.at>g.haunted)s=mt>.1f&&g.run_t>1?70:0;else if(g.place==g.at)game_key(&g,KEY_CENTRE,1);}}
    if(g.state>=ST_WIN&&g.state<=ST_CRACK)s=0;
    if(g.combo>combo)combo=g.combo;
    acc+=s/60;int w=(int)acc;acc-=w;audio_wheel(w);audio_motor(g.motor);audio_tempo(g.tempo);audio_scene(game_audio(&g));audio_drums(g.drums);audio_crowd(g.won?256:30+(int)(g.hype*130+g.cheer*95));g.song_pos=out?audio_song_pos():(int)(g.clock*44100);
    for(have+=735;have>=256;have-=256){audio_mix(pcm,256);if(a)fwrite(pcm,4,256,a);}
    game_tick(&g,1/60.f,w);
    if(g.snd){audio_fx(g.snd);g.snd=0;}
    if(g.snd2){audio_fx2(g.snd2);g.snd2=0;}
    if(out&&f%(g.state==ST_INTRO?30:g.state==ST_PLAY?240:20)==0){snprintf(n,200,"f%05d_%d%d",f,g.state,g.mode);ppm(&g,n);}
    {static int had;int w=g.won&&g.state>=ST_SOLO;if(w&&!had){if(g.state==ST_SOLO)solos++;else digs++;}had=w;}
    if(g.state>=ST_WIN&&g.state<=ST_CRACK&&g.end_t>1.5f){if(!(g.state==ST_WIN&&--more>0))break;total+=g.t;g.t=0;game_key(&g,KEY_CENTRE,1);}
  }
  static const char*const R[]={"title","city","intro","timeout","banish","match","finish","WIN","DEAD","CRACK","solo","dig"};
  printf("speed %3.0f react %.2f mode %d diff %d lvl %d: %-7s %3.0fs combo %d blocks %d/%d last %d back %d solos %d/%d digs %d/%d you %d demon %d misses %d burns %d wrong %d late %d",speed,react,mode,level,g.lvl,R[g.state],g.t+total,combo,g.blocks,g.blocks+g.swiped,g.lasts,g.backs,solos,g.solos,digs,g.digs,g.you,g.demon,g.misses,g.burns,g.wrong,g.lates);
  if(nd)printf(" draw %.2fms",dr/nd);
  puts("");if(a)fclose(a);if(out)song_quit();return 0;}
