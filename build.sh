#!/bin/sh
# SYSROOT/lib holds the Q2's own libraries (from the q2-pod 1.9.5 update);
# headers come from Ubuntu's libc6-dev-mipsel-cross, linux-libc-dev-mipsel-cross and libasound2-dev.
set -e
SYSROOT=${SYSROOT:-/tmp/sysroot}
mkdir -p build inc/gnu; : > inc/gnu/stubs-o32_hard_2008.h; [ -e inc/alsa ] || ln -s /usr/include/alsa inc/alsa
F="--target=mipsel-linux-gnu -nostdinc -isystem $(clang -print-resource-dir)/include -isystem /usr/mipsel-linux-gnu/include -Iinc -I. -march=mips32r2 -mabi=32 -mfp64 -mnan=2008 -mabs=2008 -fno-strict-aliasing -fno-math-errno -ffp-contract=off -std=gnu11 -O2 -fno-builtin-stat -Wall -Wextra"
for f in game audio song compat main_q2 crt0; do clang $F -c $f.c -o build/$f.o; done
clang --target=mipsel-linux-gnu -march=mips32r2 -mfp64 -mnan=2008 -c gen/assets.S -o build/assets.o; clang --target=mipsel-linux-gnu -march=mips32r2 -mfp64 -mnan=2008 -c gen/assets2.S -o build/assets2.o; clang --target=mipsel-linux-gnu -march=mips32r2 -mfp64 -mnan=2008 -c gen/assets3.S -o build/assets3.o; clang --target=mipsel-linux-gnu -march=mips32r2 -mfp64 -mnan=2008 -c gen/assets4.S -o build/assets4.o
L=$SYSROOT/lib
mkdir -p dist/.infernal/songs
ld.lld -m elf32ltsmip -e __start --dynamic-linker /lib/ld-linux-mipsn8.so.1 --image-base=0x400000 -z noexecstack --hash-style=sysv --build-id=none -s -o dist/.infernal/q2-infernal build/game.o build/audio.o build/song.o build/compat.o build/main_q2.o build/crt0.o build/assets.o build/assets2.o build/assets3.o build/assets4.o $L/libc.so.6 $L/libpthread.so.0 $L/libasound.so.2 $L/libm.so.6 $L/libgcc_s.so.1 $L/ld-linux-mipsn8.so.1
cp q2app icon.png icon-40.png LICENSE.txt dist/.infernal/; cp -r licenses dist/.infernal/; for i in 1 2 3 4; do [ ! -e songs/$i.mp3 ] || cp songs/$i.mp3 dist/.infernal/songs/; done
cd dist && zip -q -FS -r q2-infernal.zip .infernal -x '*/userdata/*'
