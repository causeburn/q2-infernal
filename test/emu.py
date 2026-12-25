import subprocess,socket,time,os,numpy as np
from PIL import Image
os.makedirs('/tmp/emu',exist_ok=True); open('/tmp/emu/fb','wb').write(b'\0'*1280*750)
R='/tmp/sysroot'
p=subprocess.Popen(['qemu-mipsel','-cpu','P5600','-L',R,'-E','LD_PRELOAD=/tmp/emu/shim.so','-E','LD_LIBRARY_PATH=/tmp/sysroot/lib','dist/.infernal/q2-infernal','plughw:0,0'],stderr=open('/tmp/emu/err','w'))
S='/tmp/q2-infernal.input.sock'
for _ in range(100):
    if os.path.exists(S): break
    time.sleep(.05)
s=socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM); s.connect(S)
def shot(n):
    o=int(open('/tmp/emu/off').read() or 0); a=np.fromfile('/tmp/emu/fb','<u4').reshape(750,320)[o:o+375]
    assert (a>>24==255).all(); v=a[:,::-1].T; Image.fromarray(np.dstack([v>>16&255,v>>8&255,v&255]).astype('u1')).save(f'/tmp/emu/{n}.png')
def key(c): s.send(b'k d %d'%c); time.sleep(.05); s.send(b'k u %d'%c); time.sleep(.1)
PREV,NEXT=222,223          # what q2-pod really sends (KEY_BACK_BTN, KEY_FWD_BTN); 163 and 165 are its wheel codes
def spin(sec,u):
    e=time.time()+sec
    while time.time()<e: s.send(b'w %d'%u); time.sleep(.016)
time.sleep(1.5); shot(0); key(NEXT); time.sleep(.2); shot(1); key(PREV); key(218); time.sleep(.3); key(NEXT); key(NEXT); time.sleep(1); shot(2); key(218)
time.sleep(3); shot(3); time.sleep(4.2)
t0=time.time()
while time.time()-t0<8: s.send(b'w 3'); time.sleep(.016)
shot(4); key(170); time.sleep(1.2); shot(5)
print(os.popen("grep -h -i -E 'rss|HWM' /proc/%d/status"%p.pid).read())
t=time.time(); p.terminate(); print('exit',p.wait(5),'in %.2fs'%(time.time()-t),'socket left',os.path.exists(S)); print(open('/tmp/emu/err').read())
im=Image.new('RGB',(1145,650))
for i in range(6): im.paste(Image.open(f'/tmp/emu/{i}.png'),(i%3*385,i//3*330))
im.save('/tmp/emu/sheet.png')

import glob
for f in glob.glob('dist/.infernal/userdata/*'): print(f,open(f).read())
