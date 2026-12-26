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
