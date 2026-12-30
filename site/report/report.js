// report.html: the digits after the # become a chart on paper, and charts are kept on a shelf in the browser.
import { parse, tell, link, text, parts, iso, fromIso, swing, nextBirthday, WAVES, TOGETHER, LETTERS, LAST } from "./reading.js";
import * as shelf from "./shelf.js";

const KEY = "bioron-2600-charts", $ = (id) => document.getElementById(id), SVG = "http://www.w3.org/2000/svg";
const valid = (t) => !!parse(t), BEFORE = 7, WEEKS = 28;
let box = null, shown = null, after = 35;           // shown: { id, code, asked }. after: days of paper past the day
try { box = window.localStorage; } catch { /* a browser may refuse */ }

function el(tag, words, props, ...inside) {         // words are always text: a name may hold anything
  const e = document.createElement(tag);
  if (words) e.textContent = words;
  Object.assign(e, props);
  e.append(...inside);
  return e;
}
function shape(tag, attrs) {
  const e = document.createElementNS(SVG, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  return e;
}
function say(words, label, act) {
  const n = $("notice");
  n.replaceChildren(document.createTextNode(words));
  if (label) n.append(Object.assign(el("button", label, { type: "button" }), { onclick: () => { n.hidden = true; act(); } }));
  n.hidden = false;
}
const plain = (t) => { const p = parts(t); return `${p.d} ${p.month[0]}${p.month.slice(1).toLowerCase()} ${p.y}`; };
const about = (code) => { const c = parse(code); return `Born ${plain(c.born)}` + (c.friend === null ? "" : `, and a friend born ${plain(c.friend)}`) + `. ${plain(c.day)}`; };
const now = () => { const d = new Date(); return fromIso(`${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`); };

// ---------------------------------------------------------------- the paper
const days = (n) => `${n.toLocaleString("en")} DAY${n === 1 ? "" : "S"}`, kin = (name) => name.toLowerCase();
function heading() {                                // the name, in the letters of the cartridge's title
  const s = shape("svg", { viewBox: "0 0 90 13", class: "big", role: "img", "aria-label": "BIORON" });
  LETTERS.forEach((rows, i) => rows.forEach((row, y) => [...row].forEach((c, x) => { if (c === "#") s.append(shape("rect", { x: i * 15 + x + 0.5, y: y + 0.5, width: 0.86, height: 0.82 })); })));
  return s;
}
function facts(rows) {
  const dl = el("dl");
  for (const [a, b] of rows) dl.append(el("div", "", {}, el("dt", a), el("dd", b)));
  return dl;
}
function wave(name, how, words, extra) {
  const d = el("div", "", { className: "wave" }, el("h3", `${name}  ${how}`, { className: kin(name) }));
  if (extra) d.append(el("p", "", { className: "two" }, ...extra.map((x) => el("span", x))));
  d.append(el("p", words));
  return d;
}
const part = (name, ...inside) => el("section", "", { className: "part" }, el("h2", name), ...inside);

// The chart: a row a day down the paper, and the waves drawn over the rows. One person has three waves on one line; two people have a
// line for each wave, with you solid and the friend dotted.
function chart(t) {
  const top = t.day - BEFORE, count = BEFORE + after + 1, list = el("ol"), notes = [], lanes = t.pair ? 3 : 1, wide = 100 / lanes;
  for (let i = 0; i < count; i++) {
    const day = top + i, p = parts(day), li = el("li", `${p.d === 1 || i === 0 ? p.month : p.week} ${String(p.d).padStart(2, " ")}`), age = day - t.born;
    li.style.whiteSpace = "pre";
    if (Math.floor((day + 3) / 7) % 2) li.classList.add("bar-week");
    if (p.d === 1) li.classList.add("month");
    if (day === t.day) li.classList.add("the-day");
    if (age >= 0) li.append(el("span", ": " + t.waves.map((w) => `${w.name} ${tellHeight(age, w.period)}`).join(", "), { className: "sr" }));
    list.append(li);
    if (day > t.day && age >= 0) {
      const cross = t.waves.filter((w) => tellHeight(age, w.period) === "CROSSING").map((w) => w.name);
      if (age % TOGETHER === 0) notes.push(`${text(day)}: ALL THREE START AGAIN`);
      else if (cross.length) notes.push(`${text(day)}: ${cross.join(" AND ")} CROSS${cross.length > 1 ? "" : "ES"}`);
      if (day === t.birthday) notes.push(`${text(day)}: YOUR BIRTHDAY`);
    }
  }
  const over = el("div", "", { className: "waves", ariaHidden: "true" }), s = shape("svg", { viewBox: `0 0 100 ${count}`, preserveAspectRatio: "none" });
  WAVES.forEach(([name, period], w) => {
    const middle = lanes === 1 ? 50 : wide * (w + 0.5), swingBy = wide * (lanes === 1 ? 0.46 : 0.4), x = (age) => middle + swingBy * swing(age, period);
    if (w === 0 || lanes > 1) s.append(shape("line", { x1: middle, x2: middle, y1: 0, y2: count }));
    const line = (from, look) => {
      const start = Math.max(0, from - top), pts = [];
      for (let y = start; y <= count - 0.5 + 0.001; y += 0.25) pts.push(`${x(top + y - from).toFixed(2)} ${(y + 0.5).toFixed(2)}`);
      if (pts.length > 1) s.append(shape("path", { d: "M" + pts.join("L"), class: `${kin(name)} ${look}` }));
    };
    line(t.born, "");
    if (t.pair) line(t.friend, "friend");
    if (lanes === 1) for (let y = 3 + w * 3; y < count; y += 14) {         // its letter, now and then, so that it does not hang on the colour alone
      if (top + y < t.born) continue;
      over.append(Object.assign(el("b", name[0], { className: kin(name) }), { style: `left:${x(top + y - t.born)}%;top:${((y + 0.5) / count) * 100}%` }));
    }
  });
  over.prepend(s);
  return { rows: el("div", "", { className: "chart" }, list, over), notes };
}
function tellHeight(age, period) {
  const r = age % period, h = r === 0 || r === Math.floor((period + 1) / 2) ? null : Math.round(100 * swing(r, period));
  return h === null ? "CROSSING" : `${h > 0 ? "UP" : "DOWN"} ${Math.abs(h)}`;
}

function paper(t) {
  const out = [heading(), el("p", t.pair ? "A CHART FOR TWO" : "A CHART FOR ONE", { className: "under" })];
  out.push(facts([["BORN", text(t.born)], ...(t.pair ? [["FRIEND BORN", text(t.friend)]] : []), ["THE DAY", text(t.day)], ["DAY OF YOUR LIFE", t.n.toLocaleString("en")]]));
  if (t.pair) out.push(part("YOU AND A FRIEND", ...t.pair.map((p) => wave(p.name, p.apart ? `ALWAYS ${p.gap}` : "ALWAYS IN STEP", p.text, [`YOU ${p.you}`, `FRIEND ${p.friend}`]))));
  out.push(part(t.pair ? "YOU, ON THE DAY" : "ON THE DAY", ...t.waves.map((w) => wave(w.name, w.says === "CROSSING" ? "CROSSING" : `${w.says}, ${w.state}`, w.text)), el("div", "", { className: "wave" }, el("h3", "ALL THREE TOGETHER"), el("p", t.together))));
  const c = chart(t), key = el("p", "", { className: "key" }, ...WAVES.map(([n, p]) => el("span", `${n} ${p} DAYS`, { className: kin(n) })));
  out.push(part("THE WAVES", key, ...(t.pair ? [el("p", "YOU ARE THE LINE. YOUR FRIEND IS THE DOTS.")] : [el("p", "B IS BODY, F IS FEELINGS, M IS MIND.")]),
    el("p", "", { className: "sides" }, el("span", "DATE"), el("span", "DOWN < > UP")), c.rows));
  if (c.notes.length) out.push(part("DAYS TO WATCH, IT SAYS", el("ol", "", { className: "notes" }, ...c.notes.map((x) => el("li", x)))));
  out.push(part("ONLY SUMS, SO THESE ARE SURE", facts([["NEXT CROSSING", t.cross === 1 ? "TOMORROW" : `IN ${days(t.cross)}`], ["NEXT BIRTHDAY", text(t.birthday)], ["ALL THREE START AGAIN", `IN ${days(t.again)}`], ["WHICH IS", text(t.day + t.again)]])));
  out.push(el("div", "", { className: "part end" }, el("p", "IT HAS BEEN TESTED, AND IT DOES NOT WORK."), el("p", "THANK YOU. PLEASE TEAR HERE.")));
  return out;
}

function draw(fresh) {
  const r = shown;
  for (const id of ["report", "move", "keep"]) $(id).hidden = !r;
  $("howto").hidden = !!r;
  $("sharing").hidden = $("copying").hidden = !r;
  if (!r) return;
  const t = tell(r.code), p = $("paper");
  $("title").textContent = r.asked || "Your chart";
  document.title = `${r.asked || "Your chart"}: BIORON for the Atari 2600`;
  $("asked").value = r.asked || "";
  p.replaceChildren(...paper(t));
  p.classList.remove("out");
  if (fresh) { void p.offsetWidth; p.classList.add("out"); }
  $("copied").textContent = "";
  $("before").disabled = t.day <= Math.max(t.born, t.friend ?? t.born);
  $("after").disabled = t.day >= LAST;
  $("today").disabled = t.day === now() || now() < Math.max(t.born, t.friend ?? t.born) || now() > LAST;
  $("birthday").disabled = t.birthday > LAST;
}

// Another day: the same people, and the same three digits of chance.
function go(day) {
  const c = parse(shown.code), code = link({ ...c, day }, [...shown.code.slice(0, 3)].map(Number));
  shown = { id: null, code, asked: shown.asked };
  history.replaceState(null, "", "#" + code);
  $("notice").hidden = true;
  draw();
}
$("before").onclick = () => go(parse(shown.code).day - 1);
$("after").onclick = () => go(parse(shown.code).day + 1);
$("today").onclick = () => go(now());
$("birthday").onclick = () => { const c = parse(shown.code); go(nextBirthday(c.born, c.day)); };
$("longer").onclick = () => { after += WEEKS; draw(); };

// ---------------------------------------------------------------- the shelf
function stock() {
  const all = box ? shelf.read(box, KEY).filter((r) => r && valid(r.code)) : [];
  $("none").hidden = all.length > 0;
  $("export").disabled = !all.length;
  $("list").replaceChildren(...all.map((r) => {
    const li = el("li"), d = el("div"), a = el("a", r.asked || about(r.code), { href: "#" + r.code });
    a.onclick = (e) => { e.preventDefault(); open(r); };
    d.append(a, el("small", (r.asked ? about(r.code) + ". " : "") + "Saved " + new Date(r.saved).toLocaleDateString()));
    const b = el("button", "Delete", { type: "button" });
    b.setAttribute("aria-label", "Delete " + (r.asked || about(r.code)));
    b.onclick = () => {
      const gone = shelf.take(box, KEY, r.id);
      if (shown && shown.id === r.id) shown.id = null;
      stock();
      if (gone) say(`Deleted: ${r.asked || about(r.code)}`, "Undo", () => { shelf.back(box, KEY, gone); if (shown && !shown.id && shown.code === r.code) shown.id = r.id; stock(); });
    };
    li.append(d, b);
    return li;
  }));
  return all;
}
function open(r) {
  shown = { ...r };
  history.pushState(null, "", "#" + r.code);
  $("notice").hidden = true;
  draw(true);
  scrollTo(0, 0);
  $("title").focus({ preventScroll: true });
}
function fromLink() {
  const t = location.hash.slice(1);
  shown = null;
  $("notice").hidden = true;
  if (/^\d+$/.test(t)) {
    if (valid(t)) shown = (box && shelf.read(box, KEY).find((r) => r.code === t)) || { id: null, code: t, asked: "" };
    else say("That link does not hold a chart this page knows. Try pointing the camera at the code again.");
  }
  draw(true);
}
$("keep").onsubmit = (e) => {
  e.preventDefault();
  try {
    shown = shelf.put(box, KEY, { ...shown, asked: $("asked").value });
    draw();
    stock();
    say("Saved on this device.");
  } catch { say("This browser will not store anything for this page, so the chart cannot be saved. You can still print it, or keep the link."); }
};
$("print").onclick = () => print();

// ---------------------------------------------------------------- a chart made here
if (now() <= LAST) $("day").value = iso(now());
const dates = ["born", "day", "friend"].map($);
const check = () => {
  const [born, day, friend] = dates.map((i) => fromIso(i.value));
  $("day").setCustomValidity(day < born ? "That is before your birthday." : day < friend ? "That is before your friend’s birthday." : "");
};
for (const i of dates) i.oninput = check;
$("lay").onsubmit = (e) => {
  e.preventDefault();
  const [born, day, friend] = dates.map((i) => fromIso(i.value));
  open({ id: null, code: link({ born, day, friend: isNaN(friend) ? null : friend }), asked: "" });
};

// ---------------------------------------------------------------- the archive
$("export").onclick = () => {
  const words = (r) => { const t = tell(r.code); return { ...t, born: iso(t.born), day: iso(t.day), friend: t.friend === null ? null : iso(t.friend), birthday: iso(t.birthday) }; };
  const a = el("a", "", { download: `bioron-charts-${iso(now())}.json` });
  a.href = URL.createObjectURL(new Blob([shelf.pack(KEY, stock(), words)], { type: "application/json" }));
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
};
$("import").onclick = () => $("file").click();
$("file").onchange = async () => {
  const f = $("file").files[0];
  $("file").value = "";
  if (!f) return;
  try {
    const n = shelf.merge(box, KEY, await f.text(), valid);
    stock();
    say(`${n.added} added` + (n.had ? `, ${n.had} already here` : "") + (n.bad ? `, ${n.bad} could not be read` : "") + ".");
  } catch { say("That file is not an archive from this page, or the browser will not store it. Nothing was changed."); }
};
$("copy").onclick = () => {
  const address = location.origin + location.pathname + "#" + shown.code, done = (t) => { $("copied").textContent = t; };
  if (!navigator.clipboard) return done("Copy the address at the top of the browser.");
  navigator.clipboard.writeText(address).then(() => done("Copied."), () => done("Copy the address at the top of the browser."));
};
addEventListener("hashchange", fromLink);
addEventListener("popstate", fromLink);
fromLink();
stock();
