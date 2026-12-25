# Infernal Rhythms

![Infernal Rhythms](docs/banner.png)

**You're a world-famous DJ with a second job.** People come to you from all over with their haunted records and ask you to expel the demons trapped inside. Put the record on, scratch the demon out of the groove and send it back where it came from.

Infernal Rhythms is a turntable exorcism game for the Shanling Q2 running [Q2 Pod](https://github.com/DiamondBond/q2-pod) firmware. The touch wheel is your record.

| | | |
|---|---|---|
| ![Start screen](docs/screenshots/title.png) | ![City picker](docs/screenshots/city.png) | ![Drawing a symbol](docs/screenshots/symbol.png) |
| ![Stop turning](docs/screenshots/stop.png) | ![An angry demon](docs/screenshots/angry.png) | ![Getting hit](docs/screenshots/hurt.png) |
| ![Scratch solo](docs/screenshots/solo.png) | ![Crate dig](docs/screenshots/crate.png) | ![Found it](docs/screenshots/found.png) |

Screenshots come from the game's own drawing code, run on a PC.

## Install

1. Download [q2-infernal.zip](https://github.com/causeburn/q2-infernal/raw/main/download/q2-infernal.zip) (21 MB).
2. Unzip it and copy the hidden `.infernal` folder to the root of your microSD card.
3. Open it from your games list on the Q2.

## How to play

1. **Pick your city** and let the music play for a few seconds. Something is wrong with this record.
2. **Spin the record!** Turn the wheel either way to pull the demon out. Stop and it sinks back in. Go too fast and the record cracks, and you lose.
3. **When the demon turns pink and growls, press Centre.** Your finger draws an occult symbol in the air and hurts it, and it can't sink below that point any more. Miss your chance and it hurts you. On later records a miss can break your last hold too.
4. **When the record turns red, stop turning.** Keep going and you take damage. Once the demon is below half health it gets desperate and does this a lot more.
5. **BANISH IT!** Once the demon is all the way out, turn the wheel to find the red symbol that exactly matches the white one, then press Centre before time runs out. A wrong pick costs you two hearts.
6. **Take the next haunted record.** Each one is a little harder than the last.

**Hearts:** you have five, and they carry over from record to record. Each demon you banish gives one back.

**Combos:** the CRACK meter shows how fast you're spinning. Green is safe. Ride near the top of the green and the demon comes up faster, and staying there builds a combo. Getting hit ends it.

### Between records

- **Crate dig:** one record in the crate is haunted. Turn the wheel to flip through and press Centre to grab. The lights on the stand turn red when you're close, and the haunted cover shows its real face for a moment while it flips. The wrong record costs a heart.
- **Scratch solo:** the beat is on your record now, so it plays forwards and backwards with your hand. Scratch back and forth to win over the crowd before time runs out. Fill the hype meter and you get a heart back.

They take turns, starting with the crate.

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

Each city has its own song. It keeps playing whatever you do, and turning the wheel scratches over top of it. The scratch solo has its own beat, which does follow the wheel. The songs are in `songs/`, and their loop points are in `gen/songs.h`.

## Status

The latest version is tested in an emulator and by a bot.

## Build

You need clang, lld, zip, the mipsel cross headers (`libc6-dev-mipsel-cross`, `linux-libc-dev-mipsel-cross`, `libasound2-dev`) and a folder with the Q2's own libraries in `lib/`:

```sh
SYSROOT=/path/to/sysroot sh build.sh
```

The result is `dist/q2-infernal.zip`. The artwork is already generated in `gen/`. To redraw it, run `genA.py`, `genB.py`, `genC.py`, `genD.py` and `genE.py` in that order from inside `art/` (Python with NumPy, SciPy and Pillow). The crate holds whatever covers are in `art/covers/`.

`test/sim.c` is a bot that plays the game on a PC, and `test/shots.c` draws every screen.

## Licence

The code is GPL-3.0, see [LICENSE.txt](LICENSE.txt). The songs are included with permission and aren't covered by that licence. [minimp3](https://github.com/lieff/minimp3) is CC0. The Shrikhand and Barlow Condensed fonts are under the SIL Open Font License, see [licenses](licenses).
