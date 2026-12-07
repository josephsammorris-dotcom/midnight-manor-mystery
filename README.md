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

## How it works

The TV is the sole authority: it holds the game state, deals clues, counts votes and broadcasts a public snapshot
after every change. Each player's clues are sent only to that player's phone, never in the broadcast. `src/worker.js`
is the relay: the same game-agnostic Cloudflare Durable Object-per-room-code relay as the other games.

| Path | What it is |
| --- | --- |
| `src/story.js` | The mystery: suspects, scenes, clues and solution (pure data) |
| `src/engine.js` | The rules: phases, dealing, votes, accusation (no graphics) |
| `src/game.template.html` | The page: TV and phone screens, networking, rain and thunder |
| `src/vendor/qrcode.js` | qrcode-generator (MIT, Kazuhiko Arase), inlined so the QR code works offline |
| `src/worker.js` | Cloudflare Worker: serves the game and runs the TV-to-phones relay |
| `build.py` | Inlines everything into `dist/index.html` |
| `tests/tests.js` | Rules and story tests |

## Building and testing

Needs Python 3 and Node.js.

```sh
python3 build.py     # writes dist/index.html
node tests/tests.js  # rules and story tests
npx wrangler dev     # runs the game and relay locally at http://localhost:8787
```

## Hosting

Like the other games, this runs on Cloudflare Workers (GitHub Pages can't host the TV-to-phones relay). Two
one-off manual steps:

1. **Connect it in Cloudflare** (Workers & Pages → Create application → Connect to Git → pick this repo).
   Every push to `main` then deploys automatically.
2. **Tag the repo** `game` on GitHub (Settings → General → Topics) so it appears on the games hub.
