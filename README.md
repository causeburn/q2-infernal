# Infernal Rhythms

![Infernal Rhythms](docs/banner.png)

**You're a world-famous DJ with a second job.** People come to you from all over with their haunted records and ask you to expel the demons trapped inside. Put the record on, scratch the demon out of the groove and send it back where it came from.

Infernal Rhythms is a turntable exorcism game for the Shanling Q2 running [Q2 Pod](https://github.com/DiamondBond/q2-pod) firmware. The touch wheel is your record.

| | | |
|---|---|---|
| ![Start screen](docs/screenshots/title.png) | ![City picker](docs/screenshots/city.png) | ![City Hall](docs/screenshots/whale.png) |
| ![Riverfront](docs/screenshots/riverfront.png) | ![Stop turning](docs/screenshots/stop.png) | ![Drawing a symbol](docs/screenshots/symbol.png) |

Screenshots come from the game's own drawing code, run on a PC.

## Install

1. Download [q2-infernal.zip](https://github.com/causeburn/q2-infernal/raw/main/download/q2-infernal.zip) (16 MB).
2. Unzip it and copy the hidden `.infernal` folder to the root of your microSD card.
3. Open it from your games list on the Q2.

## How to play

1. **Pick your city** and let the music play for a few seconds. Something is wrong with this record.
2. **Spin the record!** Turn the wheel either way to pull the demon out. Go too fast and the record cracks, and you lose.
3. **When the demon turns pink and growls, press Centre.** Your finger draws an occult symbol in the air and hurts it. Miss your chance and it hurts you.
4. **When the record turns red, stop turning.** Keep going and you take damage.
5. **BANISH IT!** Once the demon is all the way out, turn the wheel to find the red symbol that exactly matches the white one, then press Centre before time runs out. A wrong pick costs you extra health.
6. **Take the next haunted record.** Each one is a little harder than the last.

There are four cities to play in and four demons to face: Disco Inferna, Yodelzebub, Jazzmodeus and Beelzebass.

### Controls

| Control | What it does |
|---|---|
| Wheel | Spin the record, move through menus |
| Centre | Draw a symbol, choose |
| Previous / Next | Change the sound option or the city |
| Return | Pause, or hold to quit |

On the start screen you can pick sound on, effects only or no sound. Difficulty and sound delay are in the pause menu. If scratching feels late, try a shorter delay.

## Music

Each city has its own song. It keeps playing whatever you do, and turning the wheel scratches over top of it. The songs are in `songs/`, and their loop points are in `gen/songs.h`.

## Status

Tested in an emulator and by a bot. Not confirmed on a real Q2 yet.

## Build

You need clang, lld, zip, the mipsel cross headers (`libc6-dev-mipsel-cross`, `linux-libc-dev-mipsel-cross`, `libasound2-dev`) and a folder with the Q2's own libraries in `lib/`:

```sh
SYSROOT=/path/to/sysroot sh build.sh
```

The result is `dist/q2-infernal.zip`. The artwork is already generated in `gen/`. To redraw it, run `genA.py`, `genB.py`, `genC.py` and `genD.py` in that order from inside `art/` (Python with NumPy, SciPy and Pillow).

`test/sim.c` is a bot that plays the game on a PC.

## Licence

The code is GPL-3.0, see [LICENSE.txt](LICENSE.txt). The songs are included with permission and aren't covered by that licence. [minimp3](https://github.com/lieff/minimp3) is CC0. The Shrikhand and Barlow Condensed fonts are under the SIL Open Font License, see [licenses](licenses).
