from dataclasses import dataclass, field
from html import escape

from analyses.base import Analysis
from rendering.charts import balken_chart
from rendering.components import euro, nice_scale, tile


@dataclass
class GewinnvergleichAnalyse(Analysis):
    """Gewinnvergleichsrechnung: Gewinn = Erlöse − Kosten je Variante.
    varianten: Liste aus (Name, [Erlöse, Kosten])."""

    varianten: list
    title: str = "Gewinnvergleichsrechnung"
    subtitle: str = ""

    namen: list = field(init=False, default_factory=list)
    erloese: list = field(init=False, default_factory=list)
    kosten: list = field(init=False, default_factory=list)
    gewinne: list = field(init=False, default_factory=list)
    sieger: int = field(init=False, default=0)

    def compute(self) -> None:
        self.namen, self.erloese, self.kosten = [], [], []
        for name, zahlen in self.varianten:
            if len(zahlen) != 2:
                raise ValueError(f"Variante '{name}': erwartet 'Erlöse; Kosten'.")
            self.namen.append(name)
            self.erloese.append(zahlen[0])
            self.kosten.append(zahlen[1])
        self.gewinne = [e - k for e, k in zip(self.erloese, self.kosten)]
        self.sieger = max(range(len(self.namen)), key=lambda j: self.gewinne[j])

    def _badge(self) -> tuple[str, str]:
        return (f"Empfehlung: {self.namen[self.sieger]}", "ok")

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(euro(self.gewinne[self.sieger]), "Höchster Gewinn", accent=True)
            + tile(self.namen[self.sieger], "beste Variante")
            + tile(str(len(self.namen)), "Varianten")
            + "</div>"
        )

        achsmax, xticks = nice_scale(max(self.gewinne))
        reihenfolge = sorted(range(len(self.namen)), key=lambda j: -self.gewinne[j])
        eintraege = [
            (self.namen[j], self.gewinne[j], euro(self.gewinne[j]), j == self.sieger)
            for j in reihenfolge
        ]
        chart = balken_chart("Gewinn je Variante", eintraege, achsmax, xticks)

        zeilen = []
        for j in range(len(self.namen)):
            win = ' class="win"' if j == self.sieger else ""
            zeilen.append(
                f"<tr><td{win}>{escape(self.namen[j])}</td><td{win}>{euro(self.erloese[j])}</td>"
                f"<td{win}>{euro(self.kosten[j])}</td><td{win}>{euro(self.gewinne[j])}</td></tr>"
            )
        tabelle = (
            '<table class="nw-table"><thead><tr><th>Variante</th><th>Erlöse</th>'
            f"<th>Kosten</th><th>Gewinn</th></tr></thead><tbody>{''.join(zeilen)}</tbody></table>"
        )
        return tiles + chart + tabelle
