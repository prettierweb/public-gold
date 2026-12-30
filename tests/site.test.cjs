// Runs the real docs/app.js against the checked-in data, with small stand-ins for the page and the map library.
// Needs Node 22 or newer and nothing else: node --test tests/site.test.cjs
// This covers clicks, addresses and the HTML the app writes. It does not cover layout or what a screen reader says.
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const test = require("node:test");

const read = (name) => fs.readFileSync(path.join(__dirname, "..", "docs", name), "utf8");
const names = (html, attribute) => [...html.matchAll(new RegExp(`${attribute}="([^"]+)"`, "g"))].map((m) => m[1]);

// One link in a set such as #layers. It remembers its attributes the way a page does: always as text.
function link(key, name) {
  const attributes = new Map();
  return {
    dataset: { [key]: name },
    setAttribute(k, v) { attributes.set(k, String(v)); },
    removeAttribute(k) { attributes.delete(k); },
    toggleAttribute(k, on) { if (on) attributes.set(k, ""); else attributes.delete(k); },
    getAttribute: (k) => attributes.get(k) ?? null,
    hasAttribute: (k) => attributes.has(k),
  };
}

// Opens the site at one address, in a context of its own. change can edit a data file on its way in.
async function open(hash, change = (name, body) => body) {
  const elements = new Map(), events = new Map(), errors = [], fetched = [], sets = {};
  function el(id) {
    if (!elements.has(id)) elements.set(id, {
      dataset: {}, value: "", style: {},
      addEventListener(type, fn) { events.set(id + ":" + type, fn); },
      querySelectorAll: () => [], querySelector: () => null,
      focus() { this.focused = true; },
      scrollIntoView(how) { this.scrolled = how; },
      getBoundingClientRect: () => ({ top: 0, bottom: 0, left: 0, right: 0 }),
    });
    return elements.get(id);
  }
  // The map library starts up even in table mode. Only its chainable calls are needed.
  const L = new Proxy(function () {}, { get: () => L, apply: () => L, construct: () => L });
  const location = { hash, href: "https://example.test/" };
  // The section links come from index.html, and the layer links from what the app wrote.
  const links = {
    "[data-nav]": () => names(read("index.html"), "data-nav").map((name) => link("nav", name)),
    "#layers a": () => names(el("layers").innerHTML, "data-layer").map((name) => link("layer", name)),
  };
  const document = {
    fonts: el("fonts"), getElementById: el, querySelector: el,
    querySelectorAll: (selector) => links[selector] ? (sets[selector] ??= links[selector]()) : [],
  };
  vm.runInNewContext(read("app.js"), {
    L, location, document,
    fetch: async (name) => { fetched.push(name); return { ok: true, json: async () => change(name, JSON.parse(read(name))) }; },
    DOMParser: class { parseFromString(html) { return { body: { textContent: html.replace(/<[^>]+>/g, "") } }; } },
    matchMedia: () => el("media"), addEventListener(type, fn) { events.set("window:" + type, fn); }, scrollTo() {}, innerHeight: 900,
    console: { error: (err) => errors.push(err.message) },
  });
  await new Promise(setImmediate);
  return {
    el, events, errors, fetched, document, html: () => [...elements.values()].map((e) => e.innerHTML ?? "").join("\n"),
    async go(next) { location.hash = next; await events.get("window:hashchange")(); },
    nav: () => sets["[data-nav]"], layers: () => sets["#layers a"],
    rows: () => (el("table").innerHTML.match(/<tr data-id=/g) || []).length,
  };
}

// Exactly one link says it is current, with the right word. The rest have no such attribute, because the styles match any value.
function current(set, key, name, word) {
  assert.ok(set.length >= 5);
  assert.deepEqual(set.filter((a) => a.hasAttribute("aria-current")).map((a) => [a.dataset[key], a.getAttribute("aria-current")]), [[name, word]]);
}

const data = (name) => JSON.parse(read(`data/${name}.json`));
const LAYERS = ["water", "grid", "dams", "nursing", "disaster"];
const count = (html, piece) => html.split(piece).length - 1;
const svg = (html) => html.match(/<svg class="chart".*?<\/svg>/gs) ?? [];
// Every bar in a chart: where it starts, how wide it is, and its color. Positions across are in percent.
const bars = (chart) => [...chart.matchAll(/<rect x="([\d.]+)%?" y="[\d.]+" width="([\d.]+)%" height="\d+" fill="(#[0-9A-F]{6})"/g)].map((m) => ({ x: +m[1], width: +m[2], fill: m[3] }));
const near = (a, b) => assert.ok(Math.abs(a - b) < 0.02, `${a} is not ${b}`);
const SLATE = "#536074", OCHRE = "#B45309";
const DM = 'href="https://x.com/prettierweb"', ISSUES = 'href="https://github.com/prettierweb/public-gold/issues"';

test("Show them brings back hidden search results", async () => {
  const page = await open("#atlas/dams/table");
  assert.deepEqual(page.errors, []);
  const table = page.el("table"), q = page.el("q");
  q.value = "Texas";
  page.events.get("q:input")();
  assert.match(table.innerHTML, /data-act="reveal">Show them/);
  assert.equal(page.el("csv").disabled, true);
  page.events.get("table:click")({ target: { closest: (selector) => selector === '[data-act="reveal"]' } });
  assert.equal(page.rows(), 71);  // 70 dams in Texas, and one in Texas County, Missouri
  assert.match(table.innerHTML, /data-id="MO32088"/);
  assert.doesNotMatch(table.innerHTML, /data-act="reveal"/);
  assert.equal(page.el("csv").disabled, false);
  assert.equal(q.focused, true);
  assert.equal(q.value, "Texas");
});

// ---------- the five tabs

const INDEX = read("index.html");
const view = (id) => INDEX.split(`id="view-${id}"`)[1].split(/<section id="view-|<p id="fail"/)[0];
const GH = "https://github.com/prettierweb/public-gold/blob/main/";
const register = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "audits", "index.json"), "utf8"));
const escaped = (t) => t.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll("'", "&#39;").replaceAll('"', "&quot;");

test("five tabs, in order, and each opens one view", async () => {
  const nav = [...INDEX.split('aria-label="Sections"')[1].split("</nav>")[0].matchAll(/<a href="([^"]+)" data-nav="([^"]+)">([^<]+)<\/a>/g)].map((m) => m.slice(1));
  assert.deepEqual(nav, [["#overview", "overview", "Overview"], ["#audits", "audits", "Audits"], ["#atlas/water", "atlas", "Maps"], ["#ledger", "ledger", "Corrections"], ["#method", "method", "How we check"]]);
  for (const [hash, name] of [...nav, ["", "overview"], ["#evals", "method"], ["#audits/7", "audits"], ["#ledger/t01", "ledger"], ["#atlas/dams/table", "atlas"], ["#nowhere", "overview"]]) {
    const page = await open(hash.replace("water", "water/table"));
    assert.deepEqual(page.errors, [], hash);
    assert.deepEqual(nav.map(([, v]) => v).filter((v) => !page.el("view-" + v).hidden), [name], hash);
    current(page.nav(), "nav", name, "page");
  }
});

test("each thing has one home", async () => {
  const over = await open("#overview"), audits = await open("#audits");
  assert.equal(count(INDEX, "About and private contact"), 1);
  assert.ok(view("method").includes('id="about"') && !view("overview").includes('id="about"'));
  assert.equal(count(INDEX, 'id="evals"'), 1);
  // No scores and no table of audits on the front page, and no scores next to the audits.
  const front = view("overview") + ["standing", "walk", "walk-links", "leads", "maps", "door-checks-say"].map((id) => over.el(id).innerHTML ?? "").join("") + over.el("standing").textContent;
  assert.doesNotMatch(front, /<table|Active tracker|12 of 12|Haiku|off-the-record/);
  assert.doesNotMatch(view("audits") + audits.el("audit-list").innerHTML, /Three tests|12 of 12|Haiku|benchmark/i);
  assert.equal(over.el("tracker").innerHTML, undefined);
  assert.equal("tracker" in data("site"), false);
});

test("who does what is said the way the README says it", () => {
  const readme = fs.readFileSync(path.join(__dirname, "..", "README.md"), "utf8");
  const who = readme.match(/^Claude does most of the research\..+$/m)[0];
  assert.match(who, /Gemini gave one review of the project's direction and takes our agent tests\. A person decides what gets sent\.$/);
  for (const id of ["overview", "method"]) assert.ok(view(id).includes(who), id);
  assert.doesNotMatch(INDEX + read("app.js"), /cross-examine|Claude Opus 5\.6 did the research|using Claude, Gemini and GPT/);
  assert.ok(readme.includes("When the evidence holds up, we draft one short letter to the office that can act, and track what happens."));
  assert.ok(view("overview").includes("When the evidence holds up, we draft one short letter to the office that can act, and track what happens."));
});

test("the front page counts the audits, walks through one, and has three doors", async () => {
  const page = await open("#overview"), front = view("overview");
  assert.equal(page.el("standing").textContent, "10 audits: 1 sent, 1 ready to send, 5 drafts, 3 parked \u00b7 5 mapped \u00b7 none confirmed by an outside expert");
  const walk = page.el("walk").innerHTML;
  assert.equal(count(walk, "<li>"), 4);
  for (const words of ["states have until January 1", "page for 2027 leaves that date out", "On December 23, 2026 we wrote to the state", "both replied the same day, and we are waiting for public word"]) assert.ok(walk.includes(words), words);
  assert.deepEqual(names(page.el("walk-links").innerHTML, "href"), ["#audits/2", GH + "audits/02-food/README.md", GH + "RESULTS.md"]);
  assert.equal(count(front, "<section aria-labelledby=\"door-"), 3);
  assert.deepEqual(names(page.el("maps").innerHTML, "href"), LAYERS.map((id) => "#atlas/" + id));
  for (const to of ["#audits", GH + "RESULTS.md", "#ledger", "#evals", GH + "HARNESS.md"]) assert.ok(front.includes(`href="${to}"`), to);
  assert.equal(page.el("n-entries").textContent, 69);
});

// ---------- audits

test("every audit is one row that holds what the register says", async () => {
  const page = await open("#audits"), html = page.el("audit-list").innerHTML, rows = html.split('<details class="audit"').slice(1);
  assert.deepEqual(page.errors, []);
  assert.deepEqual(page.fetched, ["data/site.json"]);
  assert.match(html, /Active <span>7<\/span>.+Parked <span>3<\/span>/s);
  assert.deepEqual(rows.map((r) => +r.match(/^ id="audit-(\d+)"/)[1]), register.map((a) => a.n));
  assert.ok(html.indexOf('id="audit-10"') < html.indexOf('id="group-parked"') && html.indexOf('id="group-parked"') < html.indexOf('id="audit-6"'));
  register.forEach((a, i) => {
    const row = rows[i], [top, body] = row.split("</summary>");
    for (const k of ["name", "review_status", "summary"]) assert.ok(top.includes(escaped(a[k])), `${a.name}: ${k}`);
    for (const k of ["summary", "what_it_does_not_show", "ask", "outreach_state", "outcome", "next_date", "next_why", ...(a.why_parked ? ["why_parked"] : [])]) assert.ok(body.includes(escaped(a[k])), `${a.name}: ${k}`);
    for (const x of a.letters) assert.ok(body.includes(`<a href="${GH}${x.path}" target="_blank" rel="noopener">${x.label}</a>`), x.label);
    assert.ok(body.includes(`<a href="${GH}audits/${a.slug}/README.md" target="_blank" rel="noopener">Read full audit on GitHub</a>`));
    assert.equal(body.includes(`<a href="#atlas/${a.layer}">Open map</a>`), Boolean(a.layer));
    assert.equal(body.includes(", not sent</dt>"), !a.review_status.startsWith("Sent"), a.name);
  });
  assert.equal(count(html, "Open map"), 5);
  assert.ok(!page.el("audit-7").open);
});

test("#audits/7 opens the power grid audit, with both letters", async () => {
  const page = await open("#audits/7"), row = page.el("audit-7");
  assert.deepEqual(page.errors, []);
  assert.equal(row.open, true);
  assert.equal(row.scrolled.block, "start");
  assert.ok(!page.el("audit-2").open);
  const html = page.el("audit-list").innerHTML.split('id="audit-7"')[1].split("</details>")[0];
  assert.ok(html.includes(">Letters, not sent</dt>"));
  assert.ok(html.includes(`href="${GH}outreach/oregon-ue473-pge.md"`) && html.includes(`href="${GH}outreach/new-mexico-26-0000205-pnm.md"`));
  assert.equal(page.document.title, "Audit 7, Power grid | Public Gold");
  await page.go("#audits/2");
  assert.equal(page.el("audit-2").open, true);
  await page.go("#audits/99");  // not an audit: the list, and no error
  assert.deepEqual(page.errors, []);
  assert.equal(page.document.title, "All 10 audits | Public Gold");
});

// ---------- maps

test("the maps page says what it leaves out, and a phone reads the limit before the map", () => {
  const atlas = view("atlas"), at = (piece) => { const i = atlas.indexOf(piece); assert.ok(i > 0, piece); return i; };
  assert.ok(at("Five separate investigations with geographic data. The other five audits have no map.") < at('id="layers"'));
  assert.ok(at('id="layers"') < at('id="glance"') && at('id="glance"') < at('id="map"'));
  const [wide, phone] = read("styles.css").split("@media (max-width: 768px) {");
  assert.match(wide, /^\.glance \{ display: none; \}/m);
  assert.match(phone, /^ {2}\.glance \{ display: block;/m);
});
for (const [id, n] of [["water", 4], ["grid", 7], ["dams", 8], ["nursing", 9], ["disaster", 10]]) {
  test(`the ${id} map leads back to Audit ${n}`, async () => {
    const page = await open(`#atlas/${id}/table`), rail = page.el("rail").innerHTML, glance = page.el("glance").innerHTML, d = data(id);
    assert.ok(rail.includes(`<a href="#audits/${n}">Part of Audit ${n}</a> <span>${register.find((a) => a.n === n).name}</span>`));
    assert.ok(rail.indexOf("Part of Audit") < rail.indexOf("<h1>"));
    assert.equal(register.find((a) => a.n === n).layer, id);
    assert.equal(glance, `<b>${escaped(d.glance[0])}</b> <span>${escaped(`${d.status}. ${d.glance[1]}`)}</span>`);
    assert.ok(d.glance[0].length <= 42, "one line on a phone");
    assert.match(glance, /not|may/);  // it carries a limit, not only a title
  });
}

// ---------- corrections

const entries = (page) => names(page.el("entries").innerHTML, 'article class="[^"]*" id');
const pick = (page, kind) => page.events.get("kinds:click")({ target: { closest: () => ({ dataset: { kind } }) } });

test("corrections open on our own 69 entries, and the agency traps are a list of their own", async () => {
  const page = await open("#ledger"), L = data("ledger"), kinds = page.el("kinds").innerHTML;
  assert.deepEqual(page.errors, []);
  assert.deepEqual([...kinds.matchAll(/data-kind="(\w+)">([^<]+)</g)].map((m) => m.slice(1)), [["audits", "All audit entries 69"], ["claim", "Wrong claims 62"], ["omission", "Notes 7"], ["trap", "Traps in agency files 12"]]);
  assert.deepEqual(entries(page), L.entries.map((e) => "entry-" + e.id));
  assert.equal(entries(page).length, 69);
  assert.equal(page.el("ledger-title").textContent, "What we got wrong");
  assert.match(page.el("ledger-why").textContent, /^Only Audits 1 to 6 and our own scripts appear here\..+does not mean they are error-free\.$/);
  assert.ok(page.el("topic").innerHTML.includes("Oklahoma water") && !page.el("topic").innerHTML.includes("EIA"));
  pick(page, "claim"); assert.equal(entries(page).length, 62);
  pick(page, "omission"); assert.equal(entries(page).length, 7);
  pick(page, "trap");
  assert.deepEqual(entries(page), L.traps.map((t) => "entry-" + t.id));
  assert.equal(page.el("ledger-title").textContent, "What agency files can hide");
  assert.equal(page.el("caught").disabled, true);
  assert.ok(page.el("topic").innerHTML.includes("EIA") && !page.el("topic").innerHTML.includes("Oklahoma water"));
  assert.doesNotMatch(INDEX + read("app.js") + JSON.stringify(L), /synthetic trap/i);
});

test("a link to a trap opens the traps, and a link to a correction goes back", async () => {
  const page = await open("#ledger/t01"), L = data("ledger"), hit = () => page.el("entries").innerHTML.match(/<article class="entry hit" id="entry-(\w+)"/)?.[1];
  assert.deepEqual(page.errors, []);
  assert.equal(entries(page).length, 12);
  assert.equal(hit(), "t01");
  assert.ok(page.el("entry-t01").scrolled);
  for (const e of [L.entries[0], L.entries.find((x) => x.kind === "omission"), L.traps[11], L.entries.at(-1)]) {
    await page.go("#ledger/" + e.id);
    assert.equal(hit(), e.id);
    assert.equal(entries(page).length, e.kind === "trap" ? 12 : 69);
  }
  await page.go("#ledger/t12");
  await page.go("#ledger");  // the tab always opens on our own mistakes
  assert.equal(entries(page).length, 69);
  assert.deepEqual(page.errors, []);
});

test("a search says when the match is in the other list", async () => {
  const page = await open("#ledger"), q = page.el("lq");
  q.value = "Dominion";
  page.events.get("lq:input")();
  assert.match(page.el("lcount").innerHTML, /1 more match is in the agency traps\. <button type="button" data-act="cross">Show it<\/button>/);
  page.events.get("lcount:click")({ target: { closest: () => ({ dataset: { act: "cross" } }) } });
  assert.deepEqual(entries(page), ["entry-t12"]);
  assert.equal(q.value, "Dominion");
});

// ---------- text from a data file is never read as HTML

test("markup inside the data shows up as text on every tab", async () => {
  const BAD = '<img src=x onerror="alert(1)">', skip = ["id", "layer", "group", "kind", "review_status", "url", "n", "audit_n"];
  const spoil = (v, key) => skip.includes(key) ? v : typeof v === "string" ? v + BAD : Array.isArray(v) ? v.map((x) => spoil(x)) : v && typeof v === "object" ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, spoil(x, k)])) : v;
  const change = (name, body) => {
    const parts = name === "data/site.json" ? ["audits", "example", "evals", "leads", "layers"] : name === "data/grid.json" ? ["title", "status", "headline", "glance", "brief", "notes", "expert", "actions", "links", "legend", "dates", "chart"] : [];
    for (const k of parts) body[k] = k === "legend" ? body[k].map((l) => ({ ...l, label: l.label + BAD })) : spoil(body[k], k);
    return body;
  };
  for (const [hash, least] of [["#overview", 10], ["#audits/7", 80], ["#atlas/grid/table", 20], ["#evals", 25]]) {
    const page = await open(hash, change), html = page.html();
    assert.deepEqual(page.errors, [], hash);
    assert.doesNotMatch(html, /<img/, hash);
    assert.ok(count(html, "&lt;img src=x onerror=&quot;alert(1)&quot;&gt;") >= least, `${hash}: ${count(html, "&lt;img")}`);
  }
});

// ---------- how we check

test("#evals opens How we check at the AI tests, with every condition", async () => {
  const page = await open("#evals"), html = page.el("evals-body").innerHTML;
  assert.deepEqual(page.errors, []);
  assert.equal(page.el("view-method").hidden, false);
  assert.equal(page.el("evals").scrolled.block, "start");
  for (const words of ["12-task Public-Data Traps", "Conditions 1 to 3", "Condition 4A and 4B", "0 of 24 unproven headlines were approved", "8 of 8 for Opus 5.6, GPT-6.3 Astra and Gemini Helium; 7 of 8 for Sonnet 5.6", "What these tests do not show", "it is one of the models tested", "is untested"]) assert.ok(html.includes(words), words);
  for (const file of ["evals/README.md", "evals/PUBLIC-DATA-TRAPS.md", "evals/haystack/HAYSTACK-BENCHMARK.md", "evals/open-world/OPEN-WORLD-BENCHMARK.md"]) assert.ok(html.includes(`href="${GH}${file}"`), file);
  assert.deepEqual([...html.matchAll(/<th scope="col">([^<]+)</g)].map((m) => m[1]), ["Model", "Small files", "Full size", "Messy archive"]);
  assert.equal(count(html, '<th scope="row">'), 6);
  await page.go("#overview");
  page.el("evals").scrolled = null;
  await page.go("#evals");  // from inside the site it rides there, and the keyboard follows
  assert.equal(page.el("evals").scrolled.behavior, "smooth");
  assert.equal(page.el("evals").focused, true);
  page.el("evals").scrolled = null;
  await page.go("#method");
  assert.equal(page.el("evals").scrolled, null);
});

test("How we check keeps the method, the sources and the one way to reach us", async () => {
  const page = await open("#method"), method = view("method");
  assert.deepEqual(page.errors, []);
  assert.equal(count(page.el("checks").innerHTML, '<th scope="row">'), 5);
  for (const words of ["Three passes", "How the AI is tested", "Status labels", "Ready to send", "Confirmed", "Likely", "Limits", "Mistakes stay visible", "SHA-256", "About and private contact", "Credits and licenses"]) assert.ok(method.includes(words), words);
  assert.ok(page.el("claims").innerHTML.includes(`<a href="${GH}claims.json" target="_blank" rel="noopener">claims.json</a> lists 52 claims across all 10 audits`));
  assert.ok(page.el("inputs").innerHTML.includes("claims.json") && page.el("inputs").innerHTML.includes("audits/index.json"));
  const about = method.split('id="about"')[1].split("</dl>")[0];
  for (const words of ["Built by one independent person, Kani", "not affiliated with any AI lab", "off-the-record note", "never post private names or confidential files", DM, ISSUES]) assert.ok(about.includes(words), words);
  assert.ok(method.includes(`<a href="${GH}HARNESS.md">Our 3-pass check</a>`));
});

// ---------- the maps, as before

test("one link in each set says where you are", async () => {
  const page = await open("#atlas/dams/table");
  current(page.nav(), "nav", "atlas", "page");
  current(page.layers(), "layer", "dams", "true");
  await page.go("#atlas/grid/table");
  current(page.nav(), "nav", "atlas", "page");
  current(page.layers(), "layer", "grid", "true");
  await page.go("#audits");
  current(page.nav(), "nav", "audits", "page");
  assert.equal(page.el("view-atlas").hidden, true);
  assert.deepEqual(page.errors, []);
});

for (const name of ["constructor", "__proto__", "toString", "nowhere"]) {
  test(`a layer called ${name} opens water`, async () => {
    const page = await open(`#atlas/${name}/table`), water = JSON.parse(read("data/water.json"));
    assert.deepEqual(page.errors, []);
    assert.equal(page.el("view-atlas").dataset.layer, "water");
    assert.equal(page.rows(), water.records.filter((r) => !water.startHidden.includes(r.cls)).length);
    assert.deepEqual(page.fetched, ["data/site.json", "data/water.json", "data/base.json"]);
    assert.equal(page.el("fail").hidden, true);
  });
}

test("a real layer still opens itself", async () => {
  const page = await open("#atlas/grid/table");
  assert.deepEqual(page.errors, []);
  assert.equal(page.el("view-atlas").dataset.layer, "grid");
  assert.ok(page.fetched.includes("data/grid.json") && !page.fetched.includes("data/water.json"));
});

// %254D is %4D encoded a second time. It stays an unknown record: an address is decoded once.
for (const [address, shown] of [["water/table/%zz", "%zz"], ["water/table/%25", "%"], ["dams/table/%254DO32088", "%4DO32088"]]) {
  test(`${address} names a record we do not have`, async () => {
    const page = await open("#atlas/" + address);
    assert.deepEqual(page.errors, []);
    assert.equal(page.el("fail").hidden, true);
    assert.ok(page.el("rail").innerHTML.includes(`Record ${shown} is not in this layer. Showing the layer summary instead.`));
  });
}

test("an encoded record ID opens that record", async () => {
  const page = await open("#atlas/dams/table/%4DO32088");
  assert.deepEqual(page.errors, []);
  assert.match(page.el("table").innerHTML, /<tr data-id="MO32088" aria-selected="true">/);
  assert.doesNotMatch(page.el("rail").innerHTML, /is not in this layer/);
});

// ---------- charts, contact and expert questions

test("the power grid chart draws all eight utilities from one zero line", async () => {
  const page = await open("#atlas/grid/table"), rail = page.el("rail").innerHTML, grid = data("grid");
  assert.deepEqual(page.errors, []);
  const [chart, ...others] = svg(rail);
  assert.equal(others.length, 0);
  const rows = grid.chart.rows, drawn = bars(chart);
  assert.deepEqual(rows.map((r) => r.id), ["AESIndiana", "EntergyTexas", "PGE", "PNM", "PortlandGeneralElectric", "EntergyMississippi", "NevadaPower", "ComEd"]);
  assert.equal(drawn.length, 16);
  assert.ok(chart.includes(">-4.0%</text>") && chart.includes(">-46.0%</text>"));
  const zero = +chart.match(/<line class="zero" x1="([\d.]+)%"/)[1], scale = drawn[0].width / rows[0].change[0];
  rows.forEach((r, i) => {
    const record = grid.records.find((x) => x.id === r.id);  // the chart, the table and the panel say the same thing
    assert.deepEqual(r.change.map((v) => +v.toFixed(1)), [record.t[3], record.t[7]]);
    r.change.forEach((v, n) => {
      const b = drawn[2 * i + n];
      assert.equal(b.fill, [SLATE, OCHRE][n]);
      near(b.width, Math.abs(v) * scale);
      near(v > 0 ? b.x : b.x + b.width, zero);  // rises go right of zero, falls go left
      assert.ok(chart.includes(`>${v > 0 ? "+" : ""}${v.toFixed(1)}%</text>`));
    });
    assert.ok(chart.includes(`href="#atlas/grid/${r.id}"`));
  });
  assert.ok(rail.includes("Using BLS transformer prices instead of CPI: the 7 rose +35% to +147%; ComEd fell 31%. Portland includes $184.2M in 2024 energy storage (+108.9% CPI without it)."));
  assert.ok(rail.includes("Eight chosen examples, not a national trend."));
  assert.ok(rail.includes("Does not prove causation or waste."));
  assert.ok(rail.indexOf(chart) < rail.indexOf("The gap"));
});

test("a chart row opens its utility and keeps the table open", async () => {
  const page = await open("#atlas/grid/table");
  let stopped = 0;
  const click = (extra) => page.events.get("rail:click")({ preventDefault() { stopped++; }, target: { closest: (s) => s === "a[data-id]" ? { dataset: { id: "PNM" } } : null }, ...extra });
  click({ ctrlKey: true });  // a new tab is the browser's job
  assert.equal(stopped, 0);
  click();
  assert.equal(stopped, 1);
  await page.events.get("window:hashchange")();
  assert.match(page.el("rail").innerHTML, /<h1[^>]*>Public Service Company of New Mexico<\/h1>/);
  assert.equal(page.el("table").hidden, false);
});

for (const [id, ...says] of [
  ["PortlandGeneralElectric", "$184.2 million of energy storage in 2024", "Without storage, additions rose 108.9%, from $240 to $501", "Nobody here has opened the original", "Additions up 66.4%"],
  ["PNM", "Most of the increase is recent", "Additions were only 5.0% higher in 2019-21 than in 2013-16", "Additions up 74.1%"],
  ["ComEd", "Additions down 30.9%", "down 4.0%", "down 46.0%"],
]) {
  test(`the ${id} panel matches the updated audit`, async () => {
    const page = await open(`#atlas/grid/table/${id}`), rail = page.el("rail").innerHTML;
    assert.deepEqual(page.errors, []);
    for (const words of says) assert.ok(rail.includes(words), words);
  });
}

test("the nursing home chart puts both lists on one scale", async () => {
  const page = await open("#atlas/nursing/table"), rail = page.el("rail").innerHTML;
  assert.deepEqual(page.errors, []);
  const [chart, ...others] = svg(rail), drawn = bars(chart);
  assert.equal(others.length, 0);
  assert.deepEqual(drawn.map((b) => b.fill), [SLATE, SLATE, OCHRE]);
  const [then, zero, more] = drawn;
  near(then.width, 100);
  near(zero.width, 26900 / 1013);
  near(more.width, 35700 / 1013);
  near(more.x, zero.x + zero.width);
  for (const n of ["1,013", "269", "357", "626"]) assert.ok(chart.includes(`<tspan class="big">${n}</tspan>`), n);
  // The top bar is one group and the bottom bar is two, so the page has to name what the top one leaves out.
  assert.ok(rail.includes("In late 2022, 804 more homes had short days that the alert did not count either."));
  for (const words of ["Counts reconstructed from public CMS staffing files (not actual alert lists).", "Adding 357 homes would raise today&#39;s 269-home zero-hour count by 132.7%", "from 26.5% of homes in Sep 2022 to 16.1% in Sep 2026", "June 2025 to June 2026 ticked up, from 12.5% to 14.1%", "We found no national count of inspector vacancies after 2022&#39;s 29% average"]) assert.ok(rail.includes(words), words);
});

for (const id of LAYERS) {
  test(`the ${id} layer asks its own expert question`, async () => {
    const page = await open(`#atlas/${id}/table`), rail = page.el("rail").innerHTML, { ask, care } = data(id).expert;
    assert.deepEqual(page.errors, []);
    const block = rail.match(/<section class="ask"[^>]*>.*?<\/section>/s)[0];
    assert.equal(count(rail, "Expert check needed"), 1);
    assert.match(rail, /No outside expert has checked this\. <button type="button" data-act="ask">Are you one\?<\/button>/);
    assert.ok(rail.indexOf('class="legend"') < rail.indexOf('class="ask"'));  // the map key comes first
    assert.match(ask, /^If you (work|engineer).+\?$/);
    const audit = fs.readFileSync(path.join(__dirname, "..", ...data(id).actions[0].url.split("/blob/main/")[1].split("/")), "utf8");
    assert.ok(audit.replaceAll("`", "").includes(`**Expert check needed:** ${ask} Send notes privately`));  // word for word
    for (const piece of [escaped(ask), escaped(care), DM, ISSUES]) assert.ok(block.includes(piece), piece);
  });
}
test("the five expert questions differ", () => assert.equal(new Set(LAYERS.map((id) => data(id).expert.ask)).size, 5));

test("the front page shows two charts that open their maps", async () => {
  const page = await open("#overview"), leads = page.el("leads").innerHTML;
  assert.deepEqual(page.errors, []);
  assert.deepEqual(page.fetched, ["data/site.json"]);  // the charts come with the page
  assert.deepEqual(names(leads, "href"), ["#atlas/grid", "#atlas/nursing"]);
  const [grid, nursing] = svg(leads);
  assert.equal(bars(grid).length, 16);
  assert.equal(bars(nursing).length, 3);
  for (const words of ["+241%", "+86%", "+125%", "+41%", "+82%", "-4%", "-46%"]) assert.ok(grid.includes(`>${words}</text>`), words);
  assert.ok(!grid.includes("+83%"));  // 82.49 is 82, not 82.5 rounded again
  assert.match(grid, /role="img" aria-label="AES Indiana: [^"]+ComEd, Illinois: [^"]+-46\.0%"/);
  for (const words of ["Eight chosen examples, not a national trend. Does not prove causation or waste.", "804 more homes had short days", "It does not show that a home broke a rule. We name no homes."]) assert.ok(leads.includes(words), words);
  for (const id of ["grid", "nursing"]) assert.deepEqual(data("site").leads.find((l) => l.layer === id).chart.rows, data(id).chart.rows);
});

test("no em or en dashes in anything the site serves", () => {
  for (const name of ["index.html", "app.js", "styles.css", ...["site", "ledger", "base", "detail", ...LAYERS].map((n) => `data/${n}.json`)]) assert.doesNotMatch(read(name), /[\u2013\u2014]/, name);
});
