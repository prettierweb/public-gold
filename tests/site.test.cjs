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

// Opens the site at one address, in a context of its own.
async function open(hash) {
  const elements = new Map(), events = new Map(), errors = [], fetched = [], sets = {};
  function el(id) {
    if (!elements.has(id)) elements.set(id, {
      dataset: {}, value: "", style: {},
      addEventListener(type, fn) { events.set(id + ":" + type, fn); },
      querySelectorAll: () => [], querySelector: () => null,
      focus() { this.focused = true; },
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
  vm.runInNewContext(read("app.js"), {
    L, location,
    document: {
      fonts: el("fonts"), getElementById: el, querySelector: el,
      querySelectorAll: (selector) => links[selector] ? (sets[selector] ??= links[selector]()) : [],
    },
    fetch: async (name) => { fetched.push(name); return { ok: true, json: async () => JSON.parse(read(name)) }; },
    matchMedia: () => el("media"), addEventListener(type, fn) { events.set("window:" + type, fn); }, scrollTo() {},
    console: { error: (err) => errors.push(err.message) },
  });
  await new Promise(setImmediate);
  return {
    el, events, errors, fetched,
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

const data = (name) => JSON.parse(read(`data/${name}.json`));
const LAYERS = ["water", "grid", "dams", "nursing", "disaster"];
const count = (html, piece) => html.split(piece).length - 1;
const svg = (html) => html.match(/<svg class="chart".*?<\/svg>/gs) ?? [];
// Every bar in a chart: where it starts, how wide it is, and its color. Positions across are in percent.
const bars = (chart) => [...chart.matchAll(/<rect x="([\d.]+)%?" y="[\d.]+" width="([\d.]+)%" height="\d+" fill="(#[0-9A-F]{6})"/g)].map((m) => ({ x: +m[1], width: +m[2], fill: m[3] }));
const near = (a, b) => assert.ok(Math.abs(a - b) < 0.02, `${a} is not ${b}`);
const SLATE = "#536074", OCHRE = "#B45309";
const DM = 'href="https://x.com/prettierweb"', ISSUES = 'href="https://github.com/prettierweb/public-gold/issues"';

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
    const escaped = (t) => t.replaceAll("&", "&amp;").replaceAll("'", "&#39;").replaceAll('"', "&quot;");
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

for (const [hash, id] of [["#overview", "about"], ["#method", "method-about"]]) {
  test(`${hash} says who made this and how to reach them`, async () => {
    const page = await open(hash), about = page.el(id).innerHTML;
    assert.deepEqual(page.errors, []);
    for (const words of ["Built by one independent person, Kani", "using Claude, Gemini and GPT; not affiliated with any AI lab.", "off-the-record note", "never post private names or confidential files in a public issue", DM, ISSUES]) assert.ok(about.includes(words), words);
  });
}

test("the 3-pass check is linked from the front page and the methodology", async () => {
  const page = await open("#overview"), harness = "https://github.com/prettierweb/public-gold/blob/main/HARNESS.md";
  assert.ok(page.el("learned").innerHTML.includes(`<a href="${harness}" target="_blank" rel="noopener">Our 3-pass check</a>`));
  const method = read("index.html").split('id="view-method"')[1];
  assert.ok(method.includes(`<a href="${harness}">Our 3-pass check</a>`));
});

test("Condition 4A and 4B is linked from #overview and #audits", async () => {
  const url = "https://github.com/prettierweb/public-gold/blob/main/evals/open-world/OPEN-WORLD-BENCHMARK.md";
  const over = await open("#overview");
  assert.ok(over.el("learned").innerHTML.includes(url));
  assert.ok(over.el("learned").innerHTML.includes("0 of 24 unproven headlines were approved"));
  const audits = await open("#audits");
  assert.ok(audits.el("evals").innerHTML.includes("Three tests for AI agents"));
  assert.ok(audits.el("evals").innerHTML.includes(url));
  assert.ok(audits.el("evals").innerHTML.includes("8 of 8 for Opus 5.6, GPT-6.3 Astra and Gemini Helium; 7 of 8 for Sonnet 5.6"));
});

test("no em or en dashes in anything the site serves", () => {
  for (const name of ["index.html", "app.js", "styles.css", ...["site", "ledger", "base", "detail", ...LAYERS].map((n) => `data/${n}.json`)]) assert.doesNotMatch(read(name), /[\u2013\u2014]/, name);
});
