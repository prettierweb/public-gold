/* Public Gold explorer. Plain JavaScript, no build step.
   Addresses: #overview (also with no address), #audits[/<audit number>], #atlas/<layer>[/table][/<record, state or county id>],
   #ledger[/<entry or trap id>], #method, and #evals, which is a part of #method */
(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmt = new Intl.NumberFormat("en-US", { maximumFractionDigits: 1 });
  const one = new Intl.NumberFormat("en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" ");
  const VIEWS = ["overview", "audits", "atlas", "ledger", "method"];
  const phone = matchMedia("(max-width: 768px)");
  const touch = matchMedia("(pointer: coarse)");
  const calm = matchMedia("(prefers-reduced-motion: reduce)");

  const INK = "#181817", OCHRE = "#B45309", SLATE = "#64748B", PAPER = "#F7F6F2", WHITE = "#FFFFFF", LAND = "#FBFAF7";
  // One spec draws the map mark or shading, the legend mark and the table mark. The first class with a visible record shades a state or county.
  const MARKS = {
    water: {
      gap: { r: 9, fill: OCHRE, stroke: WHITE, w: 1.5 },
      conditional: { r: 7.5, fill: PAPER, stroke: OCHRE, w: 3.4 },
      buyer: { r: 4.5, fill: INK, stroke: WHITE, w: 1 },
      quiet: { r: 4, fill: PAPER, stroke: INK, w: 1.3 },
      funded: { r: 7, fill: SLATE, stroke: WHITE, w: 1.5 },
      fbuyer: { r: 4, fill: SLATE, stroke: WHITE, w: 1 },
      fquiet: { r: 3.6, fill: PAPER, stroke: SLATE, w: 1.3 },
    },
    grid: {
      held: { box: true, fill: "#E8BE98", stroke: OCHRE },
      outlier: { box: true, fill: "#C3CBD6", stroke: SLATE },
      other: { box: true, fill: "#E9E4D6", stroke: "#B9B4A7" },
      aside: { box: true, fill: "#F3F0E7", stroke: "#C9C5BA" },
    },
    dams: {
      listed_no: { box: true, fill: "#E2AC7E", stroke: OCHRE },
      gone: { box: true, fill: "#C3CBD6", stroke: SLATE },
      aside: { box: true, fill: "#DDE1E7", stroke: "#8491A3" },
      fed_only: { box: true, fill: "#E9E4D6", stroke: "#B9B4A7" },
    },
    nursing: {
      separate: { box: true, fill: "#E2AC7E", stroke: OCHRE },
      pooled: { box: true, fill: "url(#hatch)", stroke: "#B9B4A7" },  // the hatch is drawn in index.html
      pool: { box: true, fill: "url(#hatch)", stroke: "#8A8576" },
    },
    disaster: {
      nebraska: { box: true, fill: "#F0D2B6", stroke: "#CF9A6C" },
      other: { box: true, fill: "#D3D9E1", stroke: "#9DA9B9" },
      city: { r: 7, fill: OCHRE, stroke: WHITE, w: 1.6 },
    },
  };
  const SHADES = { 1: "#F2D8C0", 2: "#E2AC7E", 4: "#CB7B3B" };  // three steps, light to dark. Each layer says what they mean
  const GROUPS = {
    grid: { held: "Additions and outage minutes both rose", outlier: "Additions about flat, outage minutes fell", other: "Other utilities, first pass only", aside: "Not comparable" },
    dams: { listed_no: "State inventory lists No", gone: "Set aside: drained, breached or failed", aside: "Set aside: other reasons", fed_only: "Federal list only, not checked" },
    disaster: { nebraska: "Grant recorded as ending in 2027", other: "Recorded as ending in 2027" },
  };

  const cache = {};
  const get = (name) => (cache[name] ??= fetch(`data/${name}.json`).then((r) => {
    if (!r.ok) throw new Error(`data/${name}.json: ${r.status}`);
    return r.json();
  }).catch((err) => { delete cache[name]; throw err; }));

  let site, base, map, group, ring, focusShape, labelPane, canvas, detailLines;
  let shown = null, mapped = null;  // the layer in the rail, and the layer drawn on the map
  let mode = "map", picked = null, topOfTable = true;
  let held = null;                  // where the map was before we moved it to show a record
  const hidden = {};                // layer id -> Set of switched-off classes
  const sorts = {};                 // layer id -> [column, direction]
  const marks = new Map();          // record id -> Leaflet marker

  // ---------- small pieces

  function svgMark(m, size = 22) {
    const c = size / 2, r = Math.min(m.r ?? 0, c - 2), s = size * 0.64, o = (size - s) / 2;
    const body = m.box
      ? `<rect x="${o}" y="${o}" width="${s}" height="${s}" fill="${m.fill}" stroke="${m.stroke}"/>`
      : `<circle cx="${c}" cy="${c}" r="${r}" fill="${m.fill}" stroke="${m.stroke}" stroke-width="${m.w}"/>`;
    return `<svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" aria-hidden="true">${body}</svg>`;
  }
  const anchor = (l) => `<a href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.label)}</a>`;
  const links = (list) => `<ul class="links">${list.map((l) => `<li>${anchor(l)}</li>`).join("")}</ul>`;
  const isNum = (v) => /^[$\d][\d,.$]*( of \d+)?$/.test(v);
  const mini = ({ head, rows }) => `<table class="mini"><thead><tr>${head.map((h) => `<th scope="col">${esc(h)}</th>`).join("")}</tr></thead><tbody>${rows.map((row) => `<tr>${row.map((c) => `<td>${esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
  // Grant numbers and dates stay on one line.
  const whole = (html) => html.replace(/B-\d\d-[A-Z]{2}-\d\d-\d{4}|[A-Z][a-z]{2}-[A-Z][a-z]{2} \d{4}|[A-Z][a-z]{2} \d\d?, \d{4}/g, '<span class="nb">$&</span>');
  const pickList = (d, { ids, say, names }, n) => `<ul class="related">${ids.map((id, i) => `<li><button type="button" data-id="${esc(id)}"><span>${esc(names ? names[i] : d.byId.get(id).name)}</span><span class="n">${esc(say ? say[i] : n(d.byId.get(id)))}</span></button></li>`).join("")}</ul>`;
  const plural = (n, d) => `${fmt.format(n)} ${n === 1 ? d.regions.one : d.regions.many}`;

  // The styles match any aria-current, so a link that is not current must not carry the attribute at all.
  const current = (a, on, token) => on ? a.setAttribute("aria-current", token) : a.removeAttribute("aria-current");

  const right = (t) => ["num", "num1", "pct", "usd"].includes(t);

  // Search ignores case, accents, curly quotes and the difference between & and "and".
  const norm = (s) => String(s ?? "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "").replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"').replace(/\s*&\s*/g, " and ").replace(/\s+/g, " ").trim().toLowerCase();
  const query = (id) => norm($(id).value.trim().replace(/^["'\u201c\u201d]+|["'\u201c\u201d]+$/g, ""));

  function cell(v, type) {
    if (v === null || v === undefined || v === "") return "";
    if (right(type) && typeof v !== "number") return `<span class="word">${esc(v)}</span>`;  // "Pooled" stands where a number is withheld
    if (type === "usd") return "$" + fmt.format(v);
    if (type === "num") return fmt.format(v);
    if (type === "num1") return one.format(v);
    if (type === "pct") return (v > 0 ? "+" : "") + one.format(v);
    if (type === "date") { const [y, m, d] = v.split("-"); return `${MONTHS[m - 1]} ${+d}, ${y}`; }
    if (type === "ym") { const [y, m] = v.split("-"); return `${MONTHS[m - 1]} ${y}`; }
    return esc(v);
  }

  // ---------- charts
  // Plain SVG. Everything across is in percent and everything down is in pixels, so the words keep their size at any width.

  const BAR = "#536074";  // the darker slate, so white numbers read on it
  const pc = (n) => `${+n.toFixed(2)}%`;
  const keyed = (items) => `<p class="scale">${items.map(([fill, label]) => `<span>${svgMark({ box: true, fill, stroke: fill }, 18)}${esc(label)}</span>`).join("")}</p>`;

  // Two changes per row, both measured from one zero line. With open, each row leads to its own record.
  function changeChart({ keys, rows }, front, open) {
    const ZERO = 43, PER = 0.155, bar = front ? 9 : 10, step = front ? 30 : 34, top = 18, gap = 12;
    const said = (v) => front ? `${v > 0 ? "+" : ""}${Math.round(v)}%` : `${cell(v, "pct")}%`;
    const turn = rows.findIndex((r) => r.change[0] < 0);  // the rows that went the other way sit under a hairline
    const y = (i) => top + i * step + (i >= turn ? gap : 0), end = y(rows.length - 1) + step - 4;
    const line = (r) => `${r.name}: ${keys.map((k, n) => `${k.split(",")[0].toLowerCase()} ${cell(r.change[n], "pct")}%`).join(", ")}`;
    const body = rows.map((r, i) => {
      const t = y(i) + 4, bars = r.change.map((v, n) => {
        const at = t + n * (bar + 2);
        return `<rect x="${pc(ZERO + Math.min(0, v) * PER)}" y="${at}" width="${pc(Math.abs(v) * PER)}" height="${bar}" fill="${[BAR, OCHRE][n]}"/><text class="v" x="${pc(ZERO + Math.max(0, v) * PER)}" dx="5" y="${at + bar - 0.5}">${said(v)}</text>`;
      }).join("");
      const row = `<text class="who" x="0" y="${t + bar + 5}">${esc(r.name)}</text>${bars}`;
      return open ? `<a href="#atlas/${open}/${esc(r.id)}" data-id="${esc(r.id)}" aria-label="${esc(line(r))}"><rect x="0" y="${y(i)}" width="100%" height="${step - 4}" fill="transparent"/>${row}</a>` : row;
    }).join("");
    return `<svg class="chart" width="100%" height="${end}" role="${open ? "group" : "img"}" aria-label="${esc(open ? "Change at each utility. Each row opens its record." : rows.map(line).join(". "))}">
      <text class="axis" x="${ZERO}%" y="10" text-anchor="middle">No change</text><line class="cut" x1="0" x2="100%" y1="${y(turn) - gap / 2 - 1}" y2="${y(turn) - gap / 2 - 1}"/>
      ${body}<line class="zero" x1="${ZERO}%" x2="${ZERO}%" y1="${top - 2}" y2="${end}"/></svg>`;
  }

  // Two lists on one scale. The second one is what the alert counts now, plus the homes it does not.
  function stackChart({ rows: [then, now] }, front) {
    const all = now.zero + now.more, wide = (n) => pc(100 * n / then.zero), bar = front ? 54 : 38, two = bar + 46, first = 25 + bar / 2, second = two + 13 + bar / 2;
    return `<svg class="chart" width="100%" height="${two + bar + 31}" role="img" aria-label="${esc(`${then.when}: ${fmt.format(then.zero)} zero-hour homes. ${now.when}: ${now.zero} zero-hour homes and ${now.more} more homes with short days, ${all} together.`)}">
      <text class="who" x="0" y="12">${esc(then.when)}</text>
      <rect x="0" y="20" width="100%" height="${bar}" fill="${BAR}"/><text class="in" x="0" dx="9" y="${first}"><tspan class="big">${fmt.format(then.zero)}</tspan> zero-hour homes</text>
      <text class="who" x="0" y="${two}">${esc(now.when)}</text>
      <rect x="0" y="${two + 8}" width="${wide(now.zero)}" height="${bar}" fill="${BAR}"/><text class="in" x="0" dx="9" y="${second}"><tspan class="big">${now.zero}</tspan></text>
      <rect x="${wide(now.zero)}" y="${two + 8}" width="${wide(now.more)}" height="${bar}" fill="${OCHRE}"/><text class="in" x="${wide(now.zero)}" dx="9" y="${second}"><tspan class="big">${now.more}</tspan></text>
      <line class="split" x1="${wide(now.zero)}" x2="${wide(now.zero)}" y1="${two + 8}" y2="${two + 8 + bar}"/>
      <text x="${wide(all)}" dx="9" y="${second}"><tspan class="big">${all}</tspan> combined</text>
      <text class="under" x="0" y="${two + bar + 25}">Zero-hour</text><text class="under" x="${wide(now.zero)}" dx="1" y="${two + bar + 25}">Short days, not on the alert</text></svg>`;
  }
  const draw = (c, front, open) => keyed(c.keys.map((k, i) => [[BAR, OCHRE][i], k])) + (c.kind === "change" ? changeChart(c, front, open) : stackChart(c, front));

  // ---------- shapes

  const pairs = (flat) => { const out = []; for (let i = 0; i < flat.length; i += 2) out.push([flat[i], flat[i + 1]]); return out; };
  const arcs = [];
  const arc = (i) => (arcs[i] ??= pairs(base.arcs[i]));
  // A ring is a list of shared arcs. ~n means arc n backwards.
  const ringPoints = (ids) => ids.flatMap((i, n) => { const a = i >= 0 ? arc(i) : [...arc(~i)].reverse(); return n ? a.slice(1) : a; });
  const points = (g) => (g.pts ??= g.rings.map(ringPoints));

  // Albers equal-area conic, the projection US atlases use. Zoom levels stay close to web map zooms.
  // The meridian is the line that points straight up, so one state on its own does not sit tilted.
  const crs = {};
  const albers = (meridian) => (crs[meridian] ??= (() => {
    const rad = Math.PI / 180, s1 = Math.sin(29.5 * rad), s2 = Math.sin(45.5 * rad), n = (s1 + s2) / 2;
    const c = Math.cos(29.5 * rad) ** 2 + 2 * n * s1, rho = (lat) => Math.sqrt(Math.max(0, c - 2 * n * Math.sin(lat * rad))) / n, r0 = rho(37.5), k = 1.27 / (2 * Math.PI);
    return L.extend({}, L.CRS, {
      infinite: true, R: L.CRS.Earth.R, distance: L.CRS.Earth.distance, transformation: new L.Transformation(k, 0.5, -k, 0.5),
      projection: {
        project: ({ lat, lng }) => { const r = rho(lat), t = n * (lng - meridian) * rad; return new L.Point(r * Math.sin(t), r0 - r * Math.cos(t)); },
        unproject: ({ x, y }) => { const r = Math.hypot(x, r0 - y), t = Math.atan2(x, r0 - y); return new L.LatLng(Math.asin(Math.max(-1, Math.min(1, (c - (r * n) ** 2) / (2 * n)))) / rad, t / n / rad + meridian); },
      },
    });
  })());

  // ---------- map

  function setupMap() {
    map = L.map("map", { crs: albers(-96), zoomControl: false, minZoom: 3, maxZoom: 11, zoomSnap: 0.05, zoomDelta: 0.75, wheelPxPerZoomLevel: 90 });
    L.control.zoom({ position: "topright" }).addTo(map);
    L.control.scale({ metric: false, position: "bottomleft", maxWidth: 110 }).addTo(map);
    map.attributionControl.setPrefix('<a href="https://leafletjs.com">Leaflet</a>').addAttribution("US Census Bureau, Natural Earth");
    map.createPane("base").style.zIndex = 200;
    labelPane = map.createPane("labels");
    labelPane.style.zIndex = 450;
    canvas = L.canvas({ pane: "base", padding: 0.3 });
    const add = (lines, style, shape = L.polyline) => shape(lines, { renderer: canvas, interactive: false, ...style }).addTo(map);
    add(base.abroad.map(pairs), { stroke: false, fillColor: "#EFEEE9", fillOpacity: 1 }, L.polygon);
    add([...Object.values(base.states).flatMap(points), ...base.islands.map(ringPoints)], { stroke: false, fillColor: LAND, fillOpacity: 1 }, L.polygon);
    const inner = new Set(base.borders);
    const outer = new Set([...Object.values(base.states).flatMap((g) => g.rings), ...base.islands].flat().map((i) => (i < 0 ? ~i : i)).filter((i) => !inner.has(i)));
    add([...outer].map(arc), { color: "#B9B4A7", weight: 0.9 });
    add(base.borders.map(arc), { color: "#CFCABE", weight: 0.9 });
    map.on("zoomstart", () => { labelPane.style.visibility = "hidden"; });
    map.on("zoomend", placeRing);
    map.on("moveend", () => { showDetail(); drawLabels(); });
    map.on("tooltipopen", ({ tooltip }) => {
      const el = tooltip.getElement(), frame = $("map").getBoundingClientRect();
      el.style.translate = "";
      const b = el.getBoundingClientRect();
      const dx = Math.max(frame.left + 5 - b.left, Math.min(0, frame.right - 5 - b.right));
      const dy = b.top < frame.top + 5 ? b.height + 26 : 0;
      el.style.translate = `${dx}px ${dy}px`;
    });
    map.on("click", () => { if (picked) go({ id: null }); });
    map.on("dragend zoomend", () => { held = null; });
    gestures();
  }

  // On a phone the map sits in the page, so one finger scrolls the page and two fingers move the map.
  function gestures() {
    if (!map) return;
    map.dragging[phone.matches && touch.matches ? "disable" : "enable"]();
    map.scrollWheelZoom[phone.matches ? "disable" : "enable"]();
  }

  // County lines, highways, rivers and lakes for the water map. They arrive only when someone is close enough to use them.
  async function showDetail() {
    if (shown.id !== "water" || map.getZoom() < 5.75) { detailLines?.remove(); return; }
    if (!detailLines) {
      detailLines = L.layerGroup();
      let d;
      try { d = await get("detail"); } catch (err) { console.warn(err); detailLines = null; return; }
      const add = (lines, style, shape = L.polyline) => shape(lines, { renderer: canvas, interactive: false, ...style }).addTo(detailLines);
      add(d.counties.map(pairs), { color: "#E9E6DD", weight: 0.8 });
      add(d.rivers.map(pairs), { color: "#CBD3D6", weight: 1.1 });
      add(d.lakes.map(pairs), { stroke: false, fillColor: "#D9DFE0", fillOpacity: 1 }, L.polygon);
      add(d.roads.map(pairs), { color: "#DDD5C6", weight: 1.6 });
      add(base.borders.map(arc), { color: "#BDB7A9", weight: 1 });
    }
    if (shown.id === "water" && map.getZoom() >= 5.75 && !map.hasLayer(detailLines)) detailLines.addTo(map);
    focusShape?.bringToFront();
  }

  // The states or counties a layer is counted by. Dams use North Carolina counties, plus other states when that group is on.
  function regionsOf(layer) {
    if (!layer.regions) return new Map();
    if (layer.areas) return layer.areas;
    const out = new Map();
    const add = (id, g, name, kind) => out.set(id, { id, name, kind, at: g.at, geo: g, records: [] });
    if (layer.id === "dams") for (const [id, g] of Object.entries(base.nc)) add(id, g, `${g.name} County`, "county");
    if (layer.shapes) for (const [id, g] of Object.entries(layer.shapes)) add(id, { ...g, pts: g.rings.map(pairs) }, g.name, "county");
    else for (const [id, g] of Object.entries(base.states)) if (layer.id !== "dams" || id !== "NC") add(id, g, g.name, "state");
    for (const r of layer.records) for (const id of r.regions) out.get(id).records.push(r);
    return (layer.areas = out);
  }
  const farStates = (layer) => layer.id === "dams" && !hidden.dams.has("fed_only");
  const drawnRegions = (layer) => [...regionsOf(layer).values()].filter((g) => layer.id !== "dams" || g.kind === "county" || farStates(layer));

  function look(layer, g) {
    const off = hidden[layer.id], order = Object.keys(MARKS[layer.id]);
    const n = Object.fromEntries(order.map((c) => [c, off.has(c) ? 0 : g.records.filter((r) => r.cls === c).length]));
    const cls = order.find((c) => n[c]);
    const m = MARKS[layer.id][cls];
    const step = cls === "listed_no" ? (n[cls] >= 4 ? 4 : n[cls] >= 2 ? 2 : 1) : cls && g.records.find((r) => r.cls === cls).shade;
    const fill = step ? SHADES[step] : m?.fill ?? LAND;
    return { n, cls, fill, stroke: m?.stroke ?? "#CFCABE", total: order.reduce((sum, c) => sum + n[c], 0) };
  }

  function drawMarks(layer) {
    group?.remove(); marks.clear();
    group = L.layerGroup().addTo(map);
    const off = hidden[layer.id];
    focusShape?.remove(); focusShape = null;
    if (layer.focus) focusShape = L.polygon(points(base.states[layer.focus]), { renderer: canvas, interactive: false, color: "#8A8576", weight: 1.3, fill: false }).addTo(map);
    if (layer.regions) {
      // Strongest last, so its edge is never covered by a neighbor.
      const list = drawnRegions(layer).map((g) => [g, look(layer, g)]), rank = Object.keys(MARKS[layer.id]);
      list.sort(([, a], [, b]) => (a.cls ? rank.indexOf(a.cls) : 9) < (b.cls ? rank.indexOf(b.cls) : 9) ? 1 : -1);
      for (const [g, v] of list) {
        const on = layer.id === "grid" || g.records.length > 0;
        const p = L.polygon(points(g.geo), { color: v.stroke, weight: layer.shapes ? 0.7 : v.cls ? 1.1 : 0.8, fillColor: v.fill, fillOpacity: 1, interactive: on, bubblingMouseEvents: !on, className: on ? "area" : "" }).addTo(group);
        if (!on) continue;
        const strong = layer.id === "grid" ? g.records.filter((r) => r.label).map((r) => r.name) : [];
        p.bindTooltip(`<strong>${esc(g.name)}</strong><br>${strong.length ? esc(strong[0]) + "<br>" : ""}${esc(tally(layer, g))}`, { sticky: true, direction: "top", offset: [0, -8], opacity: 1 });
        p.on("click", (e) => { L.DomEvent.stop(e); go({ id: g.id }); });
      }
    } else {
      for (const l of layer.lines) {
        const from = layer.byId.get(l.from), to = layer.byId.get(l.to);
        if (off.has(from.cls) || off.has(to.cls)) continue;
        const ours = from.cls !== "funded";
        L.polyline(l.pts, { color: ours ? OCHRE : SLATE, weight: 1.4, opacity: 0.8, dashArray: ours ? null : "4 4", interactive: false }).addTo(group);
      }
    }
    for (const r of [...layer.records].reverse()) {
      if (!placed(r) || off.has(r.cls)) continue;
      const s = MARKS[layer.id][r.cls];
      const m = L.circleMarker([r.lat, r.lon], { radius: s.r, fillColor: s.fill, fillOpacity: 1, color: s.stroke, weight: s.w, bubblingMouseEvents: false }).addTo(group);
      m.bindTooltip(`<strong>${esc(r.name)}</strong><br>${esc(r.role ?? r.place)}`, { direction: "top", offset: [0, -7], opacity: 1 });
      m.on("click", (e) => { L.DomEvent.stop(e); go({ id: r.id }); });
      marks.set(r.id, m);
    }
    placeRing();
    drawLabels();
  }

  // Only a few records have a point: the water systems and Plattsmouth. The rest are shaded areas.
  const placed = (r) => typeof r?.lat === "number";

  // What one county or state holds, in words.
  function tally(d, g) {
    const n = g.records.length;
    if (d.id === "nursing") { const own = d.byId.get(g.id); return own.n ? `${own.n} additional homes, ${own.compare.head[2]}` : "Pooled with others. No count of its own"; }
    if (d.id === "disaster") return `Named in federal disaster ${g.geo.dr}, behind ${plural(n, d)}`;
    if (d.id === "grid") return n ? plural(n, d) : "None in this comparison";
    if (g.kind === "state") return `${plural(n, d)} on the federal list, not checked`;
    const ok = g.records.filter((r) => r.cls === "listed_no").length;
    return [ok ? `${ok} meet${ok === 1 ? "s" : ""} all checks` : "", n - ok ? `${n - ok} set aside` : ""].filter(Boolean).join(", ");
  }

  // The edge around a group of areas: every line that only one of them has.
  function edgeOf(list) {
    const seen = new Map();
    for (const g of list) for (const ring of points(g.geo)) ring.forEach((a, i) => {
      const b = ring[(i + 1) % ring.length];
      if (a[0] === b[0] && a[1] === b[1]) return;
      const key = [a, b].map(String).sort().join(" ");
      seen.set(key, seen.has(key) ? null : [a, b]);
    });
    return [...seen.values()].filter(Boolean);
  }

  function placeRing() {
    ring?.remove(); ring = null;
    if (!picked || !shown) return;
    const r = shown.byId.get(picked), areas = regionsOf(shown);
    if (shown.regions && !placed(r)) {
      const list = (r ? r.regions : [picked]).map((id) => areas.get(id)).filter(Boolean);
      const line = { fill: false, color: INK, weight: 2, interactive: false };
      ring = (list.length > 3 ? L.polyline(edgeOf(list), { ...line, weight: 1.5 }) : L.layerGroup(list.map((g) => L.polygon(points(g.geo), line)))).addTo(map);
      for (const m of marks.values()) m.bringToFront();
    } else if (placed(r)) {
      ring = L.circleMarker([r.lat, r.lon], { radius: MARKS[shown.id][r.cls].r + 5, fill: false, color: INK, weight: 1.6, interactive: false }).addTo(map);
    }
  }

  // How wide a state or county is at zoom 0, by its largest piece.
  const widthOf = (g) => (g.box ??= L.bounds(points(g.geo).reduce((a, q) => (q.length > a.length ? q : a)).map((q) => map.project(q, 0))).getSize()).x;

  // Every label on the map is ours and is rebuilt in one go. Nothing fades, so an old label can never push a new one off.
  function drawLabels() {
    if (!shown || mode !== "map" || mapped !== shown) return;
    const z = map.getZoom(), size = map.getSize(), frame = $("map").getBoundingClientRect(), taken = [], scale = map.getZoomScale(z, 0);
    const want = [];
    if (shown.id === "nursing") {
      for (const g of drawnRegions(shown)) {
        const own = shown.byId.get(g.id), count = own.n && !hidden.nursing.has(own.cls);
        want.push({ at: g.at, html: count ? `${g.id} <b>${own.n}</b>` : g.id, cls: `lab mid code${count ? " own" : ""}`, g, must: count, rank: count ? 0 : 1 });
      }
    } else if (shown.shapes) {
      for (const l of shown.labels) if (!hidden[shown.id].has(l.cls)) want.push({ at: l.at, html: esc(phone.matches ? l.code : l.text), cls: phone.matches ? "lab mid code own" : "lab mid", must: true, rank: 0 });
    } else if (shown.regions) {
      const far = shown.id === "dams" && farStates(shown) && z < 5.4;
      const all = drawnRegions(shown).map((g) => {
        const v = look(shown, g);
        return [g, v, shown.id === "grid" && ["held", "outlier"].includes(v.cls) && g.records.find((r) => r.cls === v.cls)];
      });
      // Utility names when every one fits its state, otherwise state codes for all of them.
      const names = all.every(([g, , big]) => !big || widthOf(g) * scale >= Math.max(...big.label.map((t) => t.length)) * 6.8);
      for (const [g, v, big] of all) {
        if (far && g.kind === "county") continue;
        let html = "", cls = "lab mid";
        if (big && names) { html = big.label.map(esc).join("<br>"); cls += v.cls === "held" ? "" : " calm"; }
        else if (big) { html = `<b>${g.id}</b>`; cls += " code"; }
        else if (shown.id === "grid") { html = `${g.id}${v.total ? ` <b>${v.total}</b>` : ""}`; cls += " code"; }
        else if (g.kind === "state") { html = v.total ? `${g.id} <b>${v.total}</b>` : g.id; cls += " code"; }
        else if (v.total) { const aside = v.n.gone + v.n.aside; html = `${v.n.listed_no ? `<b>${v.n.listed_no}</b>` : ""}${aside ? ` <i>${aside}</i>` : ""}`; cls += " num"; }
        if (html) want.push({ at: g.at, html, cls, g, must: !!big, rank: big ? 0 : 1 / (1 + v.total) });
      }
      if (far) {
        const n = shown.records.filter((r) => r.cls !== "fed_only" && !hidden.dams.has(r.cls)).length;
        want.push({ at: base.states.NC.at, html: `NC <b>${n}</b>`, cls: "lab mid code", must: true, rank: 0 });
      }
    }
    for (const r of shown.records) if (r.label && marks.has(r.id)) {
      want.push({ at: [r.lat, r.lon], html: esc(r.label), cls: r.cls === "funded" ? "lab calm" : "lab", side: r.side, gap: Math.max(14, r.gap - (phone.matches ? 9 : 0)), must: true, rank: 0 });
    }
    want.sort((a, b) => a.rank - b.rank);
    labelPane.innerHTML = want.map((w) => `<span class="${w.cls}">${w.html}</span>`).join("");
    const nodes = [...labelPane.children], sizes = nodes.map((el) => [el.offsetWidth, el.offsetHeight]);
    for (const el of document.querySelectorAll("#map .leaflet-control")) {
      const b = el.getBoundingClientRect();
      if (b.width) taken.push([b.left - frame.left - 4, b.top - frame.top - 2, b.right - frame.left + 4, b.bottom - frame.top + 2]);
    }
    const free = ([x, y, right, bottom]) => !taken.some(([l, t, r, b]) => x < r && right > l && y < b && bottom > t);
    const inside = ([x, y, right, bottom]) => x >= 2 && y >= 2 && right <= size.x - 2 && bottom <= size.y - 2;
    want.forEach((w, i) => {
      const p = map.latLngToContainerPoint(w.at), [bw, bh] = sizes[i], d = w.gap;
      const spots = { mid: [-bw / 2, -bh / 2], right: [d, -bh / 2], left: [-d - bw, -bh / 2], top: [-bw / 2, -d - bh], bottom: [-bw / 2, d] };
      const box = ([dx, dy]) => [p.x + dx, p.y + dy, p.x + dx + bw, p.y + dy + bh];
      let room = true;
      if (w.g && !w.must) {  // a small state or county keeps its number only while the number fits inside
        room = widthOf(w.g) * scale >= bw + 1 && w.g.box.y * scale >= bh * 0.72;
      }
      const sides = w.side ? [w.side, "right", "left", "top", "bottom"] : ["mid"];
      const at = room && sides.map((s) => spots[s]).find((s) => inside(box(s)) && free(box(s)));
      if (!at) { nodes[i].remove(); return; }
      const q = map.latLngToLayerPoint(w.at);
      nodes[i].style.transform = `translate(${Math.round(q.x + at[0])}px,${Math.round(q.y + at[1])}px)`;
      const [x, y, r, b] = box(at);
      taken.push([x - 3, y - 1, r + 3, b + 1]);
    });
    // City names for orientation, biggest first. Not on the grid map, where a city could be read as a utility's location.
    if (!["grid", "nursing"].includes(shown.id) && !(shown.regions && z < 5.4)) {
      for (const m of marks.values()) {
        const p = map.latLngToContainerPoint(m.getLatLng()), k = m.getRadius() + 1;
        taken.push([p.x - k, p.y - k, p.x + k, p.y + k]);
      }
      const limit = z < 5.5 ? 4 : z < 6.5 ? 6 : z < 7.5 ? 7 : 12;
      let out = "", n = 0;
      for (const [name, lat, lon, rank] of base.places) {
        if (rank > limit || n > 60) break;
        const p = map.latLngToContainerPoint([lat, lon]);
        const box = [p.x - 4, p.y - 8, p.x + name.length * 6.4 + 10, p.y + 8];
        if (!inside(box) || !free(box)) continue;
        taken.push(box); n++;
        const q = map.latLngToLayerPoint([lat, lon]);
        out += `<span class="city" style="transform:translate(${q.x}px,${q.y}px)">${esc(name)}</span>`;
      }
      labelPane.insertAdjacentHTML("beforeend", out);
    }
    labelPane.style.visibility = "";
  }

  // Leaflet fits a latitude and longitude box. On a conic map that box is curved, so fit the projected points instead.
  function home(layer) {
    const wide = layer.regions && layer.id !== "dams" || farStates(layer);
    const pts = wide ? Object.entries(base.states).filter(([id]) => id !== "AK" && id !== "HI").flatMap(([, g]) => points(g).flat())
      : layer.id === "dams" ? points(base.states.NC).flat()
        : layer.records.filter((r) => placed(r) && !hidden[layer.id].has(r.cls)).map((r) => [r.lat, r.lon]);
    map.options.crs = albers(layer.id === "dams" && !wide ? -79.8 : -96);
    if (!pts.length) pts.push(...points(base.states[layer.focus]).flat());
    const box = L.bounds(pts.map((p) => map.project(L.latLng(p), 0))), pad = phone.matches ? 16 : layer.id === "water" ? 60 : 26;
    const size = map.getSize().subtract([pad * 2, pad * 2]), span = box.getSize();
    const zoom = map.getScaleZoom(Math.min(size.x / span.x, size.y / span.y), 0);
    // reset makes Leaflet redraw every line, which it has to when the projection changes.
    map.setView(map.unproject(box.getCenter(), 0), Math.min(9, Math.max(3, zoom)), { animate: false, reset: true });
  }

  // ---------- rail

  const caveats = (list, extra = "") => `<details><summary>Notes &amp; caveats</summary>${list.map(([h, p]) => `<p>${h ? `<b>${esc(h)}.</b> ` : ""}${esc(p)}</p>`).join("")}${extra}</details>`;
  const factList = (rows) => `<dl class="facts">${rows.map(([k, v, url, sub]) => `<div><dt>${esc(k)}</dt><dd${isNum(v) ? ' class="num"' : ""}>${url ? anchor({ label: v, url }) : esc(v)}${sub ? `<small>${esc(sub)}</small>` : ""}</dd></div>`).join("")}</dl>`;
  const back = (id, label) => `<button type="button" class="back" data-back="${esc(id)}">${esc(label)}</button>`;

  // The full address of one record, state or county, without the table view or anything else a reader's own link picked up.
  const address = (d, id) => `${location.href.split(/[?#]/)[0]}#atlas/${d.id}/${encodeURIComponent(id)}`;
  // Every detail panel can be shared, and challenged.
  function tools(d, id, name) {
    const issue = { title: `Possible error: ${d.title}, ${name}`, body: `Page: ${address(d, id)}\n${d.flag ? `\n${d.flag}\n` : ""}\nWhat looks wrong:\n\nA record that shows it:\n` };
    return `<p class="tools"><button type="button" data-act="copy" data-link="${esc(address(d, id))}" aria-live="polite">Copy link</button><a href="${esc(`${site.repo}/issues/new?${Object.entries(issue).map(([k, v]) => `${k}=${encodeURIComponent(v)}`).join("&")}`)}" target="_blank" rel="noopener">Flag an error</a></p>`;
  }
  async function copyLink(b) {
    const url = b.dataset.link;
    let ok = false;
    try { await navigator.clipboard.writeText(url); ok = true; } catch {  // no clipboard here, or the browser said no
      const t = Object.assign(document.createElement("textarea"), { value: url, className: "vh" });
      b.after(t); t.select();
      try { ok = document.execCommand("copy"); } catch { /* the address is shown below */ }
      t.remove(); b.focus({ preventScroll: true });
    }
    if (ok) {
      b.textContent = "Copied";
      clearTimeout(b.timer);
      b.timer = setTimeout(() => { b.textContent = "Copy link"; }, 2000);
    } else if (!b.parentNode.nextElementSibling?.matches(".address")) {
      b.parentNode.insertAdjacentHTML("afterend", `<input class="address" readonly aria-label="Link to this page" value="${esc(url)}">`);
      b.parentNode.nextElementSibling.select();
    }
  }

  const figure = (d) => `<figure class="fig"><h2>${esc(d.chart.title)}</h2><p class="key">${esc(d.chart.sub)}</p>${draw(d.chart, false, d.id)}<figcaption>${d.chart.notes.map((n) => `<p>${esc(n)}</p>`).join("")}</figcaption></figure>`;
  // The question comes from the audit. Private notes go to X, and anything public goes to GitHub.
  const expert = ({ ask, care }) => `<section class="ask" tabindex="-1"><h2>Expert check needed</h2><p class="say">${esc(ask)}</p>
      <p class="key">Answer privately by ${anchor({ label: "X direct message to @prettierweb", url: site.contact.x })}, or in a ${anchor({ label: "public GitHub issue", url: site.contact.issues })}. ${esc(care)}</p></section>`;

  let missingId = null;  // non-null when a deep link named a record not in this layer
  function overview(d) {
    const off = hidden[d.id];
    const many = (g) => d.id === "nursing" ? ` (${d.byId.get(g.id).n ?? "pooled"})` : d.id === "disaster" ? "" : ` (${g.records.length})`;
    const jump = d.regions && `<label class="jump">${esc(d.regions.jump)} <select id="jump"><option value="">choose a ${d.regions.kind}</option>${[...regionsOf(d).values()].filter((g) => d.id !== "dams" || g.records.length && g.kind === "county")
      .sort((a, b) => a.name.localeCompare(b.name)).map((g) => `<option value="${esc(g.id)}">${esc(g.name)}${many(g)}</option>`).join("")}</select></label>`;
    return `${missingId ? `<p class="care">Record ${esc(missingId)} is not in this layer. Showing the layer summary instead.</p>` : ""}<p class="part"><a href="#audits/${d.audit_n}">Part of Audit ${d.audit_n}</a> <span>${esc(site.audits.find((a) => a.n === d.audit_n).name)}</span></p>
      <h1>${esc(d.headline)}</h1>
      <p class="status">${esc(d.status)}. No outside expert has checked this. <button type="button" data-act="ask">Are you one?</button></p>
      ${d.chart ? figure(d) : ""}
      ${d.brief.map(([h, p, warn]) => `<h2>${esc(h)}</h2><p class="say">${esc(p)}</p>${warn ? `<p class="warn">${esc(warn)}</p>` : ""}`).join("")}
      ${d.dates ? factList(d.dates) : ""}
      ${d.compare ? mini(d.compare) : ""}
      ${d.list ? `<h2>${esc(d.list.title)}</h2>${pickList(d, d.list)}` : ""}
      <div class="legend" role="group" aria-label="Map marks. Each one can be hidden or shown.">${d.legend.map((l) =>
        `<button type="button" data-cls="${l.cls.join(" ")}" aria-pressed="${!off.has(l.cls[0])}">${svgMark(MARKS[d.id][l.cls[0]])}<span class="l">${esc(l.label)}</span><span class="n">${fmt.format(l.n)}</span></button>`).join("")}</div>
      ${d.scale ? `<p class="scale">${d.scale.map(([n, label]) => `<span>${svgMark({ box: true, fill: SHADES[n], stroke: OCHRE }, 18)}${esc(label)}</span>`).join("")}</p>` : ""}
      ${d.key ? `<p class="key">${esc(d.key)}</p>` : ""}
      ${jump || ""}
      ${expert(d.expert)}
      ${d.caveat ? `<p class="care">${esc(d.caveat)}</p>` : ""}
      <p class="acts">${d.actions.map(anchor).join("")}</p>
      ${caveats(d.notes, `<p class="acts">${[...d.links, { label: "This layer as JSON", url: `data/${d.id}.json` }].map(anchor).join("")}</p>`)}`;
  }

  // One state or county: everything in it, including groups that are switched off on the map.
  function area(d, g) {
    const say = (r) => d.id === "disaster" ? r.end : d.id === "grid" ? (r.compare.rows[1][3] || "not listed") : r.cls === "listed_no" ? `State: ${r.t[4]}` : r.cls === "fed_only" ? `Federal: ${r.t[5]}` : r.t[3];
    const groups = Object.entries(GROUPS[d.id]).map(([cls, title]) => [cls, title, g.records.filter((r) => r.cls === cls)]).filter(([, , list]) => list.length);
    return `<p class="backs">${back("", "Back to summary")}</p>
      <h1>${esc(g.name)}</h1><p class="where">${esc(tally(d, g))}</p>
      <p class="status">${esc(d.status)}</p>${tools(d, g.id, g.name)}
      ${groups.length ? `<p class="key">${d.id === "disaster" ? "Recorded end date of each grant." : d.id === "grid" ? "Change in yearly outage minutes per customer, 2013-16 to 2022-25." : "Condition rating, or the reason a dam was set aside."}</p>` : `<p class="say">No utility from ${esc(g.name)} had enough years of data for this comparison.</p>`}
      ${groups.map(([cls, title, list]) => `<h2>${esc(title)}</h2>${cls === "listed_no" ? `<p class="warn">${esc(d.brief[0][2])}</p>` : ""}<ul class="related">${list.map((r) =>
        `<li><button type="button" data-id="${esc(r.id)}"><span>${esc(d.id === "dams" ? r.id : r.name)}</span><span class="n">${esc(say(r))}</span></button></li>`).join("")}</ul>`).join("")}
      ${d.id === "grid" && groups.length ? `<p class="care">${esc(d.brief[0][2])}</p>` : ""}
      ${d.caveat ? `<p class="care">${esc(d.caveat)}</p>` : ""}
      <p class="acts">${anchor(d.actions[0])}</p>`;
  }

  function card(d, r) {
    const compare = r.compare ? mini(r.compare) : "";
    const money = r.money ? `<table class="mini"><tbody>${r.money.map(([k, v, t]) => `<tr class="${t}"><td>${esc(k)}</td><td class="v">${esc(v)}</td></tr>`).join("")}</tbody></table>` : "";
    const rel = r.related, list = rel ? pickList(d, rel, (x) => `${x.t[5]} since 2024`) : "";
    const related = !rel ? "" : rel.title === "Buyers" ? `<details><summary>${rel.ids.length} buyers</summary>${list}</details>` : `<h2>${esc(rel.title)}</h2>${list}`;
    const from = r.sources ?? d.recordLinks.filter((l) => l.not !== r.cls).map((l) => ({ label: l.label, url: l.url.replace("{id}", r.id) }));
    const top = from.slice(0, 3), rest = from.slice(3);
    const sources = `<h2>Sources</h2>${links(top)}${rest.length ? `<details><summary>${rest.length} more</summary>${links(rest)}</details>` : ""}`;
    const near = d.id === "nursing" ? null : r.regions?.includes(cameFrom) ? cameFrom : d.shapes ? null : r.regions?.[0];
    const id = d.id === "water" ? `, <span class="id">${esc(r.id)}</span>` : "";
    const care = r.caveat ?? d.caveat;
    return `<p class="backs">${back("", "Back to summary")}${near ? back(near, regionsOf(d).get(near).name) : ""}${r.lat !== null ? '<button type="button" class="back" data-act="map">Show on the map</button>' : ""}</p>
      <h1 tabindex="-1">${whole(esc(r.name))}</h1><p class="where">${esc(r.role ? r.role + ", " + r.place : r.place)}${id}</p>
      <p class="status">${esc(d.status)}</p>${tools(d, r.id, r.name)}
      ${r.callout ? `<p class="care">${esc(r.callout)}</p>` : ""}
      ${d.id === "nursing" && r.n ? compare + factList(r.facts) : factList(r.facts) + compare}${care ? `<p class="care">${esc(care)}</p>` : ""}${sources}${related}${r.notes.length || money ? caveats(r.notes.map((n) => ["", n]), money) : ""}`;
  }

  let cameFrom = null;  // the state or county someone last opened, so a record can lead back to it
  function drawRail(focus) {
    const r = picked && shown.byId.get(picked), g = picked && !r && regionsOf(shown).get(picked);
    if (g) cameFrom = g.id;
    $("rail").innerHTML = r ? card(shown, r) : g ? area(shown, g) : overview(shown);
    if (!phone.matches) $("rail").scrollTop = 0;
    if (focus) {
      const h = $("rail").querySelector("h1");
      if (h) { h.tabIndex = -1; h.focus?.({ preventScroll: true }); }
    }
    if (focus && phone.matches) {
      const y = picked ? $("rail").getBoundingClientRect().top + scrollY - innerHeight * 0.42 : $("layers").getBoundingClientRect().top + scrollY;
      scrollTo({ top: y, behavior: calm.matches ? "auto" : "smooth" });
    }
  }

  // ---------- table

  // Everything a reader can see about a record, plus the names it also goes by.
  const hay = (d, r) => (r.hay ??= norm([
    r.name, r.alias, r.label, r.place, r.id, r.role, r.t, r.callout,
    r.facts.map(([k, v, , sub]) => [k, v, sub]),
    r.compare?.head, r.compare?.rows,
    r.regions?.map((id) => [id, regionsOf(d).get(id)?.name]),
    r.notes, r.money?.map((m) => m.slice(0, 2)), r.sources?.map((s) => s.label), r.end
  ].flat(4).filter((v) => v !== null && v !== undefined).join(" ")));

  // The rows a reader sees now, in the order they see them. The table and the download both use this.
  function tableRows() {
    const d = shown, off = hidden[d.id], q = query("q");
    const hits = d.records.filter((r) => !q || hay(d, r).includes(q)), list = hits.filter((r) => !off.has(r.cls)), s = sorts[d.id];
    if (s) {
      const [c, dir] = s, number = right(d.columns[c][1]);
      const none = (v) => v === null || v === "" || number && typeof v !== "number";  // blanks, and words in a number column, always go last
      list.sort((a, b) => {
        const x = a.t[c], y = b.t[c], nx = none(x), ny = none(y);
        if (nx || ny) return nx - ny;
        return dir * (typeof x === "number" ? x - y : String(x).localeCompare(String(y), "en", { numeric: true }));
      });
    }
    return { list, out: hits.length - list.length };
  }

  // RFC 4180: commas between fields, quotes around any field that needs them, CRLF after every line.
  // Prefix formula-like strings with an apostrophe while leaving numeric values untouched.
  function downloadCsv() {
    const d = shown;
    const safe = (v) => {
      if (v === null || v === undefined) return "";
      if (typeof v === "number") return String(v);
      const s = String(v);
      return /^[\t\r\n ]*[=+\-@]/.test(s) ? "'" + s : s;
    };
    const field = (v) => { const s = safe(v); return /[",\r\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
    const lines = [[...d.columns.map(([h]) => h), "Record link"], ...tableRows().list.map((r) => [...r.t, address(d, r.id)])];
    const url = URL.createObjectURL(new Blob([lines.map((l) => l.map(field).join(",") + "\r\n").join("")], { type: "text/csv;charset=utf-8" }));
    const a = Object.assign(document.createElement("a"), { href: url, download: `public-gold-${d.id}.csv` });
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
  }

  function drawTable() {
    const d = shown, q = query("q"), s = sorts[d.id], { list, out } = tableRows();
    $("csv").disabled = !list.length;
    const more = q && out ? `<p class="found">${list.length ? `${out} more match${out === 1 ? " is" : "es are"}` : out === 1 ? "The only match is" : `All ${out} matches are`} in a hidden group. <button type="button" data-act="reveal">Show ${out === 1 ? "it" : "them"}</button></p>` : "";
    $("table").innerHTML = more + (list.length ? `<table class="data"><caption class="vh">${esc(d.title)}. Select a column heading to sort.</caption><thead><tr>${d.columns.map(([h, t], i) =>
      `<th scope="col"${right(t) ? ' class="r"' : ""}${s && s[0] === i ? ` aria-sort="${s[1] > 0 ? "ascending" : "descending"}"` : ""}><button type="button" data-col="${i}">${whole(esc(h))}</button></th>`).join("")}</tr></thead>
      <tbody>${list.map((r) => `<tr data-id="${esc(r.id)}" aria-selected="${r.id === picked}">${r.t.map((v, i) => {
        const t = d.columns[i][1], c = right(t) ? "r" : t === "id" ? "id" : t === "date" || t === "ym" ? "date" : "";
        return `<td class="${c}">${i === 0 ? `<span class="nm">${svgMark(MARKS[d.id][r.cls], 20)}<button type="button">${cell(v, t)}</button></span>` : cell(v, t)}</td>`;
      }).join("")}</tr>`).join("")}</tbody></table>` : more ? "" : `<p class="empty">${q ? "Nothing matches. Try a shorter word." : "Every group is hidden. Show one from the list of marks."}</p>`);
    count(list.length);
  }

  function count(n) {
    const total = shown.records.length;
    $("count").textContent = mode === "map" ? "" : n === total ? `${fmt.format(total)} ${shown.count}` : `${fmt.format(n)} of ${fmt.format(total)} ${shown.count}`;
  }

  // Switch on the legend groups these classes belong to.
  function reveal(classes) {
    const off = hidden[shown.id];
    for (const l of shown.legend) if (l.cls.some((c) => classes.has(c) && off.has(c))) for (const c of l.cls) off.delete(c);
    mapped = null;
    for (const b of $("rail").querySelectorAll("[data-cls]")) b.setAttribute("aria-pressed", String(!off.has(b.dataset.cls.split(" ")[0])));
  }

  function drawStage(fresh) {
    const table = mode === "table";
    for (const b of document.querySelectorAll("[data-mode]")) b.setAttribute("aria-pressed", String(b.dataset.mode === mode));
    $("map").hidden = table;
    $("table").hidden = $("find").hidden = $("csv").hidden = !table;
    $("zooms").hidden = $("hint").hidden = table;
    if (table && !fresh) {
      for (const t of $("table").querySelectorAll("tr[data-id]")) t.setAttribute("aria-selected", String(t.dataset.id === picked));
    } else if (table) drawTable(); else { map.invalidateSize({ animate: false }); count(); }
    if (table && topOfTable) { $("table").scrollTop = $("table").scrollLeft = 0; topOfTable = false; }
  }

  // ---------- atlas routing

  function go({ layer = shown?.id ?? "water", id = picked, view = mode }) {
    location.hash = ["#atlas", layer, view === "table" ? "table" : null, id].filter(Boolean).join("/");
  }

  async function showAtlas(parts, stale) {
    const layerId = Object.hasOwn(MARKS, parts[0]) ? parts[0] : "water";
    const rest = parts.slice(1);
    const nextMode = rest[0] === "table" ? (rest.shift(), "table") : "map";
    const [d, b] = await Promise.all([get(layerId), get("base")]);
    if (stale()) return;
    base = b;
    if (!d.byId) d.byId = new Map(d.records.map((r) => [r.id, r]));
    hidden[layerId] ??= new Set(d.startHidden);
    const changed = shown !== d, before = picked, wasMode = mode, wasMissing = missingId;
    shown = d;
    mode = nextMode;
    const rawId = rest[0] || null;  // route() already decoded the address once
    const record = rawId && d.byId.get(rawId), place = rawId && regionsOf(d).get(rawId);
    picked = record || place?.records.length || place && d.id === "grid" ? rawId : null;
    missingId = rawId && !picked ? rawId : null;
    // A link or click straight to a record restores its group if hidden, and clears a table search that would hide it.
    let opened = false, cleared = false;
    const cls = record ? record.cls : place?.kind === "state" && d.id === "dams" ? "fed_only" : null;
    if (picked && cls && hidden[layerId].has(cls)) { reveal(new Set([cls])); opened = true; }
    if (record && mode === "table" && query("q") && !hay(d, record).includes(query("q"))) { $("q").value = ""; cleared = true; }
    if (!map) setupMap();
    if (changed) {
      $("q").value = "";
      topOfTable = true;
      cameFrom = null;
      $("view-atlas").dataset.layer = layerId;
      for (const a of document.querySelectorAll("#layers a")) current(a, a.dataset.layer === layerId, "true");
      $("glance").innerHTML = `<b>${esc(d.glance[0])}</b> <span>${esc(d.status)}. ${esc(d.glance[1])}</span>`;
      $("funnel").hidden = !d.funnel;
      $("funnel").innerHTML = (d.funnel ?? []).map((t) => `<span>${esc(t)}</span>`).join(" \u2192 ");
    }
    drawStage(changed || wasMode !== mode || opened || cleared);
    if (mode === "map") {
      if (mapped !== d) { mapped = d; home(d); drawMarks(d); showDetail(); }
      else if (wasMode !== mode) drawMarks(d);
      else placeRing();
    }
    if (changed) held = null;
    if (!picked && held && mode === "map") { map.panTo(held, { animate: !calm.matches }); held = null; }
    if (picked && mode === "map") {
      held ??= map.getCenter();
      // The pooled total covers most of the country, so there is nowhere to move to.
      const spot = placed(record) ? [record.lat, record.lon] : record?.cls === "pool" ? null : regionsOf(d).get(record ? record.regions?.[0] : picked)?.at;
      if (spot) {
        // On phones, the panel scrolls up over the top part of the map.
        const top = phone.matches ? Math.max(70, map.getSize().y - innerHeight * 0.42 + 40) : 70;
        if (!phone.matches || !d.regions || !map.getSize().contains(map.latLngToContainerPoint(spot))) map.panInside(spot, { paddingTopLeft: [70, top], paddingBottomRight: [70, 70], animate: !calm.matches });
      }
    }
    if (changed || before !== picked || opened || wasMissing !== missingId) drawRail(!changed);
    const onMap = $("rail").querySelector('[data-act="map"]');
    if (onMap) onMap.hidden = mode !== "table";
    if (phone.matches && picked && wasMode === "table" && mode === "map") {
      $("map").scrollIntoView({ block: "center", behavior: calm.matches ? "auto" : "smooth" });
    }
    document.title = `${record ? record.name + ", " : picked ? place.name + ", " : ""}${d.title} | Public Gold`;
  }

  // ---------- overview

  const tallyOf = (test) => site.audits.filter(test).length;
  const SENT = (a) => a.review_status.startsWith("Sent");
  const standing = () => `${tallyOf(SENT)} sent, ${tallyOf((a) => a.review_status === "Ready to send")} ready to send, ${tallyOf((a) => a.review_status === "Draft, not sent")} drafts, ${tallyOf((a) => a.group === "parked")} parked`;

  function showOverview() {
    if (!$("standing").textContent) {
      const { example, counts: { ledger: c } } = site, a = site.audits.find((x) => x.n === example.n);
      $("standing").textContent = `${site.audits.length} audits: ${standing()} \u00b7 ${tallyOf((x) => x.layer)} mapped \u00b7 none confirmed by an outside expert`;
      $("walk-name").textContent = `Audit ${example.n}, ${example.name}`;
      $("walk").innerHTML = example.steps.map(([when, what]) => `<li><b>${esc(when)}</b><p>${esc(what)}</p></li>`).join("");
      $("walk-links").innerHTML = `<a href="#audits/${example.n}">Where it stands now</a>${anchor({ label: `Read Audit ${example.n}`, url: a.url })}${anchor({ label: "Results, either way", url: `${site.repo}/blob/main/RESULTS.md` })}`;
      $("leads").innerHTML = site.leads.map((l) => `<article class="lead"><h3><a href="#atlas/${l.layer}">${esc(l.title)}</a></h3>${draw(l.chart, true)}<p class="key">${esc(l.say)}</p><p class="open" aria-hidden="true">Open the map</p></article>`).join("");
      $("maps").innerHTML = site.layers.map((l) => `<li><a href="#atlas/${l.id}">${esc(l.title)}</a> <span>Audit ${l.audit_n}</span></li>`).join("");
      $("n-entries").textContent = c.entries;
      $("door-checks-say").textContent = `${c.wrong_claims} wrong claims of ours, crossed out next to what is right, and ${c.omissions} notes. Then the tests we built from traps in real public records, and how five AI models did on them.`;
    }
    document.title = "Public Gold: civic atlas, audits and corrections";
  }

  // ---------- audits
  // One row per audit, straight from audits/index.json. A row opens in place, and #audits/<n> opens it from anywhere.

  function auditRow(a) {
    const sent = SENT(a), many = a.letters.length > 1;
    const rows = [
      ["What the records show", esc(a.summary), "a-lead"], ["What it does not show", esc(a.what_it_does_not_show)], ["What we ask for", esc(a.ask)],
      ["What has happened", `${esc(a.outreach_state)} ${esc(a.outcome)}`], ["Next date", `<b>${esc(a.next_date)}.</b> ${esc(a.next_why)}`],
      ...(a.why_parked ? [["Why it is parked", esc(a.why_parked)]] : []),
      [`${many ? "Letters" : "Letter"}${sent ? "" : ", not sent"}`, `<span class="acts">${a.letters.map(anchor).join("")}</span>`],
    ];
    return `<details class="audit" id="audit-${a.n}"><summary><span class="a-n"><span class="vh">Audit </span>${a.n}</span><h3>${esc(a.name)}</h3><span class="a-status${a.review_status.includes("raft") ? "" : " live"}">${esc(a.review_status)}</span>
        <span class="a-found">${esc(a.summary)}</span><span class="a-next"><span class="k">Next date: </span>${esc(a.when)}</span></summary>
      <div class="a-body"><dl>${rows.map(([k, v, cls]) => `<div${cls ? ` class="${cls}"` : ""}><dt>${k}</dt><dd>${v}</dd></div>`).join("")}</dl>
        <p class="acts a-go">${a.layer ? `<a href="#atlas/${a.layer}">Open map</a>` : ""}${anchor({ label: "Read full audit on GitHub", url: a.url })}<a href="#audits/${a.n}">Link to this audit</a></p></div></details>`;
  }

  function showAudits(parts, first) {
    if (!$("audit-list").innerHTML) {
      const part = (title, id, why) => {
        const list = site.audits.filter((a) => a.group === id);
        return `<section class="group" aria-labelledby="group-${id}"><h2 id="group-${id}">${title} <span>${list.length}</span></h2>${why ? `<p>${why}</p>` : ""}${list.map(auditRow).join("")}</section>`;
      };
      $("audit-stand").textContent = `${standing()}. No outside expert has confirmed any of them yet.`;
      $("audit-list").innerHTML = `<p class="a-head" aria-hidden="true"><span>#</span><span>Audit</span><span>Status</span><span>What the records show</span><span>Next date</span></p>
        ${part("Active", "active")}${part("Parked", "parked", "Set aside while the active work is finished.")}`;
    }
    const a = site.audits.find((x) => String(x.n) === parts[0]);
    if (a) {
      const row = $(`audit-${a.n}`);
      row.open = true;
      arrive(row, row.querySelector("summary"), first);
    }
    document.title = `${a ? `Audit ${a.n}, ${a.name}` : "All 10 audits"} | Public Gold`;
  }

  // Scroll to a part of a page and put the keyboard there. The first page a reader opens starts in place, without the ride.
  function arrive(el, target, first) {
    if (!first) target?.focus({ preventScroll: true });
    el.scrollIntoView({ block: "start", behavior: first || calm.matches ? "instant" : "smooth" });
  }

  // ---------- ledger

  // Two lists that never mix: our own mistakes, and the traps in agency files. "audits" means every entry in the first one.
  let ledger, kind = "audits", topicsOf = null;
  const KINDS = { audits: "All audit entries", claim: "Wrong claims", omission: "Notes", trap: "Traps in agency files" };
  const listOf = (k) => k === "trap" ? ledger.traps : ledger.entries;
  async function showLedger(parts, stale) {
    ledger = await get("ledger");
    if (stale()) return;
    const c = ledger.counts;
    if (!$("kinds").innerHTML) {
      $("kinds").innerHTML = [["audits", c.entries], ["claim", c.wrong_claims], ["omission", c.omissions], ["trap", c.traps]]
        .map(([k, n]) => `<button type="button" data-kind="${k}">${KINDS[k]} ${n}</button>`).join("");
      $("caught").innerHTML = '<option value="">Caught by anyone</option>' + ledger.caught.map(([k, n]) => `<option value="${esc(k)}">${esc(k)} (${n})</option>`).join("");
    }
    const entry = [...ledger.entries, ...ledger.traps].find((e) => e.id === parts[0]);
    // Keep the reader's filters. Clear them only when they would hide the entry this link points to.
    if (entry && !filtered().includes(entry)) clearFilters(entry.kind);
    if (!entry && kind === "trap") clearFilters("audits");  // the plain address always opens on our own mistakes
    drawLedger(entry?.id);
    document.title = `${kind === "trap" ? "Traps in agency files" : "Corrections"} | Public Gold`;
  }
  function clearFilters(to) { kind = to === "trap" ? "trap" : "audits"; $("topic").value = $("caught").value = $("lq").value = ""; }

  const words = (h) => new DOMParser().parseFromString(h, "text/html").body.textContent;
  const plain = (e) => (e.plain ??= norm([e.topic, e.title, e.date, e.how, e.kind === "trap" ? `Trap ${e.code}` : `${KINDS[e.kind]} Caught by ${e.caught} ${e.date ? "" : "Undated"}`, e.file, e.code_text, e.source, e.page,
    ...[e.head, e.wrong, e.where, e.right, e.naive, e.real, e.context, e.note].filter(Boolean).map(words)].filter(Boolean).join(" ")));

  const found = (list) => { const q = query("lq"); return list.filter((e) => !q || plain(e).includes(q)); };
  function filtered() {
    const t = $("topic").value, by = $("caught").value;
    return found(listOf(kind)).filter((e) => (kind === "audits" || kind === e.kind) && (!t || e.topic === t) && (!by || e.caught === by));
  }

  function entryHtml(e, hit) {
    const more = [];
    let body;
    if (e.kind === "trap") {
      body = `<h2>${e.head}</h2><p class="answer"><span class="vh">Naive answer: </span><s>${e.naive}</s> <span class="vh">Right answer: </span><strong>${e.real}</strong></p>
        <p class="right">${e.right}</p>${e.context ?? ""}<pre>${esc(e.code_text)}</pre><p class="right">${e.note}</p>`;
      more.push(["Source", e.source]);
    } else {
      body = (e.kind === "claim" ? `<p class="wrong"><span class="retracted">Retracted: </span><s>${e.wrong}</s>${e.where ? ` <small>${e.where}</small>` : ""}</p>` : `<h2>${e.head}</h2>`) + `<p class="right">${e.right}</p>`;
      more.push(["On GitHub", e.source]);
      if (e.page) more.push(["Audit", e.page]);
    }
    const meta = `<b>${esc(e.topic)}</b><a href="#ledger/${e.id}">${e.kind === "trap" ? `Trap ${esc(e.code)}` : esc(e.date || "Undated")}</a>${e.caught ? `<span>Caught by: ${esc(e.caught)}</span>` : ""}`;
    return `<article class="entry${hit ? " hit" : ""}" id="entry-${e.id}"><div class="meta">${meta}</div><div>${body}
      <p class="more">${more.map(([l, u]) => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(l)}</a>`).join("")}</p></div></article>`;
  }

  function drawLedger(hit) {
    const trap = kind === "trap", c = ledger.counts, set = listOf(kind);
    for (const b of document.querySelectorAll("[data-kind]")) b.setAttribute("aria-pressed", String(b.dataset.kind === kind));
    if (topicsOf !== set) {  // the two lists have no topic in common
      topicsOf = set;
      $("topic").innerHTML = `<option value="">All ${trap ? "agencies" : "topics"}</option>` + [...new Set(set.map((e) => e.topic))].map((t) => `<option>${esc(t)}</option>`).join("");
      $("topic").value = "";
      $("ledger-title").textContent = trap ? "What agency files can hide" : "What we got wrong";
      $("ledger-stand").textContent = trap ? `${c.traps} places where a real public file gives a clean-looking wrong answer.` : `${c.entries} entries from our own work: ${c.wrong_claims} wrong claims, crossed out, and ${c.omissions} notes.`;
      $("ledger-why").textContent = ledger.why[trap ? "traps" : "audits"];
    }
    $("caught").disabled = trap;  // no reviewer caught a trap
    if (trap) $("caught").value = "";
    const list = filtered(), q = $("lq").value.trim(), out = q ? found(set).length - list.length : 0, other = q ? found(listOf(trap ? "audits" : "trap")).length : 0;
    const more = (n, where, act) => n ? ` ${n} more match${n === 1 ? " is" : "es are"} ${where}. <button type="button" data-act="${act}">Show ${n === 1 ? "it" : "them"}</button>` : "";
    $("lcount").innerHTML = (list.length === set.length ? "" : `Showing ${list.length} of ${set.length}.`) + more(out, "hidden by your filters", "unfilter") + more(other, trap ? "in our own entries" : "in the agency traps", "cross");
    $("entries").innerHTML = list.map((e) => entryHtml(e, e.id === hit)).join("") || (out || other ? "" : '<p class="empty">Nothing matches. Try a shorter word or clear the filters.</p>');
    const el = hit && $("entry-" + hit);
    if (el) { const b = el.getBoundingClientRect(); if (b.top < 110 || b.top > innerHeight * 0.7) el.scrollIntoView({ block: "center" }); }
  }

  // ---------- method

  const PASSES = ["First pass", "Second pass", "Third pass", "Status"];
  const scorecard = ({ head, rows }) => `<table class="mini scores"><thead><tr>${head.map((h) => `<th scope="col">${esc(h)}</th>`).join("")}</tr></thead><tbody>${rows.map(([who, ...got]) =>
    `<tr><th scope="row">${esc(who)}</th>${got.map((g) => `<td${g === "Not run" ? ' class="none"' : ""}>${esc(g)}</td>`).join("")}</tr>`).join("")}</tbody></table>`;

  function showMethod(toEvals, first) {
    if (!$("checks").innerHTML) {
      $("checked").textContent = site.checked;
      $("checks").innerHTML = `<table class="plain stack"><thead><tr><th scope="col">Map</th>${PASSES.map((h) => `<th scope="col">${h}</th>`).join("")}</tr></thead><tbody>${site.layers.map((l) =>
        `<tr><th scope="row">${esc(l.title)}<small>Audit ${l.audit_n}</small></th>${[...l.checks, l.status].map((c, i) => `<td data-h="${PASSES[i]}">${esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
      $("downloads").innerHTML = [...site.layers.map((l) => l.id), "ledger"].map((n) => `<a href="data/${n}.json">${n}.json</a>`).join(", ");
      $("learned").textContent = site.evals.learned;
      $("claims").innerHTML = `${anchor({ label: "claims.json", url: site.claims.url })} lists ${site.claims.n} claims across all ${site.audits.length} audits, each with its evidence and what would prove it false. It is the best place to start if you want to break one.`;
      const { run, runs, url, traps, haystack, open_world, limits } = site.evals;
      $("evals-body").innerHTML = `<p>We turned traps from real public records into tests for AI agents. All of it is a draft: ${runs} saved runs, the last on ${esc(run)}. ${anchor({ label: "Every condition, score and file", url })}</p>
        <h3>${anchor({ label: traps.title, url: traps.url })}</h3><p>${esc(traps.text)}</p>
        <h3>${anchor({ label: haystack.title, url: haystack.url })}</h3><p>${esc(haystack.text)}</p>${scorecard(haystack)}<p class="fine">${esc(haystack.note)}</p>
        <h3>${anchor({ label: open_world.title, url: open_world.url })}</h3><p>${esc(open_world.text)}</p>
        <h3>What these tests do not show</h3><dl class="terms">${limits.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join("")}</dl>`;
      $("commit").innerHTML = `<a href="${site.repo}/tree/${site.commit}">commit ${site.commit.slice(0, 7)}</a>`;
      $("inputs").innerHTML = `<table class="plain"><thead><tr><th scope="col">File, as it was in that commit</th><th scope="col">SHA-256, first 12</th></tr></thead><tbody>${site.inputs.map((f) =>
        `<tr><td class="id"><a href="${site.repo}/blob/${site.commit}/${esc(f.file)}">${esc(f.file)}</a></td><td class="id">${f.sha256.slice(0, 12)}</td></tr>`).join("")}</tbody></table>`;
    }
    if (toEvals) arrive($("evals"), $("evals"), first);
    document.title = `${toEvals ? "How the AI is tested" : "How we check"} | Public Gold`;
  }

  // ---------- wiring

  let lastView = null, turn = 0;
  async function route() {
    // "Skip to content" is a jump inside the page, not a place in the site.
    if (location.hash === "#main" && lastView) return;
    const mine = ++turn, stale = () => mine !== turn;
    let hash = location.hash.slice(1);
    try { hash = decodeURIComponent(hash); } catch { /* a broken address opens the front page */ }
    const parts = hash.split("/").filter(Boolean);
    const toEvals = parts[0] === "evals", view = toEvals ? "method" : VIEWS.includes(parts[0]) ? parts[0] : "overview", first = lastView === null;
    $("fail").hidden = true;
    try {
      for (const v of VIEWS) $("view-" + v).hidden = v !== view;
      for (const a of document.querySelectorAll("[data-nav]")) current(a, a.dataset.nav === view, "page");
      if (view !== lastView || view !== "atlas" && !parts[1] && !toEvals) scrollTo(0, 0);
      lastView = view;
      if (view === "overview") showOverview();
      else if (view === "ledger") await showLedger(parts.slice(1), stale);
      else if (view === "audits") showAudits(parts.slice(1), first);
      else if (view === "method") showMethod(toEvals, first);
      else await showAtlas(parts.slice(1), stale);
    } catch (err) { fail(err); }
  }
  function fail(err) {
    console.error(err);
    const f = $("fail");
    f.hidden = false;
    f.textContent = location.protocol === "file:" ? "Browsers block data files opened straight from disk. In this folder run: python -m http.server, then open http://localhost:8000" : `The data did not load (${err.message}). Reload the page to try again.`;
    for (const v of VIEWS) $("view-" + v).hidden = true;
  }

  function wire() {
    $("layers").innerHTML = site.layers.map((l) => `<a href="#atlas/${l.id}" data-layer="${l.id}">${esc(l.title)}</a>`).join("");
    document.querySelector(".skip").addEventListener("click", (e) => { e.preventDefault(); $("main").focus({ preventScroll: true }); $("main").scrollIntoView(); });
    document.querySelector(".bar .mode").addEventListener("click", (e) => { const b = e.target.closest("[data-mode]"); if (b) go({ view: b.dataset.mode }); });
    $("csv").addEventListener("click", downloadCsv);
    $("zooms").addEventListener("click", (e) => { if (e.target.closest("button")) home(shown); });
    $("rail").addEventListener("change", (e) => { if (e.target.id === "jump" && e.target.value) go({ id: e.target.value }); });
    $("rail").addEventListener("click", (e) => {
      const bar = e.target.closest("a[data-id]");  // a chart row. Ours to handle, so the table view stays open
      if (bar && !e.ctrlKey && !e.metaKey && !e.shiftKey) { e.preventDefault(); go({ id: bar.dataset.id }); return; }
      const b = e.target.closest("button");
      if (!b) return;
      if (b.dataset.cls) {
        const off = hidden[shown.id], on = b.getAttribute("aria-pressed") !== "true", list = b.dataset.cls.split(" ");
        for (const c of list) on ? off.delete(c) : off.add(c);
        b.setAttribute("aria-pressed", String(on));
        if (mode === "table") { drawTable(); mapped = null; return; }
        if (list.includes("fed_only")) home(shown);  // all states, or back to North Carolina
        drawMarks(shown);
      } else if (b.dataset.act === "copy") copyLink(b);
      else if (b.dataset.act === "map") go({ view: "map" });
      else if (b.dataset.act === "ask") { const s = $("rail").querySelector(".ask"); s.focus({ preventScroll: true }); s.scrollIntoView({ block: phone.matches ? "start" : "nearest", behavior: calm.matches ? "auto" : "smooth" }); }
      else if (b.dataset.back !== undefined) go({ id: b.dataset.back || null });
      else if (b.dataset.id) go({ id: b.dataset.id });
    });
    $("table").addEventListener("click", (e) => {
      if (e.target.closest('[data-act="reveal"]')) {
        const q = query("q");
        reveal(new Set(shown.records.filter((r) => hay(shown, r).includes(q)).map((r) => r.cls)));
        drawTable();
        $("q").focus();
        return;
      }
      const h = e.target.closest("[data-col]");
      if (h) {
        const c = +h.dataset.col, s = sorts[shown.id], first = ["num", "num1", "pct", "usd", "date", "ym"].includes(shown.columns[c][1]) ? -1 : 1;
        sorts[shown.id] = s && s[0] === c ? [c, -s[1]] : [c, first];
        drawTable();
        $("table").querySelector(`[data-col="${c}"]`)?.focus();
        return;
      }
      const row = e.target.closest("tr[data-id]");
      if (row) go({ id: row.dataset.id });
    });
    $("q").addEventListener("input", drawTable);
    $("kinds").addEventListener("click", (e) => { const b = e.target.closest("[data-kind]"); if (b) { kind = b.dataset.kind; drawLedger(); } });
    $("lcount").addEventListener("click", (e) => {
      const b = e.target.closest("button"), q = $("lq").value;
      if (!b) return;
      const cross = b.dataset.act === "cross";  // go to the other list, or clear the filters on this one
      clearFilters(cross === (kind === "trap") ? "audits" : "trap");
      $("lq").value = q; drawLedger(); $("lq").focus();
    });
    for (const id of ["topic", "caught"]) $(id).addEventListener("change", () => drawLedger());
    $("lq").addEventListener("input", () => drawLedger());
    addEventListener("hashchange", route);
    phone.addEventListener("change", () => {
      gestures();
      if (mode !== "map" || $("view-atlas").hidden) { mapped = null; return; }
      if (map && shown) { map.invalidateSize(); home(shown); drawMarks(shown); }
    });
    touch.addEventListener("change", gestures);
    document.fonts.addEventListener("loadingdone", () => { if (map && mapped && !$("view-atlas").hidden) drawLabels(); });
    addEventListener("keydown", (e) => { if (e.key === "Escape" && picked && !$("view-atlas").hidden) go({ id: null }); });
  }

  async function start() {
    try { site = await get("site"); wire(); await route(); } catch (err) { fail(err); }
  }
  start();
})();
