from html import escape

CSS = """
:root {
  --bg2:#111318; --bg3:#181c24; --bg4:#1e2330;
  --border:#2a3040; --border2:#3a4560;
  --text:#e8ecf4; --text2:#8a95b0; --text3:#4a5570;
  --accent:#4f8ef7; --accent2:#2d6ee0;
  --green:#3de8a0; --red:#f74f6a; --orange:#f7a24f;
  --tile:#181c24;
  --shadow:rgba(0,0,0,.45);
  --font-sans:-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  --font-mono:"SF Mono",ui-monospace,Consolas,"JetBrains Mono",monospace;
}
body.light {
  --bg2:#ffffff; --bg3:#f1f4fa; --bg4:#e4e8f2;
  --border:#e3e7f1; --border2:#c8cfe0;
  --text:#1a1f2e; --text2:#5c6677; --text3:#9099b8;
  --accent:#2d6ee0; --accent2:#1a55c0;
  --green:#15a866; --red:#d63050; --orange:#d27a18;
  --tile:#f6f8fc;
  --shadow:rgba(20,40,80,.13);
}
* { box-sizing:border-box; margin:0; padding:0; }
body {
  font-family:var(--font-sans); background:transparent;
  color:var(--text); line-height:1.5; padding:46px;
}

.graphic {
  width:720px; background:var(--bg2);
  border:1px solid var(--border); border-radius:20px;
  padding:28px 30px 30px;
  box-shadow:0 14px 50px var(--shadow);
}

.g-head { display:flex; align-items:center; justify-content:space-between; gap:18px; }
.g-title { font-size:1.5rem; font-weight:700; letter-spacing:-.5px; }
.g-sub { font-size:.92rem; color:var(--text2); margin-top:3px; }

.badge { font-size:.8rem; font-weight:600; padding:6px 14px; border-radius:999px; white-space:nowrap; }
.badge.ok  { background:rgba(26,168,102,.14); color:var(--green); border:1px solid rgba(26,168,102,.3); }
.badge.bad { background:rgba(214,48,80,.14); color:var(--red); border:1px solid rgba(214,48,80,.3); }

.tiles { display:grid; grid-template-columns:repeat(3,1fr); gap:13px; margin:22px 0 24px; }
.tile { background:var(--tile); border:1px solid var(--border); border-radius:14px; padding:16px 18px; }
.tile .v { font-size:1.75rem; font-weight:700; letter-spacing:-.6px; white-space:nowrap; }
.tile.accent .v { color:var(--accent); }
.tile .l { font-size:.72rem; color:var(--text2); text-transform:uppercase; letter-spacing:.04em; margin-top:4px; }

.chart-title { font-size:.74rem; font-weight:600; text-transform:uppercase; letter-spacing:.06em; color:var(--text2); margin-bottom:6px; }
.plot { position:relative; height:72px; margin:28px 4px 2px; }
.grid { position:absolute; top:0; bottom:0; width:1px; background:var(--border); }
.roibar { position:absolute; left:0; top:50%; transform:translateY(-50%); height:40px; border-radius:9px;
  display:flex; align-items:center; justify-content:flex-end; padding-right:12px;
  color:#fff; font-weight:700; font-size:.85rem; z-index:2;
  background:linear-gradient(90deg,var(--accent2),var(--accent)); box-shadow:0 2px 9px rgba(45,110,224,.28); }
.roibar.bad { background:linear-gradient(90deg,#b02a43,var(--red)); box-shadow:0 2px 9px rgba(214,48,80,.28); }
.refline { position:absolute; top:-5px; bottom:0; border-left:2px dashed var(--text2); z-index:3; }
.refline .reflabel { position:absolute; top:-21px; left:0; transform:translateX(-50%); white-space:nowrap;
  font-size:.72rem; font-weight:600; color:var(--text); background:var(--bg2); padding:0 6px; }
.axis { position:relative; height:16px; margin:3px 4px 0; }
.axis span { position:absolute; transform:translateX(-50%); white-space:nowrap; font-size:.7rem; color:var(--text3); }

/* Kostenverlauf-Diagramm (Make-or-Buy) */
.legend { display:flex; gap:20px; margin:2px 0 10px; font-size:.8rem; color:var(--text2); }
.legend i { display:inline-block; width:11px; height:11px; border-radius:3px; margin-right:7px; vertical-align:middle; }
.costchart { width:100%; height:auto; display:block; }
.costchart text { font-family:var(--font-sans); font-size:11px; fill:var(--text2); }
.costchart .axis-line { stroke:var(--border2); stroke-width:1; }
.costchart .grid-line { stroke:var(--border); stroke-width:1; }
.costchart .line-eigen { stroke:var(--accent); stroke-width:2.5; fill:none; }
.costchart .line-fremd { stroke:var(--orange); stroke-width:2.5; fill:none; }
.costchart .krit-line { stroke:var(--text2); stroke-width:1.5; stroke-dasharray:5 4; }
.costchart .krit-dot { fill:var(--text); }
.costchart .krit-label { fill:var(--text); font-weight:700; }
.costchart .line-1 { stroke:var(--accent); stroke-width:2.5; fill:none; }
.costchart .line-2 { stroke:var(--orange); stroke-width:2.5; fill:none; }
.costchart .line-3 { stroke:var(--green); stroke-width:2.5; fill:none; }
.costchart .line-4 { stroke:var(--red); stroke-width:2.5; fill:none; }

/* 8D-Report Schritte */
.steps { display:grid; gap:9px; margin-top:6px; }
.step8 { display:grid; grid-template-columns:40px 1fr; gap:12px; align-items:start;
  background:var(--bg3); border:1px solid var(--border); border-radius:10px; padding:11px 13px; }
.step8 .s-no { width:34px; height:34px; border-radius:9px; background:var(--accent); color:#fff;
  font-weight:700; font-size:.8rem; display:flex; align-items:center; justify-content:center; }
.step8 .s-title { color:var(--text); font-weight:700; font-size:.85rem; }
.step8 .s-text { color:var(--text2); font-size:.82rem; margin-top:2px; white-space:pre-wrap; }

/* Stapelbalken (Deckungsbeitrag, Kapitalbedarf) */
.stack { display:flex; height:42px; border-radius:9px; overflow:hidden; margin:6px 0 12px; }
.stack .seg { display:flex; align-items:center; justify-content:center; color:#fff; font-weight:700;
  font-size:.78rem; white-space:nowrap; overflow:hidden; min-width:0; }
.stack-legend { display:flex; flex-wrap:wrap; gap:16px; font-size:.78rem; color:var(--text2); }
.stack-legend i { display:inline-block; width:11px; height:11px; border-radius:3px; margin-right:6px; vertical-align:middle; }

/* Kalkulationsschema-Zwischensummen */
.nw-table tr.sum td { font-weight:700; color:var(--text); border-bottom:1px solid var(--border2); }

/* ABC-Klassen */
.rl-badge.abc-A { background:var(--accent); color:#fff; }
.rl-badge.abc-B { background:var(--orange); color:#fff; }
.rl-badge.abc-C { background:var(--text3); color:#fff; }

/* 8D-Report tabellarisch */
.d8-table th, .d8-table td { text-align:left; vertical-align:top; }
.d8-table th:first-child, .d8-table td:first-child { white-space:nowrap; width:44px; color:var(--accent); font-weight:700; }
.d8-table td:nth-child(2) { white-space:nowrap; color:var(--text); font-weight:600; }

/* Bruchstrich / Rechenblatt */
.frac-row { display:flex; flex-wrap:wrap; gap:28px; margin:10px 0 4px; }
.frac-item { display:flex; align-items:center; gap:11px; font-size:.92rem; color:var(--text); }
.frac-item .opt { color:var(--text2); font-size:.8rem; }
.frac-item .erg { color:var(--accent); font-weight:700; }
.frac { display:inline-flex; flex-direction:column; text-align:center; line-height:1.2; }
.frac .num { padding:0 10px 2px; border-bottom:2px solid var(--text2); }
.frac .den { padding:2px 10px 0; }

/* Formelrechnung (MathML) */
.formel-liste { display:grid; gap:13px; margin-top:6px; }
.formel-zeile { background:var(--bg3); border:1px solid var(--border); border-radius:10px;
  padding:12px 16px; overflow-x:auto; }
.formel-zeile math { font-size:1.3rem; color:var(--text); }
.formel-zeile math mtext { color:var(--text2); padding-right:.15em; }
.formel-zeile math mn.res { color:var(--accent); font-weight:700; }
.formel-zeile.fehler { font-family:var(--font-mono); font-size:.85rem; color:var(--red); }

/* Ishikawa */
.fishbone .fb-sub { stroke:var(--border2); stroke-width:1.3; }
.fishbone { width:100%; height:auto; display:block; }
.fishbone text { font-family:var(--font-sans); fill:var(--text2); font-size:11px; }
.fishbone .fb-spine { stroke:var(--text2); stroke-width:2.5; }
.fishbone .fb-bone { stroke:var(--border2); stroke-width:2; }
.fishbone .fb-cat { fill:var(--text); font-weight:700; font-size:12px; }
.fishbone .fb-head { fill:var(--accent); }
.fishbone .fb-head-text { fill:#fff; font-weight:700; font-size:12px; }

.note { margin-top:16px; font-size:.78rem; color:var(--text2); background:var(--bg3);
  border-left:3px solid var(--accent); border-radius:0 8px 8px 0; padding:9px 13px; }
.note b { color:var(--text); }

/* Risikomatrix */
.rm-gering { background:#3fb87f; } .rm-mittel { background:#e8c34a; }
.rm-hoch { background:#e8924a; }  .rm-sehr { background:#e0556e; }
.riskmatrix { display:grid; grid-template-columns:18px 1fr; grid-template-rows:1fr 18px; gap:6px; }
.rm-ytitle { writing-mode:vertical-rl; transform:rotate(180deg); text-align:center;
  font-size:.72rem; color:var(--text2); grid-column:1; grid-row:1; }
.rm-xtitle { grid-column:2; grid-row:2; text-align:center; font-size:.72rem; color:var(--text2); }
.rm-grid { grid-column:2; grid-row:1; display:grid;
  grid-template-columns:22px repeat(5,1fr); grid-template-rows:repeat(5,46px) 20px; gap:4px; }
.rm-cell { border-radius:6px; display:flex; flex-wrap:wrap; gap:3px;
  align-items:center; justify-content:center; padding:3px; }
.rm-mark { min-width:20px; height:20px; padding:0 5px; border-radius:10px;
  background:rgba(255,255,255,.92); color:#1a1f2e; font-size:.72rem; font-weight:700;
  display:inline-flex; align-items:center; justify-content:center; }
.rm-axis-y, .rm-axis-x { display:flex; align-items:center; justify-content:center;
  font-size:.72rem; color:var(--text2); }
.rm-legend { display:flex; flex-wrap:wrap; gap:16px; margin-top:14px; font-size:.76rem; color:var(--text2); }
.rm-legend i { display:inline-block; width:11px; height:11px; border-radius:3px; margin-right:6px; vertical-align:middle; }

.risk-list { display:grid; gap:6px; margin-top:18px; }
.rl-row { display:grid; grid-template-columns:24px 1fr auto auto; gap:11px; align-items:center;
  font-size:.82rem; background:var(--bg3); border:1px solid var(--border); border-radius:9px; padding:8px 11px; }
.rl-nr { width:22px; height:22px; border-radius:11px; background:var(--accent); color:#fff;
  font-weight:700; font-size:.72rem; display:flex; align-items:center; justify-content:center; }
.rl-name { color:var(--text); }
.rl-meta { color:var(--text2); font-size:.78rem; white-space:nowrap; }
.rl-badge { color:#10182a; font-weight:700; font-size:.74rem; padding:3px 10px; border-radius:999px; white-space:nowrap; }

/* Nutzwertanalyse */
.nw-plot { margin-top:4px; }
.nw-row { display:grid; grid-template-columns:130px 1fr; align-items:center; gap:12px; margin-bottom:9px; }
.nw-name { font-size:.84rem; color:var(--text2); text-align:right; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.nw-track { background:var(--bg3); border-radius:8px; height:30px; }
.nw-fill { height:100%; border-radius:8px; display:flex; align-items:center; justify-content:flex-end;
  padding-right:10px; font-size:.8rem; font-weight:700; color:#fff; background:var(--text3); min-width:fit-content; }
.nw-fill.top { background:linear-gradient(90deg,var(--accent2),var(--accent)); }
.nw-axis { display:grid; grid-template-columns:130px 1fr; gap:12px; margin-top:2px; }
.nw-axis .ticks { position:relative; height:16px; }
.nw-axis .ticks span { position:absolute; white-space:nowrap; font-size:.7rem; color:var(--text3); }

.nw-table { width:100%; border-collapse:collapse; margin-top:20px; font-size:.8rem; }
.nw-table th, .nw-table td { padding:8px 10px; text-align:right; border-bottom:1px solid var(--border); }
.nw-table th:first-child, .nw-table td:first-child { text-align:left; color:var(--text); }
.nw-table thead th { color:var(--text2); font-weight:600; font-size:.7rem; text-transform:uppercase;
  letter-spacing:.04em; border-bottom:1px solid var(--border2); }
.nw-table tfoot td { font-weight:700; color:var(--text); border-top:1px solid var(--border2); border-bottom:none; padding-top:11px; }
.nw-table .win { color:var(--accent); }
.nw-table .op { display:inline-block; width:16px; color:var(--text2); font-weight:700; }

.formel-box { display:grid; gap:9px; margin-top:24px; }
.formel-row { font-family:var(--font-mono); font-size:.82rem; color:var(--text2); background:var(--bg3); border:1px solid var(--border); border-radius:10px; padding:11px 14px; }
.formel-row b { color:var(--text); font-weight:600; }
.formel-row .r { color:var(--accent); font-weight:700; white-space:nowrap; }
.formel-block { line-height:1.75; }
.formel-block .fb-label { display:block; color:var(--text); font-weight:700; margin-bottom:2px; }
.formel-block .fb-cont { padding-left:1.5em; }
"""


def graphic_document(inner: str, theme: str = "light") -> str:
    cls = "light" if theme == "light" else ""
    return (
        '<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8">'
        f"<style>{CSS}</style></head>"
        f'<body class="{cls}">{inner}</body></html>'
    )
