from html import escape

from rendering.components import num, tick_style

_FARBE = {
    "line-1": "var(--accent)", "line-2": "var(--orange)",
    "line-3": "var(--green)", "line-4": "var(--red)",
}

_W, _H, _ML, _MR, _MT, _MB = 660, 300, 64, 22, 22, 46
_PX0, _PX1, _PY0, _PY1 = _ML, _W - _MR, _MT, _H - _MB


def linien_chart(titel, serien, xmax, ymax, xticks, yticks, xlabel, ylabel,
                 marker=None, xfmt=num, yfmt=num) -> str:
    """SVG-XY-Liniendiagramm. serien: list[{name, klasse, punkte:[(x,y),...]}].
    marker: optional {x, y, text} fuer eine senkrechte Markierungslinie."""

    def fx(x: float) -> float:
        return _PX0 + x / xmax * (_PX1 - _PX0)

    def fy(y: float) -> float:
        return _PY1 - y / ymax * (_PY1 - _PY0)

    grid, ax, ay = [], [], []
    for t in xticks:
        x = fx(t)
        grid.append(f'<line class="grid-line" x1="{x:.1f}" y1="{_PY0}" x2="{x:.1f}" y2="{_PY1}"/>')
        ax.append(f'<text x="{x:.1f}" y="{_PY1 + 16}" text-anchor="middle">{xfmt(t)}</text>')
    for t in yticks:
        y = fy(t)
        grid.append(f'<line class="grid-line" x1="{_PX0}" y1="{y:.1f}" x2="{_PX1}" y2="{y:.1f}"/>')
        ay.append(f'<text x="{_PX0 - 8}" y="{y + 4:.1f}" text-anchor="end">{yfmt(t)}</text>')

    polylinien = ""
    for s in serien:
        punkte = " ".join(f"{fx(x):.1f},{fy(y):.1f}" for x, y in s["punkte"])
        polylinien += f'<polyline class="{s["klasse"]}" points="{punkte}"/>'

    mk = ""
    if marker:
        cx, cy = fx(marker["x"]), fy(marker["y"])
        mk = (
            f'<line class="krit-line" x1="{cx:.1f}" y1="{_PY1}" x2="{cx:.1f}" y2="{cy:.1f}"/>'
            f'<circle class="krit-dot" cx="{cx:.1f}" cy="{cy:.1f}" r="4"/>'
            f'<text class="krit-label" x="{cx + 8:.1f}" y="{cy - 8:.1f}">{escape(marker["text"])}</text>'
        )

    achsen = (
        f'<line class="axis-line" x1="{_PX0}" y1="{_PY1}" x2="{_PX1}" y2="{_PY1}"/>'
        f'<line class="axis-line" x1="{_PX0}" y1="{_PY0}" x2="{_PX0}" y2="{_PY1}"/>'
        f'<text x="{_PX1}" y="{_PY1 + 32}" text-anchor="end">{escape(xlabel)}</text>'
        f'<text x="{_PX0}" y="{_PY0 - 6}" text-anchor="start">{escape(ylabel)}</text>'
    )
    svg = (
        f'<svg class="costchart" viewBox="0 0 {_W} {_H}" preserveAspectRatio="xMidYMid meet">'
        + "".join(grid) + achsen + polylinien + mk + "".join(ax) + "".join(ay) + "</svg>"
    )
    legende = '<div class="legend">' + "".join(
        f'<span><i style="background:{_FARBE[s["klasse"]]}"></i>{escape(s["name"])}</span>'
        for s in serien
    ) + "</div>"
    return (
        f'<div class="chart"><div class="chart-title" style="margin-bottom:8px">{escape(titel)}</div>'
        f"{legende}{svg}</div>"
    )


def stapel_balken(titel, segmente) -> str:
    """Ein horizontaler, proportional geteilter Balken.
    segmente: list[{label, wert, farbe, anzeige}]."""
    gesamt = sum(s["wert"] for s in segmente if s["wert"] > 0) or 1
    bar = "".join(
        f'<div class="seg" style="width:{s["wert"] / gesamt * 100:.2f}%;background:{s["farbe"]}">'
        f'<span>{escape(s["anzeige"])}</span></div>'
        for s in segmente if s["wert"] > 0
    )
    legende = "".join(
        f'<span><i style="background:{s["farbe"]}"></i>{escape(s["label"])}: {escape(s["anzeige"])}</span>'
        for s in segmente
    )
    return (
        f'<div class="chart"><div class="chart-title">{escape(titel)}</div>'
        f'<div class="stack">{bar}</div><div class="stack-legend">{legende}</div></div>'
    )


def balken_chart(titel, eintraege, achsmax, xticks) -> str:
    """Horizontales Balken-Ranking. eintraege: list[(label, wert, anzeige, top)]."""
    rows = []
    for label, wert, anzeige, top in eintraege:
        breite = max(wert / achsmax * 100, 0)
        cls = "nw-fill top" if top else "nw-fill"
        rows.append(
            f'<div class="nw-row"><div class="nw-name">{escape(label)}</div>'
            f'<div class="nw-track"><div class="{cls}" style="width:{breite:.1f}%">'
            f"<span>{escape(anzeige)}</span></div></div></div>"
        )
    achse = "".join(
        f'<span style="{tick_style(t / achsmax * 100)}">{num(t)}</span>' for t in xticks
    )
    return (
        f'<div class="chart"><div class="chart-title">{escape(titel)}</div>'
        f'<div class="nw-plot">{"".join(rows)}'
        f'<div class="nw-axis"><div></div><div class="ticks">{achse}</div></div></div></div>'
    )
