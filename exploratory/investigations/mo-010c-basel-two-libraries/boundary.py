"""MO-010C boundary view: each proof's own part and where it leaves it.

For each matched theorem and each library, the script takes the family
recorded by ``family.py`` (the part of the proof written for it) and
records every reference from the family to the rest of the library. It
then draws the two libraries side by side in ``boundary.html``.

Boundary targets are shown in two ways:

- **marked**: a target the family's own text names (a set.mm ``~``
  citation; a Mathlib backticked identifier), a designated listed
  theorem, or, for Leibniz (#26), a declaration paired with a stated step
  in findings section 4. That pairing is an investigator reading and is
  marked as one;
- **grouped**: every other target, counted under the source's own kind
  (set.mm statement kind; Lean declaration kind), with Mathlib's
  generated declarations, tactic modules and declarations outside the
  extracted roots counted separately.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010c-basel-two-libraries/boundary.py \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        corpus/derived/mathlib/2026-12-07-6ab08a03 \
        corpus/raw/mathlib/2026-12-07-6ab08a03 \
        path/to/dependencies.jsonl \
        exploratory/investigations/mo-010c-basel-two-libraries/runs \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/boundary-v1

The runs folder supplies ``snapshot-v1`` and ``family-v1``.
"""

from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

from se_math_ops.visualization.common import BASE_CSS, embed, with_theme

sys.path.insert(0, str(Path(__file__).parent))
import family as fm  # noqa: E402
import named as nm  # noqa: E402
import two_libraries as tl  # noqa: E402
import views  # noqa: E402

SCHEMA = "se-math-ops/mo-010c-boundary/0.1.0"
DEFAULT = 26
# WHY: findings section 4 pairs Leibniz's stated steps across the libraries
# by reading the quoted sources. It is a reading, so it is kept apart from
# what the records mark and labelled as such on the page.
PAIRED = {
    26: [
        [
            "Alternating series converges",
            "iseralt",
            "Antitone.tendsto_alternating_series_of_tendsto_zero",
        ],
        ["Power series of arctan", "atantayl2", "Real.hasSum_arctan"],
        [
            "Abel's theorem",
            "abelth2",
            "Real.tendsto_tsum_powerSeries_nhdsWithin_lt",
        ],
        ["Arctan continuous at 1", "atancn", "Real.continuous_arctan"],
    ]
}


def main(argv: list[str]) -> None:
    """Write evidence.json and boundary.html, and print a summary."""
    mm_dir, ml_dir, ml_raw, deps, runs, out_dir = (Path(a) for a in argv[:6])
    rows = tl.setmm_rows(mm_dir)
    graph = tl.Graph(deps)
    text = nm.MathlibText(ml_dir, ml_raw)
    mm_how = nm.setmm_how(rows)
    ml_how = nm.mathlib_how(graph, text)
    snap_path = runs / "snapshot-v1" / "evidence.json"
    family_path = runs / "family-v1" / "evidence.json"
    snap = {
        t["number"]: t for t in json.loads(snap_path.read_text("utf-8"))["theorems"]
    }
    fams = json.loads(family_path.read_text("utf-8"))["theorems"]
    authors: dict[str, list[str]] = {}
    with (ml_dir / "modules.jsonl").open(encoding="utf-8") as f:
        for line in f:
            m = json.loads(line)
            authors[m["module"]] = m["authors"]
    mm_listed = {x: t for t, s in snap.items() for x in s["setmm_labels"]}
    ml_listed = {d["decl"]: t for t, s in snap.items() for d in s["mathlib_decls"]}

    def ml_group(v: int) -> str:
        name, module = graph.names[v], graph.module.get(v)
        if module is None:
            return "outside the extracted roots"
        if fm.generated(name):
            return "generated or private"
        if module.startswith("Mathlib.Tactic") or name.startswith("Mathlib."):
            return "tactic"
        return graph.kind.get(v, "unknown")

    theorems: list[dict[str, Any]] = []
    for ft in fams:
        n = ft["number"]
        paired = PAIRED.get(n, [])
        out: dict[str, Any] = {"number": n, "title": ft["title"], "paired": paired}

        # --- set.mm ---
        fam = ft["setmm"]["family"]
        inside = set(fam)
        marks: dict[str, dict[str, Any]] = {}
        groups: dict[str, Counter[str]] = {}
        named_by: dict[str, list[str]] = {}
        for k, u in enumerate(fam):
            for v in rows[u]["proof_references"]:
                if v in inside:
                    continue
                how = mm_how(u, v)
                why = []
                if how and how.startswith("down:"):
                    why.append("named")
                if v in mm_listed:
                    why.append(f"#{mm_listed[v]}")
                if any(p[1] == v for p in paired):
                    why.append("paired")
                if why:
                    m = marks.setdefault(
                        v,
                        {
                            "name": v,
                            "why": [],
                            "from": [],
                            "credits": rows[v].get("credits", []),
                        },
                    )
                    m["why"] = sorted(set(m["why"]) | set(why))
                    if k not in m["from"]:
                        m["from"].append(k)
                    if "named" in why:
                        named_by.setdefault(v, []).append(u)
                else:
                    kind = rows[v].get("kind", "unknown")
                    groups.setdefault(kind, Counter())[v] += 1
        out["setmm"] = {
            "family": [{"name": u, "credits": rows[u].get("credits", [])} for u in fam],
            "marked": sorted(marks.values(), key=lambda m: m["name"]),
            "groups": {g: sorted(c) for g, c in sorted(groups.items())},
            "boundary_targets": len(marks) + sum(len(c) for c in groups.values()),
        }

        # --- Mathlib ---
        fam_ids = [graph.ids[x] for x in ft["mathlib"]["family"]]
        inside_ids = set(fam_ids)
        mmarks: dict[int, dict[str, Any]] = {}
        mgroups: dict[str, set[str]] = {}
        for k, u in enumerate(fam_ids):
            for v in graph.adj[u]:
                if v in inside_ids:
                    continue
                name = graph.names[v]
                how = ml_how(u, v)
                why = []
                if how and how.startswith("down:"):
                    why.append("named")
                if name in ml_listed:
                    why.append(f"#{ml_listed[name]}")
                if any(p[2] == name for p in paired):
                    why.append("paired")
                if why:
                    module = graph.module.get(v)
                    m = mmarks.setdefault(
                        v,
                        {
                            "name": name,
                            "why": [],
                            "from": [],
                            "module": module,
                            "module_authors": authors.get(module or "", []),
                        },
                    )
                    m["why"] = sorted(set(m["why"]) | set(why))
                    if k not in m["from"]:
                        m["from"].append(k)
                else:
                    mgroups.setdefault(ml_group(v), set()).add(name)
        out["mathlib"] = {
            "family": [
                {"name": graph.names[u], "generated": fm.generated(graph.names[u])}
                for u in fam_ids
            ],
            "module": ft["mathlib"]["module"],
            "module_authors": ft["mathlib"]["module_authors"],
            "marked": sorted(mmarks.values(), key=lambda m: m["name"]),
            "groups": {g: sorted(s) for g, s in sorted(mgroups.items())},
            "boundary_targets": len(mmarks) + sum(len(s) for s in mgroups.values()),
        }
        theorems.append(out)

    here = Path(__file__).parent
    evidence = {
        "schema": SCHEMA,
        "semantics": "For each matched theorem and library: the family from "
        "family-v1, and every reference from it to the rest of the library. "
        "Marked targets: named by the family's text, designated listed "
        "theorems, or (#26 only) paired with a stated step by investigator "
        "reading (findings section 4). Other targets grouped by the source's "
        "own kind.",
        "input_sha256": {
            "statements.jsonl": tl.sha256(mm_dir / "statements.jsonl"),
            "declarations.jsonl": tl.sha256(ml_dir / "declarations.jsonl"),
            "modules.jsonl": tl.sha256(ml_dir / "modules.jsonl"),
            "dependencies.jsonl": tl.sha256(deps),
            "snapshot-v1 evidence.json": tl.sha256(snap_path),
            "family-v1 evidence.json": tl.sha256(family_path),
        },
        "code_sha256": {
            n: tl.sha256(here / n, lf=True)
            for n in (
                "boundary.py",
                "views.py",
                "family.py",
                "named.py",
                "two_libraries.py",
            )
        },
        "theorems": theorems,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    body = json.dumps(evidence, indent=1, ensure_ascii=False) + "\n"
    (out_dir / "evidence.json").write_text(body, encoding="utf-8", newline="\n")
    page = {
        "default": DEFAULT,
        "evidence_sha256": tl.sha256(out_dir / "evidence.json", lf=True),
        "inputs": evidence["input_sha256"],
        "theorems": theorems,
    }
    html = TEMPLATE.replace("/*CSS*/", BASE_CSS + views.EXTRA_CSS + EXTRA_CSS)
    html = html.replace("/*DATA*/", embed(page))
    (out_dir / "boundary.html").write_text(
        with_theme(html), encoding="utf-8", newline="\n"
    )
    for t in theorems:
        if t["number"] in (14, 26, 67):
            for lib in ("setmm", "mathlib"):
                s = t[lib]
                print(
                    f"#{t['number']} {lib}: family {len(s['family'])}, "
                    f"targets {s['boundary_targets']}, marked "
                    f"{[(m['name'], m['why']) for m in s['marked']]}, groups "
                    f"{ {g: len(v) for g, v in s['groups'].items()} }"
                )


EXTRA_CSS = r"""
.libs { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
@media (max-width: 900px) { .libs { grid-template-columns: 1fr; } }
svg .node { fill: var(--surface-1); stroke: var(--axis); stroke-width: 1; }
svg .own1 { fill: var(--series-1); fill-opacity: 0.10; stroke: var(--series-1); stroke-width: 1; }
svg .own2 { fill: var(--series-2); fill-opacity: 0.10; stroke: var(--series-2); stroke-width: 1; }
svg .named { stroke: var(--text-primary); stroke-width: 2; }
svg .paired { stroke: var(--text-primary); stroke-width: 1.5; stroke-dasharray: 4 3; }
svg .edge { fill: none; stroke: var(--axis); stroke-width: 1; }
svg .edge.hot { stroke: var(--text-secondary); stroke-width: 1.5; }
svg .agg { fill: var(--grid); }
svg .name { fill: var(--text-primary); font-size: 11px; }
svg .note { fill: var(--text-secondary); font-size: 10px; }
.key { display: flex; flex-wrap: wrap; gap: 14px; font-size: 12px; color: var(--text-secondary); margin: 4px 0 8px; }
.key svg { vertical-align: -3px; margin-right: 4px; }
"""

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MO-010C: the proof's own part and its boundary</title>
<style>/*CSS*/</style>
</head>
<body>
<div class="viz-root">
<h1>The proof's own part and its boundary</h1>
<p class="sub">For each matched theorem, the part of the proof written for it (left in each
panel) and the references by which it leaves into the rest of the library (right). From the
records of <code>family.py</code>: set.mm lemmas that cite what they are for or extend the
theorem's label with <q>lem</q>; Mathlib declarations in the theorem's own module.</p>
<div class="controls"><label for="pick">Theorem</label> <select id="pick"></select></div>
<div class="key">
  <span><svg width="22" height="12"><rect x="1" y="1" width="20" height="10" rx="3" class="node named"/></svg>named in the family's own text</span>
  <span><svg width="22" height="12"><rect x="1" y="1" width="20" height="10" rx="3" class="node paired"/></svg>paired with a stated step (investigator reading, findings section 4)</span>
  <span><svg width="22" height="12"><rect x="1" y="1" width="20" height="10" rx="3" class="node"/></svg><b>#n</b> a listed theorem</span>
  <span><svg width="22" height="12"><rect x="1" y="1" width="20" height="10" rx="3" class="agg"/></svg>other targets, by the source's kind</span>
</div>
<div class="libs">
  <div class="card"><h2>set.mm</h2><div id="mm"></div><p class="cap" id="mm-cap"></p></div>
  <div class="card"><h2>Mathlib</h2><div id="ml"></div><p class="cap" id="ml-cap"></p></div>
</div>
<div class="card" id="steps-card"><h2>Stated steps, paired</h2><p class="sub">Investigator reading of the quoted
sources (findings section 4), shown only where the findings make one.</p><div id="steps"></div></div>
<div class="card"><h2>Table view</h2>
  <details><summary>Marked boundary targets</summary><div id="t-marked"></div></details>
  <details><summary>All other boundary targets, by kind</summary><div id="t-groups"></div></details>
</div>
<p class="cap" id="prov"></p>
<div class="tip" id="tip" role="tooltip"></div>
</div>
<script type="application/json" id="data">/*DATA*/</script>
<script>
const D = JSON.parse(document.getElementById("data").textContent);
const T = D.theorems, byNum = new Map(T.map(t => [t.number, t]));
const NS = "http://www.w3.org/2000/svg", tip = document.getElementById("tip");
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
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const fit = (s, n) => s.length > n ? s.slice(0, n - 1) + "…" : s;
const credit = cs => (cs || []).map(c => `${c.role} ${c.name} ${c.date}`).join("; ");
const MAXFAM = 12;

function panel(lib, t) {
  const s = t[lib], k = lib === "setmm" ? 1 : 2;
  // family display nodes: up to MAXFAM own members, generated ones folded
  const fam = s.family, show = [], idx = new Map();
  fam.forEach((f, i) => { if (!f.generated && show.length < MAXFAM) { idx.set(i, show.length); show.push({ label: f.name, tipText: f.credits ? credit(f.credits) : "" }); } });
  const gen = fam.map((f, i) => i).filter(i => !idx.has(i) && fam[i].generated);
  const more = fam.map((f, i) => i).filter(i => !idx.has(i) && !fam[i].generated);
  if (more.length) { more.forEach(i => idx.set(i, show.length)); show.push({ label: `+${more.length} more`, tipText: more.map(i => fam[i].name).join(", ") }); }
  if (gen.length) { gen.forEach(i => idx.set(i, show.length)); show.push({ label: `${gen.length} generated`, tipText: gen.map(i => fam[i].name).join(", ") }); }
  const groups = Object.entries(s.groups).sort((a, b) => b[1].length - a[1].length);
  const W = 520, R = 26, colA = 8, wA = 190, colB = 300, wB = 212, top = 8;
  const rightRows = s.marked.length + groups.length;
  const H = top * 2 + Math.max(show.length, rightRows) * R + 4;
  const svg = el("svg:svg", { viewBox: `0 0 ${W} ${H}`, width: "100%", role: "img",
    "aria-label": `${lib === "setmm" ? "set.mm" : "Mathlib"}: family of ${show.length} shown nodes with ${s.boundary_targets} boundary targets; table view below` });
  const famY = i => top + i * R, famH = R - 6;
  svg.append(el("svg:rect", { class: "own" + k, x: colA - 4, y: top - 4, width: wA + 8, height: show.length * R + 2, rx: 6 }));
  const rightY = i => top + i * R;
  const edges = el("svg:g"); svg.append(edges);
  const edgeEls = [];
  function link(fromNodes, j, cls) {
    for (const a of fromNodes) {
      const y1 = famY(a) + famH / 2, y2 = rightY(j) + famH / 2, x1 = colA + wA, x2 = colB, mx = (x1 + x2) / 2;
      const p = el("svg:path", { class: "edge " + cls, d: `M${x1} ${y1}C${mx} ${y1} ${mx} ${y2} ${x2} ${y2}` });
      p.dataset.a = a; p.dataset.b = j; edges.append(p); edgeEls.push(p);
    }
  }
  function hot(a, b) { for (const p of edgeEls) p.classList.toggle("hot", (a !== null && +p.dataset.a === a) || (b !== null && +p.dataset.b === b)); }
  show.forEach((n, i) => {
    const g = el("svg:g", { tabindex: 0 });
    g.append(el("svg:rect", { class: "node", x: colA, y: famY(i), width: wA, height: famH, rx: 4 }));
    g.append(el("svg:text", { class: "name", x: colA + 6, y: famY(i) + famH / 2 + 4, text: fit(n.label, 30) }));
    g.addEventListener("pointermove", ev => { hot(i, null); showTip(ev, `<b>${esc(n.label)}</b>` + (n.tipText ? `<div class="muted">${esc(fit(n.tipText, 400))}</div>` : "")); });
    g.addEventListener("pointerleave", () => { hot(null, null); hideTip(); });
    svg.append(g);
  });
  s.marked.forEach((m, j) => {
    const from = [...new Set(m.from.map(f => idx.get(f)))];
    link(from, j, "");
    const named = m.why.includes("named"), paired = m.why.includes("paired");
    const listed = m.why.filter(w => w.startsWith("#"));
    const g = el("svg:g", { tabindex: 0 });
    g.append(el("svg:rect", { class: "node" + (named ? " named" : paired ? " paired" : ""), x: colB, y: rightY(j), width: wB, height: famH, rx: 4 }));
    const tag = [listed.join(" "), named ? "named" : "", paired ? "paired" : ""].filter(Boolean).join(" · ");
    g.append(el("svg:text", { class: "name", x: colB + 6, y: rightY(j) + famH / 2 + 4, text: fit(m.name, 34 - Math.ceil(tag.length * 0.85)) }));
    g.append(el("svg:text", { class: "note", x: colB + wB - 5, y: rightY(j) + famH / 2 + 4, "text-anchor": "end", text: tag }));
    const who = lib === "setmm" ? credit(m.credits) : `${m.module || "outside the roots"}${m.module_authors && m.module_authors.length ? " (" + m.module_authors.join(", ") + ")" : ""}`;
    g.addEventListener("pointermove", ev => { hot(null, j); showTip(ev, `<b>${esc(m.name)}</b><div>${esc(tag)}</div><div class="muted">${esc(who)}</div><div class="muted">used by ${from.map(a => esc(show[a].label)).join(", ")}</div>`); });
    g.addEventListener("pointerleave", () => { hot(null, null); hideTip(); });
    svg.append(g);
  });
  const maxG = Math.max(1, ...groups.map(([, v]) => v.length));
  groups.forEach(([g0, names], q) => {
    const j = s.marked.length + q;
    const g = el("svg:g", { tabindex: 0 });
    g.append(el("svg:rect", { class: "node", x: colB, y: rightY(j), width: wB, height: famH, rx: 4 }));
    g.append(el("svg:rect", { class: "agg", x: colB + 1, y: rightY(j) + famH - 5, width: Math.max(2, (wB - 2) * names.length / maxG), height: 4, rx: 2 }));
    g.append(el("svg:text", { class: "name", x: colB + 6, y: rightY(j) + famH / 2 + 2, text: `${names.length} ${g0}` }));
    g.addEventListener("pointermove", ev => showTip(ev, `<b>${names.length} ${esc(g0)}</b><div class="muted">${esc(fit(names.slice(0, 30).join(", "), 600))}${names.length > 30 ? ", …" : ""}</div>`));
    g.addEventListener("pointerleave", hideTip);
    svg.append(g);
  });
  return svg;
}

function draw(t) {
  document.getElementById("mm").replaceChildren(panel("setmm", t));
  document.getElementById("ml").replaceChildren(panel("mathlib", t));
  const s = t.setmm, l = t.mathlib;
  const fc = [...new Set(s.family.flatMap(f => (f.credits || []).map(c => c.name)))];
  document.getElementById("mm-cap").textContent = `Family: ${s.family.length} label${s.family.length > 1 ? "s" : ""}, credited to ${fc.join(", ") || "no one"}. ` +
    `${s.boundary_targets} distinct boundary targets; ${s.marked.length} marked. Edges are drawn to marked targets only; grouped targets are counted, with names in the tooltip and table.`;
  document.getElementById("ml-cap").textContent = `Family: ${l.family.length} declarations of ${l.module} (module authors: ${l.module_authors.join(", ") || "none recorded"}), ` +
    `${l.family.filter(f => f.generated).length} generated. ${l.boundary_targets} distinct boundary targets; ${l.marked.length} marked. Module authors are the header's, not the authors of each declaration.`;
  const steps = document.getElementById("steps-card");
  steps.style.display = t.paired.length ? "" : "none";
  if (t.paired.length) {
    const tbl = el("table", {}, el("tr", {}, el("th", { text: "Step (reading)" }), el("th", { text: "set.mm" }), el("th", { text: "Mathlib" })));
    for (const [st, a, b] of t.paired) tbl.append(el("tr", {}, el("td", { text: st }), el("td", {}, el("code", { text: a })), el("td", {}, el("code", { text: b }))));
    document.getElementById("steps").replaceChildren(tbl);
  }
  const mk = el("table", {}, el("tr", {}, el("th", { text: "Library" }), el("th", { text: "Target" }), el("th", { text: "Marked as" }), el("th", { text: "Used by" }), el("th", { text: "Credit" })));
  for (const [lib, name] of [["setmm", "set.mm"], ["mathlib", "Mathlib"]]) for (const m of t[lib].marked) mk.append(el("tr", {},
    el("td", { text: name }), el("td", {}, el("code", { text: m.name })), el("td", { text: m.why.join(", ") }),
    el("td", { text: m.from.map(i => t[lib].family[i].name).join(", ") }),
    el("td", { text: lib === "setmm" ? credit(m.credits) : `${m.module || "outside the roots"} (${(m.module_authors || []).join(", ")})` })));
  document.getElementById("t-marked").replaceChildren(mk);
  const gt = el("table", {}, el("tr", {}, el("th", { text: "Library" }), el("th", { text: "Kind" }), el("th", { text: "Count" }), el("th", { text: "Targets" })));
  for (const [lib, name] of [["setmm", "set.mm"], ["mathlib", "Mathlib"]]) for (const [g0, v] of Object.entries(t[lib].groups)) gt.append(el("tr", {},
    el("td", { text: name }), el("td", { text: g0 }), el("td", { class: "n", text: v.length }), el("td", { class: "math", text: v.join(" ") })));
  document.getElementById("t-groups").replaceChildren(gt);
}

const pick = document.getElementById("pick");
for (const t of T) pick.append(el("option", { value: t.number, text: `#${t.number} ${t.title}` }));
pick.value = D.default;
pick.addEventListener("change", () => draw(byNum.get(+pick.value)));
draw(byNum.get(D.default));
document.getElementById("prov").innerHTML = "Evidence: <code>runs/boundary-v1/evidence.json</code> sha256 <code>" + D.evidence_sha256 +
  "</code>. Inputs: " + Object.entries(D.inputs).map(([k, v]) => `${esc(k)} <code>${v.slice(0, 12)}…</code>`).join(", ") +
  ". set.mm is CC0; Mathlib is Apache-2.0. Credit is shown as each source records it.";
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main(sys.argv[1:])
