"""MO-010C views: shoulders over time and the reach matrix.

Two charts, computed from the records and drawn in one self-contained page
(``views.html``) with the observatory's shared style:

- **Shoulders over time.** For each matched theorem, the share of its
  proof closure credited by a given date. set.mm: each assertion in the
  closure (axioms, definitions, theorems) at its first ``contributed``
  date, counted by month. Mathlib: each declaration in the closure that
  has a module in the extracted roots, at its module's copyright year. A
  module's copyright year is when the module was begun, not when each
  declaration in it was written, so the Mathlib line is coarse and early.
- **Reach matrix.** For each pair of matched theorems, whether one's proof
  closure reaches the other's designated declarations, in set.mm, in
  Mathlib, or in both (``two_libraries.py``'s evidence; other forms from
  ``variants.py`` are not added).

Dates and years are as the sources record them. The charts show when
credited work entered the libraries, not when the mathematics was found.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010c-basel-two-libraries/views.py \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        corpus/derived/mathlib/2026-12-07-6ab08a03 \
        path/to/dependencies.jsonl \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/views-v1
"""

from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

from se_math_ops.visualization.common import BASE_CSS, embed, with_theme

sys.path.insert(0, str(Path(__file__).parent))
import two_libraries as tl  # noqa: E402

SCHEMA = "se-math-ops/mo-010c-views/0.1.0"
ASSERTION = {"assertion-theorem", "assertion-axiom"}
BASEL = 14


def first_contributed(row: dict[str, Any]) -> str | None:
    """Earliest ``contributed`` date of a set.mm row, if any."""
    dates = [c["date"] for c in row.get("credits", []) if c["role"] == "contributed"]
    return min(dates) if dates else None


def main(argv: list[str]) -> None:
    """Write evidence.json and views.html, and print a summary."""
    mm_dir, ml_dir, deps, reach_path, out_dir = (Path(a) for a in argv[:5])
    rows = tl.setmm_rows(mm_dir)
    graph = tl.Graph(deps)
    reach = json.loads(reach_path.read_text(encoding="utf-8"))
    year: dict[str, int] = {}
    with (ml_dir / "modules.jsonl").open(encoding="utf-8") as f:
        for line in f:
            m = json.loads(line)
            if m["copyright_years"]:
                year[m["module"]] = min(m["copyright_years"])

    theorems: list[dict[str, Any]] = []
    for t in reach["theorems"]:
        top = t["setmm_labels"][0]
        labels = [
            x
            for x in tl.setmm_closure(rows, top) | {top}
            if rows[x].get("kind") in ASSERTION
        ]
        months: Counter[str] = Counter()
        undated = 0
        for x in labels:
            d = first_contributed(rows[x])
            if d is None:
                undated += 1
            else:
                months[d[:7]] += 1
        start = graph.ids[t["mathlib_decls"][0]["decl"]]
        years: Counter[int] = Counter()
        outside = no_year = 0
        for i in graph.closure(start) | {start}:
            module = graph.module.get(i)
            if module is None:
                outside += 1
            elif module not in year:
                no_year += 1
            else:
                years[year[module]] += 1
        theorems.append(
            {
                "number": t["number"],
                "title": t["title"],
                "setmm": {
                    "start": top,
                    "start_contributed": first_contributed(rows[top]),
                    "assertions": len(labels),
                    "without_contributed_date": undated,
                    "by_month": sorted([k, v] for k, v in months.items()),
                },
                "mathlib": {
                    "start": graph.names[start],
                    "start_module_year": year.get(graph.module.get(start, "")),
                    "declarations_in_roots": sum(years.values()) + no_year,
                    "outside_extracted_roots": outside,
                    "in_modules_without_year": no_year,
                    "by_year": sorted([k, v] for k, v in years.items()),
                },
                "reaches": {
                    "setmm": t["setmm_reaches"],
                    "mathlib": t["mathlib_reaches"],
                },
            }
        )

    pairs = Counter()
    for t in theorems:
        mm, ml = set(t["reaches"]["setmm"]), set(t["reaches"]["mathlib"])
        pairs["both"] += len(mm & ml)
        pairs["setmm_only"] += len(mm - ml)
        pairs["mathlib_only"] += len(ml - mm)
    here = Path(__file__).parent
    evidence = {
        "schema": SCHEMA,
        "semantics": "Per matched theorem: set.mm closure assertions by month "
        "of first 'contributed' credit; Mathlib closure declarations in the "
        "extracted roots by module copyright year; and the list numbers each "
        "proof reaches (designated declarations only). Dates as the sources "
        "record them.",
        "input_sha256": {
            "statements.jsonl": tl.sha256(mm_dir / "statements.jsonl"),
            "modules.jsonl": tl.sha256(ml_dir / "modules.jsonl"),
            "dependencies.jsonl": tl.sha256(deps),
            "two_libraries evidence.json": tl.sha256(reach_path),
        },
        "code_sha256": {
            n: tl.sha256(here / n, lf=True) for n in ("views.py", "two_libraries.py")
        },
        "summary": {
            "theorems": len(theorems),
            "reach_pairs": dict(sorted(pairs.items())),
        },
        "theorems": theorems,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    text = json.dumps(evidence, indent=1, ensure_ascii=False) + "\n"
    (out_dir / "evidence.json").write_text(text, encoding="utf-8", newline="\n")
    page = {
        "basel": BASEL,
        "evidence_sha256": tl.sha256(out_dir / "evidence.json", lf=True),
        "inputs": evidence["input_sha256"],
        "theorems": theorems,
    }
    html = TEMPLATE.replace("/*CSS*/", BASE_CSS + EXTRA_CSS).replace(
        "/*DATA*/", embed(page)
    )
    (out_dir / "views.html").write_text(
        with_theme(html), encoding="utf-8", newline="\n"
    )
    print(json.dumps(evidence["summary"]))
    b = next(t for t in theorems if t["number"] == BASEL)
    print(json.dumps({k: b[k] for k in ("setmm", "mathlib")})[:800])


EXTRA_CSS = r"""
.mult { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 6px; }
.panel { all: unset; display: block; cursor: pointer; border: 1px solid var(--border);
  border-radius: 6px; padding: 4px 6px 2px; background: var(--surface-1); }
.panel:hover { background: var(--wash); }
.panel[aria-pressed="true"] { outline: 2px solid var(--text-secondary); }
.panel:focus-visible { outline: 2px solid var(--series-1); outline-offset: 2px; }
.panel .t { font-size: 11px; color: var(--text-secondary); white-space: nowrap;
  overflow: hidden; text-overflow: ellipsis; }
.cap { color: var(--text-secondary); font-size: 12px; margin: 6px 0 0; }
.cap code { font-size: 11px; word-break: break-all; }
svg .gridline { stroke: var(--grid); stroke-width: 1; }
svg .axisline { stroke: var(--axis); stroke-width: 1; }
svg .ref { stroke: var(--axis); stroke-width: 1; stroke-dasharray: 3 3; }
svg .s1 { stroke: var(--series-1); }
svg .s2 { stroke: var(--series-2); }
svg .f1 { fill: var(--series-1); }
svg .f2 { fill: var(--series-2); }
svg .cross { stroke: var(--text-secondary); stroke-width: 1; }
svg .diag { fill: var(--grid); }
svg .hit { fill: transparent; }
svg .ink { fill: var(--text-primary); }
"""

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MO-010C views: shoulders over time and reach</title>
<style>/*CSS*/</style>
</head>
<body>
<div class="viz-root">
<h1>MO-010C: Basel in two libraries</h1>
<p class="sub">Two views of the 69 theorems matched between set.mm and Mathlib.
Built from recorded evidence; dates and credit as the sources record them.</p>

<div class="card">
  <h2>Shoulders over time</h2>
  <p class="sub">Share of a proof's closure credited by each date: set.mm by month of
  first <q>contributed</q> credit, Mathlib by the copyright year of each declaration's
  module. A module's year is when the module was begun, so the Mathlib line is coarse and
  early. Some module years precede mathlib itself (begun in 2017): a module keeps the year its
  header gives. This shows when credited work entered each library, not when the mathematics was found.</p>
  <div class="controls">
    <label for="pick">Theorem</label> <select id="pick"></select>
  </div>
  <div class="legend" id="legend"></div>
  <div id="detail"></div>
  <p class="cap" id="detail-note"></p>
  <details><summary>Table view</summary><div id="detail-table"></div></details>
</div>

<div class="card">
  <h2>All 69 theorems</h2>
  <p class="sub">Same axes for each panel: 1990 to 2026 across, 0 to 100% up.
  Select a panel to show it above.</p>
  <div class="mult" id="mult"></div>
</div>

<div class="card">
  <h2>Reach matrix</h2>
  <p class="sub">Row: the proof. Column: a listed theorem its closure reaches (designated
  declarations only). Upper-left triangle: set.mm reaches it. Lower-right triangle: Mathlib
  reaches it. A full square: both.</p>
  <div class="legend" id="mlegend"></div>
  <div id="matrix" style="overflow-x:auto"></div>
  <p class="cap" id="matrix-note"></p>
  <details><summary>Table view</summary><div id="matrix-table"></div></details>
</div>

<p class="cap" id="prov"></p>
<div class="tip" id="tip" role="tooltip"></div>
</div>
<script type="application/json" id="data">/*DATA*/</script>
<script>
const D = JSON.parse(document.getElementById("data").textContent);
const T = D.theorems, byNum = new Map(T.map(t => [t.number, t]));
const NS = "http://www.w3.org/2000/svg";
const tip = document.getElementById("tip");
function el(tag, attrs = {}, ...kids) {
  const e = tag.startsWith("svg:") ? document.createElementNS(NS, tag.slice(4)) : document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) { if (k === "text") e.textContent = v; else e.setAttribute(k, v); }
  for (const c of kids) e.append(c);
  return e;
}
function showTip(ev, html) {
  tip.innerHTML = html; tip.style.display = "block";
  const x = Math.min(ev.clientX + 12, window.innerWidth - tip.offsetWidth - 8);
  tip.style.left = x + "px"; tip.style.top = (ev.clientY + 12) + "px";
}
function hideTip() { tip.style.display = "none"; }
window.addEventListener("scroll", hideTip, { passive: true });
const pct = v => (100 * v).toFixed(1) + "%";
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const swatch = cls => `<span class="sw" style="background:var(--series-${cls})"></span>`;

// --- series: cumulative share as step points [t (fractional year), share] ---
const Y0 = 1990, Y1 = 2027;
function mmSeries(t) {
  const n = t.setmm.assertions; let c = 0; const pts = [[Y0, 0]];
  for (const [m, k] of t.setmm.by_month) {
    const x = +m.slice(0, 4) + (+m.slice(5, 7) - 1) / 12;
    pts.push([x, c / n]); c += k; pts.push([x, c / n]);
  }
  pts.push([Y1, c / n]); return pts;
}
function mlSeries(t) {
  const n = t.mathlib.declarations_in_roots; let c = 0; const pts = [[Y0, 0]];
  for (const [y, k] of t.mathlib.by_year) { pts.push([y, c / n]); c += k; pts.push([y, c / n]); }
  pts.push([Y1, c / n]); return pts;
}
function at(pts, x) { let v = 0; for (const [px, py] of pts) { if (px <= x) v = py; else break; } return v; }
const path = (pts, sx, sy) => pts.map(([x, y], i) => (i ? "L" : "M") + sx(x).toFixed(1) + " " + sy(y).toFixed(1)).join("");

document.getElementById("legend").innerHTML =
  `<span>${swatch(1)}set.mm (month of first contribution)</span><span>${swatch(2)}Mathlib (module copyright year)</span>`;

function drawDetail(t) {
  const W = 760, H = 320, m = { l: 44, r: 120, t: 40, b: 28 };
  const sx = x => m.l + (x - Y0) / (Y1 - Y0) * (W - m.l - m.r);
  const sy = y => H - m.b - y * (H - m.t - m.b);
  const svg = el("svg:svg", { viewBox: `0 0 ${W} ${H}`, width: "100%", role: "img",
    "aria-label": `Share of the closure of #${t.number} ${t.title} credited by date, set.mm and Mathlib` });
  for (const v of [0, .25, .5, .75, 1]) {
    svg.append(el("svg:line", { class: "gridline", x1: m.l, x2: W - m.r, y1: sy(v), y2: sy(v) }));
    svg.append(el("svg:text", { x: m.l - 6, y: sy(v) + 4, "text-anchor": "end", text: (v * 100) + "%" }));
  }
  for (let y = 1990; y <= 2025; y += 5)
    svg.append(el("svg:text", { x: sx(y), y: H - 8, "text-anchor": "middle", text: y }));
  svg.append(el("svg:line", { class: "axisline", x1: m.l, x2: W - m.r, y1: sy(0), y2: sy(0) }));
  const a = mmSeries(t), b = mlSeries(t);
  // reference marks: when each library's own statement entered
  const refs = [];
  if (t.setmm.start_contributed) { const d = t.setmm.start_contributed;
    refs.push([+d.slice(0, 4) + (+d.slice(5, 7) - 1) / 12, `${t.setmm.start} contributed ${d}`, 1]); }
  if (t.mathlib.start_module_year) refs.push([t.mathlib.start_module_year, `${t.mathlib.start}: module year ${t.mathlib.start_module_year}`, 2]);
  const short = [t.setmm.start, t.mathlib.start];
  refs.forEach(([x, , k], i) => {
    const s = short[k - 1];
    svg.append(el("svg:line", { class: "ref", x1: sx(x), x2: sx(x), y1: sy(1) - 4, y2: sy(0) }));
    const right = sx(x) + 6.2 * s.length > W - m.r;
    svg.append(el("svg:text", { x: sx(x) + (right ? -4 : 4), y: 11 + 13 * i, "text-anchor": right ? "end" : "start", text: s }));
  });
  svg.append(el("svg:path", { d: path(a, sx, sy), class: "s1", fill: "none", "stroke-width": 2, "stroke-linejoin": "round" }));
  svg.append(el("svg:path", { d: path(b, sx, sy), class: "s2", fill: "none", "stroke-width": 2, "stroke-linejoin": "round" }));
  // direct labels at line ends, nudged apart
  let ya = sy(a.at(-1)[1]), yb = sy(b.at(-1)[1]);
  if (Math.abs(ya - yb) < 14) { const mid = (ya + yb) / 2, s = ya <= yb ? -1 : 1; ya = mid + 7 * s; yb = mid - 7 * s; }
  svg.append(el("svg:text", { x: W - m.r + 6, y: ya + 4, class: "ink", text: `set.mm ${pct(a.at(-1)[1])}` }));
  svg.append(el("svg:text", { x: W - m.r + 6, y: yb + 4, class: "ink", text: `Mathlib ${pct(b.at(-1)[1])}` }));
  // crosshair + tooltip
  const cross = el("svg:line", { class: "cross", y1: sy(1), y2: sy(0), visibility: "hidden" });
  const da = el("svg:circle", { r: 4, class: "f1", stroke: "var(--surface-1)", "stroke-width": 2, visibility: "hidden" });
  const db = el("svg:circle", { r: 4, class: "f2", stroke: "var(--surface-1)", "stroke-width": 2, visibility: "hidden" });
  svg.append(cross, da, db);
  const hit = el("svg:rect", { class: "hit", x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b });
  hit.addEventListener("pointermove", ev => {
    const r = svg.getBoundingClientRect(), x = Y0 + ((ev.clientX - r.left) * W / r.width - m.l) / (W - m.l - m.r) * (Y1 - Y0);
    const yr = Math.floor(x), mo = Math.floor((x - yr) * 12);
    const va = at(a, x), vb = at(b, x), X = sx(x);
    for (const [c, v] of [[da, va], [db, vb]]) { c.setAttribute("cx", X); c.setAttribute("cy", sy(v)); c.setAttribute("visibility", "visible"); }
    cross.setAttribute("x1", X); cross.setAttribute("x2", X); cross.setAttribute("visibility", "visible");
    const near = refs.filter(([rx]) => Math.abs(rx - x) < 0.5).map(([, s]) => `<div class="muted">${esc(s)}</div>`).join("");
    showTip(ev, `<b>${yr}-${String(mo + 1).padStart(2, "0")}</b><div>${swatch(1)}set.mm ${pct(va)}</div><div>${swatch(2)}Mathlib ${pct(vb)}</div>${near}`);
  });
  hit.addEventListener("pointerleave", () => { hideTip(); for (const c of [cross, da, db]) c.setAttribute("visibility", "hidden"); });
  svg.append(hit);
  document.getElementById("detail").replaceChildren(svg);
  const s = t.setmm, l = t.mathlib;
  document.getElementById("detail-note").innerHTML =
    `#${t.number} ${esc(t.title.replace(/\.+$/, ""))}. set.mm: closure of <code>${esc(s.start)}</code>, ${s.assertions.toLocaleString()} assertions` +
    (s.without_contributed_date ? `, ${s.without_contributed_date} without a contribution date (not counted, so the line ends below 100%)` : "") +
    `; dashed line: <code>${esc(s.start)}</code>, contributed ${esc(s.start_contributed)}. ` +
    `Mathlib: closure of <code>${esc(l.start)}</code>, ${l.declarations_in_roots.toLocaleString()} declarations in the extracted roots` +
    (l.in_modules_without_year ? `, ${l.in_modules_without_year} in modules without a copyright year (not counted)` : "") +
    `; ${l.outside_extracted_roots.toLocaleString()} outside the roots (Lean core and dependencies) are left out; dashed line: <code>${esc(l.start)}</code>, module year ${l.start_module_year}.`;
  const years = []; for (let y = 1990; y <= 2026; y++) years.push(y);
  const tbl = el("table", {}, el("tr", {}, el("th", { text: "End of year" }), el("th", { text: "set.mm share" }), el("th", { text: "Mathlib share" })));
  for (const y of years) {
    const va = at(a, y + 0.999), vb = at(b, y + 0.999);
    if (va === 0 && vb === 0) continue;
    tbl.append(el("tr", {}, el("td", { text: y }), el("td", { class: "n", text: pct(va) }), el("td", { class: "n", text: pct(vb) })));
  }
  document.getElementById("detail-table").replaceChildren(tbl);
  for (const p of document.querySelectorAll(".panel")) p.setAttribute("aria-pressed", p.dataset.n == t.number);
}

const pick = document.getElementById("pick");
for (const t of T) pick.append(el("option", { value: t.number, text: `#${t.number} ${t.title}` }));
pick.value = D.basel;
pick.addEventListener("change", () => drawDetail(byNum.get(+pick.value)));

// --- small multiples ---
const mult = document.getElementById("mult");
for (const t of T) {
  const W = 140, H = 56, sx = x => 2 + (x - Y0) / (Y1 - Y0) * (W - 4), sy = y => H - 2 - y * (H - 4);
  const svg = el("svg:svg", { viewBox: `0 0 ${W} ${H}`, width: "100%", "aria-hidden": "true" });
  svg.append(el("svg:line", { class: "axisline", x1: 2, x2: W - 2, y1: sy(0), y2: sy(0) }));
  svg.append(el("svg:line", { class: "gridline", x1: 2, x2: W - 2, y1: sy(1), y2: sy(1) }));
  const a = mmSeries(t), b = mlSeries(t);
  svg.append(el("svg:path", { d: path(a, sx, sy), class: "s1", fill: "none", "stroke-width": 1.5 }));
  svg.append(el("svg:path", { d: path(b, sx, sy), class: "s2", fill: "none", "stroke-width": 1.5 }));
  const label = `#${t.number} ${t.title}: set.mm ${pct(a.at(-1)[1])} of ${t.setmm.assertions}, Mathlib ${pct(b.at(-1)[1])} of ${t.mathlib.declarations_in_roots}`;
  const btn = el("button", { class: "panel", "data-n": t.number, "aria-label": label, "aria-pressed": "false" },
    el("div", { class: "t", text: `#${t.number} ${t.title}` }), svg);
  btn.addEventListener("click", () => { pick.value = t.number; drawDetail(t); document.getElementById("detail").scrollIntoView({ behavior: "smooth", block: "center" }); });
  btn.addEventListener("pointermove", ev => showTip(ev, esc(label)));
  btn.addEventListener("pointerleave", hideTip);
  mult.append(btn);
}
drawDetail(byNum.get(D.basel));

// --- reach matrix ---
(function () {
  const N = T.length, C = 9, L = 40, W = L + N * C + 4, H = L + N * C + 4;
  const idx = new Map(T.map((t, i) => [t.number, i]));
  const svg = el("svg:svg", { viewBox: `0 0 ${W} ${H}`, width: Math.min(W * 1.4, 860), role: "img",
    "aria-label": "Matrix of which listed theorems each proof's closure reaches, in set.mm and Mathlib" });
  for (let i = 0; i < N; i++) {
    svg.append(el("svg:rect", { class: "diag", x: L + i * C, y: L + i * C, width: C, height: C }));
    if (i % 5 === 0 || i === N - 1) {
      svg.append(el("svg:text", { x: L - 4, y: L + i * C + C - 1, "text-anchor": "end", "font-size": 8, text: "#" + T[i].number }));
      svg.append(el("svg:text", { x: L + i * C + C / 2, y: L - 4, "text-anchor": "middle", "font-size": 8, text: "#" + T[i].number }));
    }
  }
  for (let i = 0; i <= N; i += 5) {
    svg.append(el("svg:line", { class: "gridline", x1: L, x2: L + N * C, y1: L + i * C, y2: L + i * C }));
    svg.append(el("svg:line", { class: "gridline", y1: L, y2: L + N * C, x1: L + i * C, x2: L + i * C }));
  }
  const rows = [];
  for (const t of T) {
    const i = idx.get(t.number), mm = new Set(t.reaches.setmm), ml = new Set(t.reaches.mathlib);
    for (const n of [...new Set([...mm, ...ml])].sort((p, q) => idx.get(p) - idx.get(q))) {
      const j = idx.get(n); if (j === undefined) continue;
      const x = L + j * C, y = L + i * C, g = 1;
      const kind = mm.has(n) && ml.has(n) ? "both" : mm.has(n) ? "set.mm only" : "Mathlib only";
      if (mm.has(n)) svg.append(el("svg:path", { class: "f1", d: `M${x + g} ${y + g}H${x + C - g}L${x + g} ${y + C - g}Z` }));
      if (ml.has(n)) svg.append(el("svg:path", { class: "f2", d: `M${x + C - g} ${y + g}V${y + C - g}H${x + g}Z` }));
      const u = byNum.get(n);
      const hit = el("svg:rect", { class: "hit", x, y, width: C, height: C });
      hit.addEventListener("pointermove", ev => showTip(ev, `<b>#${t.number} ${esc(t.title)}</b><div class="muted">reaches</div><b>#${n} ${esc(u.title)}</b><div>${kind}</div>`));
      hit.addEventListener("pointerleave", hideTip);
      svg.append(hit);
      rows.push([t, u, kind]);
    }
  }
  document.getElementById("matrix").replaceChildren(svg);
  const count = k => rows.filter(r => r[2] === k).length;
  document.getElementById("mlegend").innerHTML =
    `<span>${swatch(1)}set.mm reaches (upper-left): ${count("set.mm only")} only</span><span>${swatch(2)}Mathlib reaches (lower-right): ${count("Mathlib only")} only</span><span>both (full square): ${count("both")}</span>`;
  document.getElementById("matrix-note").textContent =
    "Rows and columns in list order. Designated declarations only: section 9 of the findings recovers three more set.mm reaches through other forms (#9 to #15, #14 to #17, #46 to #37), not drawn here.";
  const tbl = el("table", {}, el("tr", {}, el("th", { text: "Proof" }), el("th", { text: "Reaches" }), el("th", { text: "Library" })));
  for (const [t, u, k] of rows) tbl.append(el("tr", {}, el("td", { text: `#${t.number} ${t.title}` }), el("td", { text: `#${u.number} ${u.title}` }), el("td", { text: k })));
  document.getElementById("matrix-table").replaceChildren(tbl);
})();

document.getElementById("prov").innerHTML = "Evidence: <code>runs/views-v1/evidence.json</code> sha256 <code>" + D.evidence_sha256 +
  "</code>. Inputs: " + Object.entries(D.inputs).map(([k, v]) => `${esc(k)} <code>${v.slice(0, 12)}…</code>`).join(", ") +
  ". set.mm is CC0; Mathlib is Apache-2.0. Credit is shown as each source records it.";
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main(sys.argv[1:])
