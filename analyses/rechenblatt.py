from dataclasses import dataclass, field
from html import escape

from analyses.base import Analysis
from rendering.charts import balken_chart
from rendering.components import nice_scale, num, tile

_OPCHARS = "+-−*×/÷"
_SYM = {"-": "−", "*": "×", "/": "÷"}


def _apply(op: str, a: float, b: float) -> float:
    if op in ("+",):
        return a + b
    if op in ("-", "−"):
        return a - b
    if op in ("*", "×"):
        return a * b
    return a / b  # / ÷


def _split_op(label: str) -> tuple[str | None, str]:
    label = label.strip()
    if label and label[0] in _OPCHARS:
        return label[0], label[1:].strip()
    return None, label


@dataclass
class RechenblattAnalyse(Analysis):
    """Freies Rechenblatt: eigene Zahlen untereinander, je Spalte eine Option.
    Operator (+ − × ÷) direkt vor jeden Posten schreiben — gemischt möglich;
    ausgewertet wird von oben nach unten."""

    spalten: list
    posten: list
    diagramm: str = "balken"
    title: str = "Eigene Berechnung"
    subtitle: str = ""

    namen: list = field(init=False, default_factory=list)
    ops: list = field(init=False, default_factory=list)
    matrix: list = field(init=False, default_factory=list)
    ergebnisse: list = field(init=False, default_factory=list)

    def compute(self) -> None:
        n = len(self.spalten)
        self.namen, self.ops, self.matrix = [], [], []
        for i, (label, werte) in enumerate(self.posten):
            if len(werte) != n:
                raise ValueError(f"'{label}': erwartet {n} Werte (eine je Spalte).")
            op, name = _split_op(label)
            self.ops.append(None if i == 0 else (op or "+"))
            self.namen.append(name)
            self.matrix.append(list(werte))

        self.ergebnisse = []
        for j in range(n):
            r = self.matrix[0][j]
            for i in range(1, len(self.matrix)):
                r = _apply(self.ops[i], r, self.matrix[i][j])
            self.ergebnisse.append(r)

    def _body(self) -> str:
        tiles = '<div class="tiles">' + "".join(
            tile(num(self.ergebnisse[j]), escape(self.spalten[j]), accent=True)
            for j in range(min(len(self.spalten), 3))
        ) + "</div>"

        teile = [tiles, self._tabelle()]
        if len(self.matrix) == 2 and self.ops[1] in ("/", "÷"):
            teile.append(self._brueche())
        if self.diagramm == "balken" and all(e > 0 for e in self.ergebnisse):
            achsmax, xticks = nice_scale(max(self.ergebnisse))
            eintraege = [
                (self.spalten[j], self.ergebnisse[j], num(self.ergebnisse[j]), True)
                for j in range(len(self.spalten))
            ]
            teile.append(balken_chart("Ergebnis je Option", eintraege, achsmax, xticks))
        return "".join(teile)

    def _tabelle(self) -> str:
        kopf = "".join(f"<th>{escape(s)}</th>" for s in self.spalten)
        zeilen = ""
        for i, name in enumerate(self.namen):
            op = "" if self.ops[i] is None else f'<span class="op">{_SYM.get(self.ops[i], self.ops[i])}</span>'
            zellen = "".join(f"<td>{num(self.matrix[i][j])}</td>" for j in range(len(self.spalten)))
            zeilen += f"<tr><td>{op}{escape(name)}</td>{zellen}</tr>"
        erg = "".join(f"<td>{num(e)}</td>" for e in self.ergebnisse)
        zeilen += f'<tr class="sum"><td>= Ergebnis</td>{erg}</tr>'
        return (
            f'<table class="nw-table"><thead><tr><th>Posten</th>{kopf}</tr></thead>'
            f"<tbody>{zeilen}</tbody></table>"
        )

    def _brueche(self) -> str:
        items = ""
        for j, spalte in enumerate(self.spalten):
            items += (
                f'<div class="frac-item"><span class="opt">{escape(spalte)}</span>'
                f'<div class="frac"><span class="num">{num(self.matrix[0][j])}</span>'
                f'<span class="den">{num(self.matrix[1][j])}</span></div>'
                f'= <span class="erg">{num(self.ergebnisse[j])}</span></div>'
            )
        return f'<div class="frac-row">{items}</div>'
