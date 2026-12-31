// 두 글자 낱말을 자모 하나만 바꿔 건너가는 길을 찾는다
const CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ', JUNG = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ', JONG = ' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ';
const slots = w => [...w].flatMap(c => { const n = c.charCodeAt(0) - 0xAC00; return [Math.floor(n / 588), Math.floor(n % 588 / 28), n % 28]; });

function links(words) {
  const bag = new Map(), near = new Map(words.map(w => [w, []]));
  for (const w of words) { const s = slots(w);
    s.forEach((_, i) => { const k = i + ':' + s.filter((_, j) => j !== i); bag.has(k) ? bag.get(k).push(w) : bag.set(k, [w]); }); }
  for (const g of bag.values()) for (const a of g) for (const b of g) if (a !== b) near.get(a).push(b);
  for (const v of near.values()) v.sort();
  return near;
}

function walk(near, start) {
  const seen = new Map([[start, [0, null]]]), todo = [start];
  for (let i = 0; i < todo.length; i++) for (const x of near.get(todo[i])) if (!seen.has(x)) { seen.set(x, [seen.get(todo[i])[0] + 1, todo[i]]); todo.push(x); }
  return seen;
}

function path(near, a, b) {
  const seen = walk(near, a);
  if (!seen.has(b)) return null;
  const out = [b];
  while (out[0] !== a) out.unshift(seen.get(out[0])[1]);
  return out;
}

// 무엇이 바뀌었나: 'ㄴ→ㅁ', '받침 ㅇ 빠짐'
function change(a, b) {
  const p = slots(a), q = slots(b), i = p.findIndex((x, k) => x !== q[k]), t = [CHO, JUNG, JONG][i % 3];
  if (i % 3 < 2) return `${t[p[i]]}→${t[q[i]]}`;
  return !p[i] ? `받침 ${t[q[i]]} 붙음` : !q[i] ? `받침 ${t[p[i]]} 빠짐` : `받침 ${t[p[i]]}→${t[q[i]]}`;
}
if (typeof module !== 'undefined') module.exports = { slots, links, walk, path, change };
