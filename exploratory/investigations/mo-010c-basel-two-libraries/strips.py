"""MO-010C strips: witness paths drawn as layered strips.

For Basel (#14) and Leibniz (#26), ``paths.py`` recorded one shortest
reference path from the proof to each listed theorem it reaches, and
``named.py`` recorded, for each step, whether the source text names it.
This script lays each path out as a strip of cells, one per step, colored
by where the step sits in its library:

- set.mm: the part of the database that holds the statement (its first
  section index, titled as ``sections.json`` gives it), with the chapter
  in the tooltip;
- Mathlib: the area of the declaration's module (``modules.jsonl``);
  declarations outside the extracted roots have no module and are marked
  as such.

A step whose source text names the next or the previous step is
outlined. Areas are each library's own divisions; the two libraries'
areas are not matched to each other.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010c-basel-two-libraries/strips.py \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        corpus/derived/mathlib/2026-12-07-6ab08a03 \
        exploratory/investigations/mo-010c-basel-two-libraries/runs \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/strips-v1

The runs folder supplies ``snapshot-v1``, ``paths-v1`` and ``named-v1``.
"""

from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

from se_math_ops.visualization.common import BASE_CSS, embed, with_theme

sys.path.insert(0, str(Path(__file__).parent))
import two_libraries as tl  # noqa: E402
import views  # noqa: E402

SCHEMA = "se-math-ops/mo-010c-strips/0.1.0"
OUTSIDE = "outside the extracted roots"
# WHY: seven categorical slots plus a neutral "other" keep every color
# distinct under the reference palette's adjacent-pair checks.
SLOTS = 7


def changes(areas: list[str]) -> int:
    """How many times a path moves from one area to another."""
    return sum(1 for a, b in zip(areas, areas[1:], strict=False) if a != b)


def main(argv: list[str]) -> None:
    """Write evidence.json and strips.html, and print a summary."""
    mm_dir, ml_dir, runs, out_dir = (Path(a) for a in argv[:4])
    snap_path = runs / "snapshot-v1" / "evidence.json"
    paths_path = runs / "paths-v1" / "evidence.json"
    named_path = runs / "named-v1" / "evidence.json"
    snap = json.loads(snap_path.read_text("utf-8"))["theorems"]
    paths = json.loads(paths_path.read_text("utf-8"))["theorems"]
    named = {
        w["number"]: w
        for w in json.loads(named_path.read_text("utf-8"))["witness_paths"]
    }
    sections = {
        s["index"]: s
        for s in json.loads((mm_dir / "sections.json").read_text(encoding="utf-8"))
    }
    section_of: dict[str, list[int]] = {}
    with (mm_dir / "statements.jsonl").open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            section_of[r["label"]] = r.get("section") or []
    area: dict[str, str] = {}
    with (ml_dir / "modules.jsonl").open(encoding="utf-8") as f:
        for line in f:
            m = json.loads(line)
            area[m["module"]] = m["area"]
    mm_number = {x: t["number"] for t in snap for x in t["setmm_labels"]}
    ml_number = {d["decl"]: t["number"] for t in snap for d in t["mathlib_decls"]}
    title = {t["number"]: t["title"] for t in snap}

    theorems: list[dict[str, Any]] = []
    for t in paths:
        w = named[t["number"]]
        mm_strips = []
        for p, steps in zip(t["setmm"], w["setmm"], strict=True):
            cells = []
            for label, s in zip(p["path"], steps, strict=True):
                assert s["label"] == label
                sec = section_of[label]
                cells.append(
                    {
                        "name": label,
                        "kind": s["kind"],
                        "area": sections[sec[0]]["title"] if sec else "",
                        "detail": sections[sec[1]]["title"] if len(sec) > 1 else "",
                        "named": s["named"],
                    }
                )
            mm_strips.append(
                {
                    "target": p["target"],
                    "number": mm_number[p["target"]],
                    "cells": cells,
                }
            )
        ml_strips = []
        for p, steps in zip(t["mathlib"], w["mathlib"], strict=True):
            cells = []
            for x, s in zip(p["path"], steps, strict=True):
                assert s["decl"] == x["decl"]
                module = x["module"]
                cells.append(
                    {
                        "name": x["decl"],
                        "kind": s["kind"],
                        "area": area[module] if module else OUTSIDE,
                        "detail": module or "",
                        "named": s["named"],
                    }
                )
            ml_strips.append(
                {
                    "target": p["target"],
                    "number": ml_number[p["target"]],
                    "cells": cells,
                }
            )
        theorems.append(
            {
                "number": t["number"],
                "title": title[t["number"]],
                "setmm": mm_strips,
                "mathlib": ml_strips,
            }
        )

    def legend(lib: str) -> list[dict[str, Any]]:
        """Areas by cell count across both theorems; the rest fold into other."""
        c = Counter(
            cell["area"] for t in theorems for s in t[lib] for cell in s["cells"]
        )
        ranked = sorted(c.items(), key=lambda x: (-x[1], x[0]))
        out = [
            {"area": a, "cells": k, "slot": i + 1}
            for i, (a, k) in enumerate(ranked[:SLOTS])
        ]
        rest = ranked[SLOTS:]
        if rest:
            out.append(
                {
                    "area": "other",
                    "cells": sum(k for _, k in rest),
                    "slot": 0,
                    "members": [a for a, _ in rest],
                }
            )
        return out

    summary: dict[str, Any] = {}
    for t in theorems:
        for lib in ("setmm", "mathlib"):
            strips = t[lib]
            areas = [[c["area"] for c in s["cells"]] for s in strips]
            summary[f"{t['number']} {lib}"] = {
                "paths": len(strips),
                "steps": [len(a) for a in areas],
                "areas_per_path": [len(set(a)) for a in areas],
                "area_changes_per_path": [changes(a) for a in areas],
                "cells": sum(len(a) for a in areas),
                "named_cells": sum(1 for s in strips for c in s["cells"] if c["named"]),
                "start_area": areas[0][0] if areas else None,
            }

    here = Path(__file__).parent
    evidence = {
        "schema": SCHEMA,
        "semantics": "The witness paths of paths.py for Basel and Leibniz, each "
        "step with its library area (set.mm: part of the database; Mathlib: "
        "module area) and named.py's record of whether the source text names "
        "it. Areas are each library's own divisions, not matched across "
        "libraries.",
        "input_sha256": {
            "statements.jsonl": tl.sha256(mm_dir / "statements.jsonl"),
            "sections.json": tl.sha256(mm_dir / "sections.json"),
            "modules.jsonl": tl.sha256(ml_dir / "modules.jsonl"),
            "snapshot-v1 evidence.json": tl.sha256(snap_path),
            "paths-v1 evidence.json": tl.sha256(paths_path),
            "named-v1 evidence.json": tl.sha256(named_path),
        },
        "code_sha256": {
            n: tl.sha256(here / n, lf=True)
            for n in ("strips.py", "views.py", "two_libraries.py")
        },
        "legend": {"setmm": legend("setmm"), "mathlib": legend("mathlib")},
        "summary": summary,
        "theorems": theorems,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    text = json.dumps(evidence, indent=1, ensure_ascii=False) + "\n"
    (out_dir / "evidence.json").write_text(text, encoding="utf-8", newline="\n")
    page = {
        "evidence_sha256": tl.sha256(out_dir / "evidence.json", lf=True),
        "inputs": evidence["input_sha256"],
        "legend": evidence["legend"],
        "theorems": theorems,
    }
    html = TEMPLATE.replace("/*CSS*/", BASE_CSS + views.EXTRA_CSS + EXTRA_CSS).replace(
        "/*DATA*/", embed(page)
    )
    (out_dir / "strips.html").write_text(
        with_theme(html), encoding="utf-8", newline="\n"
    )
    print(json.dumps(evidence["legend"], indent=1, ensure_ascii=False))
    print(json.dumps(summary, indent=1, ensure_ascii=False))


EXTRA_CSS = r"""
.viz-root { --c1: #257de0; --c2: #f47230; --c3: #00b894; --c4: #f2a600;
  --c5: #ee7fac; --c6: #008a17; --c7: #6a4ce2; --c0: #c2c2c2; }
@media (prefers-color-scheme: dark) {
  :root:where(:not([data-theme="light"])) .viz-root { --c1: #338ced; --c2: #e76624;
    --c3: #00a888; --c4: #d28e05; --c5: #e24d8b; --c6: #0aac23; --c7: #9887ef; --c0: #5a5a5a; }
}
:root[data-theme="dark"] .viz-root { --c1: #338ced; --c2: #e76624;
  --c3: #00a888; --c4: #d28e05; --c5: #e24d8b; --c6: #0aac23; --c7: #9887ef; --c0: #5a5a5a; }
svg .cell { stroke: var(--surface-1); stroke-width: 2; }
svg .cell.named { stroke: var(--text-primary); stroke-width: 2; }
svg .cell.on { stroke: var(--text-primary); stroke-width: 1; }
.lsw { display: inline-block; width: 12px; height: 12px; border-radius: 3px;
  vertical-align: -2px; margin-right: 4px; }
.lsw.named { background: transparent; border: 2px solid var(--text-primary); width: 8px; height: 8px; }
.legend { flex-wrap: wrap; row-gap: 4px; }
.legend > span { white-space: nowrap; }
.strips { overflow-x: auto; }
.strips h3 { font-size: 13px; margin: 10px 0 2px; }
td.steps { font-family: ui-monospace, Consolas, monospace; font-size: 11px; }
"""

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MO-010C strips: witness paths by library area</title>
<style>/*CSS*/</style>
</head>
<body>
<div class="viz-root">
<h1>MO-010C: witness paths by library area</h1>
<p class="sub">For Basel (#14) and Leibniz (#26): one shortest reference path from the
proof to each listed theorem it reaches, one strip per path, one cell per step, read from
left to right. Cell color: where the step sits in its library (set.mm: part of the database;
Mathlib: module area). Each library's areas are its own and are not matched to the other's.
An outlined cell is a step whose source text names the step next to it on the path.
A shortest path is one witness among many; the strips show where one route runs, not the
route the authors had in mind.</p>
<div class="controls"><label for="pick">Theorem</label> <select id="pick"></select></div>
<div class="card">
  <h2 id="h-setmm">set.mm</h2>
  <div class="legend" id="leg-setmm"></div>
  <div class="strips" id="strips-setmm"></div>
</div>
<div class="card">
  <h2 id="h-mathlib">Mathlib</h2>
  <div class="legend" id="leg-mathlib"></div>
  <div class="strips" id="strips-mathlib"></div>
</div>
<div class="card">
  <h2>Table view</h2>
  <details><summary>Each path, step by step</summary><div id="table"></div></details>
</div>
<p class="cap" id="prov"></p>
<div class="tip" id="tip" role="tooltip"></div>
</div>
<script type="application/json" id="data">/*DATA*/</script>
<script>
const D = JSON.parse(document.getElementById("data").textContent);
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
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const LIB = { setmm: "set.mm", mathlib: "Mathlib" };
const slotOf = {};
for (const lib of ["setmm", "mathlib"]) {
  slotOf[lib] = new Map();
  for (const e of D.legend[lib]) {
    if (e.slot) slotOf[lib].set(e.area, e.slot);
    for (const m of e.members || []) slotOf[lib].set(m, 0);
  }
  const leg = document.getElementById("leg-" + lib);
  for (const e of D.legend[lib]) {
    const name = e.slot ? e.area : `other (${e.members.join(", ")})`;
    leg.append(el("span", {}, el("span", { class: "lsw", style: `background:var(--c${e.slot})` }), name));
  }
  leg.append(el("span", {}, el("span", { class: "lsw named" }), "named in the source text"));
}
const pick = document.getElementById("pick");
for (const t of D.theorems) pick.append(el("option", { value: t.number, text: `#${t.number} ${t.title}` }));

const CW = 26, CH = 18, GAP = 4, LW = 210;
function draw(t) {
  for (const lib of ["setmm", "mathlib"]) {
    const strips = t[lib];
    const n = Math.max(...strips.map(s => s.cells.length));
    const W = LW + n * CW + 8, H = strips.length * (CH + GAP) + 22;
    const svg = el("svg:svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: "img",
      "aria-label": `${LIB[lib]} witness paths for #${t.number}` });
    for (let k = 0; k < n; k += 5) svg.append(el("svg:text", { x: LW + k * CW + CW / 2, y: 12, "text-anchor": "middle", text: k === 0 ? "start" : String(k) }));
    strips.forEach((s, i) => {
      const y = 18 + i * (CH + GAP);
      const label = `#${s.number} ${s.target}`;
      svg.append(el("svg:text", { x: LW - 8, y: y + CH / 2 + 4, "text-anchor": "end", class: "ink",
        text: label.length > 30 ? label.slice(0, 29) + "…" : label }));
      s.cells.forEach((c, j) => {
        const slot = slotOf[lib].get(c.area) ?? 0;
        const r = el("svg:rect", { x: LW + j * CW, y, width: CW, height: CH, rx: 3,
          class: "cell" + (c.named ? " named" : ""), style: `fill:var(--c${slot})` });
        const where = lib === "setmm" ? `${esc(c.area)}<div class="muted">${esc(c.detail)}</div>` : `${esc(c.area)}<div class="muted">${esc(c.detail || "no module in the extracted roots")}</div>`;
        const nm = c.named ? `<div>named in the source text, ${esc(c.named)}</div>` : "";
        r.addEventListener("pointermove", ev => showTip(ev, `<b>${esc(c.name)}</b> <span class="muted">${esc(c.kind ?? "")}</span><div class="muted">step ${j} of path to #${s.number} ${esc(s.target)}</div>${where}${nm}`));
        r.addEventListener("pointerleave", hideTip);
        svg.append(r);
      });
    });
    document.getElementById("strips-" + lib).replaceChildren(svg);
    document.getElementById("h-" + lib).textContent = `${LIB[lib]}: ${strips.length} paths from ${strips[0].cells[0].name}`;
  }
  const tbl = el("table", {}, el("tr", {}, el("th", { text: "Library" }), el("th", { text: "Reaches" }), el("th", { text: "Steps (area)" })));
  for (const lib of ["setmm", "mathlib"]) for (const s of t[lib]) {
    tbl.append(el("tr", {}, el("td", { text: LIB[lib] }), el("td", { text: `#${s.number} ${s.target}` }),
      el("td", { class: "steps", text: s.cells.map(c => `${c.name}${c.named ? " [named]" : ""} (${c.area})`).join(" → ") })));
  }
  document.getElementById("table").replaceChildren(tbl);
}
pick.addEventListener("change", () => draw(D.theorems.find(t => t.number === +pick.value)));
draw(D.theorems[0]);
document.getElementById("prov").innerHTML = "Evidence: <code>runs/strips-v1/evidence.json</code> sha256 <code>" + D.evidence_sha256 +
  "</code>. Inputs: " + Object.entries(D.inputs).map(([k, v]) => `${esc(k)} <code>${v.slice(0, 12)}…</code>`).join(", ") +
  ". set.mm is CC0; Mathlib is Apache-2.0.";
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main(sys.argv[1:])
