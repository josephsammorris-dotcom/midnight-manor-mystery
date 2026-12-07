/* Midnight Manor Mystery — the case. Pure data, no logic. Works in Node and the browser.
 *
 * Shape:
 *   suspects   the six people in the house (one of them is STORY.killer)
 *   options    everything the group can vote to do: interview a suspect or search an area.
 *              `tv` is read out on the TV for everyone; `clues` are dealt out privately, a few
 *              to each phone, so nobody sees the whole picture without talking to the others.
 *   opening    the option every game starts with (the crime scene), before any voting
 *
 * Each clue carries `tags` so the tests can check the case stays solvable (every key deduction is
 * reachable from several different options) — the game itself ignores tags.
 *   time    Sir Edmund was alive after 11:15, so the smashed clock was faked
 *   weapon  the wound came from the library's bronze owl, not a fall against the fender
 *   door    the library-study connecting door was in use, despite what Iris says
 *   alibi   the library was empty at a quarter to twelve, so Iris's alibi is false
 *   keys    only Edmund and Iris had keys to the gem cabinet
 *   motive  the Sapphire is a fake, and Iris's family has a claim to the real one
 *   frame   whoever sat in the library could hear Clara's argument (and so knew to frame her)
 *   herring a lead that goes nowhere
 */
(function (root, factory) {
  if (typeof module !== 'undefined' && module.exports) module.exports = factory();
  else root.MysteryStory = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const suspects = [
    { id: 'vivienne', name: 'Lady Vivienne Hale', short: 'Vivienne', icon: '💎', colour: '#c9a227',
      role: 'Sir Edmund’s second wife, thirty years his junior.' },
    { id: 'marsh', name: 'Dr Felix Marsh', short: 'Dr Marsh', icon: '🩺', colour: '#5f9ea0',
      role: 'The family physician, and an old friend of the house.' },
    { id: 'clara', name: 'Clara Hale', short: 'Clara', icon: '🌹', colour: '#c0392b',
      role: 'Sir Edmund’s daughter, newly engaged to a penniless painter.' },
    { id: 'crane', name: 'Basil Crane', short: 'Crane', icon: '🕯️', colour: '#8e7f6f',
      role: 'The butler, thirty-one years in service at Midnight Manor.' },
    { id: 'vane', name: 'Captain Rupert Vane', short: 'Capt. Vane', icon: '🎖️', colour: '#4a6fa5',
      role: 'Sir Edmund’s business partner since the war.' },
    { id: 'iris', name: 'Miss Iris Pell', short: 'Miss Pell', icon: '📜', colour: '#7d5ba6',
      role: 'The archivist, hired in the spring to catalogue Sir Edmund’s collection.' }
  ];

  const prologue = [
    'November, 1926. A storm has cut Midnight Manor off from the village below.',
    'Sir Edmund Hale — collector, financier, and tonight seventy years old — dined with his family and guests until half past ten.',
    'At the stroke of midnight his butler carried a nightcap into the study and found Sir Edmund dead on the hearthrug.',
    'The telephone line is down. The road is flooded. Nobody leaves until morning.',
    'Six people are still in this house. One of them is a killer.'
  ];

  const T = (text, ...tags) => ({ text, tags });

  const options = [
    // ------------------------------------------------------------------ the crime scene (always first)
    { id: 'study', kind: 'search', name: 'The Study', icon: '🔥',
      tv: 'The fire has burned low. Sir Edmund lies on the hearthrug beside the brass fender, a wound at his temple. The mantel clock lies smashed on the floor. Each of you notices something different…',
      clues: [
        T('The mantel clock lies face down on the hearthrug, its glass shattered. Its hands are stopped at a quarter past eleven.', 'time'),
        T('The minute hand of the smashed clock is bent sideways, and there is a clean thumb-shaped smudge in the dust on its face.', 'time'),
        T('The brass fender by his head is spotless: no blood, no hair, not a dent. If he fell against it, it left no trace.', 'weapon'),
        T('The wound at Sir Edmund’s temple is small, deep and oddly curved, like a crescent moon.', 'weapon'),
        T('The door between the study and the library is closed but unlocked. Its key is in the lock, on the library side.', 'door'),
        T('Charred paper in the grate. One scrap survives: “…the loupe confirms it. The Sapphire is paste. Only one other person has opened that cabinet since the valuation, and in the morn…”', 'keys', 'motive'),
        T('On the desk, a new will in Sir Edmund’s hand, unsigned: Clara is to receive nothing “until she comes to her senses”. Everything else goes to Lady Vivienne.', 'herring'),
        T('In the desk drawer: an IOU for two thousand pounds signed “F. Marsh”, and beside it a small bottle of heart drops, its wax seal unbroken.', 'herring')
      ] },

    // ------------------------------------------------------------------ searches
    { id: 'library', kind: 'search', name: 'The Library', icon: '📚',
      tv: 'Shelves to the ceiling, a reading lamp still burning, and a typewriter on the long table beside stacks of catalogue sheets. A connecting door leads through to the study.',
      clues: [
        T('A pair of bronze owl bookends on the shelf nearest the study door. The left owl gleams as if freshly polished; the right one is furred with dust.', 'weapon'),
        T('The left owl’s green felt base is damp and darkened at one corner. Its bronze ear comes to a sharp, curved point.', 'weapon'),
        T('The connecting door to the study swings open without a sound. Its hinges have been oiled recently; there’s a smear of grease on the frame.', 'door'),
        T('The sheet in the typewriter stops mid-word: “Item 212: Pair of bronze owl bookends, Fren—”. The ink is fresh. It was typed tonight.', 'alibi', 'weapon'),
        T('In the waste-paper basket: a crumpled, empty envelope from Cartwright & Sons of Hatton Garden, London.', 'motive'),
        T('With your ear to the wall the library shares with the study, you can hear the fire crackling next door. A raised voice in there would carry straight through.', 'frame')
      ] },
    { id: 'gallery', kind: 'search', name: 'The Gem Gallery', icon: '💠',
      tv: 'A long gallery of glass cabinets: carved jade, Roman coins, and at the centre, alone on black velvet, the Midnight Sapphire, Sir Edmund’s pride.',
      clues: [
        T('The Sapphire’s cabinet has no scratches and no forced lock. Whoever opened it had a key.', 'keys'),
        T('Under a lamp the Sapphire is a shade too bright, and there is a tiny bubble deep inside it. Real sapphires don’t have bubbles. Glass does.', 'motive'),
        T('Beside the cabinet: a jeweller’s loupe, and a valuation certificate dated last March. “Midnight Sapphire. Oval cut. 42 carats.”', 'motive'),
        T('The brass placard reads: “The Midnight Sapphire. Acquired by Sir E. Hale in Ceylon, 1899, from a prospector who had fallen on hard times.”', 'motive'),
        T('A gap in the coin cabinet, labelled “Sold to Capt. R. Vane, 1924”. Beside it, in Sir Edmund’s hand: “Never paid.”', 'herring'),
        T('A framed photograph of Sir Edmund and Lady Vivienne on their wedding day has been turned face down.', 'herring')
      ] },
    { id: 'conservatory', kind: 'search', name: 'The Conservatory', icon: '🌿',
      tv: 'Rain hammers the glass roof. Palms and orchids, a pair of wicker chairs, and the smell of cigar smoke.',
      clues: [
        T('Two brandy glasses on the side table. One has a smear of crimson lipstick on the rim.', 'herring'),
        T('Draped over a wicker chair: a silk shawl embroidered with the initials V.H.', 'herring'),
        T('A saucer heaped with cigar ash, and a Havana band. Somebody sat here for a good half hour.', 'herring'),
        T('From the conservatory door you can see straight down the corridor to the library. Anyone walking back from here passes its open door.', 'alibi'),
        T('Tucked under an orchid pot, a note in a lady’s hand: “Half past eleven. The usual place. Burn this.”', 'herring'),
        T('The rain on the glass roof is deafening. Nobody in here would have heard a thing from the study.', 'herring')
      ] },
    { id: 'cellar', kind: 'search', name: 'The Wine Cellar', icon: '🍷',
      tv: 'Stone steps lead down into a cold, low cellar. Racks of bottles, a board of servants’ bells, and the drip of water somewhere in the dark.',
      clues: [
        T('Whole racks of the best claret stand empty, though the cellar book says they should be full.', 'herring'),
        T('Behind the racks: a crate of bottles addressed to a wine merchant in Bristol. The paperwork is signed “B. Crane”.', 'herring'),
        T('A key register on the wall, in the butler’s neat hand: “Gem cabinet, two keys. Sir E. (on his watch chain). Miss Pell (for the catalogue).”', 'keys'),
        T('The servants’ bell board. Beside the bell marked STUDY, someone has chalked tonight’s time: 11:38.', 'time'),
        T('An open bottle of tonight’s claret from dinner, a dribble running down the label.', 'herring'),
        T('Crane’s private account book: a payment every month marked “from Bristol”. Hundreds of pounds in all.', 'herring')
      ] },
    { id: 'bedrooms', kind: 'search', name: 'The Bedrooms', icon: '🛏️',
      tv: 'A long upstairs corridor of bedrooms. While the household waits in the drawing room, you slip from door to door.',
      clues: [
        T('In Miss Pell’s room, inside a book: a receipt from Cartwright & Sons, Hatton Garden. “Fine paste reproductions. One oval stone, deep blue, to specification.” Paid in cash; no name given.', 'motive'),
        T('In Miss Pell’s room: a faded photograph of a young man at a mine entrance under palm trees. On the back: “T. Pell, Ceylon, 1898. The day we found her.”', 'motive'),
        T('In Captain Vane’s room: his dinner shirt, with a dark red spot on one cuff. It smells strongly of wine.', 'herring'),
        T('In Dr Marsh’s room: his medical bag. The slot for one small bottle is empty.', 'herring'),
        T('In Clara’s room, an unfinished letter: “Darling Tom, I told him tonight and he said I’d never see a penny. I could have killed him. I hate this house—”', 'herring'),
        T('In Lady Vivienne’s room: a bundle of letters tied with ribbon, every one of them signed simply “R.”', 'herring')
      ] },

    // ------------------------------------------------------------------ interviews
    { id: 'i-vivienne', kind: 'interview', suspect: 'vivienne', name: 'Interview Lady Vivienne', icon: '💎',
      tv: 'Lady Vivienne Hale takes the chair by the window, composed and dry-eyed.',
      clues: [
        T('“Edmund and I were… comfortable. Not every marriage is a love story, darling.”', 'herring'),
        T('“After dinner I went to the conservatory for some air, at about half past eleven. Alone, of course.”', 'herring'),
        T('“Coming back at about a quarter to twelve I passed the library. The lamp was on, but the room was empty. Not a sound from that typewriter.”', 'alibi'),
        T('“The will? Edmund changed his will every time someone annoyed him. It meant nothing.”', 'herring'),
        T('“Clara screamed at him tonight. Anyone near the study would have heard every word.”', 'frame'),
        T('“That archivist girl was forever in the gallery, staring at the Sapphire as if it owed her something.”', 'motive')
      ] },
    { id: 'i-marsh', kind: 'interview', suspect: 'marsh', name: 'Interview Dr Marsh', icon: '🩺',
      tv: 'Dr Felix Marsh mops his brow and keeps glancing at the door.',
      clues: [
        T('“I took Edmund his heart drops at half past eleven. He was alive, and in a foul temper.”', 'time'),
        T('“He had a jeweller’s eyeglass in his hand and said, ‘Someone in this house is a thief, Felix, and they’ll be in handcuffs by breakfast.’”', 'motive'),
        T('“I examined him. That wound didn’t come from a fall against the fender. The shape is wrong. Something small and heavy, with a point.”', 'weapon'),
        T('“Poison? Nonsense. The drops I gave him were still sealed. It was a blow to the head, plain and simple.”', 'herring'),
        T('“Yes, I owed him money. Half the county owed Edmund money. That’s hardly a reason to kill a man.”', 'herring'),
        T('“There’s a bottle missing from my bag because I gave it to Edmund. Look in his desk if you don’t believe me.”', 'herring')
      ] },
    { id: 'i-clara', kind: 'interview', suspect: 'clara', name: 'Interview Clara', icon: '🌹',
      tv: 'Clara Hale’s eyes are red, from crying or from fury. It’s hard to tell which.',
      clues: [
        T('“Yes, we argued, at about a quarter past eleven. He said if I married Tom I’d be cut off. I told him I didn’t care.”', 'herring'),
        T('“He was very much alive when I slammed that door, I promise you. He was still shouting after me down the corridor.”', 'time'),
        T('“As I left I could hear Miss Pell typing away in the library, clack clack clack, as if nothing in the world was wrong.”', 'frame'),
        T('“I went to my room and wrote to Tom. I didn’t come down again until I heard Crane.”', 'herring'),
        T('“Father loved telling people he got the Sapphire for a song from some poor devil in Ceylon. He thought it was a funny story.”', 'motive'),
        T('“The door from the library? Father had it locked years ago. Although Miss Pell was always popping through to ask him things lately.”', 'door')
      ] },
    { id: 'i-crane', kind: 'interview', suspect: 'crane', name: 'Interview Crane', icon: '🕯️',
      tv: 'Crane stands rather than sits, hands clasped, every inch the butler, though his collar is damp with sweat.',
      clues: [
        T('“I saw the doctor leave the study at half past eleven. The master shouted ‘And shut the door!’ after him.”', 'time'),
        T('“The master rang for me at 11:38. When I knocked he called through the door, ‘Not now, Crane!’ That was the last I heard him speak.”', 'time'),
        T('“There are only two keys to the gem cabinet: the master’s, on his watch chain, and Miss Pell’s, for her catalogue work.”', 'keys'),
        T('“Miss Pell asked me for the key to the connecting door last week. She said it would save her carrying ledgers the long way round.”', 'door'),
        T('“The cellar? I’d… rather not discuss the cellar. It has nothing to do with this.”', 'herring'),
        T('“At midnight I took in the master’s nightcap and found him. The fire was low and the clock was on the floor. I touched nothing.”', 'herring')
      ] },
    { id: 'i-vane', kind: 'interview', suspect: 'vane', name: 'Interview Captain Vane', icon: '🎖️',
      tv: 'Captain Rupert Vane lounges in the armchair, cigar in hand, as if this were a tiresome parlour game.',
      clues: [
        T('“I was in the conservatory from half eleven until midnight. Smoking. Alone.”', 'herring'),
        T('“Walking back, at about ten to twelve, I glanced into the library. Lamp on, nobody home. Typewriter quiet.”', 'alibi'),
        T('“Edmund and I had a disagreement about some railway shares. Business. He’d have calmed down by Monday.”', 'herring'),
        T('“The stain on my cuff? Claret, old boy. Edmund’s cellar is the only good thing about this house.”', 'herring'),
        T('“The Sapphire? He bought it from some prospector who’d lost everything, paid him a pittance, and called it the bargain of his life.”', 'motive'),
        T('“Vivienne? Charming woman. Quite wasted on Edmund.” He smiles a little too long.', 'herring')
      ] },
    { id: 'i-iris', kind: 'interview', suspect: 'iris', name: 'Interview Miss Pell', icon: '📜',
      tv: 'Miss Iris Pell sits very straight, ink on her fingers, and answers every question politely.',
      clues: [
        T('“I was at my typewriter in the library from a quarter to eleven until I heard Mr Crane cry out at midnight. I never left the room.”', 'alibi'),
        T('“The connecting door? It’s been locked for years. I always go round by the corridor.”', 'door'),
        T('“I heard raised voices through the wall at about a quarter past eleven. Miss Clara, I think. She was very angry.”', 'frame'),
        T('“Sir Edmund trusted me with the keys to the cabinets. I’ve handled every piece in the collection, some of them many times.”', 'keys'),
        T('“My father was a prospector, out East. He died with nothing. That’s why I’ve had to work for my living.”', 'motive'),
        T('“Sir Edmund was a great collector. Some would say a great taker. But I’m sure he was kind to his family.”', 'motive')
      ] }
  ];

  const solution = [
    'Miss Iris Pell killed Sir Edmund Hale.',
    'Twenty-eight years ago her father, Thomas Pell, dug the Midnight Sapphire out of the ground in Ceylon. Ruined, he sold it to Sir Edmund for a pittance. Iris took the archivist’s job to get close to the stone, and with her cabinet key she swapped it for a paste copy made in Hatton Garden.',
    'Tonight Sir Edmund looked at the Sapphire through a loupe and saw the bubble. Only he and Miss Pell had keys. At half past eleven he told Dr Marsh there was a thief in the house, and at 11:38 he rang for Crane, then sent him away.',
    'Minutes later Iris slipped through the connecting door, whose key she had borrowed and whose hinges she had oiled. Sir Edmund confronted her, and she struck him with the bronze owl from the library shelf. Its curved ear left the crescent-shaped wound.',
    'She had heard Clara’s quarrel through the wall at a quarter past eleven, so she smashed the clock and pushed its hands back to 11:15 to frame Clara. She burned his note, wiped the owl and put it back on the shelf.',
    'But Lady Vivienne and Captain Vane, walking back from their secret meeting in the conservatory, both passed the library at a quarter to twelve and found it empty. Their lie covered a love affair, not a murder.'
  ];

  const herrings = [
    'Crane has been selling the best claret to a Bristol merchant. Shameful, but no motive for murder.',
    'Dr Marsh owed money, but his drops were sealed and Sir Edmund was alive after he left.',
    'Clara quarrelled with her father, but he was still alive long after the clock said 11:15.',
    'Captain Vane’s “blood” is claret, and his secret is the railway shares and Lady Vivienne.'
  ];

  return { title: 'Midnight Manor Mystery', suspects, prologue, options, opening: 'study', killer: 'iris', solution, herrings };
});
