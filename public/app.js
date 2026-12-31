/* Family tree app. Plain JavaScript plus D3 (vendor/d3.min.js). Data comes from data.js (window.FAMILY). */
(function () {
'use strict';

/* ---------- Helpers ---------- */
const F = Object.assign({ people: [], sources: [], places: [], artifacts: [], stories: [], summary: {}, meta: {}, config: {} }, window.FAMILY);
/* Everything about this particular family comes from family.config.json, which the build copies into data.js. */
const C = Object.assign({ title: 'Family tree', owner: '', centre_called: '', guide: '', share_form: 'netlify', demo: false, tiles: '', tiles_credit: '', tiles_credit_url: '', max_zoom: 16, family_starts: [] }, F.config);
const OWNER = C.owner || 'The person who keeps this tree';
const $ = (s, r = document) => r.querySelector(s);
const isPhone = () => window.innerWidth <= 760;
const calm = window.matchMedia('(prefers-reduced-motion: reduce)');
const ms = n => (calm.matches ? 0 : n);
const index = list => new Map(list.map(x => [x.id, x]));
const P = index(F.people), S = index(F.sources), L = index(F.places), A = index(F.artifacts);

function h(tag, attrs, ...kids) {           // build an element; text is always inserted as text
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'html') el.innerHTML = v;
    else el.setAttribute(k, v === true ? '' : v);
  }
  el.append(...kids.flat(9).filter(x => x != null && x !== false && x !== ''));
  return el;
}
const icon = d => `<svg class="svgi" viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`;
const I = {
  search: icon('<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/>'),
  close: icon('<path d="m6 6 12 12M18 6 6 18"/>'),
  back: icon('<path d="m14.5 5-7 7 7 7"/>'), next: icon('<path d="m9.5 5 7 7-7 7"/>'),
  plus: icon('<path d="M12 5v14M5 12h14"/>'), minus: icon('<path d="M5 12h14"/>'),
  fit: icon('<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>'),
  tree: icon('<path d="M3 17a9 9 0 0 1 18 0M7.5 17a4.500 4.500 0 0 1 9 0M12 8v4.500M5.700 10.700l3.100 3.100M18.300 10.700l-3.100 3.100"/>'),
  highlights: icon('<path d="m12 3.500 2.600 5.400 5.900.8-4.300 4.100 1 5.900-5.200-2.800-5.200 2.800 1-5.900-4.300-4.100 5.900-.8z"/>'),
  family: icon('<rect x="3" y="9" width="6" height="6" rx="1.5"/><rect x="15" y="3.500" width="6" height="6" rx="1.5"/><rect x="15" y="14.500" width="6" height="6" rx="1.5"/><path d="M9 12h3M15 6.500h-3v11h3"/>'),
  artifacts: icon('<path d="M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6"/>'),
  timeline: icon('<path d="M6 3v18M10 6h9M10 12h7M10 18h9"/><circle cx="6" cy="6" r="1.500"/><circle cx="6" cy="12" r="1.500"/><circle cx="6" cy="18" r="1.500"/>'),
  places: icon('<path d="M12 21s7-6.200 7-11.500a7 7 0 0 0-14 0C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/>'),
  summary: icon('<path d="M12 6c-2-1.500-5-2-8-2v14c3 0 6 .5 8 2 2-1.500 5-2 8-2V4c-3 0-6 .5-8 2zM12 6v14"/>')
};
const iconBtn = (name, label, fn, cls = '') => h('button', { type: 'button', class: 'iconbtn ' + cls, 'aria-label': label, title: label, html: I[name], onclick: fn });
function seg(label, opts, cur, fn) {
  const el = h('div', { class: 'seg', role: 'group', 'aria-label': label }, opts.map(([v, t]) =>
    h('button', { type: 'button', 'aria-pressed': String(v === cur), onclick: e => {
      for (const b of el.children) b.setAttribute('aria-pressed', String(b === e.currentTarget));
      fn(v);
    } }, t)));
  return el;
}
const link = (url, text) => /^https?:\/\//.test(url || '') ? h('a', { href: url, target: '_blank', rel: 'noopener' }, text) : text;
const store = {
  get(k) { try { return localStorage.getItem('family.' + k); } catch (e) { return null; } },
  set(k, v) { try { localStorage.setItem('family.' + k, v); } catch (e) { /* convenience only */ } }
};

/* Copy to the clipboard. Where that is not allowed, the words are selected in a box so they can be copied by hand. */
async function copyText(text, box, done) {
  try { await navigator.clipboard.writeText(text); box.hidden = box.dataset.keep !== '1'; done(true); }
  catch (e) { box.value = text; box.hidden = false; box.focus(); box.select(); done(false); }
}

/* ---------- Dates and names ---------- */
const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'June', 'July', 'Aug', 'Sept', 'Oct', 'Nov', 'Dec'];
/* Dates come as 1802-12-11, 1802-12, 1802, "abt 1738", "aft 1969", "bef 1608-05", "bapt 1613-11-10", "abt 1844 to 1850" or plain words. */
const QUAL = [[/^(abt|about|c|ca|circa|est)\b\.?\s*/i, 'about '], [/^(bef|before|by)\b\.?\s*/i, 'before '], [/^(aft|after)\b\.?\s*/i, 'after '], [/^(bapt|bap|baptized|baptised|chr)\b\.?\s*/i, 'baptized '], [/^(bet|btw|between)\b\.?\s*/i, 'between ']];
const isoText = d => d.replace(/\b(\d{4})-(\d\d)(?:-(\d\d))?(?![\d-])/g, (all, y, m, day) => (+m < 1 || +m > 12 ? (day ? y : all) : [+day || '', MON[+m - 1], y].filter(Boolean).join(' ')));
function splitDate(d) {                    // [qualifier word, the rest]
  d = String(d || '').trim();
  for (const [re, word] of QUAL) if (re.test(d)) return [word, d.replace(re, '')];
  return ['', d];
}
function fmt(d) { const [q, rest] = splitDate(d); return q + isoText(rest); }
const yearOf = d => { const m = String(d || '').match(/\b1\d{3}\b|\b20\d{2}\b/); return m ? +m[0] : null; };
function sortKey(d) {
  const m = String(d || '').match(/(\d{4})(?:-(\d\d))?(?:-(\d\d))?/); if (!m) return 1e9;
  return +m[1] * 1e4 + (+m[2] || 0) * 100 + (+m[3] || 0) + (splitDate(d)[0] === 'after ' ? .5 : 0);
}
function years(p) {
  if (p.living) return 'Living';
  const y = d => { const n = yearOf(d); if (!n) return ''; const [q, rest] = splitDate(d); return q === 'after ' || q === 'before ' ? q + n : q || !/^\d/.test(rest) || rest.includes('?') ? 'about ' + n : '' + n; };
  const b = y(p.born.date), d = y(p.died.date);
  return b && d ? `${b} to ${d}` : b ? `born ${b}` : d ? `died ${d}` : '';
}
const shortYears = p => years(p).replace(' to ', '\u2013').replace(/about /g, 'c. ').replace(/after /g, 'aft. ').replace(/before /g, 'bef. ').replace('born ', 'b. ').replace('died ', 'd. ');
const when = (d, place) => [fmt(d), place].filter(Boolean).join(', ');
/* "born 3 Apr 1747", but "baptized 10 Nov 1613" rather than "born baptized 10 Nov 1613" */
const happened = (verb, d) => { const t = fmt(d); return !t ? verb : t.startsWith('baptized') && verb === 'born' ? t : verb + ' ' + t; };
const UNSPACED = /[\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff\uac00-\ud7af]/;     // scripts that write a name without a space
const surname = p => { if (p.family_name) return p.family_name; const w = p.name.replace(/\s*\(.*\)/, '').replace(/,?\s+(Sr|Jr|I+)\.?$/, '').split(/\s+/); return w[w.length - 1]; };

/* A line is named after the family the grandparent was born into: her father's surname, or a birth name in brackets. */
function lineName(id, all) {
  const born = i => { const p = P.get(i); if (p.family_name) return p.family_name; const m = p.name.match(/\((?:n[eé]e\s+|born\s+)?([^)]+)\)/i); return p.father && p.sex === 'F' ? surname(P.get(p.father)) : m && p.sex === 'F' ? m[1].split(/\s+/).pop() : surname(p); };
  const s = born(id);
  return all.filter(i => born(i) === s).length > 1 ? (P.get(id).family_name ? firstName(P.get(id)) : P.get(id).name.split(/\s+/)[0]) + ' ' + s : s;
}

/* ---------- Family links ---------- */
const kidsOf = new Map(), spousesOf = new Map();
const push = (m, k, v) => { if (!m.has(k)) m.set(k, []); m.get(k).push(v); };
/* The two slots can hold any two parents. Others, such as a birth mother beside two adoptive parents, are in other_parents. */
const SIDES = ['father', 'mother'], FITS = { father: 'M', mother: 'F' };
const otherParents = p => (p.other_parents || []).filter(o => P.has(o.id));
const allParents = p => [p.father, p.mother, ...otherParents(p).map(o => o.id)].filter(x => P.has(x));
const kindOf = (p, id) => (SIDES.some(s => p[s] === id) ? (p.parent_kinds || {})[SIDES.find(s => p[s] === id)] : (otherParents(p).find(o => o.id === id) || {}).kind) || 'birth';
const ofKind = (kind, word) => ({ step: 'step' + word, 'on paper': word + ' on paper', unknown: word + ', kind not known' }[kind] || kind + ' ' + word);
/* "father" and "mother" are only said when the person in the slot is one. For an empty slot, the other one decides. */
function slotWord(p, side) {
  const id = p[side], other = P.get(p[side === 'father' ? 'mother' : 'father']);
  if (P.has(id)) return P.get(id).sex === FITS[side] ? side : 'parent';
  return !other || other.sex === FITS[side === 'father' ? 'mother' : 'father'] ? side : 'parent';
}
const cap = s => s[0].toUpperCase() + s.slice(1);
for (const p of F.people) for (const s of allParents(p)) push(kidsOf, s, p.id);
function addSpouse(a, b, date, place) {
  const list = spousesOf.get(a) || spousesOf.set(a, []).get(a);
  const had = list.find(x => x.id === b);
  if (!had) list.push({ id: b, date: date || '', place: place || '' });
  else { had.date = had.date || date || ''; had.place = had.place || place || ''; }
}
for (const p of F.people) for (const s of p.spouses) if (P.has(s.id)) { addSpouse(p.id, s.id, s.date, s.place); addSpouse(s.id, p.id, s.date, s.place); }
/* Parents of a child are shown as a couple, except living parents: a marriage is never assumed for them. */
for (const p of F.people) if (p.father && p.mother && (kindOf(p, p.father) === kindOf(p, p.mother) || [kindOf(p, p.father), kindOf(p, p.mother)].includes('step')) && P.has(p.father) && P.has(p.mother) && !P.get(p.father).living && !P.get(p.mother).living) { addSpouse(p.father, p.mother); addSpouse(p.mother, p.father); }

/* Brothers and sisters: everyone who shares a father or a mother. "how" says so when only one parent is shared. */
const byBirth = ids => ids.slice().sort((a, b) => sortKey(P.get(a).born.date) - sortKey(P.get(b).born.date));
function siblings(id) {
  const p = P.get(id), ids = new Set(allParents(p).flatMap(i => kidsOf.get(i) || []));
  ids.delete(id);
  return byBirth([...ids]).map(i => {
    const q = P.get(i), both = SIDES.filter(s => p[s] && [q.father, q.mother].includes(p[s]));
    let how = '';
    if (both.length === 1) {
      const side = both[0], other = side === 'father' ? 'mother' : 'father', x = p[other], y = [q.father, q.mother].find(k => k && k !== p[side]);
      const birth = [p, q].every(c => kindOf(c, p[side]) === 'birth');
      if (x && y && birth) how = `half-${sexed(q, 'brother', 'sister', 'sibling')}, same ${slotWord(p, side)}`;
      else if (x && y) how = `same ${slotWord(p, side)}`;
      else if (x || y) how = `same ${slotWord(p, side)}, ${slotWord(x ? q : p, other)} not recorded`;   // half or full: the records do not say
    } else if (!both.length) {
      const s = allParents(p).find(k => allParents(q).includes(k)), k = kindOf(p, s);
      how = `same ${k === kindOf(q, s) ? ofKind(k, parentWord(s)) : parentWord(s)}`;
    }
    return { id: i, how };
  });
}
const anyLiving = (a, b) => P.get(a).living || P.get(b).living;   // no dates or places for a marriage of someone living
/* Living relatives are left out of the data, apart from a few shown by name, so a short list may not be the whole family. */
const recent = id => P.get(id).living || yearOf(P.get(id).born.date) >= new Date().getFullYear() - 110;
const livingNote = ids => (!ids.some(recent) ? '' : ids.some(i => P.get(i).living) ? 'Other living relatives are not shown.' : 'Living relatives are not shown.');

function upDist(id) {                     // every ancestor of id, with the distance and the next step back down
  const d = new Map([[id, { n: 0, via: null }]]);
  let q = [id];
  while (q.length) {
    const nx = [];
    for (const i of q) for (const par of [P.get(i).father, P.get(i).mother])
      if (par && !d.has(par)) { d.set(par, { n: d.get(i).n + 1, via: i }); nx.push(par); }
    q = nx;
  }
  return d;
}
/* ---------- The centre person: whose tree this is ---------- */
/* ?me=<person id> in the address wins over the remembered choice. Anything unknown quietly means the data's own root. */
const HOME = P.has(F.root) ? F.root : (F.people[0] || {}).id;
const asked = new URLSearchParams(location.search).get('me');
const wanted = asked !== null ? asked : store.get('me');
let me = P.has(wanted) ? wanted : HOME;
let centreUp = upDist(me);
const onCentre = [];                       // parts of the page to redraw when the centre changes
const called = p => p.nickname || (p.id === HOME && C.centre_called) || firstName(p);
const fullCalled = p => (p.family_name && p.id === HOME && C.centre_called ? (UNSPACED.test(p.name) || p.name.includes(C.centre_called) ? p.name : p.name.replace(firstName(p), C.centre_called)) : p.id === HOME && C.centre_called ? p.name.replace(/^\S+/, C.centre_called) : p.name);
const hasParents = id => [P.get(id).father, P.get(id).mother].some(x => P.has(x));
function syncAddress() {                   // keep ?me= in the address, through every change of view
  const u = new URL(location.href), had = u.searchParams.get('me');
  if (had === me || (had === null && me === HOME)) return;
  u.searchParams.set('me', me);
  try { history.replaceState(history.state, '', u.href); } catch (e) { /* the address stays as it is */ }
}
function setCentre(id) {
  if (!P.has(id)) return;
  closePanel();
  me = id; centreUp = upDist(id); store.set('me', id); syncAddress();
  for (const fn of onCentre) fn();
}
if (P.has(wanted)) { store.set('me', me); syncAddress(); }
const ord = n => n + (n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th');
const sexed = (p, m, f, x) => (p.sex === 'F' ? f : p.sex === 'M' ? m : x);
const parentWord = id => sexed(P.get(id), 'father', 'mother', 'parent');
const greats = n => (n < 1 ? '' : n === 1 ? 'great-' : ord(n) + ' great-');
function bloodRelation(id) {              // what id is to the centre person, or null when they share no ancestor
  const p = P.get(id);
  if (id === me) return null;
  const a = centreUp.get(id);
  if (a) return a.n === 1 ? sexed(p, 'father', 'mother', 'parent') : greats(a.n - 2) + sexed(p, 'grandfather', 'grandmother', 'grandparent');
  let best = null;
  for (const [anc, e] of upDist(id)) { const n = centreUp.get(anc); if (n && (!best || n.n + e.n < best.a + best.b)) best = { a: n.n, b: e.n }; }
  if (!best) return null;
  const { a: up, b: down } = best;
  if (!up) return down === 1 ? sexed(p, 'son', 'daughter', 'child') : greats(down - 2) + sexed(p, 'grandson', 'granddaughter', 'grandchild');
  if (up === 1 && down === 1) {
    const c = P.get(me), slots = q => [q.father, q.mother].filter(Boolean), same = slots(c).filter(k => slots(p).includes(k));
    return (same.length === 1 && slots(c).length === 2 && slots(p).length === 2 && [c, p].every(q => kindOf(q, same[0]) === 'birth') ? 'half-' : '') + sexed(p, 'brother', 'sister', 'sibling');
  }
  if (down === 1) return greats(up - 2) + sexed(p, 'uncle', 'aunt', 'aunt or uncle');
  if (up === 1) return greats(down - 2) + sexed(p, 'nephew', 'niece', 'niece or nephew');
  const rem = Math.abs(up - down);
  return ord(Math.min(up, down) - 1) + ' cousin' + (rem ? `, ${rem === 1 ? 'once' : rem === 2 ? 'twice' : rem + ' times'} removed` : '');
}
function relation(id) {
  if (id === me) return 'The starting point of this tree';
  const whose = called(P.get(me)) + "'s ";
  const b = bloodRelation(id);
  if (b) return whose + b;
  for (const k of centreUp.keys()) if (otherParents(P.get(k)).some(o => o.id === id)) return `${cap(ofKind(kindOf(P.get(k), id), parentWord(id)))} of ${called(P.get(k))}`;
  const married = (spousesOf.get(id) || []).map(s => s.id), word = sexed(P.get(id), 'Husband', 'Wife', 'Spouse');
  if (married.includes(me)) return `${word} of ${called(P.get(me))}`;
  for (const s of married) { const r = bloodRelation(s); if (r) return `${word} of ${whose}${r}`; }
  for (const k of kidsOf.get(id) || []) { const r = bloodRelation(k); if (r) return `Parent of ${whose}${r}`; }
  if (me !== HOME) return '';              // on someone else's tree, say nothing rather than guess
  return P.get(id).status === 'open' ? 'Possible relative, link not proven' : 'Related by marriage or link not recorded';
}
function lineToCentre(id) {
  const out = [];
  for (let i = id; i; i = centreUp.get(i).via) out.push(i);
  return out;
}

/* ---------- Places: match the place text on people to place records ---------- */
const norm = s => String(s || '').toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
const placeKeys = F.places.map(p => ({ p, key: norm(p.name), town: norm(p.name.split(',')[0]) })).sort((a, b) => b.key.length - a.key.length);
const placeCache = new Map();
function placeFor(text) {
  if (!text) return null;
  if (!placeCache.has(text)) {
    const n = ' ' + norm(text) + ' ';
    const hit = placeKeys.find(k => n.includes(' ' + k.key + ' ')) || (text.includes(',') ? placeKeys.find(k => (' ' + k.key + ' ').startsWith(n)) : placeKeys.find(k => n === ' ' + k.town + ' '));
    placeCache.set(text, hit ? hit.p : null);
  }
  return placeCache.get(text);
}
const eventsAt = new Map(F.places.map(p => [p.id, []]));
const placesOf = new Map(), lifeEvents = [];
function addEvent(pl, ev) {
  if (!pl) return;
  eventsAt.get(pl.id).push(ev);
  for (const id of ev.ids || []) { const l = placesOf.get(id) || placesOf.set(id, []).get(id); if (!l.includes(pl.id)) l.push(pl.id); }
}
const weds = new Set();
for (const p of F.people) {
  if (!p.living) for (const [k, verb] of [['born', 'born'], ['died', 'died']]) {
    const f = p[k]; if (!f.date && !f.place) continue;
    const ev = { who: p.name, what: happened(verb, f.date), date: f.date, ids: [p.id] };
    addEvent(placeFor(f.place), ev);
    if (yearOf(f.date)) lifeEvents.push(Object.assign({ place: f.place }, ev));
  }
  for (const s of spousesOf.get(p.id) || []) {
    const key = [p.id, s.id].sort().join('|'), q = P.get(s.id);
    if (weds.has(key) || (!s.date && !s.place) || anyLiving(p.id, s.id)) continue;
    weds.add(key);
    const [a, b] = p.sex === 'F' ? [q, p] : [p, q];
    const ev = { who: `${a.name} and ${b.name}`, what: ['married', fmt(s.date)].filter(Boolean).join(' '), date: s.date, ids: [a.id, b.id] };
    addEvent(placeFor(s.place), ev);
    if (yearOf(s.date)) lifeEvents.push(Object.assign({ place: s.place }, ev));
  }
  if (!p.living) for (const r of p.events || []) {      // {what: "worked as a baker", date, place}
    const date = String(r.date || ''), ev = { who: p.name, what: [r.what || 'lived here', fmt(date)].filter(Boolean).join(', '), date, ids: [p.id] };
    addEvent(placeFor(r.place), ev);
    if (yearOf(date)) lifeEvents.push(Object.assign({ place: r.place || '' }, ev));
  }
}
const artsOf = new Map();
for (const a of F.artifacts) {
  for (const id of a.people || []) push(artsOf, id, a);
  if (a.place && L.has(a.place)) eventsAt.get(a.place).push({ who: a.title, what: ['document', fmt(a.date)].filter(Boolean).join(', '), date: a.date, artifact: a.id });
}
for (const s of F.stories) if (s.place && L.has(s.place)) eventsAt.get(s.place).push({ who: s.title, what: 'story, ' + (fmt(s.date) || s.year), date: s.date || String(s.year), story: s.id });
for (const l of eventsAt.values()) l.sort((a, b) => sortKey(a.date) - sortKey(b.date));
const artifacts = F.artifacts.slice().sort((a, b) => sortKey(a.date) - sortKey(b.date));

/* ---------- Draggable sheet (phone) ---------- */
function sheet(el, handle, snaps, onClose) {   // snaps are fractions of the window height, small to large
  let start = null, at = snaps.length > 2 ? 1 : 0;
  const total = () => window.innerHeight;
  const set = (i, animate) => { at = i; el.style.transition = animate && !calm.matches ? 'height .22s ease' : 'none'; el.style.height = isPhone() ? Math.round(snaps[i] * total()) + 'px' : ''; el.dispatchEvent(new CustomEvent('sheet')); };
  handle.addEventListener('pointerdown', e => { start = { y: e.clientY, h: el.offsetHeight, moved: false }; handle.setPointerCapture(e.pointerId); el.style.transition = 'none'; });
  handle.addEventListener('pointermove', e => {
    if (!start) return;
    const dy = start.y - e.clientY;
    if (Math.abs(dy) > 5) start.moved = true;
    if (start.moved) el.style.height = Math.max(40, Math.min(snaps[snaps.length - 1] * total(), start.h + dy)) + 'px';
  });
  const up = () => {
    if (!start) return;
    if (start.moved) {
      const f = el.offsetHeight / total();
      if (onClose && f < snaps[0] * .6) { start = null; onClose(); return; }
      set(snaps.reduce((b, s, i) => (Math.abs(s - f) < Math.abs(snaps[b] - f) ? i : b), 0), true);
      handle.dataset.dragged = '1';
    }
    start = null;
  };
  handle.addEventListener('pointerup', up); handle.addEventListener('pointercancel', up);
  handle.addEventListener('click', () => { if (handle.dataset.dragged) { delete handle.dataset.dragged; return; } set((at + 1) % snaps.length, true); });
  return { reset: () => set(snaps.length > 2 ? 1 : 0), refresh: () => set(at) };
}

/* ---------- Panel (person, place, list of places) ---------- */
const panel = $('#panel');
let stack = [], lastFocus = null;
const grab = h('button', { type: 'button', class: 'grab', 'aria-label': 'Resize panel' });
const phead = h('div', { class: 'phead' }), pbody = h('div', { class: 'pbody' });
panel.append(grab, phead, pbody);
const psheet = sheet(panel, grab, [.62, .93], () => closePanel());

function openPanel(entry, replace) {
  if (panel.hidden) lastFocus = document.activeElement;
  if (replace) stack = [];
  const top = stack[stack.length - 1];
  if (!top || top.type !== entry.type || top.id !== entry.id) stack.push(entry);
  const fresh = panel.hidden;
  panel.hidden = false;
  if (fresh) psheet.reset();
  renderPanel();
}
function renderPanel() {
  const e = stack[stack.length - 1];
  const [kick, body] = e.type === 'person' ? ['Person', personBody(P.get(e.id))] : e.type === 'place' ? ['Place', placeBody(L.get(e.id))] : ['Places', placesBody(e.ids)];
  phead.replaceChildren(
    stack.length > 1 ? iconBtn('back', 'Back', () => { stack.pop(); renderPanel(); }, 'plain') : h('span', { class: 'kick' }, kick),
    iconBtn('close', 'Close', closePanel, 'plain'));
  pbody.replaceChildren(...body.filter(Boolean));
  pbody.scrollTop = 0;
  const t = $('h2', pbody); if (t) { t.tabIndex = -1; t.focus({ preventScroll: true }); }
  if (e.type === 'person') { tree.select(e.id); family.select(e.id); }
}
function closePanel() {
  if (panel.hidden) return;
  panel.hidden = true; stack = []; tree.select(null); family.select(null);
  if (lastFocus && lastFocus.isConnected && lastFocus.focus) lastFocus.focus({ preventScroll: true });
}
const openPerson = (id, replace) => openPanel({ type: 'person', id }, replace);
const openPlace = (id, replace) => openPanel({ type: 'place', id }, replace);

const STATUS = { confirmed: ['Confirmed', 'From the family, or an obituary, will or vital record.'], compiled: ['Compiled', 'From a printed genealogy, a town history or a compiled family history website.'], told: ['Told by the family', 'The family names this person. No record has been found yet.'], open: ['Uncertain', 'Likely but not proven, or the sources disagree.'] };
/* A link to or from someone living that no checked record states yet. The build works out "told" from data/checks.json. */
const toldLink = (child, parent) => { const p = P.get(child); return (p.told || []).some(x => x === parent || p[x] === parent); };
const isTold = id => P.get(id).status === 'told';
const TOLD = "on the family's word";
const section = (title, ...kids) => h('section', {}, h('h3', {}, title), kids);
const personRow = (id, note) => h('li', {}, h('button', { type: 'button', onclick: () => openPerson(id) }, h('b', {}, P.get(id).name), h('small', {}, note || years(P.get(id)))));
function sourceItem(s) {
  const o = typeof s === 'object' && s ? s : {}, id = typeof s === 'string' ? s : s.id, r = S.get(id) || {}, page = o.page;
  const licence = o.licence || o.license;
  const text = [r.author || o.author, r.title || o.title, r.year && !String(r.title).includes(r.year) ? r.year : '', page && 'page ' + String(page).replace(/^p(age|p?\.)?\s*/i, ''), licence && 'licence ' + String(licence).replace(/\s*\(https?:[^)]*\)/, '')].filter(Boolean).join(', ');
  return h('li', {}, link((typeof s === 'object' && s.url) || r.url, text || id));
}
const firstName = p => (p.family_name && (UNSPACED.test(p.name) ? p.name : p.name.split(/\s+/).filter(w => !p.family_name.split(/\s+/).includes(w))[0])) || p.name.replace(/^((Dr|Capt|Rev|Mrs|Mr|Sir)\.?\s+)+/, '').split(/\s+/)[0];
function personBody(p) {
  const st = STATUS[p.status], kids = byBirth(kidsOf.get(p.id) || []);
  const sibs = siblings(p.id), up = [p.father, p.mother].filter(Boolean), more = otherParents(p), sibNote = up.length > 0 && [p.id, ...sibs.map(s => s.id)].some(recent) && (livingNote(sibs.map(s => s.id)) || 'Living relatives are not shown.');
  const sp = spousesOf.get(p.id) || [], arts = artsOf.get(p.id) || [], pls = placesOf.get(p.id) || [];
  const stories = F.stories.filter(s => (s.people || []).includes(p.id));
  const line = centreUp.has(p.id) && p.id !== me ? lineToCentre(p.id) : null;
  const rel = relation(p.id);
  const born = !p.living && when(p.born.date, p.born.place), died = !p.living && when(p.died.date, p.died.place);
  const yrs = years(p);
  const kindNote = (child, parent, word) => { const k = kindOf(child, parent); return (k !== 'birth' || !SIDES.some(s => child[s] === parent)) && ofKind(k, word); };
  const parentNote = (i, note) => { const parts = [kindNote(p, i, parentWord(i)), toldLink(p.id, i) && TOLD, isTold(i) && 'told by the family', note].filter(Boolean); return parts.length > 0 && [years(P.get(i)), ...parts].filter(Boolean).join(', '); };
  const empty = side => h('li', {}, h('span', { class: 'static' }, cap(slotWord(p, side)) + (p.living ? ' not recorded here' : ' not found yet')));
  return [
    h('div', {}, rel && h('p', { class: 'rel' }, rel), h('h2', {}, p.name),
      h('div', { class: 'headrow' }, yrs && h('span', { class: 'muted' }, yrs), p.living ? null : h('span', { class: 'pill ' + p.status, title: st[1] }, st[0]))),
    p.bio && !p.living && h('p', {}, p.bio),
    ['open', 'told'].includes(p.status) && h('p', { class: 'muted' }, st[1]),
    (p.other_names || []).length > 0 && section('Other names', h('ul', { class: 'rows' }, p.other_names.map(o => h('li', {}, h('span', { class: 'static' }, h('b', {}, o.name), h('small', {}, [o.kind, o.seen].filter(Boolean).join(', '))))))),
    (born || died) && h('dl', { class: 'facts' }, born && [h('dt', {}, 'Born'), h('dd', {}, born)], died && [h('dt', {}, 'Died'), h('dd', {}, died)]),
    h('div', { class: 'chips' },
      p.id !== me && hasParents(p.id) && h('button', { type: 'button', class: 'btn primary seetree', onclick: () => { closePanel(); hideViewer(); go('tree'); setCentre(p.id); } }, `See ${called(p)}'s tree`),
      (up.length > 0 || more.length > 0) && h('button', { type: 'button', class: 'btn', onclick: () => family.open(up.length ? up : [more[0].id], p.id) }, 'View family'),
      kids.length > 0 && h('button', { type: 'button', class: 'btn', onclick: () => family.open([p.id], p.id) }, 'Show descendants')),
    (up.length > 0 || more.length > 0 || !p.living) && section('Parents', h('ul', { class: 'rows' },
      p.father ? personRow(p.father, parentNote(p.father)) : empty('father'),
      p.mother ? personRow(p.mother, parentNote(p.mother)) : empty('mother'),
      more.map(o => personRow(o.id, parentNote(o.id, o.note))),
      allParents(p).some(i => toldLink(p.id, i) && !P.get(i).living) && h('li', {}, h('span', { class: 'static toldnote' }, 'No record of this link has been checked yet, so it is shown as uncertain.')))),
    (sibs.length > 0 || sibNote) && section('Brothers and sisters', sibs.length > 0 && h('ul', { class: 'rows' }, sibs.map(s => personRow(s.id, [years(P.get(s.id)), s.how].filter(Boolean).join(', ')))),
      sibNote && h('p', { class: 'muted quiet' }, sibNote)),
    sp.length > 0 && section(sp.length > 1 ? 'Spouses' : 'Spouse', h('ul', { class: 'rows' }, sp.map(s => {
      const m = anyLiving(p.id, s.id) ? '' : when(s.date, s.place);
      return personRow(s.id, m ? 'married ' + m : years(P.get(s.id)));
    }))),
    kids.length > 0 && section('Children', h('ul', { class: 'rows' }, kids.map(k => { const parts = [kindNote(P.get(k), p.id, 'child'), toldLink(k, p.id) && TOLD].filter(Boolean); return personRow(k, parts.length > 0 && [years(P.get(k)), ...parts].filter(Boolean).join(', ')); }))),
    line && line.length > 2 && h('details', {}, h('summary', {}, `The line down to ${called(P.get(me))} (${line.length - 1} steps)`),
      h('ol', { class: 'linepath' }, line.map((i, n) => h('li', {}, h('button', { type: 'button', onclick: () => openPerson(i) }, h('i', {}, n || ''), P.get(i).name))))),
    arts.length > 0 && section('Artifacts', h('div', { class: 'thumbs' }, arts.map(a => h('button', { type: 'button', onclick: () => openArtifact(a.id) },
      h('img', { src: a.thumb || a.file, alt: '', loading: 'lazy' }), a.title)))),
    stories.length > 0 && section('Stories', h('ul', { class: 'rows' }, stories.map(s => h('li', {}, h('button', { type: 'button', onclick: () => showStory(s.id) }, h('b', {}, s.title), h('small', {}, s.year)))))),
    pls.length > 0 && section('Places', h('div', { class: 'chips' }, pls.map(i => h('button', { type: 'button', class: 'chip', onclick: () => openPlace(i) }, L.get(i).name)))),
    p.sources.length > 0 && !p.living && section('Sources', h('ul', { class: 'srcs' }, p.sources.map(sourceItem))),
    h('button', { type: 'button', class: 'btn know', onclick: () => openShare([p.name, !p.living && yrs].filter(Boolean).join(', ')) }, `Know something about ${firstName(p)}? Add it.`),
    C.guide && !p.living && h('button', { type: 'button', class: 'btn know addown', onclick: () => openAdd(p.id) }, `Descended from ${firstName(p)}? Add your side.`)
  ];
}
const onMap = pl => Number.isFinite(pl.lat) && Number.isFinite(pl.lon);
function range(evs) {
  const ys = evs.map(e => yearOf(e.date)).filter(Boolean), a = Math.min(...ys), b = Math.max(...ys);
  return !ys.length ? '' : a === b ? String(a) : `${a} to ${b}`;
}
function placeBody(pl) {
  const evs = eventsAt.get(pl.id), list = h('ul', { class: 'rows' });
  const draw = q => {
    const hit = evs.filter(e => (e.who + ' ' + e.what).toLowerCase().includes(q));
    list.replaceChildren(...hit.map(e => h('li', {}, h('button', { type: 'button', onclick: () => (e.artifact ? openArtifact(e.artifact) : e.story ? showStory(e.story) : openPerson(e.ids[0])) },
      h('span', {}, h('b', {}, e.who), ', ', e.what)))), ...(hit.length ? [] : [h('li', {}, h('span', { class: 'static' }, 'Nothing matches.'))]));
  };
  draw('');
  return [
    h('div', {}, h('h2', {}, pl.name), h('p', { class: 'muted' }, [range(evs), evs.length + (evs.length === 1 ? ' entry' : ' entries')].filter(Boolean).join(', '))),
    onMap(pl) && view !== 'places' && h('div', {}, h('button', { type: 'button', class: 'btn', onclick: () => { hideViewer(); go('places', true); places.show(pl.id); if (isPhone()) closePanel(); } }, 'Show on map')),
    section('People & events', evs.length > 6 && h('input', { class: 'field', type: 'search', placeholder: 'Filter this list', 'aria-label': 'Filter people and events', oninput: e => draw(e.target.value.trim().toLowerCase()) }), list)
  ];
}
function placesBody(ids) {
  const list = (ids ? ids.map(i => L.get(i)) : F.places.slice().sort((a, b) => a.name.localeCompare(b.name))).filter(p => eventsAt.get(p.id).length);
  return [h('h2', {}, ids ? 'Places close together' : 'All places'),
    h('ul', { class: 'rows' }, list.map(p => h('li', {}, h('button', { type: 'button', onclick: () => openPlace(p.id) }, h('b', {}, p.name), h('small', {}, eventsAt.get(p.id).length)))))];
}

/* ---------- Tooltip ---------- */
const tip = $('#tip'); let tipTimer;
function showTip(x, y, title, sub, hold) {
  clearTimeout(tipTimer);
  tip.replaceChildren(h('b', {}, title), sub ? h('span', {}, sub) : '');
  tip.hidden = false;
  const r = tip.getBoundingClientRect();
  tip.style.left = Math.max(8, Math.min(innerWidth - r.width - 8, x - r.width / 2)) + 'px';
  tip.style.top = (y - r.height - 14 < 8 ? y + 18 : y - r.height - 14) + 'px';
  if (hold) tipTimer = setTimeout(hideTip, hold);
}
function hideTip() { tip.hidden = true; }

/* ---------- Tree: the fan chart ---------- */
const tree = (function () {
  const box = $('#view-tree'), HALF = 100 * Math.PI / 180, R0 = 58, RING = 86;
  let gens = store.get('gens') || (isPhone() ? '5' : '8'), nodes = [], ext = null, sel = null, drawn = false, k = 1;
  const who = h('span', { class: 'whoname' });
  const change = h('button', { type: 'button', class: 'btn change', onclick: () => choosePerson('Choose whose tree to see', () => true, id => { setCentre(id); change.focus(); }) }, 'Change');
  const backHome = () => h('button', { type: 'button', class: 'btn backhome', onclick: () => { setCentre(HOME); change.focus(); } }, `Back to ${called(P.get(HOME))}'s tree`);
  const backSlot = h('span', { class: 'backslot' });
  const linkBox = h('input', { class: 'field linkbox', type: 'text', readonly: true, hidden: true, 'aria-label': 'Link to this tree' });
  const copied = h('span', { class: 'copied', role: 'status' });
  const copyBtn = h('button', { type: 'button', class: 'btn copylink', onclick: () => {
    const u = new URL(location.href); u.searchParams.set('me', me); u.hash = 'tree';
    copyText(u.href, linkBox, ok => { copied.textContent = ok ? 'Link copied' : 'Copy the link from the box'; clearTimeout(copyBtn.t); if (ok) copyBtn.t = setTimeout(() => { copied.textContent = ''; }, 2500); });
  } }, 'Copy link to this tree');
  if (location.protocol === 'file:') copyBtn.hidden = true;   // opened as a file on someone's computer: the address would help nobody else. 'Change' still lets each relative put themselves at the centre
  const whose = h('div', { class: 'whose' }, h('div', { class: 'whoseline' }, who, change),
    h('div', { class: 'whoseacts' }, backSlot, copyBtn, C.guide && h('button', { type: 'button', class: 'textbtn addlink', onclick: () => openAdd() }, 'Add your side'), copied, linkBox));
  const none = h('div', { class: 'noanc', hidden: true });
  const svg = d3.create('svg').attr('role', 'group').attr('aria-label', 'Fan chart of ancestors');
  const g = svg.append('g'), gw = g.append('g'), gd = g.append('g'), gl = g.append('g'), gs = g.append('g');
  let sibsOn = store.get('sibs') !== 'off';
  const legend = h('div', { class: 'legend' });
  const sibBtn = iconBtn('family', 'Mark who has brothers and sisters', () => { sibsOn = !sibsOn; store.set('sibs', sibsOn ? 'on' : 'off'); drawSibs(); }, 'toggle');
  const zoomer = h('div', { class: 'zoomer' }, sibBtn,
    iconBtn('plus', 'Zoom in', () => svg.transition().duration(ms(220)).call(zoom.scaleBy, 1.5)),
    iconBtn('minus', 'Zoom out', () => svg.transition().duration(ms(220)).call(zoom.scaleBy, 1 / 1.5)),
    iconBtn('fit', 'Fit the whole tree', () => fit(true)));
  const fan = h('div', { class: 'fan' }, svg.node(), legend, zoomer, none);
  const genSeg = seg('Generations shown', [['5', '5'], ['8', '8'], ['12', '12'], ['99', 'All']], gens, v => { gens = v; store.set('gens', v); draw(); fit(); });
  box.append(h('div', { class: 'treebar' }, whose, genSeg), fan);
  const zoom = d3.zoom().scaleExtent([.05, 8]).on('zoom', e => {
    g.attr('transform', e.transform); hideTip();
    if (e.transform.k !== k) { k = e.transform.k; labelsByZoom(); }
  });
  svg.call(zoom).on('dblclick.zoom', null);
  const labelsByZoom = () => { gl.selectAll('.lab').attr('display', d => (d.fs * k < 5.2 ? 'none' : null)); marksByZoom(); };
  const marksByZoom = () => { const off = 10 * k < 5.2, key = $('.sk', legend); gs.attr('display', off ? 'none' : null); sibBtn.hidden = off; if (key) key.hidden = off; };
  /* A small +2 in the corner of a wedge: this person has two brothers and sisters, listed in the panel. */
  function drawSibs() {
    sibBtn.setAttribute('aria-pressed', String(sibsOn));
    const list = !sibsOn ? [] : nodes.filter(n => n.id && n.gen && (n.a1 - n.a0) * n.r1 > 58).map(n => ({ n, c: siblings(n.id).length })).filter(x => x.c);
    gs.selectAll('g').data(list, d => d.n.path).join(en => { const b = en.append('g').attr('class', 'sib'); b.append('circle').attr('r', 9); b.append('text').attr('font-size', 10); return b; })
      .attr('transform', ({ n }) => { const a = n.a1 - 13 / n.r1, q = n.r1 - 13; return `translate(${q * Math.sin(a)},${-q * Math.cos(a)})`; })
      .select('text').text(d => '+' + d.c);
    const old = $('.sk', legend); if (old) old.remove();
    if (list.length) legend.append(h('span', { class: 'sk' }, h('i', { class: 'b' }, '+'), 'Brothers, sisters'));
    marksByZoom();
  }

  /* Build the slots. Unknown parents become "gap" slots, so missing people show as empty wedges. */
  function build(id, gen, path, line, childName, max, unsure, word) {
    const n = { id, gen, path, line, childName, unsure, word, kids: [] };
    if (gen < max && (id || gen < 2)) {
      const p = P.get(id) || {}, name = id ? p.name : null;
      ['father', 'mother'].forEach((side, i) => n.kids.push(build(p[side] || null, gen + 1, path + 'fm'[i],
        gen === 0 ? (i ? 3 : 1) : gen === 1 ? line + i : line, name, max, !!id && !!p[side] && toldLink(id, p[side]) && !P.get(p[side]).living, cap(slotWord(p, side)))));
    }
    n.w = Math.max(id ? 1 : .4, n.kids.reduce((s, c) => s + c.w, 0));
    return n;
  }
  /* Angles: father left, mother right. A side gets room by how many ancestors are known on it, so long lines stay readable. */
  function place(n, a0, a1, out) {
    n.a0 = a0; n.a1 = a1; n.r0 = n.gen ? R0 + (n.gen - 1) * RING : 0; n.r1 = R0 + n.gen * RING;
    out.push(n);
    if (n.kids.length) {
      const [f, m] = n.kids, floor = n.gen === 0 ? .3 : n.gen === 1 ? .24 : .1;
      const share = Math.max(floor, Math.min(1 - floor, f.w / (f.w + m.w))), mid = a0 + (a1 - a0) * share;
      place(f, a0, mid, out); place(m, mid, a1, out);
    }
    return out;
  }

  const ctx = document.createElement('canvas').getContext('2d');
  const wCache = new Map();
  const textW = s => { if (!wCache.has(s)) { ctx.font = `500 100px ${getComputedStyle(document.body).fontFamily}`; wCache.set(s, ctx.measureText(s).width / 100); } return wCache.get(s); };
  function wrap(words, n) {                 // split words in n lines with the shortest longest line
    if (n === 1) return [words.join(' ')];
    let best = null;
    for (let i = 1; i <= words.length - n + 1; i++) {
      const c = [words.slice(0, i).join(' '), ...wrap(words.slice(i), n - 1)], w = Math.max(...c.map(textW));
      if (!best || w < best.w) best = { c, w };
    }
    return best.c;
  }
  function fitText(name, yrs, room, max, min) {  // room(height) gives the width available for that height
    const words = name.split(/\s+/);
    for (let fs = max; fs >= min; fs--) for (let n = 1; n <= Math.min(4, words.length); n++) {
      const lines = wrap(words, n), w = Math.max(...lines.map(textW)) * fs;
      const H = n * fs * 1.14;
      if (yrs && fs >= 9 && Math.max(w, textW(yrs) * fs * .86) <= room(H + fs * 1.1)) return { fs, lines, yrs };
      if ((!yrs || fs <= max - 4) && w <= room(H)) return { fs, lines };
    }
    return null;
  }
  function label(n) {
    const p = P.get(n.id), yrs = shortYears(p), name = p.name.replace(/\s*\(.*?\)/g, '') || p.name;
    if (!n.gen) { const f = fitText(name, yrs === 'Living' ? '' : yrs, H => 2 * Math.sqrt(Math.max(0, 52 * 52 - H * H / 4)), 18, 9); return f && Object.assign(f, { x: 0, y: 0, rot: 0 }); }
    const a = n.a1 - n.a0, mid = (n.a0 + n.a1) / 2, rm = (n.r0 + n.r1) / 2, big = n.gen < 5 ? 18 : 15;
    const y = yrs === 'Living' ? '' : yrs;
    const tan = fitText(name, y, H => {
      const lo = rm - H / 2, hi = rm + H / 2;
      if (lo < n.r0 + 3 || hi > n.r1 - 3) return 0;
      const arc = 2 * Math.sqrt(Math.max(0, (n.r1 - 3) ** 2 - hi * hi));
      return Math.min(arc, a < Math.PI * .95 ? 2 * lo * Math.tan(a / 2) - 8 : 1e9);
    }, big, 8);
    const rad = fitText(name, y, H => (H > 2 * (n.r0 + 4) * Math.tan(Math.min(a, 2) / 2) - 3 ? 0 : RING - 9), big, 6);
    const isR = !tan || (rad && rad.fs > tan.fs + 1), f = isR ? rad : tan;
    if (!f) return null;
    const deg = mid * 180 / Math.PI;
    return Object.assign(f, { x: rm * Math.sin(mid), y: -rm * Math.cos(mid), rot: isR ? (deg > 0 ? deg - 90 : deg + 90) : (Math.abs(deg) > 95 ? deg + 180 : deg) });
  }

  function header() {                      // whose tree this is, and what to show when there is no chart
    const p = P.get(me), empty = !hasParents(me);
    who.replaceChildren('Tree of ', h('b', {}, fullCalled(p)));
    backSlot.replaceChildren(...(me !== HOME && !empty ? [backHome()] : []));
    linkBox.hidden = true; copied.textContent = '';
    none.replaceChildren(...(empty ? [h('p', {}, me === HOME ? `This tree is just beginning. ${fullCalled(p)} is at the centre, and parents, grandparents and everyone before them will appear here as they are added.` : `No parents are recorded for ${fullCalled(p)} yet, so there is no chart to show.`), ...(me !== HOME ? [backHome()] : [])] : []));
    none.hidden = !empty;
    for (const el of [svg.node(), legend, zoomer, genSeg]) el.toggleAttribute('hidden', empty);
  }
  function draw() {
    if (!me) return;
    nodes = place(build(me, 0, 'r', 0, null, +gens - 1), -HALF, HALF, []);
    const xs = [-R0, R0], ys = [-R0, R0];  // the space the wedges really take up
    for (const n of nodes) if (n.gen) for (const a of [n.a0, n.a1, ...[-Math.PI / 2, 0, Math.PI / 2].filter(q => q > n.a0 && q < n.a1)]) { xs.push(n.r1 * Math.sin(a)); ys.push(-n.r1 * Math.cos(a)); }
    ext = [d3.extent(xs), d3.extent(ys)];
    const arc = d3.arc().innerRadius(d => d.r0).outerRadius(d => (d.gen ? d.r1 : R0 - 3)).startAngle(d => (d.gen ? d.a0 : 0)).endAngle(d => (d.gen ? d.a1 : 2 * Math.PI));
    const sibText = id => { const n = siblings(id).length; return n > 1 ? n + ' brothers and sisters' : n ? '1 brother or sister' : ''; };
    const info = d => (d.id ? [P.get(d.id).name, [years(P.get(d.id)), sibText(d.id), isTold(d.id) && 'told by the family', d.unsure && 'link ' + TOLD].filter(Boolean).join(', ')] : [d.childName ? `${d.word} of ${d.childName}` : 'Unknown', 'not found yet']);
    gw.selectAll('path').data(nodes, d => d.path).join('path')
      .attr('d', arc).attr('class', d => 'w ' + (!d.gen ? 'rootc' : d.id ? 'l' + (d.gen > 1 ? d.line : 0) : 'gap'))
      .attr('fill-opacity', d => (d.id && d.gen > 1 ? (d.gen % 2 ? .82 : 1) : null))
      .attr('role', d => (d.id ? 'button' : null)).attr('aria-label', d => (d.id ? info(d).filter(Boolean).join(', ') : null))
      .attr('tabindex', d => (d.gen ? (d.id ? -1 : null) : 0))
      .on('pointermove', (e, d) => { if (e.pointerType === 'mouse' && !e.buttons) showTip(e.clientX, e.clientY, ...info(d)); })
      .on('pointerleave', e => { if (e.pointerType === 'mouse') hideTip(); })
      .on('click', (e, d) => { if (e.pointerType === 'mouse' && d.id) hideTip(); else showTip(e.clientX, e.clientY, ...info(d), 1600); if (d.id) openPerson(d.id, true); })
      .on('keydown', keys);
    gd.selectAll('path').data(nodes.filter(d => d.id && d.gen && (['open', 'told'].includes(P.get(d.id).status) || d.unsure)), d => d.path).join('path').attr('class', 'dash')
      .attr('d', d3.arc().innerRadius(d => d.r0 + 3).outerRadius(d => d.r1 - 3).startAngle(d => d.a0).endAngle(d => d.a1));
    const labs = nodes.filter(n => n.id).map(n => Object.assign({ n }, label(n) || { fs: 0 })).filter(l => l.fs);
    gl.selectAll('text').data(labs, d => d.n.path).join('text').attr('class', d => 'lab' + (d.n.gen ? '' : ' rootl')).attr('font-size', d => d.fs)
      .attr('transform', d => `translate(${d.x},${d.y}) rotate(${d.rot})`)
      .each(function (d) {
        const rows = d.lines.length * 1.14 + (d.yrs ? 1.05 : 0), t = d3.select(this).text(null);
        d.lines.forEach((s, i) => t.append('tspan').attr('x', 0).attr('y', ((i + .5) * 1.14 - rows / 2) * d.fs).text(s));
        if (d.yrs) t.append('tspan').attr('class', 'y').attr('x', 0).attr('y', (rows / 2 - .5) * d.fs).attr('font-size', d.fs * .86).text(d.yrs);
      });
    const gp = nodes.filter(n => n.gen === 2);
    const marked = nodes.filter(n => n.id && n.gen), told = marked.some(n => isTold(n.id)), dashed = !told ? 'Uncertain' : marked.some(n => P.get(n.id).status === 'open' || n.unsure) ? 'Uncertain, or told by the family' : 'Told by the family';
    legend.replaceChildren(...gp.filter(n => n.id).map(n => h('span', {}, h('i', { class: 'l' + n.line }), lineName(n.id, gp.map(x => x.id).filter(Boolean)) + ' line')),
      h('span', {}, h('i', { class: 'g' }), 'Not found yet'), ...(gd.node().childNodes.length ? [h('span', {}, h('i', { class: 'o' }), dashed)] : []));
    drawSibs(); labelsByZoom(); mark(); drawn = true;
  }
  function keys(e, d) {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); if (d.id) openPerson(d.id, true); return; }
    const row = nodes.filter(n => n.id && n.gen === d.gen), i = row.indexOf(d);
    const to = { ArrowUp: d.kids.find(c => c.id), ArrowDown: nodes.find(n => n.kids.includes(d)), ArrowLeft: row[i - 1], ArrowRight: row[i + 1] }[e.key];
    if (e.key.startsWith('Arrow')) e.preventDefault();
    if (!to) return;
    const el = gw.selectAll('path').filter(n => n === to).node();
    gw.selectAll('path[tabindex="0"]').attr('tabindex', -1); el.setAttribute('tabindex', 0); el.focus();
    reveal(to); const r = el.getBoundingClientRect(); showTip(r.x + r.width / 2, r.y + r.height / 2, P.get(to.id).name, years(P.get(to.id)), 2500);
  }
  function fit(animate) {
    const W = fan.clientWidth, H = fan.clientHeight;
    if (!W || !H || !drawn || !hasParents(me)) return;
    const [[x0, x1], [y0, y1]] = ext, pad = 14, low = isPhone() ? 96 : 0;   // low: room for the legend on a phone
    const side = isPhone() ? 0 : 62;                    // room for the buttons on a wide screen
    const s = Math.min((W - 2 * pad - side) / (x1 - x0), (H - 2 * pad) / (y1 - y0), 1.6);
    const mid = W / 2 - s * (x0 + x1) / 2, clear = legend.offsetWidth + 28 - x0 * s, most = W - pad - side - x1 * s;   // clear of the legend if there is room
    const t = d3.zoomIdentity.translate(isPhone() ? mid : Math.min(most, Math.max(mid, clear)), pad + Math.max(0, H - 2 * pad - low - (y1 - y0) * s) / 2 - y0 * s).scale(s);
    zoom.scaleExtent([s * .7, 6]);
    (animate ? svg.transition().duration(ms(350)) : svg).call(zoom.transform, t);
  }
  function reveal(n) {                      // pan so a wedge is not hidden behind the panel
    const t = d3.zoomTransform(svg.node()), a = (n.a0 + n.a1) / 2, r = n.gen ? (n.r0 + n.r1) / 2 : 0;
    const [x, y] = t.apply([r * Math.sin(a), -r * Math.cos(a)]), b = fan.getBoundingClientRect(), open = !panel.hidden;
    const xMax = open && !isPhone() ? innerWidth - b.left - 410 : b.width, yMax = open && isPhone() ? innerHeight * .38 - b.top : b.height, m = 50;
    const dx = x < m ? m - x : x > xMax - m ? xMax - m - x : 0, dy = y < m ? m - y : y > yMax - m ? yMax - m - y : 0;
    if (dx || dy) svg.transition().duration(ms(300)).call(zoom.translateBy, dx / t.k, dy / t.k);
  }
  function mark() { gw.selectAll('path').classed('sel', d => d.id && d.id === sel).filter('.sel').raise(); }
  function refresh() { header(); draw(); fit(); }
  header();
  onCentre.push(refresh);
  let size = '';
  new ResizeObserver(() => {
    const s = fan.clientWidth + 'x' + fan.clientHeight;
    if (s === size || !fan.clientWidth) return;
    size = s; if (!drawn) draw(); fit();
  }).observe(fan);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { wCache.clear(); if (drawn) draw(); });
  return { select(id) { sel = id; mark(); const n = id && view === 'tree' && nodes.find(x => x.id === id); if (n) reveal(n); } };
})();

/* ---------- Family: a chart of descendants, so brothers and sisters sit together ---------- */
const family = (function () {
  const box = $('#view-family'), DEEP = 3, GAP = 14, COL = 50;
  /* Starting points: one person or a couple, with children in the data. Taken from family_starts in family.config.json, or else worked
     out: the couples above the centre person, grandparents and great-grandparents first. The first one is the default. */
  function couples() {
    const up = upDist(HOME), out = [];
    for (const n of [2, 3, 1, 4]) for (const [i, d] of up) {
      if (d.n !== n) continue;
      const kid = P.get(d.via), ids = [kid.father, kid.mother].filter(x => P.has(x));
      if (!out.some(o => o[0] === ids[0])) out.push(ids);
    }
    return out.slice(0, 8);
  }
  const quick = !HOME ? [] : (C.family_starts.length ? C.family_starts : couples()).map(ids => ids.filter(i => P.has(i))).filter(ids => ids.some(i => kidsOf.has(i))).map(ids => [ids, ids.map(i => P.get(i).name).join(' and ')]);
  const good = ids => ids.length > 0 && ids.every(i => P.has(i)) && ids.some(i => kidsOf.has(i));
  /* On someone else's tree the chart starts from their great-grandparents, or the nearest couple above them, father's side first. */
  function startFor(id) {
    const chain = [id];
    while (chain.length < 3) { const p = P.get(chain[chain.length - 1]), up = [p.father, p.mother].find(x => P.has(x)); if (!up) break; chain.push(up); }
    for (const i of chain.reverse()) { const ids = [P.get(i).father, P.get(i).mother].filter(x => P.has(x)); if (good(ids)) return ids; }
    return good([id]) ? [id] : null;
  }
  const usual = () => (quick.length ? quick[0][0] : F.people.filter(p => kidsOf.has(p.id)).slice(0, 1).map(p => p.id));
  const startDefault = () => (me !== HOME && startFor(me)) || usual();
  /* The remembered family is only kept while the tree belongs to the same person. */
  let root = ((store.get('famfor') || HOME) === me ? store.get('famroot') || '' : '').split('+').filter(Boolean), sel = null, focus = null, all = false, units = [], ext = [0, 0], drawn = false;
  const flips = new Map();                 // branches opened or closed by hand, by path
  if (!good(root)) root = startDefault();
  const first = id => (P.get(id).family_name ? firstName(P.get(id)) : P.get(id).name.split(/\s+/)[0]);
  const nameOf = ids => ids.map(i => P.get(i).name).join(' and ');
  const pick = h('select', { 'aria-label': 'Start the family chart from', onchange: e => {
    const v = e.target.value;
    if (v !== '?') return setRoot(v.split('+'));
    pick.value = root.join('+'); choosePerson('Someone who has children', i => kidsOf.has(i), i => setRoot([i]));
  } });
  const allBtn = h('button', { type: 'button', class: 'btn', onclick: () => { all = !all; flips.clear(); draw(); fit(true); } });
  const svg = d3.create('svg'), inner = h('div', { class: 'kinbox' });
  const lineText = h('span'), keyLine = h('span', {}, h('i'), lineText), keyNote = h('span'), key = h('div', { class: 'kinkey' }, keyLine, keyNote);
  const wrap = h('div', { class: 'kin' }, inner);
  const zoom = d3.zoom().scaleExtent([.2, 2.5]).on('zoom', e => { const t = e.transform; inner.style.transform = `translate(${t.x}px,${t.y}px) scale(${t.k})`; });
  const pan = d3.select(wrap).call(zoom).on('dblclick.zoom', null);
  const holder = h('div', { class: 'fan' }, wrap, key, h('div', { class: 'zoomer' },
    iconBtn('plus', 'Zoom in', () => pan.transition().duration(ms(220)).call(zoom.scaleBy, 1.4)),
    iconBtn('minus', 'Zoom out', () => pan.transition().duration(ms(220)).call(zoom.scaleBy, 1 / 1.4)),
    iconBtn('fit', 'Fit the whole chart', () => fit(true, true))));
  if (!root.length) { box.append(h('p', { class: 'empty' }, 'No families have been added yet.')); return { open() {}, select() {} }; }
  box.append(h('div', { class: 'treebar' }, h('label', { class: 'pick' }, h('span', {}, 'Start from'), pick), allBtn), holder);

  /* A unit is one card: a person and the partner or partners beside them. Their children are units one column to the right. */
  function build(ids, gen, path, note) {
    const [a] = ids, mates = ids.length > 1 ? ids.slice(1) : (spousesOf.get(a) || []).map(s => s.id);
    const kids = byBirth([...new Set(ids.flatMap(i => kidsOf.get(i) || []))]);
    const u = { a, mates, gen, path, note, count: kids.length, kids: [] };
    u.open = flips.has(path) ? flips.get(path) : all || gen < DEEP - 1;
    if (u.open) u.kids = kids.map((k, i) => build([k], gen + 1, path + '.' + i, [childNote(k, a, mates), ids.concat(mates).some(m => !P.get(m).living && toldLink(k, m)) && 'link ' + TOLD].filter(Boolean).join(', ')));
    return u;
  }
  function childNote(id, a, mates) {       // only needed when the card before it does not make the parents plain
    const p = P.get(id), extra = otherParents(p).filter(o => ![a, ...mates].includes(o.id)).map(o => `${ofKind(o.kind || 'birth', parentWord(o.id))}: ${P.get(o.id).name}`);
    const named = [a, ...mates].filter(i => allParents(p).includes(i) && (kindOf(p, i) !== 'birth' || otherParents(p).some(o => o.id === i)));
    const as = [...new Set(named.map(i => ofKind(kindOf(p, i), 'child')))].map(k => `${k} of ${named.filter(i => ofKind(kindOf(p, i), 'child') === k).map(first).join(' and ')}`);
    return [...(as.length ? as : [plainNote(p, a, mates)]), ...extra].filter(Boolean).join(', ');
  }
  function plainNote(p, a, mates) {
    const par = [p.father, p.mother].filter(Boolean), one = [a, ...mates].find(i => par.includes(i)), other = par.find(i => i !== one);
    if (other && mates.includes(other)) return mates.length > 1 ? `${sexed(p, 'son', 'daughter', 'child')} with ${P.get(other).name}` : '';
    if (other) return `${first(one)}'s ${sexed(p, 'son', 'daughter', 'child')} with ${P.get(other).name}`;
    return mates.length ? `${first(one)}'s ${sexed(p, 'son', 'daughter', 'child')}, ${slotWord(p, p.father ? 'mother' : 'father')} not recorded` : '';
  }
  function person(id, cls, note, lead) {
    const p = P.get(id);
    return h('button', { type: 'button', 'data-id': id, class: [cls, centreUp.has(id) && 'dir'].filter(Boolean).join(' '), onclick: () => openPerson(id, true) },
      lead && h('small', {}, lead), h('b', {}, p.name), h('small', {}, [years(p), isTold(id) && 'told by the family'].filter(Boolean).join(', ')), note && h('small', {}, note));
  }
  const flat = (u, out) => { out.push(u); u.kids.forEach(k => flat(k, out)); return out; };
  const span = u => { u.ks = u.kids.reduce((s, k) => s + span(k), 0) + GAP * Math.max(0, u.kids.length - 1); return (u.span = Math.max(u.h, u.ks)); };
  function place(u, top) {
    let y = top + (u.span - u.ks) / 2;
    for (const k of u.kids) { place(k, y); y += k.span + GAP; }
    const mid = u.kids.length ? (u.kids[0].cy + u.kids[u.kids.length - 1].cy) / 2 : top + u.span / 2;
    u.cy = Math.max(top + u.h / 2, Math.min(top + u.span - u.h / 2, mid));
  }
  function draw() {
    const own = me !== HOME && startFor(me), list = own && !quick.some(q => q[0].join('+') === own.join('+')) ? [[own, nameOf(own)], ...quick] : quick;
    const id = root.join('+'), known = list.some(q => q[0].join('+') === id), W = isPhone() ? 160 : 208;
    lineText.textContent = called(P.get(me)) + "'s direct line";
    pick.replaceChildren(...list.map(([ids, t]) => h('option', { value: ids.join('+') }, t)), ...(known ? [] : [h('option', { value: id }, nameOf(root) + (root.length < 2 && !P.get(root[0]).living && years(P.get(root[0])) ? ', ' + years(P.get(root[0])) : ''))]), h('option', { value: '?' }, 'Someone else\u2026'));
    pick.value = id;
    const top = build(root, 0, 'r', '');
    units = flat(top, []);
    allBtn.textContent = all ? 'Fewer' : 'Open all';
    allBtn.hidden = !all && !units.some(u => u.count && !u.open);
    inner.style.setProperty('--uw', W + 'px');
    inner.replaceChildren(svg.node());
    for (const u of units) {
      u.el = h('div', { class: 'unit' }, person(u.a, '', u.note), u.mates.map(m => person(m, 'mate', '', 'with')));
      inner.append(u.el);
      if (u.count && u.gen) inner.append(u.btn = h('button', { type: 'button', class: 'more', 'aria-expanded': String(u.open), 'aria-label': `${u.open ? 'Hide' : 'Show'} ${u.count === 1 ? 'the child' : `the ${u.count} children`} of ${P.get(u.a).name}`,
        onclick: () => flip(u) }, h('i', {}, u.open ? '\u2212' : '+' + u.count)));
    }
    for (const u of units) { u.h = u.el.offsetHeight; u.x = u.gen * (W + COL); }
    span(top); place(top, 0);
    for (const u of units) {
      u.el.style.transform = `translate(${u.x}px,${u.cy - u.h / 2}px)`;
      if (u.btn) u.btn.style.transform = `translate(${u.x + W - 8}px,${u.cy - 24}px)`;
    }
    ext = [Math.max(...units.map(u => u.x + W + (u.btn && !u.open ? 40 : 0))), top.span];
    svg.selectAll('path').data(units.flatMap(u => u.kids.map(k => [u, k]))).join('path').attr('d', ([u, k]) => {
      const x0 = u.x + W, x1 = k.x, xm = x1 - 12, dy = k.cy - u.cy, q = Math.min(8, Math.abs(dy) / 2), s = Math.sign(dy);
      return Math.abs(dy) < 1 ? `M${x0},${u.cy}H${x1}` : `M${x0},${u.cy}H${xm - q}Q${xm},${u.cy} ${xm},${u.cy + s * q}V${k.cy - s * q}Q${xm},${k.cy} ${xm + q},${k.cy}H${x1}`;
    });
    keyLine.hidden = !$('.dir', inner);
    keyNote.textContent = livingNote([...inner.querySelectorAll('button[data-id]')].map(b => b.dataset.id));
    drawn = true; mark();
  }
  function flip(u) {                       // keep the card that was pressed where it is on the screen
    flips.set(u.path, !u.open);
    const t = d3.zoomTransform(wrap), was = t.applyY(u.cy); draw();
    const now = units.find(x => x.path === u.path);
    pan.call(zoom.transform, d3.zoomIdentity.translate(t.x, was - now.cy * t.k).scale(t.k));
    if (now.kids.length) reveal(now.kids[0].x + now.el.offsetWidth, now.cy);
    now.btn.focus({ preventScroll: true });
  }
  function fit(animate, whole) {           // all of it when that stays readable, otherwise start at the root
    const W = wrap.clientWidth, H = wrap.clientHeight; if (!W || !H || !drawn) return;
    const pad = isPhone() ? 10 : 24, low = key.offsetHeight + 24, s = Math.min((W - 2 * pad) / ext[0], (H - pad - low) / ext[1], 1.15), k = whole ? s : Math.max(s, isPhone() ? .88 : .8);
    zoom.scaleExtent([Math.min(s, .5) * .8, 2.5]);
    const x = ext[0] * k <= W - 2 * pad + 1 ? (W - ext[0] * k) / 2 : pad, y = ext[1] * k <= H - pad - low + 1 ? pad + (H - pad - low - ext[1] * k) / 2 : (H - low) / 2 - units[0].cy * k;
    (animate ? pan.transition().duration(ms(300)) : pan).call(zoom.transform, d3.zoomIdentity.translate(x, y).scale(k));
  }
  function reveal(x, y) {                  // pan so this point is clear of the edges and the panel
    const t = d3.zoomTransform(wrap), b = wrap.getBoundingClientRect(), [px, py] = t.apply([x, y]), up = !panel.hidden, m = 16;
    const xMax = up && !isPhone() ? innerWidth - b.left - 410 : b.width, yMax = up && isPhone() ? innerHeight * .38 - b.top : b.height, my = Math.min(60, yMax / 2);
    const dx = px > xMax - m ? xMax - m - px : px < m ? m - px : 0, dy = py > yMax - my ? yMax - my - py : py < my ? my - py : 0;
    if (dx || dy) pan.transition().duration(ms(300)).call(zoom.translateBy, dx / t.k, dy / t.k);
  }
  const unitOf = id => units.find(u => u.a === id) || units.find(u => u.mates.includes(id));
  const bring = id => { const u = unitOf(id); if (u) reveal(u.gen ? u.x + u.el.offsetWidth : u.x + 20, u.cy); };
  function mark() { for (const b of inner.querySelectorAll('button[data-id]')) b.classList.toggle('cur', b.dataset.id === (sel || focus)); }
  function setRoot(ids, who) {
    root = ids; focus = who || null; all = false; flips.clear(); store.set('famroot', ids.join('+')); store.set('famfor', me);
    if (!wrap.clientWidth) { drawn = false; return; }   // drawn as soon as the view is on the screen
    draw(); fit(); if (who) bring(who);
  }
  wrap.addEventListener('focusin', e => {
    wrap.scrollTop = wrap.scrollLeft = 0;
    const u = units.find(x => x.el.contains(e.target) || x.btn === e.target);
    if (u && e.target.matches(':focus-visible')) reveal(u.x + u.el.offsetWidth, u.cy);
  });
  let size = '';
  new ResizeObserver(() => {
    const s = wrap.clientWidth + 'x' + wrap.clientHeight; if (!wrap.clientWidth || (s === size && drawn)) return;
    size = s; draw(); fit(); if (focus) bring(focus);
  }).observe(wrap);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { if (drawn && wrap.clientWidth) { draw(); fit(); if (focus) bring(focus); } });
  onCentre.push(() => {
    root = startDefault(); focus = null; all = false; flips.clear(); drawn = false; store.set('famroot', ''); store.set('famfor', me);
    if (wrap.clientWidth) { draw(); fit(); }
  });
  return {
    open(ids, who) {                       // use the listed couple when it is the same two people
      const q = quick.find(x => x[0].length === ids.length && x[0].every(i => ids.includes(i)));
      closePanel(); hideViewer(); go('family'); setRoot(q ? q[0] : ids, who);
    },
    select(id) { sel = id; if (!drawn) return; mark(); if (id && view === 'family') bring(id); }
  };
})();

/* ---------- Artifacts ---------- */
const picture = a => h('img', { src: a.thumb || a.file, alt: '', loading: 'lazy', decoding: 'async' });
const artMeta = a => [fmt(a.date), a.kind].filter(Boolean).join(', ');
const arts = (function () {
  const box = $('#view-artifacts'), body = h('div');
  let mode = store.get('arts') || 'gallery', cols = 0;
  box.append(h('div', { class: 'viewhead' }, h('h2', {}, 'Artifacts'), seg('Artifact layout', [['gallery', 'Gallery'], ['index', 'Index']], mode, m => { mode = m; store.set('arts', m); draw(true); })), body);
  function draw(force) {
    if (!box.clientWidth) return;
    const n = Math.max(2, Math.min(4, Math.floor(box.clientWidth / 250)));
    if (!force && n === cols) return;
    cols = n;
    box.classList.toggle('idx', mode === 'index');
    if (!artifacts.length) return body.replaceChildren(h('p', { class: 'empty' }, 'No documents have been added yet.'));
    if (mode === 'index') return body.replaceChildren(h('ul', { class: 'rows index' }, artifacts.map(a => {
      const s = S.get((a.source || {}).id);
      return h('li', {}, h('button', { type: 'button', onclick: () => openArtifact(a.id) }, h('span', { class: 'd' }, fmt(a.date) || 'no date'), h('b', {}, a.title), h('small', {}, [a.kind, s && s.title].filter(Boolean).join(', '))));
    })));
    const c = d3.range(Math.min(n, Math.max(2, artifacts.length))).map(() => ({ el: h('div'), y: 0 }));
    for (const a of artifacts) {            // next card goes to the shortest column, so dates run roughly left to right
      const ratio = Math.max(.42, Math.min(1.35, a.height / a.width)), t = c.reduce((m, x) => (x.y < m.y - .01 ? x : m));
      const im = h('span', { class: 'im' }, picture(a)); im.style.aspectRatio = `1 / ${ratio}`;
      t.el.append(h('button', { type: 'button', class: 'card', onclick: () => openArtifact(a.id) }, im, h('b', {}, a.title), h('small', {}, artMeta(a))));
      t.y += ratio + .42;
    }
    body.replaceChildren(h('div', { class: 'masonry' }, c.map(x => x.el)));
  }
  new ResizeObserver(() => draw()).observe(box);
  return { draw };
})();

/* The dark document viewer */
const viewer = $('#viewer');
let cur = null, panelBefore = null, viewerFocus = null;
const vimg = h('img', { alt: '', draggable: 'false' }), vcount = h('span', { class: 'vcount', 'aria-live': 'polite' }), vbody = h('div', { class: 'pbody' });
const vgrab = h('button', { type: 'button', class: 'grab', 'aria-label': 'Resize reading panel' });
const vread = h('div', { class: 'vread' }, vgrab, vbody);
const vzoom = d3.zoom().on('zoom', e => { vimg.style.transform = `translate(${e.transform.x}px,${e.transform.y}px) scale(${e.transform.k})`; });
const vstage = h('div', { class: 'vstage' }, vimg,
  h('div', { class: 'vtop' }, iconBtn('back', 'Previous document', () => step(-1)), vcount, iconBtn('next', 'Next document', () => step(1)), h('span', { class: 'sp' }), iconBtn('close', 'Close viewer', () => closeViewer())),
  h('div', { class: 'zoomer' }, iconBtn('plus', 'Zoom in', () => vsel.transition().duration(ms(200)).call(vzoom.scaleBy, 1.6)), iconBtn('minus', 'Zoom out', () => vsel.transition().duration(ms(200)).call(vzoom.scaleBy, 1 / 1.6)), iconBtn('fit', 'Fit the document', () => vfit(true))));
viewer.append(vstage, vread);
const vsel = d3.select(vstage).call(vzoom);
const vsheet = sheet(vread, vgrab, [.06, .44, .82]);
function vfit(animate) {
  if (!cur || viewer.hidden) return;
  const W = vstage.clientWidth, H = vstage.clientHeight, top = 64, w = cur.width, ht = cur.height;
  if (!W || !H) return;
  const k = Math.max(.01, Math.min((W - 24) / w, (H - top - 16) / ht, 2));
  vzoom.scaleExtent([k, Math.max(k * 10, 3)]).extent([[0, 0], [W, H]]).translateExtent([[-W / k / 2, -H / k / 2], [w + W / k / 2, ht + H / k / 2]]);
  const t = d3.zoomIdentity.translate((W - w * k) / 2, top + (H - top - 12 - ht * k) / 2).scale(k);
  (animate ? vsel.transition().duration(ms(250)) : vsel).call(vzoom.transform, t);
}
new ResizeObserver(() => vfit()).observe(vstage);
function openArtifact(id) {
  const a = A.get(id); if (!a) return;
  if (viewer.hidden) { viewerFocus = document.activeElement; panelBefore = panel.hidden ? null : stack.slice(); }
  panel.hidden = true; hideTip();
  const fresh = viewer.hidden;
  viewer.hidden = false; $('#app').inert = true;
  if (fresh) vsheet.reset();
  cur = a;
  vimg.src = a.file; vimg.alt = a.title; vimg.width = a.width; vimg.height = a.height;
  vcount.textContent = `${artifacts.indexOf(a) + 1} / ${artifacts.length}`;
  const src = a.source || {};
  vbody.replaceChildren(...[
    h('div', {}, h('p', { class: 'rel' }, artMeta(a)), h('h2', { tabindex: -1 }, a.title), a.caption && h('p', { class: 'muted' }, a.caption)),
    a.reading.length > 0 && section('What to look at', h('ol', { class: 'notes' }, a.reading.map((r, i) => h('li', {}, h('i', {}, i + 1), h('div', {}, r.label && h('b', {}, r.label), h('p', {}, r.text)))))),
    a.transcription && h('details', {}, h('summary', {}, 'Read the text'), h('p', { class: 'trans' }, a.transcription)),
    a.people.length > 0 && section('People in this document', h('div', { class: 'chips' }, a.people.map(i => h('button', { type: 'button', class: 'chip', onclick: () => openPerson(i, true) }, P.get(i).name)))),
    a.place && L.has(a.place) && section('Place', h('div', { class: 'chips' }, h('button', { type: 'button', class: 'chip', onclick: () => openPlace(a.place, true) }, L.get(a.place).name))),
    (src.id || src.url) && section('Source', h('ul', { class: 'srcs' }, sourceItem(S.has(src.id) ? src : { id: src.title || 'View the original', title: src.title, author: src.author, licence: src.licence || src.license, url: src.url, page: src.page }))),
    h('button', { type: 'button', class: 'textbtn', onclick: () => openShare(a.title) }, 'Know more about this document?')
  ].filter(Boolean));
  vbody.scrollTop = 0; vfit(); $('h2', vbody).focus({ preventScroll: true });
}
const step = d => openArtifact(artifacts[(artifacts.indexOf(cur) + d + artifacts.length) % artifacts.length].id);
function hideViewer() { if (viewer.hidden) return; viewer.hidden = true; $('#app').inert = false; cur = null; panelBefore = null; }
function closeViewer() {
  const back = panelBefore; panel.hidden = true; stack = []; hideViewer();
  if (back) { stack = back; panel.hidden = false; renderPanel(); }
  else if (viewerFocus && viewerFocus.isConnected) viewerFocus.focus({ preventScroll: true });
}

/* ---------- Timeline ---------- */
const chips = ids => ids && ids.length > 0 && h('div', { class: 'chips' }, ids.map(i => h('button', { type: 'button', class: 'chip', onclick: () => openPerson(i, true) }, P.get(i).name)));
const timeline = (function () {
  const box = $('#view-timeline'), body = h('div');
  let mode = 'stories';
  const modes = [['stories', 'Stories'], ['artifacts', 'Artifacts'], ['life', 'Life events']];
  const bar = seg('Timeline contents', modes, mode, m => { mode = m; draw(); box.scrollTop = 0; });
  box.append(h('div', { class: 'viewhead' }, h('h2', {}, 'Timeline'), bar), body);
  function rows(list, cls) {                // list: [year, content, id]
    let last = null;
    return h('ol', { class: 'tl ' + (cls || '') }, list.map(([y, kids, id]) => {
      const li = h('li', { 'data-id': id }, h('div', { class: 'yr' }, y !== last ? y || 'No date' : ''), h('div', { class: 'en' }, kids)); last = y; return li;
    }));
  }
  function draw() {
    let el;
    if (mode === 'stories') el = F.stories.length && rows(F.stories.slice().sort((a, b) => a.year - b.year || sortKey(a.date) - sortKey(b.date)).map(s => {
      const a = A.get(s.artifact), pl = L.get(s.place);
      return [s.year, [h('h3', {}, s.title), h('p', {}, s.text),
        a && h('button', { type: 'button', class: 'shot', 'aria-label': 'Open document: ' + a.title, onclick: () => openArtifact(a.id) }, picture(a), h('small', {}, a.title)),
        chips(s.people), pl && h('div', {}, h('button', { type: 'button', class: 'chip', onclick: () => openPlace(pl.id, true) }, pl.name)),
        (s.sources || []).length > 0 && h('details', { class: 'ssrc' }, h('summary', {}, s.sources.length === 1 ? 'Source' : 'Sources'), h('ul', { class: 'srcs' }, s.sources.map(sourceItem)))], s.id];
    }));
    else if (mode === 'artifacts') el = artifacts.length && rows(artifacts.map(a => [yearOf(a.date), [h('h3', {}, a.title), h('p', { class: 'muted' }, [artMeta(a), a.caption].filter(Boolean).join('. ')),
      h('button', { type: 'button', class: 'shot', 'aria-label': 'Open document: ' + a.title, onclick: () => openArtifact(a.id) }, picture(a))], a.id]));
    else {
      const by = d3.groups(lifeEvents.slice().sort((a, b) => sortKey(a.date) - sortKey(b.date)), e => yearOf(e.date));
      el = by.length && rows(by.map(([y, evs]) => [y, [h('ul', { class: 'rows' }, evs.map(e => h('li', {}, h('button', { type: 'button', onclick: () => openPerson(e.ids[0], true) },
        h('span', {}, h('b', {}, e.who), ', ', e.what, e.place ? ', ' + e.place : '')))))]]), 'compact');
    }
    body.replaceChildren(el || h('p', { class: 'empty' }, 'Nothing has been added here yet.'));
  }
  draw();
  return { show(id) {
    mode = 'stories'; [...bar.children].forEach((b, i) => b.setAttribute('aria-pressed', String(i === 0))); draw();
    const li = $(`li[data-id="${CSS.escape(id)}"]`, body); if (li) { li.classList.add('lit'); li.scrollIntoView({ block: 'start' }); }
  } };
})();
function showStory(id) { closePanel(); hideViewer(); go('timeline'); timeline.show(id); }

/* ---------- Highlights: the best stories first, as ranked in data/highlights.json ---------- */
const featured = F.stories.filter(s => s.feature).sort((a, b) => a.feature - b.feature);
const highlights = featured.length > 0 && (function () {
  const box = $('#view-highlights'), list = h('div', { class: 'hls' }), ROW = 4;
  const tags = [...new Set(featured.map(s => s.tag).filter(Boolean))], cards = new Map();
  let tag = store.get('hltag') || '', shown = [], last = null;
  if (!tags.includes(tag)) tag = '';
  const any = from => { const l = from.length > 1 ? from.filter(s => s.id !== last) : from, s = l[Math.floor(Math.random() * l.length)]; last = s.id; return s; };
  const filters = h('div', { class: 'chips', role: 'group', 'aria-label': 'Kind of story' }, ['', ...tags].map(t =>
    h('button', { type: 'button', class: 'chip', 'data-tag': t, onclick: () => { store.set('hltag', t); filter(t); } }, t || 'All')));
  function card(s) {
    const a = A.get(s.artifact), open = () => openArtifact(a.id), hid = 'hl-' + s.id;
    const im = a && h('button', { type: 'button', class: 'im' + (a.height / a.width < .22 ? ' strip' : ''), tabindex: -1, 'aria-hidden': 'true', onclick: open }, h('img', { src: a.height / a.width < .2 ? a.file : a.thumb || a.file, alt: '', loading: 'lazy', decoding: 'async' }));   // the thumbnail of a one-line strip is too low to fill the card; the button below does the same for the keyboard
    if (im) im.style.aspectRatio = `1 / ${Math.max(.22, Math.min(.66, a.height / a.width || .66))}`;
    return h('article', { class: 'hl', 'data-id': s.id, tabindex: -1, 'aria-labelledby': hid }, im, h('div', { class: 'hltext' },
      s.tag && h('span', { class: 'pill tag' }, s.tag), h('h3', { id: hid }, s.hook), h('p', { class: 'sub' }, [fmt(s.date) || s.year, s.title].filter(Boolean).join(', ')),
      h('p', {}, s.text), chips(s.people),
      h('div', { class: 'acts' }, a && h('button', { type: 'button', class: 'btn', onclick: open }, 'Open the document'),
        h('a', { href: '#timeline', onclick: e => { e.preventDefault(); showStory(s.id); } }, 'Show on the timeline'))));
  }
  /* Each card spans as many thin grid rows as it is tall, so the columns pack closely and the reading order stays by rank. */
  function pack() {
    if (!list.clientWidth) return;
    const tall = shown.map(s => cards.get(s.id).offsetHeight);
    shown.forEach((s, i) => { cards.get(s.id).style.gridRowEnd = 'span ' + Math.ceil((tall[i] + 18) / ROW); });
  }
  function filter(t) {
    tag = t; shown = featured.filter(s => !t || s.tag === t);
    for (const b of filters.children) b.setAttribute('aria-pressed', String(b.dataset.tag === t));
    for (const s of featured) cards.get(s.id).hidden = !shown.includes(s);
    pack();
  }
  function jump(id) {
    if (!shown.some(s => s.id === id)) filter('');
    pack();
    const el = cards.get(id);
    for (const c of cards.values()) c.classList.remove('flash');
    el.scrollIntoView({ block: 'start', behavior: calm.matches ? 'auto' : 'smooth' });
    el.focus({ preventScroll: true });
    el.classList.add('flash'); clearTimeout(jump.t); jump.t = setTimeout(() => el.classList.remove('flash'), 2200);
  }
  for (const s of featured) { const el = card(s); cards.set(s.id, el); list.append(el); }
  box.append(h('div', { class: 'viewhead' }, h('h2', {}, 'Highlights'), h('div', { class: 'headbtns' }, h('button', { type: 'button', class: 'btn', onclick: () => openShare() }, 'Share what you know'),
    h('button', { type: 'button', class: 'btn', onclick: () => jump(any(shown).id) }, 'Surprise me')), tags.length > 1 && filters), list);
  filter(tag);
  const ro = new ResizeObserver(pack); ro.observe(list); for (const c of cards.values()) ro.observe(c);

  /* The way in from the first screen: one hook in the bar above the fan chart */
  const hook = h('span'), line = h('button', { type: 'button', class: 'hlpill', onclick: () => { const id = next.id; go('highlights'); jump(id); draw(); } }, h('i', { html: I.highlights }), hook);
  let next = null;
  function draw() { next = any(featured); hook.textContent = next.hook; line.setAttribute('aria-label', 'Highlight: ' + next.hook); }
  draw();
  $('#view-tree .whose').after(h('div', { class: 'hlline' }, line));
  return true;
})();

/* ---------- Places: pins on OpenStreetMap, drawn with D3 alone ---------- */
/* The world is 256 units wide at scale 1, in the usual web map projection, so scale 2^z is zoom level z and any place on earth works
   with nothing to prepare. Tiles load from the address in family.config.json (maps.tiles) only while this view is open, and only for
   the part on the screen once a movement has stopped. Lines of latitude and longitude lie underneath, so without a network, or with
   maps.tiles empty, the pins still stand in the right places. */
const places = (function () {
  const box = $('#view-places'), TILE = 256, KMAX = 2 ** C.max_zoom, RAD = Math.PI / 180;
  const px = lon => (lon + 180) / 360 * TILE, py = lat => (1 - Math.log(Math.tan(Math.PI / 4 + Math.max(-85, Math.min(85, lat)) * RAD / 2)) / Math.PI) / 2 * TILE;
  const pts = F.places.filter(p => onMap(p) && eventsAt.get(p.id).length).map(p => ({ p, n: eventsAt.get(p.id).length, x: px(p.lon), y: py(p.lat), r: p.region || p.name.split(',').pop().trim() })).sort((a, b) => b.n - a.n);
  if (!pts.length) { box.append(h('p', { class: 'empty' }, 'No places yet. They appear here as soon as a birth, a marriage, a death or a story has a place that is on the list of places.')); return { show() {} }; }
  let t = d3.zoomIdentity, region = '', timer = 0;
  const lines = d3.create('svg').attr('class', 'grid').attr('aria-hidden', 'true'), ground = h('div', { class: 'tiles', 'aria-hidden': 'true' }), pins = h('div', { class: 'pins' });
  const map = h('div', { class: 'map' }, lines.node(), ground, pins);
  const zoom = d3.zoom().scaleExtent([1, KMAX]).translateExtent([[0, 0], [TILE, TILE]]).on('zoom', e => { t = e.transform; moveTiles(); drawLines(); drawPins(); clearTimeout(timer); timer = setTimeout(drawTiles, 180); });
  const sel = d3.select(map).call(zoom);
  const names = [...d3.rollup(pts, v => d3.sum(v, q => q.n), q => q.r)].sort((a, b) => b[1] - a[1]).map(x => x[0]);
  const pick = names.length > 1 ? h('label', { class: 'pick' }, h('span', {}, 'Show'), h('select', { 'aria-label': 'Part of the world', onchange: e => { region = e.target.value; fit(true); } },
    h('option', { value: '' }, 'Everywhere'), names.map(n => h('option', { value: n }, n)))) : h('span');
  box.append(map, h('div', { class: 'mapbar' }, pick, h('button', { type: 'button', class: 'btn', onclick: () => openPanel({ type: 'places' }, true) }, 'All places')),
    h('div', { class: 'zoomer' }, iconBtn('plus', 'Zoom in', () => sel.transition().duration(ms(220)).call(zoom.scaleBy, 2)), iconBtn('minus', 'Zoom out', () => sel.transition().duration(ms(220)).call(zoom.scaleBy, .5)), iconBtn('fit', 'Show every pin', () => fit(true))),
    C.tiles && h('div', { class: 'attr' }, link(C.tiles_credit_url, C.tiles_credit)));

  /* One layer for each zoom level. Moving the map only moves the layers. When the tiles of a new level are in, the old level goes. */
  const layers = new Map();
  const moveTiles = () => { for (const [z, l] of layers) l.el.style.transform = `translate(${t.x}px,${t.y}px) scale(${t.k / 2 ** z})`; };
  function drawTiles() {
    const W = map.clientWidth, H = map.clientHeight; if (!C.tiles || !W || !H) return;
    const z = Math.max(0, Math.min(C.max_zoom, Math.round(Math.log2(t.k)))), n = 2 ** z, size = t.k * TILE / n, clamp = v => Math.max(0, Math.min(n - 1, v));
    let l = layers.get(z);
    if (!l) { l = { el: h('div'), have: new Map(), left: 0 }; layers.set(z, l); }
    ground.append(l.el);
    const need = new Set();
    for (let x = clamp(Math.floor(-t.x / size)); x <= clamp(Math.floor((W - t.x) / size)); x++) for (let y = clamp(Math.floor(-t.y / size)); y <= clamp(Math.floor((H - t.y) / size)); y++) need.add(`${x}/${y}`);
    for (const [k, im] of l.have) if (!need.has(k)) { im.remove(); l.have.delete(k); if (!im.dataset.done) l.left--; }
    const settle = im => { if (im.dataset.done || !l.have.has(im.dataset.k)) return; im.dataset.done = '1'; l.left--; tidy(z); };
    for (const k of need) if (!l.have.has(k)) {
      const [x, y] = k.split('/').map(Number), im = h('img', { alt: '', draggable: 'false', width: TILE, height: TILE, 'data-k': k });
      im.style.left = x * TILE + 'px'; im.style.top = y * TILE + 'px';
      im.addEventListener('load', () => settle(im)); im.addEventListener('error', () => { im.style.visibility = 'hidden'; settle(im); });
      l.have.set(k, im); l.left++; l.el.append(im);
      im.src = C.tiles.replace('{z}', z).replace('{x}', x).replace('{y}', y);
    }
    moveTiles(); tidy(z);
  }
  function tidy(z) { if (layers.get(z).left > 0) return; for (const [k, l] of layers) if (k !== z) { l.el.remove(); layers.delete(k); } }

  function drawLines() {
    const W = map.clientWidth, H = map.clientHeight, deg = 360 / (t.k * TILE), step = [45, 30, 15, 10, 5, 2, 1, .5, .2, .1, .05, .02, .01].filter(s => s / deg >= 90).pop() || 45;
    const lon = x => t.invertX(x) / TILE * 360 - 180, lat = y => Math.atan(Math.sinh(Math.PI * (1 - 2 * t.invertY(y) / TILE))) / RAD, some = (a, b) => d3.range(Math.ceil(a / step), Math.floor(b / step) + 1).map(i => +(i * step).toFixed(2));
    const name = (v, plus, minus) => Math.abs(v) + '\u00b0' + (v > 0 ? plus : v < 0 ? minus : '');
    const xs = some(Math.max(-180, lon(0)), Math.min(180, lon(W))).map(v => ({ v, at: t.applyX(px(v)), t: name(v, 'E', 'W') })), ys = some(Math.max(-85, lat(H)), Math.min(85, lat(0))).map(v => ({ v, at: t.applyY(py(v)), t: name(v, 'N', 'S') }));
    lines.selectAll('path').data([xs.map(q => `M${q.at},0V${H}`).join('') + ys.map(q => `M0,${q.at}H${W}`).join('')]).join('path').attr('d', d => d);
    lines.selectAll('text').data([...xs.map(q => [q.at + 4, H - 24, q.t]), ...ys.map(q => [6, q.at - 4, q.t])]).join('text').attr('x', d => d[0]).attr('y', d => d[1]).text(d => d[2]);
  }
  function around(list, pad, limit) {        // a transform that shows all the given points
    const W = map.clientWidth, H = map.clientHeight, top = 70, [x0, x1] = d3.extent(list, d => d.x), [y0, y1] = d3.extent(list, d => d.y);
    const k = Math.max(zoom.scaleExtent()[0], Math.min((W - 2 * pad) / Math.max(1e-9, x1 - x0), (H - top - pad) / Math.max(1e-9, y1 - y0), limit));
    return d3.zoomIdentity.translate(W / 2 - k * (x0 + x1) / 2, (top + H - pad + 10) / 2 - k * (y0 + y1) / 2).scale(k);
  }
  function fit(animate) {
    const W = map.clientWidth, H = map.clientHeight; if (!W || !H) return;
    zoom.extent([[0, 0], [W, H]]).scaleExtent([Math.min(W, H) / TILE, KMAX]);
    (animate ? sel.transition().duration(ms(350)) : sel).call(zoom.transform, around(pts.filter(q => !region || q.r === region), 54, 2 ** 10));
  }
  function drawPins() {
    const groups = [], W = map.clientWidth, H = map.clientHeight;
    for (const q of pts) {
      const [x, y] = t.apply([q.x, q.y]), g = groups.find(o => Math.hypot(o.x - x, o.y - y) < 40);
      if (g) { g.list.push(q); g.n += q.n; } else groups.push({ x, y, list: [q], n: q.n });
    }
    const named = groups.filter(g => g.x > 0 && g.x < W && g.y > 0 && g.y < H).length < 13;
    d3.select(pins).selectAll('button').data(groups, d => d.list.map(q => q.p.id).join()).join(en => {
      const b = en.append('button').attr('type', 'button'); b.append('i'); b.append('span');
      return b.on('click', (e, d) => {
        if (d.list.length === 1) return openPlace(d.list[0].p.id, true);
        const to = around(d.list, 70, KMAX);
        if (to.k <= t.k * 1.05) return openPanel({ type: 'places', ids: d.list.map(q => q.p.id) }, true);
        sel.transition().duration(ms(400)).call(zoom.transform, to);
      });
    }).attr('class', d => 'pin' + (d.list.length > 1 ? ' cl' : ''))
      .attr('aria-label', d => (d.list.length > 1 ? `${d.list.length} places, ${d.n} entries: ${d.list.map(q => q.p.name.split(',')[0]).join(', ')}` : `${d.list[0].p.name}, ${d.n} ${d.n === 1 ? 'entry' : 'entries'}`))
      .style('transform', d => `translate(${d.x}px,${d.y}px)`).style('display', d => (d.x < -40 || d.y < -40 || d.x > W + 40 || d.y > H + 40 ? 'none' : null))
      .each(function (d) { const show = named && d.list.length === 1; this.firstChild.textContent = d.n; this.lastChild.textContent = show ? d.list[0].p.name.split(',')[0] : ''; this.lastChild.hidden = !show; });
  }
  let size = '';
  new ResizeObserver(() => { const s = map.clientWidth + 'x' + map.clientHeight; if (s !== size && map.clientWidth) { size = s; fit(); } }).observe(map);
  return { show(id) { const q = pts.find(x => x.p.id === id); if (!q || !map.clientWidth) return; size = map.clientWidth + 'x' + map.clientHeight; fit(); sel.call(zoom.transform, around([q], 54, 2 ** 9)); } };
})();

/* ---------- Summary ---------- */
(function () {
  const box = $('#view-summary'), s = F.summary, notes = new Map(), first = new Map();
  if (!s || !(s.sections || []).length) return box.append(h('p', { class: 'empty' }, 'The written summary has not been added yet. It grows with the tree.'),
    h('p', { class: 'empty' }, h('button', { type: 'button', class: 'btn sharebtn', onclick: () => openShare() }, 'Share what you know')));
  const jump = (el, block) => { el.scrollIntoView({ block, behavior: calm.matches ? 'auto' : 'smooth' }); el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 1400); };
  for (const n of s.notes || []) notes.set(n.n, h('li', {}, h('button', { type: 'button', 'aria-label': `Note ${n.n}, back to the text`, onclick: () => first.has(n.n) && jump(first.get(n.n).closest('p'), 'center') }, n.n), h('div', {}, n.text, ' ', link(n.url, 'View source') || '')));
  const text = str => String(str || '').split(/\s*(\[\d+(?:\s*,\s*\d+)*\])/).map((part, i) => i % 2 === 0 ? part : part.slice(1, -1).split(',').map(x => {
    const n = +x, b = h('button', { type: 'button', class: 'ref', 'aria-label': 'Note ' + n, onclick: () => notes.has(n) && jump(notes.get(n), 'center') }, n);
    if (!first.has(n)) first.set(n, b); return b;
  }));
  const heads = s.sections.map(x => h('h3', {}, x.heading));
  const to = el => el.scrollIntoView({ block: 'start', behavior: calm.matches ? 'auto' : 'smooth' });
  const notesHead = h('h3', {}, 'Notes');
  const stamp = F.meta.updated && h('p', { class: 'muted stamp' });
  function count() {                       // generations are counted back from the centre person
    if (!stamp) return;
    const n = me === HOME ? F.meta.counts.generations : 1 + Math.max(...[...centreUp.values()].map(x => x.n));
    stamp.textContent = `Updated ${fmt(F.meta.updated)}. ${F.people.length} people, ${n} ${n === 1 ? 'generation' : 'generations'}${me === HOME ? '' : ' in the tree of ' + fullCalled(P.get(me))}. Living people are shown by name only.`;
  }
  count();
  box.append(h('article', { class: 'read' }, h('h2', {}, s.title), h('div', { class: 'headbtns readbtns' }, h('button', { type: 'button', class: 'btn sharebtn', onclick: () => openShare() }, 'Share what you know'),
    C.guide && h('button', { type: 'button', class: 'btn addbtn', onclick: () => openAdd() }, 'Add your side of the family')), s.intro && [].concat(s.intro).map(x => h('p', { class: 'intro' }, text(x))),
    h('ol', { class: 'toc', 'aria-label': 'Sections' }, [...heads, notesHead].map(x => h('li', {}, h('button', { type: 'button', onclick: () => to(x) }, x.textContent)))),
    s.sections.map((x, i) => [heads[i], x.paragraphs.map(p => h('p', {}, text(p)))]),
    notesHead, h('ol', { class: 'fn' }, [...notes.values()]),
    stamp));
  onCentre.push(count);
})();

/* ---------- Search ---------- */
const search = $('#search');
const choosePerson = (function () {
  const input = h('input', { class: 'field', type: 'search', placeholder: 'Search people by name', 'aria-label': 'Search people by name', autocomplete: 'off' }), list = h('ul', { class: 'rows' });
  let back = null, only = () => true, then = null;
  const close = () => { search.hidden = true; if (back) back.focus(); };
  const LETTERS = { ł: 'l', ß: 'ss', ø: 'o', đ: 'd', ð: 'd', þ: 'th', æ: 'ae', œ: 'oe', ı: 'i' };     // letters that do not come apart into a plain one and an accent
  const names = p => [p.name, ...(p.other_names || []).map(o => o.name)];
  const plain = s => s.toLowerCase().replace(/[łßøđðþæœı]/g, c => LETTERS[c]).normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  function draw() {
    const q = plain(input.value).split(/\s+/).filter(Boolean);
    const hits = F.people.filter(p => only(p.id)).filter(p => { const t = plain(names(p).join(' ') + ' ' + years(p)); return q.every(w => t.includes(w)); })
      .sort((a, b) => ((centreUp.get(a.id) || { n: 99 }).n - (centreUp.get(b.id) || { n: 99 }).n) || a.name.localeCompare(b.name));
    list.replaceChildren(...hits.map(p => h('li', {}, h('button', { type: 'button', 'data-id': p.id, onclick: () => { search.hidden = true; if (then) then(p.id); else openPerson(p.id, true); } }, h('b', {}, p.name), h('small', {}, [years(p), q.length > 0 && (p.other_names || []).map(o => o.name).filter(n => q.some(w => plain(n).includes(w) && !plain(p.name).includes(w))).map(n => 'also ' + n)[0]].filter(Boolean).join(', '))))),
      ...(hits.length ? [] : [h('li', {}, h('span', { class: 'static' }, 'No one by that name yet.'))]));
    list.scrollTop = 0;
  }
  input.addEventListener('input', draw);
  input.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); const b = $('button', list); if (b) b.click(); } });   // or the same key press lands on whatever gets focus next
  search.append(h('div', { class: 'sbox' }, h('div', { class: 'sbar' }, input, iconBtn('close', 'Close search', close)), list));
  search.addEventListener('click', e => { if (e.target === search) close(); });
  search.addEventListener('close-me', close);
  const btn = $('#searchBtn'); btn.innerHTML = I.search;
  function ask(from, title, test, fn) {
    back = from; only = test; then = fn; closePanel(); search.hidden = false;
    input.placeholder = title; input.setAttribute('aria-label', title); input.value = ''; draw(); input.focus();
  }
  btn.addEventListener('click', () => ask(btn, 'Search people by name', () => true, null));
  return (title, test, fn) => ask(document.activeElement, title, test, fn);
})();

/* ---------- Share what you know ---------- */
/* With share_form "netlify" the form goes to Netlify Forms (see the hidden copy in index.html). With "copy", for any other host, the
   words are copied so that the relative can send them in their own way. */
const share = (function () {
  const MB = 1024 * 1024, ONE = 7 * MB, ALL = 7.5 * MB, SIDE = 2000;    // Netlify takes about 8 MB in one message
  let files = [], adding = Promise.resolve(), busy = false, done = false, byCopy = C.share_form !== 'netlify', page = '', opener = null, held = [];
  const input = (name, attrs) => h('input', Object.assign({ type: 'text', class: 'field', name, id: 'share-' + name }, attrs));
  const f = {
    about: input('about', { autocomplete: 'off' }),
    message: h('textarea', { class: 'field', name: 'message', id: 'share-message', rows: 6, 'aria-describedby': 'share-message-help' }),
    'your-name': input('your-name', { autocomplete: 'name' }),
    relationship: input('relationship', { autocomplete: 'off' }),
    contact: input('contact', { autocomplete: 'email' })
  };
  const bot = h('input', { type: 'text', name: 'bot-field', tabindex: -1, autocomplete: 'off' });
  const credit = h('input', { type: 'checkbox', name: 'credit' });
  const field = (name, label, help, optional) => h('div', { class: 'sfield' },
    h('label', { for: 'share-' + name }, label, optional && h('span', { class: 'opt' }, ' optional')),
    help && h('p', { class: 'help', id: `share-${name}-help` }, help), f[name]);
  const picker = h('input', { type: 'file', multiple: true, accept: 'image/*,application/pdf,.doc,.docx,.txt', hidden: true, onchange: () => { add([...picker.files]); picker.value = ''; } });
  const addBtn = h('button', { type: 'button', class: 'btn', onclick: () => picker.click() }, 'Add a photo');
  const chosen = h('ul', { class: 'files' }), fileNote = h('p', { class: 'note', role: 'status' });
  const gentle = h('p', { class: 'note', role: 'alert' });
  const send = h('button', { type: 'submit', class: 'btn primary' }, byCopy ? 'Copy my words' : 'Send');
  const copy = h('button', { type: 'button', class: 'btn', onclick: copyWords }, 'Copy my words');
  const spare = h('textarea', { class: 'field', rows: 5, readonly: true, hidden: true, 'aria-label': 'Your words, ready to copy' });
  const failed = h('div', { class: 'failed', hidden: true }, h('p', { role: 'alert' }, 'This could not be sent just now'),
    h('div', { class: 'acts' }, h('button', { type: 'button', class: 'btn primary', onclick: () => form.requestSubmit() }, 'Try again'), copy), !byCopy && spare);
  const fields = h('fieldset', {},
    field('about', 'Who or what is this about?', 'A person, a place, a document. Change it or leave it empty.'),
    field('message', 'What would you like to share?', 'A memory, a story, a correction, a date, a name on the back of a photograph, anything at all.'),
    !byCopy && h('div', { class: 'sfield' }, h('span', { class: 'lab2' }, 'Photos or documents'), h('p', { class: 'help' }, 'Up to three.'), chosen, h('div', {}, addBtn), picker, fileNote),
    field('your-name', 'Your name', '', true),
    field('relationship', 'How are you related?', '', true),
    field('contact', 'Email or phone, if you would like a reply', '', true),
    !byCopy && h('label', { class: 'check' }, credit, h('span', {}, 'It is fine to credit me by name on the site')),
    h('div', { hidden: true }, bot));
  const form = h('form', { novalidate: true, onsubmit: submit }, fields, gentle, failed, send, byCopy && spare,
    h('p', { class: 'help promise' }, byCopy ? `Then send them to ${C.owner || 'whoever keeps this tree'} the way you usually write to each other, with any photos.` : `${OWNER} sees everything that is sent, and nothing goes on the tree unchecked.`));
  const thanks = h('div', { class: 'thanks', hidden: true }, h('p', { tabindex: -1, role: 'status' }, `Thank you. ${OWNER} will see this.`),
    h('div', { class: 'acts' }, h('button', { type: 'button', class: 'btn primary', onclick: () => { again(); f.about.value = ''; f.message.focus(); } }, 'Share something else'),
      h('button', { type: 'button', class: 'btn', onclick: () => close() }, 'Close')));
  const title = h('h2', { id: 'share-title', tabindex: -1 }, 'Share what you know');
  const own = C.guide && h('p', { class: 'help ownside' }, 'Want to research your own side? ',
    h('button', { type: 'button', class: 'textbtn', onclick: () => { close(); openAdd(); } }, 'Add your side of the family.'));
  const body = h('div', { class: 'shbody' }, form, thanks, own);
  const box = h('div', { id: 'share', role: 'dialog', 'aria-modal': 'true', 'aria-labelledby': 'share-title', hidden: true },
    h('div', { class: 'shbox' }, h('div', { class: 'shhead' }, title, iconBtn('close', 'Close', () => close(), 'plain')), body));
  document.body.append(box);
  box.addEventListener('click', e => { if (e.target === box) close(); });

  /* The unsent words are kept, so closing the dialog or reloading loses nothing. Photos last until a reload. */
  try {
    const d = JSON.parse(store.get('share') || '{}');
    for (const k in f) f[k].value = d[k] || '';
  } catch (e) { /* a damaged draft is simply dropped */ }
  const keep = () => store.set('share', JSON.stringify(Object.fromEntries(Object.entries(f).map(([k, el]) => [k, el.value]))));
  form.addEventListener('input', e => { if (e.target.type !== 'file') { keep(); gentle.textContent = ''; } });
  form.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.matches('input')) e.preventDefault(); });   // Enter in a short box should not send half a message

  function listFiles() {
    chosen.replaceChildren(...files.map((x, i) => h('li', {}, h('span', { class: 'fname' }, x.name),
      iconBtn('close', 'Remove ' + x.name, () => { files.splice(i, 1); fileNote.textContent = ''; listFiles(); addBtn.focus(); }, 'plain'))));
    chosen.hidden = !files.length;
    addBtn.hidden = files.length >= 3;
    addBtn.textContent = files.length ? 'Add another' : 'Add a photo';
  }
  /* Phone photos are large, so anything over 2000 pixels on its long side is redrawn smaller before it is sent. */
  async function shrink(file) {
    if (!/^image\//.test(file.type)) return file;
    const url = URL.createObjectURL(file);
    try {
      const im = new Image(); im.src = url; await im.decode();
      const k = SIDE / Math.max(im.naturalWidth, im.naturalHeight);
      if (k >= 1) return file;
      const c = h('canvas'); c.width = Math.round(im.naturalWidth * k); c.height = Math.round(im.naturalHeight * k);
      const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(im, 0, 0, c.width, c.height);
      const blob = await new Promise(r => c.toBlob(r, 'image/jpeg', .85));
      return blob ? new File([blob], file.name.replace(/\.[^.]*$/, '') + '.jpg', { type: 'image/jpeg' }) : file;
    } catch (e) { return file; }            // a kind of picture this browser cannot draw goes as it is
    finally { URL.revokeObjectURL(url); }
  }
  function add(list) {
    fileNote.textContent = ''; gentle.textContent = '';
    adding = adding.then(async () => {
      const notes = [];
      for (const raw of list) {
        if (files.length >= 3) { notes.push('Three is the most for one message. You can send the rest afterwards.'); break; }
        const file = await shrink(raw);
        if (file.size > ONE) notes.push(`${raw.name} is too big to send here, so it was left out. A smaller copy or a photo of it would work.`);
        else if (files.reduce((n, x) => n + x.size, file.size) > ALL) notes.push(`${raw.name} would make this message too big, so it was left out. You can send it on its own.`);
        else { files.push(file); listFiles(); }
      }
      fileNote.textContent = notes.join(' ');
    });
  }

  function entries() {
    return [['form-name', 'family-contribution'], ['bot-field', bot.value], ...Object.entries(f).map(([k, el]) => [k, el.value.trim()]),
      ...(credit.checked ? [['credit', 'yes']] : []), ['page', page]];
  }
  function setBusy(on) { busy = on; fields.disabled = on; send.disabled = on; send.textContent = on ? 'Sending' : 'Send'; }
  async function submit(e) {
    e.preventDefault();
    if (busy) return;
    if (byCopy) {
      if (!f.message.value.trim()) { gentle.textContent = 'Write a few words first, then press the button.'; return; }
      copy.textContent = ''; await copyWords(); gentle.textContent = copy.textContent ? 'Copied.' : 'Copy the words from the box.';
      return;
    }
    busy = true;
    await adding;
    if (!f.message.value.trim() && !files.length) { busy = false; gentle.textContent = 'Add a few words or a photo, then press Send.'; return; }
    const pairs = entries(); let data;
    if (files.length) {
      data = new FormData();
      for (const [k, v] of pairs) data.append(k, v);
      files.forEach((x, i) => data.append('photo' + (i + 1), x, x.name));
    } else data = new URLSearchParams(pairs);       // the browser sets the Content-Type for both
    gentle.textContent = ''; failed.hidden = true; spare.hidden = true; send.hidden = false; setBusy(true);
    let ok = false;
    try { ok = (await fetch('/', { method: 'POST', body: data, signal: AbortSignal.timeout ? AbortSignal.timeout(90000) : undefined })).ok; }
    catch (err) { /* no network, or a copy of the site that is not on Netlify */ }
    setBusy(false);
    if (ok) {
      done = true; store.set('share', ''); f.message.value = ''; credit.checked = false; files = []; listFiles(); fileNote.textContent = '';
      form.hidden = true; thanks.hidden = false; body.scrollTop = 0; if (!box.hidden) $('p', thanks).focus();
    } else {
      failed.hidden = false; send.hidden = true; copy.textContent = 'Copy my words';
      if (!box.hidden) { failed.scrollIntoView({ block: 'nearest' }); $('button', failed).focus({ preventScroll: true }); }
    }
  }
  async function copyWords() {
    const text = [['About', f.about], ['', f.message], ['Name', f['your-name']], ['Related', f.relationship], ['Reply to', f.contact]]
      .filter(([, el]) => el.value.trim()).map(([k, el]) => (k ? k + ': ' : '') + el.value.trim()).join('\n');
    try { await navigator.clipboard.writeText(text); copy.textContent = 'Copied'; }
    catch (e) { spare.value = text; spare.hidden = false; spare.focus(); spare.select(); }   // copy by hand
  }
  function again() { done = false; form.hidden = false; thanks.hidden = true; failed.hidden = true; send.hidden = false; gentle.textContent = ''; }

  function open(about) {
    if (done) { again(); f.about.value = ''; }
    if (about && !busy) f.about.value = about;
    if (!box.hidden) return;
    const hash = location.hash;
    page = hash && hash !== '#share' && hash !== '#add' ? hash : '#' + view;
    opener = document.activeElement;
    search.hidden = true; hideTip();
    held = [$('#app'), viewer, panel].map(el => [el, el.inert]);
    for (const [el] of held) el.inert = true;
    box.hidden = false; body.scrollTop = 0; listFiles();
    title.focus({ preventScroll: true });
  }
  function close() {
    if (box.hidden) return;
    box.hidden = true;
    for (const [el, was] of held) el.inert = was;
    if (location.hash === '#share') try { history.replaceState(null, '', '#' + view); } catch (e) { /* the address stays as it is */ }
    if (opener && opener.isConnected && opener !== document.body) opener.focus({ preventScroll: true });
  }
  return { open, close, isOpen: () => !box.hidden };
})();
const openShare = about => share.open(about);

/* ---------- Add your side of the family: a message for a relative to give to their own AI assistant ---------- */
const addSide = (function () {
  const ASK = `Read ${C.guide} and follow it to help me add my side of the family to ${/tree/i.test(C.title) ? C.title : C.title + ', our family tree'}.`;
  let from = null, opener = null, held = [];
  const message = () => {
    if (!from) return ASK;
    const p = P.get(from), b = yearOf(p.born.date), d = yearOf(p.died.date);
    const span = b && d ? ` (${b} to ${d})` : b ? ` (born ${b})` : d ? ` (died ${d})` : '';
    return `${ASK} I am descended from ${p.name}${span}, tree id ${p.id}.`;
  };
  const text = h('textarea', { class: 'field addmsg', rows: 6, readonly: true, 'data-keep': '1', 'aria-label': 'Message for your AI assistant' });
  const startName = h('span'), note = h('p', { class: 'note', role: 'status' });
  const start = h('div', { class: 'starting' }, startName, h('button', { type: 'button', class: 'textbtn', 'aria-label': 'Clear the starting person', onclick: () => { from = null; fill(); copy.focus(); } }, 'Clear'));
  const copy = h('button', { type: 'button', class: 'btn primary copymsg', onclick: () => copyText(message(), text, ok => { note.textContent = ok ? 'Message copied' : 'The message is selected. Copy it from the box.'; }) }, 'Copy message');
  function fill() {
    start.hidden = !from; startName.textContent = from ? 'Starting from ' + P.get(from).name : '';
    text.value = message(); note.textContent = ''; copy.textContent = 'Copy message'; grow();
  }
  function grow() {                        // the whole message shows, however long the name is
    if (!text.offsetParent) return;
    text.style.height = 'auto'; text.style.height = text.scrollHeight + 2 + 'px';
  }
  const title = h('h2', { id: 'add-title', tabindex: -1 }, 'Add your side of the family');
  const body = h('div', { class: 'shbody' }, h('div', { class: 'addbody' },
    h('p', {}, 'An AI assistant can help you research your side of the family, and everything is checked before it is added.'),
    h('ol', { class: 'steps' }, h('li', {}, 'Copy the message below and give it to your AI assistant (any that can search the web will do).'),
      h('li', {}, 'Answer its questions and let it research with you.'),
      h('li', {}, 'Your assistant sends its findings in to be checked and added. If it tells you it cannot, it will give you a file, and you can send that with Share what you know.')),
    h('button', { type: 'button', class: 'textbtn toshare', onclick: () => { close(); openShare(); } }, 'Share what you know'),
    start, text, copy, note,
    h('p', { class: 'help' }, 'When your side has been added, you will get your own link that opens the tree with you at the centre.')));
  const box = h('div', { id: 'addside', role: 'dialog', 'aria-modal': 'true', 'aria-labelledby': 'add-title', hidden: true },
    h('div', { class: 'shbox' }, h('div', { class: 'shhead' }, title, iconBtn('close', 'Close', () => close(), 'plain')), body));
  document.body.append(box);
  box.addEventListener('click', e => { if (e.target === box) close(); });
  function open(id) {
    from = id && P.has(id) && !P.get(id).living ? id : null;    // a living person is never the starting point
    fill();
    if (!box.hidden) return;
    opener = document.activeElement;
    search.hidden = true; hideTip();
    held = [$('#app'), viewer, panel].map(el => [el, el.inert]);
    for (const [el] of held) el.inert = true;
    box.hidden = false; grow(); body.scrollTop = 0;
    title.focus({ preventScroll: true });
  }
  window.addEventListener('resize', grow);
  function close() {
    if (box.hidden) return;
    box.hidden = true;
    for (const [el, was] of held) el.inert = was;
    if (location.hash === '#add') try { history.replaceState(null, '', '#' + view); } catch (e) { /* the address stays as it is */ }
    if (opener && opener.isConnected && opener !== document.body) opener.focus({ preventScroll: true });
  }
  return { open, close, isOpen: () => !box.hidden };
})();
const openAdd = id => C.guide && addSide.open(id);

/* ---------- The title, and the note on the demo family ---------- */
document.title = C.title;
$('.brand a').textContent = C.title;
if (C.demo) $('.top').after(h('p', { class: 'demo' }, 'An invented family, here to show what the site can do.'));

/* ---------- Views and keys ---------- */
const VIEWS = [['tree', 'Tree'], ...(highlights ? [['highlights', 'Highlights']] : []), ['family', 'Family'], ['artifacts', 'Artifacts'], ['timeline', 'Timeline'], ['places', 'Places'], ['summary', 'Summary']];
var view = null;                            // var: read by the modules above
$('#tabs').append(...VIEWS.map(([id, t]) => h('a', { href: '#' + id, 'data-view': id, html: I[id] + `<span>${t}</span>` })));
function show(v, keepPanel) {
  if (!VIEWS.some(x => x[0] === v)) v = 'tree';
  if (v === view) return;
  view = v; hideTip(); if (!keepPanel) closePanel();
  for (const [id] of VIEWS) $('#view-' + id).hidden = id !== v;
  for (const a of $('#tabs').children) a.dataset.view === v ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current');
  store.set('view', v);
}
function go(v, keepPanel) { show(v, keepPanel); try { if (location.hash !== '#' + v) location.hash = v; } catch (e) { /* the view has already changed */ } }
document.addEventListener('click', e => { const a = e.target.closest('a[data-view]'); if (a) { e.preventDefault(); go(a.dataset.view); } });
window.addEventListener('hashchange', () => {            // #share opens the form over whatever view is showing
  const v = location.hash.slice(1);
  syncAddress();
  if (v === 'share') { addSide.close(); return openShare(); }
  if (v === 'add') { share.close(); return openAdd(); }
  share.close(); addSide.close(); show(v);
});
document.addEventListener('keydown', e => {
  if (share.isOpen()) { if (e.key === 'Escape') share.close(); }
  else if (addSide.isOpen()) { if (e.key === 'Escape') addSide.close(); }
  else if (e.key === 'Escape') { if (!search.hidden) search.dispatchEvent(new Event('close-me')); else if (!panel.hidden) closePanel(); else if (!viewer.hidden) closeViewer(); }
  else if (!viewer.hidden && panel.hidden && search.hidden && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')) step(e.key === 'ArrowLeft' ? -1 : 1);
});
window.addEventListener('resize', () => { if (!panel.hidden) psheet.refresh(); if (!viewer.hidden) vsheet.refresh(); });
const first = location.hash.slice(1);
show((first !== 'share' && first !== 'add' && first) || store.get('view') || 'tree');
if (first === 'share') openShare();
if (first === 'add') openAdd();
})();
