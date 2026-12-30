// Calendar days deliberately follow the learner's clock, including when offline.
function dayKey(date = new Date()) {
  return Math.floor(Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) / 86400000);
}
function createReview(cards, saved, legacy, day) {
  const byId = new Map(cards.map(c => [c.id, c]));
  const progress = saved?.items || {};
  if (!saved?.migrated) {
    const known = Array.isArray(legacy) ? new Set(legacy.map(Number)) :
      new Set(Object.keys(legacy || {}).filter(k => legacy[k]).map(Number));
    for (const card of cards) {
      if (!progress[card.id] && card.legacy?.some(i => known.has(i))) {
        progress[card.id] = { level: 2, due: day + 3, last: day, imported: true };
      }
    }
  }
  const valid = id => byId.has(id);
  const rounds = saved?.rounds || {};
  for (const [key, round] of Object.entries(rounds)) {
    if (round.day !== day || !round.ids?.length || !round.ids.every(valid) ||
        !round.queue?.every(valid) || (round.answer && !round.queue.length)) delete rounds[key];
  }
  return { version: 1, migrated: true, items: progress, rounds, mode: saved?.mode || 'mixed',
    chapter: saved?.chapter || 0, size: saved?.size || 10, active: saved?.active || '',
    pastChapter: saved?.pastChapter || 0, pastGroup: saved?.pastGroup || '',
    last: saved?.last || {}, day };
}
function mix(items) {
  const a = items.slice();
  for (let i = a.length - 1; i; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}
function dueOn(p, day) { return p?.due != null && p.due <= day; }
function choose(cards, state, source, day) {
  const p = c => state.items[c.id];
  const filter = c => source === 'past' ? !!c.past : source === 'due' ? dueOn(p(c), day) : source === 'errors' ? p(c)?.wrong :
    source === 'saved' ? p(c)?.star : source === 'unseen' ? p(c)?.due == null : true;
  const list = cards.filter(filter);
  // Fewer successful recalls, neglected items and older mistakes win ties. Rotate chapters.
  // Past-exam questions are high priority: never ahead of overdue mistakes, but ahead of
  // ordinary unseen questions when they themselves are unpractised or still weak.
  function priority(c) {
    if (p(c)?.wrong && dueOn(p(c), day)) return 0;
    if (dueOn(p(c), day)) return 1;
    if (c.past && (p(c)?.due == null || (p(c)?.level || 0) < 2)) return 1.6;
    if (p(c)?.due == null) return 2;
    return 3;
  }
  const weight = c => c.past ? c.past.weight || 0 : 0;
  const order = mix(list).sort((a,b) => priority(a) - priority(b) || weight(b) - weight(a) || (p(a)?.due || 0) - (p(b)?.due || 0)
    || (p(a)?.level || 0) - (p(b)?.level || 0) || (a.rank ?? 100) - (b.rank ?? 100));
  const result = [];
  while (order.length && result.length < state.size) {
    const last = result[result.length - 1];
    const pool = order.filter(c => priority(c) === priority(order[0]));
    const wantChoice = result.length % 2 === 0;
    const different = c => c.ch !== last?.ch;
    const match = c => !!c.choices === wantChoice;
    const chosen = pool.find(c => different(c) && match(c)) || pool.find(match) || pool.find(different) || pool[0];
    result.push(chosen);
    order.splice(order.indexOf(chosen), 1);
  }
  return result.map(c => c.id);
}
function newRound(ids, day) {
  return { ids, queue: ids.slice(), day, attempts: {}, misses: [], first: {}, answer: null,
    skipped: 0, draft: '', hinted: {}, order: mix([0, 1, 2]) };
}
function assess(state, round, quality, day, selection = null) {
  const id = round.queue[0];
  if (!id || round.answer) return;
  const item = state.items[id] ||= {};
  const missed = quality === 'again';
  const intervals = [1, 1, 3, 7, 14, 30, 60];
  let level = item.level || 0;
  const repeated = !!round.attempts[id];
  if (missed) {
    level = 0;
    item.wrong = true;
    item.lapses = (item.lapses || 0) + 1;
    if (!round.misses.includes(id)) round.misses.push(id);
  } else if (quality === 'hard' || repeated || (item.wrong && item.last === day)) {
    level = 1;
  } else if (item.last !== day || level === 0) {
    level = Math.min(level + 1, intervals.length - 1);
  }
  // A same-session retry is not evidence that the learner still knows it tomorrow.
  if (!missed && item.last !== day && quality === 'good') item.wrong = false;
  item.level = level;
  item.last = day;
  item.due = day + intervals[level];
  item.seen = (item.seen || 0) + 1;
  round.attempts[id] = (round.attempts[id] || 0) + 1;
  round.first[id] ??= quality;
  round.answer = { quality, selection, delay: intervals[level] };
}
function advance(round) {
  if (!round.answer) return;
  const id = round.queue.shift();
  if (round.answer.quality === 'again' && round.attempts[id] < 3 && round.ids.length > 1) {
    round.queue.splice(Math.min(2, round.queue.length), 0, id);
  }
  round.skipped = 0;
  round.answer = null;
  round.order = mix([0, 1, 2]);
  round.draft = '';
  round.revealed = false;
}
