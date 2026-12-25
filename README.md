# Infernal Rhythms

![Infernal Rhythms](docs/banner.png)

**You're a world-famous DJ with a second job.** People come to you from all over with their haunted records and ask you to expel the demons trapped inside. Put the record on, scratch the demon out of the groove and send it back where it came from.

Infernal Rhythms is a turntable exorcism game for the Shanling Q2 running [Q2 Pod](https://github.com/DiamondBond/q2-pod) firmware. The touch wheel is your record.

| | | |
|---|---|---|
| ![Start screen](docs/screenshots/title.png) | ![City picker](docs/screenshots/city.png) | ![A claw attack](docs/screenshots/claw.png) |
| ![Blocked, and it swears at you](docs/screenshots/block.png) | ![Stop turning](docs/screenshots/stop.png) | ![Getting hit](docs/screenshots/hurt.png) |
| ![Banish it](docs/screenshots/banish.png) | ![Scratch solo](docs/screenshots/solo.png) | ![Crate dig](docs/screenshots/crate.png) |

Screenshots come from the game's own drawing code, run on a PC.

## Install

1. Download [q2-infernal.zip](https://github.com/causeburn/q2-infernal/raw/main/download/q2-infernal.zip) (25 MB).
2. Unzip it and copy the hidden `.infernal` folder to the root of your microSD card.
3. Open it from your games list on the Q2.

## How to play

<table>
<tr>
<td><b>1. Pick your city</b> and let the music play for a few seconds. Something is wrong with this record.</td>
<td align="right" width="200"><img src="docs/screenshots/city.png" width="180" alt="Picking a city"></td>
</tr>
<tr>
<td><b>2. Spin the record!</b> Turn the wheel either way to pull the demon out. The bar on the left shows how far you've got, with the demon's face on top. Stop and it sinks back in fast. Go too fast and the record cracks, and you lose.</td>
<td align="right" width="200"><img src="docs/screenshots/spin.png" width="180" alt="The demon starting to come out"></td>
</tr>
<tr>
<td><b>3. When the demon turns pink and growls, press Centre.</b> Your finger draws an occult symbol in the air and the demon jumps up the bar. For a few seconds after that it sinks much slower, and the bar turns icy blue. Miss your chance and it drops back and hurts you.</td>
<td align="right" width="200"><img src="docs/screenshots/pink.png" width="180" alt="A pink demon and the words Press Centre"></td>
</tr>
<tr>
<td><b>4. When its fingers wiggle, block the claw.</b> Press Previous for the claw on the left of the screen, Next for the one on the right. Block it and the demon swears at you and comes up a bit more. Miss, or pick the wrong side, and you lose a heart and some progress. The higher it climbs, the more it attacks.</td>
<td align="right" width="200"><img src="docs/screenshots/claw.png" width="180" alt="Wiggling fingers and the words Press right"></td>
</tr>
<tr>
<td><b>5. When the record turns red, stop turning.</b> Keep going and you take damage. Once the demon is more than halfway out it gets desperate and does this a lot more.</td>
<td align="right" width="200"><img src="docs/screenshots/stop.png" width="180" alt="A red record and the words Stop turning"></td>
</tr>
<tr>
<td><b>6. Hang on in the pink zone.</b> The city gets darker as the demon comes out, with more and more occult symbols floating around it, and in the last stretch the bar turns pink and the claws come fastest.</td>
<td align="right" width="200"><img src="docs/screenshots/zone.png" width="180" alt="A pink bar with the demon nearly out"></td>
</tr>
<tr>
<td><b>7. BANISH IT!</b> The city goes black. Turn the wheel to find the red symbol that exactly matches the white one, then press Centre before time runs out. A wrong pick costs you two hearts.</td>
<td align="right" width="200"><img src="docs/screenshots/match.png" width="180" alt="Matching the white symbol"></td>
</tr>
<tr>
<td><b>8. Take the next haunted record.</b> Each one is a little harder than the last.</td>
<td align="right" width="200"><img src="docs/screenshots/next.png" width="180" alt="Exorcised, with a heart back"></td>
</tr>
</table>

<table>
<tr>
<td><b>Hearts:</b> you have five, and they carry over from record to record. Each demon you banish gives one back. Lose them all, or crack the record, and it's game over.</td>
<td align="right" width="200"><img src="docs/screenshots/gameover.png" width="180" alt="Game over"></td>
</tr>
</table>

**Combos:** the CRACK meter shows how fast you're spinning. Green is safe. Ride near the top of the green and the demon comes up faster, and staying there builds a combo. Getting hit ends it. A bigger combo also makes each symbol count for more.

### Between records

<table>
<tr>
<td><b>Crate dig:</b> one record in the crate is haunted. Turn the wheel to flip through and press Centre to grab. The lights on the stand turn red when you're close, and the haunted cover shows its real face for a moment while it flips. The wrong record costs a heart.</td>
<td align="right" width="200"><img src="docs/screenshots/crate.png" width="180" alt="Flipping through the crate"></td>
</tr>
<tr>
<td><b>Scratch solo:</b> copy the scratch. Watch the record scratch itself, then do the same moves in the same order. A right arrow is clockwise, a left arrow is the other way. There are four rounds and they get faster. Then go nuts for the last few seconds, when hype counts double. Fill the hype meter and you get a heart back.</td>
<td align="right" width="200"><img src="docs/screenshots/solo.png" width="180" alt="Copying the arrows"></td>
</tr>
</table>

They take turns, starting with the crate.

There are four cities to play in and four demons to face: Disco Inferna, Yodelzebub, Jazzmodeus and Beelzebass.

### Controls

| Control | What it does |
|---|---|
| Wheel | Spin the record, move through menus |
| Centre | Draw a symbol, choose |
| Previous / Next | Block the left or right claw, change the sound option or the city |
| Return | Pause, or hold to quit |

On the start screen you can pick sound on, effects only or no sound. Difficulty and sound delay are in the pause menu. If scratching feels late, try a shorter delay.

## Music

Each city has its own song. It keeps playing whatever you do, and turning the wheel scratches over top of it. The scratch solo has its own beat, which does follow the wheel, over steady drums. The songs are in `songs/`, and their loop points are in `gen/songs.h`.

## Build

You need clang, lld, zip, the mipsel cross headers (`libc6-dev-mipsel-cross`, `linux-libc-dev-mipsel-cross`, `libasound2-dev`) and a folder with the Q2's own libraries in `lib/`:

```sh
SYSROOT=/path/to/sysroot sh build.sh
```

The result is `dist/q2-infernal.zip`. The artwork is already generated in `gen/`. To redraw it, run `genA.py`, `genB.py`, `genC.py`, `genD.py` and `genE.py` in that order from inside `art/` (Python with NumPy, SciPy and Pillow). The crate holds whatever covers are in `art/covers/`.

`test/sim.c` is a bot that plays the game on a PC, and `test/shots.c` draws every screen.

## Licence

The code is GPL-3.0, see [LICENSE.txt](LICENSE.txt). The songs, `art/success.wav`, `art/death.mp3` and `art/gameover.png` are included with permission and aren't covered by that licence. [minimp3](https://github.com/lieff/minimp3) is CC0. The Shrikhand and Barlow Condensed fonts are under the SIL Open Font License, see [licenses](licenses).
