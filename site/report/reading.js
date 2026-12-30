// A chart from its 25 digits. The cartridge's QR code carries the same (src/qr.inc, tools/qr.py): three by chance, your birthday,
// the day, a friend's birthday or noughts, and which wave was on show with a friend. A date is two digits for the day, two for the month
// and three for the years since 1900. Each digit after the third has the scrambled one before it and the one three before added, less
// the tens. That keeps a link from being read at a glance. It is not a lock: whoever has the link can open it.
import D from "./data.js";

export const WAVES = D.waves, TOGETHER = 23 * 28 * 33, LETTERS = D.letters;
const DAY = 86400000, DAYS = "SUN MON TUE WED THU FRI SAT".split(" "), MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(" ");
const ten = (v) => ((v % 10) + 10) % 10, mod = (a, b) => ((a % b) + b) % b;

// A date is a whole number here: days since 1 January 1970, as the browser counts them.
export const at = (y, m, d) => Date.UTC(y, m - 1, d) / DAY;
export const FIRST = at(1900, 1, 1), LAST = at(2099, 12, 31);
export function parts(t) {
  const d = new Date(t * DAY);
  return { d: d.getUTCDate(), m: d.getUTCMonth() + 1, y: d.getUTCFullYear(), week: DAYS[d.getUTCDay()], month: MONTHS[d.getUTCMonth()] };
}
export const iso = (t) => new Date(t * DAY).toISOString().slice(0, 10);
export const fromIso = (s) => (/^\d{4}-\d\d-\d\d$/.test(s) ? Date.parse(s) / DAY : NaN);
export const text = (t) => { const p = parts(t); return `${p.week} ${p.d} ${p.month} ${p.y}`; };

const two = (v) => [Math.floor(v / 10), v % 10];
const digits = (t) => { if (t === null) return [0, 0, 0, 0, 0, 0, 0]; const p = parts(t), y = p.y - 1900; return [...two(p.d), ...two(p.m), Math.floor(y / 100), ...two(y % 100)]; };
export function link({ born, day, friend = null, wave = 0 }, key = [0, 0, 0].map(() => Math.floor(Math.random() * 10))) {
  const out = [...key];
  for (const v of [...digits(born), ...digits(day), ...digits(friend), friend === null ? 0 : wave || 1]) out.push(ten(v + out.at(-1) + out.at(-3)));
  return out.join("");
}

// { born, day, friend or null, wave }, or null if no cartridge could have made it
export function parse(t) {
  if (typeof t !== "string" || !/^\d{25}$/.test(t)) return null;
  const c = [...t].map(Number), p = c.slice(3).map((v, i) => ten(v - c[i + 2] - c[i])), num = (a, b) => +p.slice(a, b).join("");
  const date = (i) => {
    const d = num(i, i + 2), m = num(i + 2, i + 4), y = 1900 + num(i + 4, i + 7);
    if (y > 2099 || m < 1 || m > 12 || d < 1) return NaN;
    const v = at(y, m, d);
    return parts(v).d === d ? v : NaN;
  };
  const wave = p[21], none = wave === 0 && num(14, 21) === 0, born = date(0), day = date(7), friend = none ? null : date(14);
  if (!(born <= day) || wave > 3 || (!none && (wave === 0 || !(friend <= day)))) return null;
  return { born, day, friend, wave };
}

// ---------------------------------------------------------------- the sums, as in tools/model.py and tools/reading.py
export const swing = (days, period) => Math.sin((2 * Math.PI * days) / period);
export function height(r, period) {             // null: it crosses the middle that day
  if (r === 0 || r === Math.floor((period + 1) / 2)) return null;
  return Math.round(100 * swing(r, period));
}
const says = (r, period) => { const h = height(r, period); return h === null ? "CROSSING" : `${h > 0 ? "UP" : "DOWN"} ${Math.abs(h)}`; };
function state(r, period) {
  const h = height(r, period);
  if (h === null) return r === 0 ? 0 : 4;
  if (Math.abs(h) >= D.peak) return h > 0 ? 2 : 6;
  return h > 0 ? (r < period / 4 ? 1 : 3) : r < (period * 3) / 4 ? 5 : 7;
}
const turn = (n) => (n ^ (n >> 2)) & 1;
function crossing(r, period) { let d = 1; while (height((r + d) % period, period) !== null) d++; return d; }

export function nextBirthday(born, day) {       // somebody born on 29 February has it on the 28th in other years
  const b = parts(born);
  for (let y = parts(day).y; ; y++) {
    const end = parts(at(y, b.m + 1, 1) - 1).d, t = at(y, b.m, Math.min(b.d, end));
    if (t > day) return t;
  }
}

export function tell(code) {
  const { born, day, friend, wave } = parse(code), n = day - born, on = WAVES.map(([, p]) => state(n % p, p));
  const waves = WAVES.map(([name, p], i) => ({ name, period: p, says: says(n % p, p), state: D.states[on[i]], text: D.readings[i * 16 + on[i] * 2 + turn(n)] }));
  const cross = on.filter((s) => s % 4 === 0).length;
  const which = cross === 3 ? 48 + 20 + (n !== 0) : cross ? 48 + (7 + cross) * 2 + turn(n) : 48 + D.byWave[on.reduce((v, s, i) => v + ((s < 4) << i), 0)] * 2 + turn(n);
  const pair = friend === null ? null : WAVES.map(([name, p], i) => {
    const g = mod(born - friend, p), apart = Math.min(g, p - g), kind = apart === 0 ? 0 : apart === Math.floor(p / 2) ? 3 : apart <= Math.floor(p / 4) ? 1 : 2;
    return { name, apart, gap: apart ? `${apart} DAY${apart === 1 ? "" : "S"} APART` : "IN STEP", you: says(n % p, p), friend: says(mod(day - friend, p), p), text: D.two[i * 4 + kind] };
  });
  return { born, day, friend, wave, n, waves, together: D.readings[which], cross: Math.min(...WAVES.map(([, p]) => crossing(n % p, p))), again: TOGETHER - (n % TOGETHER), birthday: nextBirthday(born, day), pair };
}
