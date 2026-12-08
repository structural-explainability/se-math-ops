"""Shared styling and embedding for self-contained observatory pages.

Pages use the dataviz reference palette (series-1 blue, series-2 orange),
with light and dark modes chosen from the reader's color scheme or the
documentation theme. Pages load no external scripts, fonts or data.
"""

import json


def embed(data: dict) -> str:
    """Serialize data for a ``<script type="application/json">`` block."""
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return text.replace("</", "<\\/")


# WHY: a page shown inside the documentation site follows the site's
# light/dark toggle. Zensical (like Material for MkDocs) stores the choice
# in localStorage under "<site root path>.__palette"; "slate" is dark,
# "default" light, and media "(prefers-color-scheme)" means follow the
# system, which the page's CSS already does. A "storage" event updates a
# page in an iframe when the toggle changes. Outside the site nothing is
# stored and the page follows the system.
THEME_SCRIPT = """<script>
(function () {
  function theme() {
    try {
      var key = null, len = -1;
      for (var i = 0; i < localStorage.length; i++) {
        var k = localStorage.key(i);
        if (k && k.slice(-10) === ".__palette") {
          var root = k.slice(0, -10);
          if (location.pathname.indexOf(root) === 0 && root.length > len) { key = k; len = root.length; }
        }
      }
      if (!key) return null;
      var c = (JSON.parse(localStorage.getItem(key)) || {}).color || {};
      if (c.media === "(prefers-color-scheme)") return null;
      return c.scheme === "slate" ? "dark" : c.scheme === "default" ? "light" : null;
    } catch (e) { return null; }
  }
  function apply() {
    var t = theme(), r = document.documentElement;
    if (t) r.setAttribute("data-theme", t); else r.removeAttribute("data-theme");
  }
  apply();
  window.addEventListener("storage", apply);
})();
</script>"""


def with_theme(html: str) -> str:
    """Add the documentation-theme script to a page's head."""
    return html.replace("</head>", THEME_SCRIPT + "\n</head>", 1)


BASE_CSS = r""".viz-root {
  color-scheme: light;
  --surface-1: #ffffff; --page: #f9f9f9;
  --text-primary: #191919; --text-secondary: #666666;
  --grid: #e7e7e7; --axis: #c2c2c2; --border: rgba(11,11,11,0.10);
  --series-1: #257de0; --series-2: #f47230; --wash: rgba(37,125,224,0.08);
}
@media (prefers-color-scheme: dark) {
  :root:where(:not([data-theme="light"])) .viz-root {
    color-scheme: dark;
    --surface-1: #191919; --page: #0b0b0b;
    --text-primary: #efefef; --text-secondary: #9c9c9c;
    --grid: #303030; --axis: #474747; --border: rgba(255,255,255,0.10);
    --series-1: #338ced; --series-2: #e76624; --wash: rgba(51,140,237,0.12);
  }
}
:root[data-theme="dark"] .viz-root {
  color-scheme: dark;
  --surface-1: #191919; --page: #0b0b0b;
  --text-primary: #efefef; --text-secondary: #9c9c9c;
  --grid: #303030; --axis: #474747; --border: rgba(255,255,255,0.10);
  --series-1: #338ced; --series-2: #e76624; --wash: rgba(51,140,237,0.12);
}
* { box-sizing: border-box; }
body { margin: 0; }
.viz-root {
  font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
  background: var(--page); color: var(--text-primary);
  padding: 16px; line-height: 1.4; font-size: 14px;
}
h1 { font-size: 20px; margin: 0 0 4px; }
h2 { font-size: 16px; margin: 0 0 4px; }
.sub { color: var(--text-secondary); margin: 0 0 12px; }
.card {
  background: var(--surface-1); border: 1px solid var(--border);
  border-radius: 8px; padding: 14px 16px; margin-bottom: 14px;
}
.tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; }
.tile { background: var(--surface-1); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; }
.tile .v { font-size: 22px; font-weight: 600; }
.tile .k { color: var(--text-secondary); font-size: 12px; }
.crumbs { margin: 6px 0 10px; color: var(--text-secondary); }
.crumbs button { all: unset; cursor: pointer; color: var(--series-1); }
.crumbs button:focus-visible, .row:focus-visible { outline: 2px solid var(--series-1); outline-offset: 2px; }
.explorer { display: grid; grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); gap: 16px; }
@media (max-width: 760px) { .explorer { grid-template-columns: 1fr; } }
.row {
  display: grid; grid-template-columns: minmax(0, 1fr) 70px; gap: 8px;
  align-items: center; padding: 4px 6px; border-radius: 4px; cursor: pointer;
}
.row:hover { background: var(--wash); }
.row .name { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.row .bar { height: 6px; border-radius: 0 4px 4px 0; background: var(--series-1); margin-top: 3px; }
.row .num { text-align: right; font-variant-numeric: tabular-nums; color: var(--text-secondary); }
.row.leaf { cursor: default; }
.side h3 { font-size: 13px; margin: 10px 0 4px; color: var(--text-secondary); font-weight: 600; }
.side ol { margin: 0; padding-left: 20px; }
a { color: var(--series-1); }
.legend { display: flex; gap: 14px; color: var(--text-secondary); font-size: 12px; margin: 4px 0 6px; }
.sw { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; vertical-align: -1px; }
svg text { fill: var(--text-secondary); font-size: 11px; font-family: inherit; }
.tip {
  position: fixed; pointer-events: none; background: var(--surface-1); color: var(--text-primary);
  border: 1px solid var(--border); border-radius: 6px; padding: 6px 8px; font-size: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15); display: none; z-index: 10; max-width: 280px;
}
.controls { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; margin-bottom: 8px; }
select, input[type=search] {
  font: inherit; padding: 4px 8px; border-radius: 6px; border: 1px solid var(--axis);
  background: var(--surface-1); color: var(--text-primary);
}
table { border-collapse: collapse; width: 100%; font-size: 13px; }
th, td { text-align: left; padding: 5px 6px; border-bottom: 1px solid var(--grid); vertical-align: top; }
th { color: var(--text-secondary); font-weight: 600; }
td.n { text-align: right; font-variant-numeric: tabular-nums; }
.muted { color: var(--text-secondary); }
.math { font-family: ui-monospace, Consolas, monospace; font-size: 12px; color: var(--text-secondary); }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
@media (max-width: 760px) { .two { grid-template-columns: 1fr; } }
details summary { cursor: pointer; color: var(--text-secondary); }
"""
