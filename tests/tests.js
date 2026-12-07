// Rules and story tests. Run: node tests/tests.js
const E = require('../src/engine.js');
const S = require('../src/story.js');
let passed = 0, failed = 0;
function ok(name, cond) { if (cond) passed++; else { failed++; console.error('FAIL:', name); } }

const players = n => Array.from({ length: n }, (_, i) => ({ name: 'P' + i, phone: 'ph' + i }));

// ---------------------------------------------------------------- the story itself
{
  ok('killer is a suspect', S.suspects.some(s => s.id === S.killer));
  ok('opening option exists', S.options.some(o => o.id === S.opening));
  ok('option ids unique', new Set(S.options.map(o => o.id)).size === S.options.length);
  ok('every suspect can be interviewed', S.suspects.every(s => S.options.some(o => o.suspect === s.id)));
  ok('every option has scene text and 6+ clues', S.options.every(o => o.tv && o.clues.length >= 6 && o.clues.every(c => c.text)));
  // The case must stay solvable whichever options the group picks: every key deduction must be
  // reachable from at least two options besides the crime scene (which everyone gets).
  for (const tag of ['time', 'weapon', 'door', 'alibi', 'keys', 'motive']) {
    const from = S.options.filter(o => o.id !== S.opening && o.clues.some(c => c.tags.includes(tag))).map(o => o.id);
    ok(`deduction "${tag}" reachable from 2+ options (${from.join(', ')})`, from.length >= 2);
  }
  // ...and every other suspect needs at least one lead pointing their way, or it's too obvious.
  const herrings = S.options.flatMap(o => o.clues).filter(c => c.tags.includes('herring')).length;
  ok('plenty of red herrings', herrings >= 20);
}

// ---------------------------------------------------------------- lobby
{
  const s = E.createGame({ seed: 1 });
  ok('cannot begin with nobody', !E.begin(s));
  E.addPlayer(s, { name: 'A', phone: 'a' });
  ok('cannot begin with one player', !E.begin(s));
  E.addPlayer(s, { name: 'B', phone: 'b' });
  const again = E.addPlayer(s, { name: 'B2', phone: 'b' });
  ok('same phone keeps its seat', s.players.length === 2 && again.id === 1 && again.name === 'B2');
  for (let i = 0; i < 10; i++) E.addPlayer(s, { name: 'x' + i, phone: 'x' + i });
  ok('max players', s.players.length === E.MAX_PLAYERS);
  ok('remove a seat in the lobby', E.removePlayer(s, 0) && s.players.length === E.MAX_PLAYERS - 1 && s.players[0].id === 0 && s.players[0].phone === 'b');
  ok('begins with 2+', E.begin(s) && s.phase === 'prologue');
}

// ---------------------------------------------------------------- dealing
for (const n of [2, 3, 4, 5, 6, 7, 8]) {
  const s = E.createGame({ seed: 42 + n, players: players(n) });
  E.begin(s); E.openCrimeScene(s);
  const study = E.option('study');
  const held = new Set(), per = [];
  s.players.forEach(p => { const h = s.hands[p.id]; per.push(h.length); h.forEach(r => held.add(r.clue)); ok(`${n}p: no duplicate clue in one hand`, new Set(h.map(r => r.clue)).size === h.length); });
  ok(`${n}p: every crime-scene clue dealt`, held.size === study.clues.length);
  ok(`${n}p: nobody empty-handed`, per.every(c => c >= 1));
  ok(`${n}p: even split`, Math.max(...per) - Math.min(...per) <= 1);
  ok(`${n}p: crime scene is not a counted round`, s.rounds === 0 && s.phase === 'discuss');
}

// ---------------------------------------------------------------- votes
{
  const s = E.createGame({ seed: 7, players: players(3) });
  E.begin(s); E.openCrimeScene(s);
  ok('ready only from own phone', E.legalAction(s, { type: 'ready', player: 0, id: 'ph1' }) === null);
  for (let i = 0; i < 3; i++) E.apply(s, E.legalAction(s, { type: 'ready', player: i, id: 'ph' + i }));
  ok('everyone ready', E.everyone(s, s.ready));
  ok('to vote', E.afterDiscussion(s, 1000) && s.phase === 'vote' && s.deadline === 1000 + E.VOTE_MS);
  ok('cannot vote for the crime scene again', E.legalAction(s, { type: 'vote', player: 0, id: 'ph0', opt: 'study' }) === null);
  ok('cannot vote for nonsense', E.legalAction(s, { type: 'vote', player: 0, id: 'ph0', opt: 'attic' }) === null);
  E.apply(s, E.legalAction(s, { type: 'vote', player: 0, id: 'ph0', opt: 'library' }));
  E.apply(s, E.legalAction(s, { type: 'vote', player: 0, id: 'ph0', opt: 'i-iris' })); // changed mind
  E.apply(s, E.legalAction(s, { type: 'vote', player: 1, id: 'ph1', opt: 'i-iris' }));
  E.apply(s, E.legalAction(s, { type: 'vote', player: 2, id: 'ph2', opt: 'cellar' }));
  ok('public state hides who voted for what', !('votes' in E.publicState(s)) && E.publicState(s).voted.length === 3);
  ok('public state hides hands', !('hands' in E.publicState(s)) && !JSON.stringify(E.publicState(s)).includes('"clue"'));
  ok('most votes wins', E.closeVote(s) === 'i-iris' && s.tally.counts['i-iris'] === 2 && !s.tieBreak);
  ok('opens the winner', E.openWinner(s) && s.current === 'i-iris' && s.rounds === 1 && s.phase === 'discuss');
  ok('ready resets', Object.keys(s.ready).length === 0);
  // tie, and nobody voting at all
  E.afterDiscussion(s);
  E.apply(s, E.legalAction(s, { type: 'vote', player: 0, id: 'ph0', opt: 'library' }));
  E.apply(s, E.legalAction(s, { type: 'vote', player: 1, id: 'ph1', opt: 'gallery' }));
  const w = E.closeVote(s);
  ok('tie broken between the leaders', (w === 'library' || w === 'gallery') && s.tieBreak);
  E.openWinner(s); E.afterDiscussion(s);
  const w2 = E.closeVote(s);
  ok('no votes still picks something unvisited', !!w2 && !s.visited.includes(w2));
}

// ---------------------------------------------------------------- whole games, every length and size
for (const length of Object.keys(E.LENGTHS)) for (const n of [2, 5, 8]) {
  const s = E.createGame({ seed: n * 13, length, players: players(n) });
  E.begin(s); E.openCrimeScene(s);
  let guard = 0;
  while (s.phase !== 'accuse' && guard++ < 50) {
    E.afterDiscussion(s);
    if (s.phase === 'vote') { s.players.forEach(p => E.apply(s, E.legalAction(s, { type: 'vote', player: p.id, id: p.phone, opt: E.remaining(s)[p.id % E.remaining(s).length] }))); E.closeVote(s); E.openWinner(s); }
  }
  ok(`${length}/${n}p: reaches the accusation`, s.phase === 'accuse');
  ok(`${length}/${n}p: right number of rounds`, s.rounds === E.LENGTHS[length] && s.visited.length === E.LENGTHS[length] + 1);
  const total = Object.values(s.hands).reduce((a, h) => a + h.length, 0);
  ok(`${length}/${n}p: every visited clue dealt`, total >= s.visited.reduce((a, id) => a + E.option(id).clues.length, 0));
  s.players.forEach((p, i) => E.apply(s, E.legalAction(s, { type: 'accuse', player: p.id, id: p.phone, suspect: i % 2 ? 'iris' : 'clara' })));
  ok(`${length}/${n}p: accusations need the right phase`, E.legalAction(s, { type: 'vote', player: 0, id: 'ph0', opt: 'library' }) === null);
  E.closeAccusation(s);
  ok(`${length}/${n}p: killer hidden until the TV reveals`, E.publicState(s).verdict === null && !JSON.stringify(E.publicState(s)).includes('"killer"'));
  E.revealKiller(s);
  const v = E.publicState(s).verdict;
  ok(`${length}/${n}p: verdict right/wrong`, v && v.killer === 'iris' && v.players.every((p, i) => p.right === (i % 2 === 1)));
}

// ---------------------------------------------------------------- accuse early, and late joiners
{
  const s = E.createGame({ seed: 3, players: players(3) });
  E.begin(s); E.openCrimeScene(s);
  ok('can accuse straight from a discussion', E.startAccusation(s) && s.phase === 'accuse');
  const s2 = E.createGame({ seed: 4, players: players(2) });
  E.begin(s2); E.openCrimeScene(s2);
  const late = E.addPlayer(s2, { name: 'Late', phone: 'late' });
  ok('latecomer starts with no clues', s2.hands[late.id].length === 0);
  E.afterDiscussion(s2); E.closeVote(s2); E.openWinner(s2);
  ok('latecomer gets clues from the next option', s2.hands[late.id].length >= 1);
}

console.log(`${passed} passed, ${failed} failed`);
process.exit(failed ? 1 : 0);
