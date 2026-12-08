"""MO-010C tool pairs: section 12's four pairs side by side.

For each (proof, tool) pair of ``pairs.py``, and in each library, the
script records how many references separate the proof's own part (its
family, from ``family.py``'s evidence) from the tool:

- 1 when a family member uses a tool declaration directly;
- otherwise the steps after the last family member on ``pairs.py``'s
  shortest path;
- none when the proof's closure does not reach the tool.

The tool declaration reached is marked as designated (in the library's
own list) or as another form: set.mm's other forms from ``variants.py``;
Mathlib's path may pass through an alias. Whether the two lists name the
same statement form is investigator reading (findings section 12) and is
kept apart from the counts.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010c-basel-two-libraries/toolpairs.py \
        exploratory/investigations/mo-010c-basel-two-libraries/runs \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/toolpairs-v1

The runs folder supplies ``snapshot-v1``, ``family-v1`` and ``pairs-v1``.
"""

import json
from pathlib import Path
import sys
from typing import Any

from se_math_ops.visualization.common import BASE_CSS, embed, with_theme

sys.path.insert(0, str(Path(__file__).parent))
import two_libraries as tl  # noqa: E402
import views  # noqa: E402

SCHEMA = "se-math-ops/mo-010c-toolpairs/0.1.0"
# WHY: investigator reading from findings section 12 ("Across the four
# pairs"); not derived from the records, so stored and shown apart.
SAME_FORM = {
    (95, 55): "no (sines; distances)",
    (57, 94): "yes",
    (35, 64): "no (little-o; explicit remainder)",
    (9, 15): "yes",
}


def main(argv: list[str]) -> None:
    """Write evidence.json and toolpairs.html, and print a summary."""
    runs, out_dir = (Path(a) for a in argv[:2])
    snap_path = runs / "snapshot-v1" / "evidence.json"
    family_path = runs / "family-v1" / "evidence.json"
    pairs_path = runs / "pairs-v1" / "evidence.json"
    snap = {
        t["number"]: t for t in json.loads(snap_path.read_text("utf-8"))["theorems"]
    }
    family = {
        t["number"]: t for t in json.loads(family_path.read_text("utf-8"))["theorems"]
    }
    pairs = json.loads(pairs_path.read_text("utf-8"))["pairs"]

    rows: list[dict[str, Any]] = []
    for p in pairs:
        proof, tool = p["proof"], p["tool"]
        designated = {
            "setmm": set(snap[tool]["setmm_labels"]),
            "mathlib": {d["decl"] for d in snap[tool]["mathlib_decls"]},
        }
        row: dict[str, Any] = {
            "proof": proof,
            "proof_title": p["proof_title"],
            "tool": tool,
            "tool_title": p["tool_title"],
            "same_statement_form": SAME_FORM[(proof, tool)],
        }
        for lib, key in (("setmm", "label"), ("mathlib", "decl")):
            s = p[lib]
            fam = set(family[proof][lib]["family"])
            if s["users"]:
                u = s["users"][0]
                steps = 1
                route = [u[key], *u["uses"][:1]]
                reached = u["uses"][0]
            elif s["path"]:
                names = [x[key] for x in s["path"]]
                last = max(i for i, n in enumerate(names) if n in fam)
                steps = len(names) - 1 - last
                route = names[last:]
                reached = names[-1]
            else:
                steps, route, reached = None, [], None
            row[lib] = {
                "proof_start": s["proof"][key],
                "steps": steps,
                "route": route,
                "reached": reached,
                "designated": reached in designated[lib] if reached else None,
                "tool_declarations": s["tool_declarations"],
            }
        rows.append(row)

    here = Path(__file__).parent
    evidence = {
        "schema": SCHEMA,
        "semantics": "For each pair of pairs.py, in each library: references "
        "from the proof's own part to the nearest tool declaration (1: used "
        "directly by a family member), the route, and whether the declaration "
        "reached is the designated one. same_statement_form is investigator "
        "reading from findings section 12.",
        "input_sha256": {
            "snapshot-v1 evidence.json": tl.sha256(snap_path),
            "family-v1 evidence.json": tl.sha256(family_path),
            "pairs-v1 evidence.json": tl.sha256(pairs_path),
        },
        "code_sha256": {
            n: tl.sha256(here / n, lf=True)
            for n in ("toolpairs.py", "views.py", "two_libraries.py")
        },
        "pairs": rows,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    text = json.dumps(evidence, indent=1, ensure_ascii=False) + "\n"
    (out_dir / "evidence.json").write_text(text, encoding="utf-8", newline="\n")
    page = {
        "evidence_sha256": tl.sha256(out_dir / "evidence.json", lf=True),
        "inputs": evidence["input_sha256"],
        "pairs": rows,
    }
    html = TEMPLATE.replace("/*CSS*/", BASE_CSS + views.EXTRA_CSS + EXTRA_CSS).replace(
        "/*DATA*/", embed(page)
    )
    (out_dir / "toolpairs.html").write_text(
        with_theme(html), encoding="utf-8", newline="\n"
    )
    for r in rows:
        print(
            f"#{r['proof']}/#{r['tool']}",
            {
                lib: (r[lib]["steps"], r[lib]["designated"], r[lib]["route"])
                for lib in ("setmm", "mathlib")
            },
        )


EXTRA_CSS = r"""
svg .dot1 { fill: var(--series-1); stroke: var(--surface-1); stroke-width: 2; }
svg .dot2 { fill: var(--series-2); stroke: var(--surface-1); stroke-width: 2; }
svg .ring1 { fill: var(--surface-1); stroke: var(--series-1); stroke-width: 2.5; }
svg .ring2 { fill: var(--surface-1); stroke: var(--series-2); stroke-width: 2.5; }
svg .band { fill: var(--wash); }
.ring { display: inline-block; width: 8px; height: 8px; border-radius: 50%;
  border: 2px solid var(--text-secondary); vertical-align: -1px; margin-right: 4px; }
.dot { display: inline-block; width: 12px; height: 12px; border-radius: 50%;
  vertical-align: -2px; margin-right: 4px; }
td.route { font-family: ui-monospace, Consolas, monospace; font-size: 11px; word-break: break-all; }
td.nw { white-space: nowrap; }
"""

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MO-010C tool pairs: one theorem as a tool for another</title>
<style>/*CSS*/</style>
</head>
<body>
<div class="viz-root">
<h1>MO-010C: one theorem as a tool for another</h1>
<p class="sub">Four pairs from findings section 12. For each, how many references separate
the proof's own part from the tool, in each library: 1 when the proof's own part uses
the tool directly. A filled dot reaches the tool's designated declaration; a ring reaches
another form of it (set.mm's other forms, section 9) first.</p>
<div class="card">
  <div class="legend" id="legend"></div>
  <div id="chart" style="overflow-x:auto"></div>
  <p class="cap">"Same statement form" is investigator reading (findings section 12): whether
  the two libraries' lists name the same form of the proved theorem. It is not computed from
  the records.</p>
</div>
<div class="card">
  <h2>Table view</h2>
  <div id="table"></div>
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
const LIBS = [["setmm", "set.mm", 1], ["mathlib", "Mathlib", 2]];

const legend = document.getElementById("legend");
for (const [, name, k] of LIBS) legend.append(el("span", {}, el("span", { class: "dot", style: `background:var(--series-${k})` }), name));
legend.append(el("span", {}, el("span", { class: "ring" }), "reaches another form first"));

const P = D.pairs, LW = 290, RW = 230, ROW = 56, TOP = 34;
const COLS = [[1, "1 (direct)"], [2, "2"], [null, "not reached"]];
const CW = 96, W = LW + COLS.length * CW + RW, H = TOP + P.length * ROW + 6;
const svg = el("svg:svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: "img",
  "aria-label": "References from each proof's own part to its tool, set.mm and Mathlib" });
const cx = s => LW + COLS.findIndex(c => c[0] === s) * CW + CW / 2;
svg.append(el("svg:text", { x: LW + 1.5 * CW, y: 12, "text-anchor": "middle", text: "References from the proof's own part to the tool" }));
COLS.forEach(([s, label], i) => {
  svg.append(el("svg:text", { x: LW + i * CW + CW / 2, y: 28, "text-anchor": "middle", text: label }));
  svg.append(el("svg:line", { x1: LW + i * CW + CW / 2, x2: LW + i * CW + CW / 2, y1: TOP, y2: H - 6, class: "gridline" }));
});
svg.append(el("svg:line", { x1: LW + 2 * CW, x2: LW + 2 * CW, y1: 18, y2: H - 6, class: "ref" }));
svg.append(el("svg:text", { x: LW + COLS.length * CW + 12, y: 28, text: "Same statement form" }));
P.forEach((p, i) => {
  const y = TOP + i * ROW;
  if (i % 2 === 0) svg.append(el("svg:rect", { x: 0, y, width: W, height: ROW, class: "band" }));
  svg.append(el("svg:text", { x: 8, y: y + 22, class: "ink", text: `#${p.proof} ${p.proof_title}` }));
  svg.append(el("svg:text", { x: 8, y: y + 40, text: `tool: #${p.tool} ${p.tool_title}` }));
  svg.append(el("svg:text", { x: LW + COLS.length * CW + 12, y: y + 31, class: "ink", text: p.same_statement_form }));
  LIBS.forEach(([lib, name, k], j) => {
    const r = p[lib], yy = y + 20 + j * 16;
    const ring = r.designated === false;
    const c = el("svg:circle", { cx: cx(r.steps), cy: yy, r: ring ? 5 : 6, class: (ring ? "ring" : "dot") + k });
    const route = r.route.length ? r.route.map(esc).join(" → ") : "the proof's closure does not reach it";
    const what = r.steps === null ? "not reached" : `${r.steps} reference${r.steps > 1 ? "s" : ""}` + (ring ? `; reaches another form, <code>${esc(r.reached)}</code>` : "");
    c.addEventListener("pointermove", ev => showTip(ev, `<b>${name}</b>: ${what}<div class="muted">from <code>${esc(r.proof_start)}</code></div><div class="math">${route}</div>`));
    c.addEventListener("pointerleave", hideTip);
    svg.append(c);
  });
});
document.getElementById("chart").append(svg);

const tbl = el("table", {}, el("tr", {}, ...["Pair", "Library", "References", "Tool declaration reached", "Route from the proof's own part", "Same statement form (reading)"].map(t => el("th", { text: t }))));
for (const p of P) for (const [lib, name] of LIBS) {
  const r = p[lib];
  tbl.append(el("tr", {}, el("td", { class: "nw", text: `#${p.proof} / #${p.tool}` }), el("td", { class: "nw", text: name }),
    el("td", { text: r.steps === null ? "not reached" : String(r.steps) }),
    el("td", { class: "route", text: r.reached ? r.reached + (r.designated ? " (designated)" : " (another form)") : "" }),
    el("td", { class: "route", text: r.route.join(" → ") }), el("td", { text: p.same_statement_form })));
}
document.getElementById("table").append(tbl);
document.getElementById("prov").innerHTML = "Evidence: <code>runs/toolpairs-v1/evidence.json</code> sha256 <code>" + D.evidence_sha256 +
  "</code>. Inputs: " + Object.entries(D.inputs).map(([k, v]) => `${esc(k)} <code>${v.slice(0, 12)}…</code>`).join(", ") +
  ". set.mm is CC0; Mathlib is Apache-2.0.";
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main(sys.argv[1:])
