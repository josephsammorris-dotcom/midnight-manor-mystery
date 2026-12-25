# Midnight Manor Mystery

A murder mystery party game for a TV and everyone's phones. Same shape as the Hotel game and Buzzer Quiz:
the story plays out on the TV, and each phone holds that player's own private clues.

## Playing

1. On the computer connected to the TV, open the game and press **Play on a TV with phones** (or go to `?tv`).
2. Each player scans the QR code (or types the address and room code) on their phone and enters a name.
   2 to 8 players; latecomers can join mid-game.
3. Pick a length on the TV (Short ≈ 30 min, Standard ≈ 45, Long ≈ 60) and press **Begin the investigation**.

How a game runs:

- **Prologue.** The TV sets the scene. Everyone presses *Ready* on their phone.
- **The crime scene.** Everyone starts in the study. The TV describes the scene; each phone gets a different
  handful of clues. Nobody sees the whole picture, so you have to talk.
- **Discuss, then vote.** When everyone has pressed *Ready*, phones show the suspects you can interview and the
  rooms you can search. Most votes wins (ties are settled by a coin toss). The chosen scene opens on the TV and a
  new set of clues is dealt across the phones. Each phone keeps a notebook of everything that player has found.
- **The accusation.** After the last investigation (or sooner, with *We know who did it* on the TV) everyone
  privately accuses a suspect. The TV shows who accused whom, reveals the killer, and each phone shows whether that
  player was right or wrong. Then *How it was done* walks through the solution.

The TV has buttons to move things on if someone wanders off (*Vote on what's next*, *Close the vote*,
*Reveal the accusations*). If the TV page is reloaded, the game carries on where it was.

## The case

Sir Edmund Hale is found dead in his study at midnight. Six suspects, six rooms, and about 75 clues, written so
that every key deduction can be reached from at least two different interviews or searches (the tests check this),
with a red herring pointing at every suspect. The story is in `src/story.js`. **Spoilers:** the solution is in
there too.

## The pictures

Every person and place is a real 3D scene, modelled in code and path traced with Blender. Each one is rendered as
separate layers of light (lamps, firelight, storm light) plus a depth map. The TV puts them back together live with
WebGL, so the fire flickers, lightning lights the room, rain falls, dust drifts, the camera moves with real depth and
the suspects breathe and blink. It lowers its own resolution on slower machines, and shows still pictures if WebGL 2
isn't available. Phones only load the stills.

Changing the pictures (not needed to change the story or the rules):

```sh
python3 -m venv ~/bl && ~/bl/bin/pip install bpy numpy pillow scipy OpenEXR
git clone https://github.com/makehumancommunity/makehuman   # its CC0 body data
export MH_DATA=$PWD/makehuman/makehuman/data
~/bl/bin/python art/textures.py                              # wallpaper, rugs, paintings (once)
~/bl/bin/python art/render_all.py portrait study iris        # a few minutes each; no names = everything
~/bl/bin/python art/plates.py study iris                     # turns the renders into src/assets/
python3 build.py
```

## How it works

The TV is the sole authority: it holds the game state, deals clues, counts votes and broadcasts a public snapshot
after every change. Each player's clues are sent only to that player's phone, never in the broadcast. `src/worker.js`
is the relay: the same game-agnostic Cloudflare Durable Object-per-room-code relay as the other games.

| Path | What it is |
| --- | --- |
| `src/story.js` | The mystery: suspects, scenes, clues and solution (pure data) |
| `src/engine.js` | The rules: phases, dealing, votes, accusation (no graphics) |
| `src/game.template.html` | The page: TV and phone screens, networking, sound |
| `src/stage.js` | The live picture on the TV: relighting, fire, rain, depth, lightning, blinking (WebGL 2) |
| `src/scenes.js` | Where flames, lamps and eyes sit in each picture (written by `art/plates.py`) |
| `src/assets/` | Rendered pictures and fonts, copied to `dist/assets/` |
| `art/` | The 3D scenes and characters behind the pictures |
| `src/vendor/qrcode.js` | qrcode-generator (MIT, Kazuhiko Arase), inlined so the QR code works offline |
| `src/worker.js` | Cloudflare Worker: serves the game and runs the TV-to-phones relay |
| `build.py` | Inlines the scripts into `dist/index.html` and copies the pictures and fonts |
| `tests/tests.js` | Rules and story tests |

## Building and testing

Needs Python 3 and Node.js.

```sh
python3 build.py     # writes dist/
node tests/tests.js  # rules and story tests
npx wrangler dev     # runs the game and relay locally at http://localhost:8787
```

## Credits

Body shapes come from [MakeHuman](http://www.makehumancommunity.org)'s CC0 assets. Fonts: Italiana, EB Garamond and
Special Elite, all under the SIL Open Font License or Apache 2.0.

## Hosting

Like the other games, this runs on Cloudflare Workers (GitHub Pages can't host the TV-to-phones relay). Two
one-off manual steps:

1. **Connect it in Cloudflare** (Workers & Pages → Create application → Connect to Git → pick this repo).
   Every push to `main` then deploys automatically.
2. **Tag the repo** `game` on GitHub (Settings → General → Topics) so it appears on the games hub.
