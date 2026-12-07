/* Midnight Manor Mystery — rules engine. No graphics. Works in Node and the browser.
 *
 * Same ownership model as Buzzer Quiz: the TV holds the one `state` object, changes it with the
 * functions below, and broadcasts `publicState(state)` to every phone after each change. The clues each
 * player holds are private: they live in state.hands and are only ever sent to that player's own phone
 * (handFor), never in the broadcast.
 *
 * Phases (state.phase):
 *   lobby      seats filling up
 *   prologue   the TV sets the scene
 *   discuss    an option has just been opened: the TV shows its scene, each phone shows its new clues,
 *              and the group talks. Phones press "ready"; the TV moves on when everyone is ready.
 *   vote       everyone picks the next suspect to interview or area to search (most votes wins)
 *   result     the vote tally is showing before the chosen option opens
 *   accuse     everyone votes on who the killer is
 *   verdict    right or wrong for each player, then the solution
 */
(function (root, factory) {
  if (typeof module !== 'undefined' && module.exports) module.exports = factory(require('./story.js'));
  else root.MysteryEngine = factory(root.MysteryStory);
})(typeof self !== 'undefined' ? self : this, function (STORY) {
  'use strict';

  const MAX_PLAYERS = 8, MIN_PLAYERS = 2;
  const VOTE_MS = 45000, ACCUSE_MS = 90000;
  // investigations after the crime scene: short ≈ 30 min, standard ≈ 45, long ≈ 60
  const LENGTHS = { short: 5, standard: 7, long: 9 };

  function rand(state) {
    state.rng = (state.rng + 0x6D2B79F5) | 0;
    let t = Math.imul(state.rng ^ (state.rng >>> 15), 1 | state.rng);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  function shuffle(state, arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rand(state) * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    return a;
  }
  const option = id => STORY.options.find(o => o.id === id) || null;

  // ---------- setup ----------
  function createGame(opts) {
    opts = opts || {};
    const seed = (opts.seed === undefined ? (Math.random() * 2 ** 31) | 0 : opts.seed) | 0;
    const state = {
      version: 1, seed, rng: seed, phase: 'lobby',
      players: [], hands: {}, length: LENGTHS[opts.length] ? opts.length : 'standard',
      rounds: 0, visited: [], current: null, ready: {}, votes: {}, tally: null, tieBreak: false,
      accusations: {}, deadline: 0, startedAt: 0, discussSince: 0
    };
    (opts.players || []).forEach(p => addPlayer(state, p));
    return state;
  }
  const totalRounds = s => LENGTHS[s.length];

  // Players can join any time (a latecomer gets clues from the next option opened onwards);
  // a known phone just gets its seat back with an updated name.
  function addPlayer(state, p) {
    const seen = state.players.find(x => x.phone && x.phone === p.phone);
    if (seen) { if (p.name) seen.name = p.name; return seen; }
    if (state.players.length >= MAX_PLAYERS) return null;
    const pl = { id: state.players.length, name: p.name || 'Player ' + (state.players.length + 1), phone: p.phone || null };
    state.players.push(pl);
    state.hands[pl.id] = [];
    return pl;
  }

  // Lobby only: drop a seat (e.g. a phone that joined by mistake). Seats are renumbered.
  function removePlayer(state, id) {
    if (state.phase !== 'lobby' || !state.players[id]) return false;
    state.players.splice(id, 1);
    state.players.forEach((p, i) => { p.id = i; });
    state.hands = {}; state.players.forEach(p => { state.hands[p.id] = []; });
    return true;
  }

  function begin(state, now) {
    if (state.phase !== 'lobby') return false;
    if (state.players.length < MIN_PLAYERS) return false;
    state.phase = 'prologue';
    state.ready = {};
    state.startedAt = now || 0;
    return true;
  }

  // ---------- dealing ----------
  // Deals an option's clues across the players: each clue goes to someone, nobody gets the same clue
  // twice, and the split is as even as possible. With more players than clues, the extra players get
  // copies of clues someone else also holds (so no phone is ever empty).
  function deal(state, opt) {
    const n = opt.clues.length, ps = shuffle(state, state.players.map(p => p.id)), idx = shuffle(state, [...Array(n).keys()]);
    const out = {}; ps.forEach(id => { out[id] = []; });
    if (!ps.length) return out;
    idx.forEach((ci, k) => out[ps[k % ps.length]].push(ci));
    if (ps.length > n) {
      for (let k = n; k < ps.length; k++) out[ps[k]].push(idx[Math.floor(rand(state) * n)]);
    }
    return out;
  }

  function openOption(state, id, now) {
    const opt = option(id);
    if (!opt || state.visited.includes(id)) return false;
    const dealt = deal(state, opt);
    for (const pid in dealt) {
      dealt[pid].sort((a, b) => a - b).forEach(ci => state.hands[pid].push({ opt: id, clue: ci, round: state.rounds }));
    }
    state.visited.push(id);
    state.current = id;
    if (id !== STORY.opening) state.rounds++;
    state.phase = 'discuss';
    state.ready = {}; state.votes = {}; state.tally = null; state.tieBreak = false;
    state.discussSince = now || 0;
    return true;
  }
  function openCrimeScene(state, now) { return state.phase === 'prologue' && openOption(state, STORY.opening, now); }

  const remaining = s => STORY.options.filter(o => !s.visited.includes(o.id)).map(o => o.id);
  const roundsLeft = s => Math.max(0, Math.min(totalRounds(s) - s.rounds, remaining(s).length));

  // ---------- votes ----------
  // After a discussion: vote on the next option, or go to the accusation once the rounds are used up.
  function afterDiscussion(state, now) {
    if (state.phase !== 'discuss') return false;
    if (roundsLeft(state) <= 0) return startAccusation(state, now);
    state.phase = 'vote'; state.votes = {}; state.deadline = (now || 0) + VOTE_MS;
    return true;
  }
  function closeVote(state) {
    if (state.phase !== 'vote') return null;
    const left = remaining(state), counts = {};
    left.forEach(id => { counts[id] = 0; });
    Object.values(state.votes).forEach(id => { if (id in counts) counts[id]++; });
    const top = Math.max(...Object.values(counts));
    const leaders = left.filter(id => counts[id] === top);
    const winner = leaders[Math.floor(rand(state) * leaders.length)];
    state.tally = { counts, winner, top };
    state.tieBreak = leaders.length > 1;
    state.phase = 'result';
    return winner;
  }
  function openWinner(state, now) {
    if (state.phase !== 'result' || !state.tally) return false;
    return openOption(state, state.tally.winner, now);
  }

  function startAccusation(state, now) {
    if (state.phase !== 'discuss' && state.phase !== 'vote') return false;
    state.phase = 'accuse'; state.accusations = {}; state.deadline = (now || 0) + ACCUSE_MS;
    return true;
  }
  function closeAccusation(state) {
    if (state.phase !== 'accuse') return false;
    state.phase = 'verdict'; state.revealed = false;
    return true;
  }
  // The TV shows everyone's accusation first, then reveals the killer; phones only learn right/wrong then.
  function revealKiller(state) { if (state.phase !== 'verdict') return false; state.revealed = true; return true; }
  function verdict(state) {
    const counts = {}; STORY.suspects.forEach(s => { counts[s.id] = 0; });
    Object.values(state.accusations).forEach(id => { if (id in counts) counts[id]++; });
    return {
      killer: STORY.killer, counts,
      players: state.players.map(p => ({ id: p.id, name: p.name, accused: state.accusations[p.id] || null, right: state.accusations[p.id] === STORY.killer }))
    };
  }

  // ---------- phone actions ----------
  // A phone sends { type, player, id(phone id), ... }. Returns a cleaned action, or null if not allowed now.
  function legalAction(state, act) {
    if (!act) return null;
    const p = state.players[act.player];
    if (!p || !p.phone || p.phone !== act.id) return null;
    if (act.type === 'ready') {
      if (state.phase !== 'discuss' && state.phase !== 'prologue') return null;
      return { type: 'ready', player: p.id, on: act.on !== false };
    }
    if (act.type === 'vote') {
      if (state.phase !== 'vote' || !remaining(state).includes(act.opt)) return null;
      return { type: 'vote', player: p.id, opt: act.opt };
    }
    if (act.type === 'accuse') {
      if (state.phase !== 'accuse' || !STORY.suspects.some(s => s.id === act.suspect)) return null;
      return { type: 'accuse', player: p.id, suspect: act.suspect };
    }
    return null;
  }
  // Votes can be changed until the vote closes.
  function apply(state, a) {
    if (a.type === 'ready') { if (a.on) state.ready[a.player] = true; else delete state.ready[a.player]; return; }
    if (a.type === 'vote') { state.votes[a.player] = a.opt; return; }
    if (a.type === 'accuse') { state.accusations[a.player] = a.suspect; return; }
    throw new Error('unknown action ' + a.type);
  }
  const everyone = (state, map) => state.players.length > 0 && state.players.every(p => map[p.id] !== undefined);

  // ---------- what each screen may see ----------
  // The broadcast copy: no hands, no rng, and individual votes/accusations hidden until they're revealed.
  function publicState(state) {
    const s = {
      phase: state.phase, length: state.length, total: totalRounds(state), rounds: state.rounds, roundsLeft: roundsLeft(state),
      players: state.players.map(p => ({ id: p.id, name: p.name, phone: p.phone, clues: (state.hands[p.id] || []).length })),
      visited: state.visited.slice(), current: state.current, remaining: remaining(state),
      ready: Object.assign({}, state.ready), deadline: state.deadline, discussSince: state.discussSince, startedAt: state.startedAt,
      voted: Object.keys(state.votes).map(Number), accused: Object.keys(state.accusations).map(Number),
      tally: state.phase === 'result' ? state.tally : null, tieBreak: state.tieBreak
    };
    if (state.phase === 'verdict') s.verdict = state.revealed ? verdict(state) : null;
    s.revealed = !!state.revealed;
    return s;
  }
  function handFor(state, playerId) {
    return {
      clues: (state.hands[playerId] || []).slice(),
      vote: state.votes[playerId] || null,
      accused: state.accusations[playerId] || null
    };
  }
  function clueText(ref) { const o = option(ref.opt); return o && o.clues[ref.clue] ? o.clues[ref.clue].text : ''; }

  const api = {
    STORY, MAX_PLAYERS, MIN_PLAYERS, VOTE_MS, ACCUSE_MS, LENGTHS, option,
    createGame, addPlayer, removePlayer, begin, openCrimeScene, openOption, deal, afterDiscussion, closeVote, openWinner,
    startAccusation, closeAccusation, revealKiller, verdict, legalAction, apply, everyone, publicState, handFor, clueText,
    remaining, roundsLeft, totalRounds
  };
  return api;
});
