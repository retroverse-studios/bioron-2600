// The web page's charts against the cartridge's Python, and the shelf that keeps them.
//   node tests/test_report.mjs [HOW MANY CHARTS]
import { execFileSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { parse, tell, link, iso, fromIso, at, nextBirthday, text } from "../site/report/reading.js";
import { put, take, back, read, merge, pack, MOST } from "../site/report/shelf.js";

const root = join(dirname(fileURLToPath(import.meta.url)), ".."), same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
let ok = true;
const say = (good, what) => { ok &&= good; console.log((good ? "  ok    " : "  FAIL  ") + what); };
const s = (n) => `${n} DAY${n === 1 ? "" : "S"}`;

const cases = JSON.parse(execFileSync("python3", ["tools/web_data.py", "--cases", process.argv[2] || "3000"], { cwd: root, maxBuffer: 1 << 28 }));
const wrong = cases.filter((c) => {
  const p = parse(c.code);
  if (!p || iso(p.born) !== c.born || iso(p.day) !== c.day || (p.friend === null ? null : iso(p.friend)) !== c.friend || p.wave !== c.wave || link(p, c.key) !== c.code) return true;
  const t = tell(c.code);
  return !(t.n === c.n && same(t.waves.map((w) => w.says), c.says) && same([...t.waves.map((w) => [`${w.name} ${w.state}`, w.text]), ["ALL THREE TOGETHER", t.together]], c.pages)
    && same(["NEXT CROSSING" + (t.cross === 1 ? " TOMORROW" : ": " + s(t.cross)), "ALL THREE START AGAIN", "IN " + s(t.again)], c.sums)
    && same(t.pair && t.pair.map((w) => [`${w.name} ${w.gap}`, `YOU ${w.you}`, `FRIEND ${w.friend}`, w.text]), c.pair));
});
say(!wrong.length, `${cases.length} charts, half of them for two: the dates, the heights, every word and both sums ${wrong.slice(0, 2).map((c) => c.code)}`);
const day = (t) => fromIso(t), you = { born: day("1977-09-11"), day: day("2026-12-30") }, key = [1, 2, 3];
const bad = [link({ born: you.day, day: you.born }), link({ ...you, friend: day("2026-12-31") }), "", cases[0].code.slice(1), cases[0].code + "0", "abc", null, 5, "0".repeat(25)];
const raw = (d) => { const o = [...key]; for (const v of d) o.push((+v + o.at(-1) + o.at(-3)) % 10); return o.join(""); };
bad.push(raw("3002100" + "0101127" + "0000000" + "0"), raw("0113080" + "0101127" + "0000000" + "0"), raw("0101080" + "0101200" + "0000000" + "0"), raw("0101080" + "0101127" + "0000000" + "1"), raw("0101080" + "0101127" + "0101080" + "0"), raw("0101080" + "0101127" + "0101080" + "4"));
say(bad.every((t) => !parse(t)) && parse(raw("0101080" + "0101127" + "0101080" + "3")), "links no cartridge could make are refused: a 30th of February, a 13th month, 2100, a day before the birthday");
const some = Array.from({ length: 50 }, () => link(you));
say(new Set(some).size > 30 && some.every((t) => same(parse(t), { ...you, friend: null, wave: 0 })), "the same dates make a different link each time, and it reads back the same");
say(iso(nextBirthday(day("2000-02-29"), day("2026-12-30"))) === "2027-02-28" && iso(nextBirthday(day("2000-02-29"), day("2027-02-28"))) === "2028-02-29"
  && iso(nextBirthday(day("1980-12-31"), day("2026-12-31"))) === "2027-12-31" && iso(nextBirthday(day("1980-01-01"), day("2026-12-31"))) === "2027-01-01", "the next birthday, for the 29th of February too");
say(text(at(1977, 9, 11)) === "SUN 11 SEP 1977", "the day of the week");

const box = { m: {}, getItem(k) { return this.m[k] ?? null; }, setItem(k, v) { this.m[k] = String(v); } }, valid = (t) => !!parse(t);
const a = put(box, "t", { code: cases[0].code, asked: " Gran " }), b = put(box, "t", { code: cases[1].code });
say(same(read(box, "t").map((r) => r.id), [b.id, a.id]) && a.asked === "Gran", "saved charts are listed, the newest first");
put(box, "t", { ...a, asked: "Grandad" });
say(read(box, "t").length === 2 && read(box, "t").find((r) => r.id === a.id).asked === "Grandad", "saving again changes the one there");
const file = pack("t", read(box, "t"), (r) => tell(r.code)), gone = take(box, "t", a.id);
say(gone && read(box, "t").length === 1, "one is deleted");
back(box, "t", gone);
say(read(box, "t").length === 2 && read(box, "t")[1].id === a.id, "and put back where it was");
take(box, "t", a.id);
say(same(merge(box, "t", file, valid), { added: 1, had: 1, bad: 0 }) && read(box, "t").length === 2, "the archive brings it back, and nothing twice");
const evil = JSON.stringify({ reports: [{ id: 5, code: a.code }, { id: "x", code: "1111111" }, { id: "y", code: a.code, asked: "n".repeat(500), extra: "<b>" }, { id: "z" }, null] });
const got = merge(box, "t", evil, valid), y = read(box, "t").find((r) => r.id === "y");
say(got.added === 1 && got.bad === 4 && y.asked.length <= MOST && !("extra" in y), "an archive's bad lines are left out");
let threw = 0;
for (const t of ["not a file", "{}", "[]"]) try { merge(box, "t", t, valid); } catch { threw++; }
say(threw === 3, "a file that is not an archive is refused");
box.m.t = "broken{";
say(read(box, "t").length === 0, "storage that cannot be read is an empty shelf");
process.exit(ok ? 0 : 1);
