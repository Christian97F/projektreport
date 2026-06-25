import math
from dataclasses import dataclass, field

from analyses.base import Analysis
from rendering.charts import linien_chart
from rendering.components import euro, formel_block, nice_scale, num, tile


@dataclass
class BreakEvenAnalyse(Analysis):
    """Break-even-Point (Gewinnzonenrechnung):
    x = Fixkosten / (Verkaufspreis − variable Stückkosten)."""

    fixkosten: float
    verkaufspreis: float
    variable_stueckkosten: float
    title: str = "Break-even-Point"
    subtitle: str = ""

    deckungsbeitrag: float = field(init=False, default=0.0)
    menge: float | None = field(init=False, default=None)
    umsatz: float = field(init=False, default=0.0)

    def compute(self) -> None:
        self.deckungsbeitrag = self.verkaufspreis - self.variable_stueckkosten
        if self.deckungsbeitrag > 0:
            self.menge = self.fixkosten / self.deckungsbeitrag
            self.umsatz = self.verkaufspreis * self.menge
        else:
            self.menge = None

    def _badge(self) -> tuple[str, str]:
        if self.menge is None:
            return ("Kein Break-even", "bad")
        return (f"Break-even bei {num(math.ceil(self.menge))} Stück", "ok")

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(f"{num(math.ceil(self.menge))} Stück" if self.menge else "—",
                   "Break-even-Menge", accent=True)
            + tile(euro(self.umsatz), "Break-even-Umsatz")
            + tile(euro(self.deckungsbeitrag), "Deckungsbeitrag / Stück")
            + "</div>"
        )

        chart = ""
        if self.menge:
            xmax, xticks = nice_scale(self.menge * 1.7)
            ende_erloes = self.verkaufspreis * xmax
            ende_kosten = self.fixkosten + self.variable_stueckkosten * xmax
            ymax, yticks = nice_scale(max(ende_erloes, ende_kosten))
            chart = linien_chart(
                "Kosten und Erlöse",
                [
                    {"name": "Erlöse", "klasse": "line-3", "punkte": [(0, 0), (xmax, ende_erloes)]},
                    {"name": "Gesamtkosten", "klasse": "line-1",
                     "punkte": [(0, self.fixkosten), (xmax, ende_kosten)]},
                ],
                xmax=xmax, ymax=ymax, xticks=xticks, yticks=yticks,
                xlabel="Menge [Stück]", ylabel="€",
                marker={"x": self.menge, "y": self.umsatz,
                        "text": f"Break-even ≈ {num(math.ceil(self.menge))}"},
            )

        formel = formel_block(
            "Break-even-Menge",
            [
                "= Fixkosten / (Verkaufspreis − variable Stückkosten)",
                f"= {euro(self.fixkosten)} / ({euro(self.verkaufspreis)} − {euro(self.variable_stueckkosten)})",
            ],
            f"{num(round(self.menge, 1))} Stück" if self.menge else "—",
        )
        return tiles + chart + f'<div class="formel-box">{formel}</div>'
