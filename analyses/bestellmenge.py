import math
from dataclasses import dataclass, field

from analyses.base import Analysis
from rendering.charts import linien_chart
from rendering.components import dez, euro, formel_block, nice_scale, num, tile


@dataclass
class BestellmengeAnalyse(Analysis):
    """Optimale Bestellmenge (Andler):
    x_opt = √(200 · Jahresbedarf · Bestellkosten / (Einstandspreis · Lagerkostensatz))."""

    jahresbedarf: float
    bestellkosten: float
    einstandspreis: float
    lagerkostensatz: float
    title: str = "Optimale Bestellmenge"
    subtitle: str = ""

    x_opt: float = field(init=False, default=0.0)
    haeufigkeit: float = field(init=False, default=0.0)
    gesamtkosten: float = field(init=False, default=0.0)

    def _kb(self, x: float) -> float:
        return self.jahresbedarf / x * self.bestellkosten

    def _kl(self, x: float) -> float:
        return x / 2 * self.einstandspreis * self.lagerkostensatz / 100

    def compute(self) -> None:
        self.x_opt = math.sqrt(
            200 * self.jahresbedarf * self.bestellkosten
            / (self.einstandspreis * self.lagerkostensatz)
        )
        self.haeufigkeit = self.jahresbedarf / self.x_opt
        self.gesamtkosten = self._kb(self.x_opt) + self._kl(self.x_opt)

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(f"{num(round(self.x_opt))} Stück", "Optimale Bestellmenge", accent=True)
            + tile(dez(self.haeufigkeit, 1), "Bestellungen / Jahr")
            + tile(euro(self.gesamtkosten), "min. Gesamtkosten")
            + "</div>"
        )

        xmax, xticks = nice_scale(self.x_opt * 2)
        x_start = max(xmax * 0.07, 1.0)
        stuetz = [x_start + (xmax - x_start) * i / 48 for i in range(49)]
        serien = [
            {"name": "Bestellkosten", "klasse": "line-2",
             "punkte": [(x, self._kb(x)) for x in stuetz]},
            {"name": "Lagerkosten", "klasse": "line-3",
             "punkte": [(x, self._kl(x)) for x in stuetz]},
            {"name": "Gesamtkosten", "klasse": "line-1",
             "punkte": [(x, self._kb(x) + self._kl(x)) for x in stuetz]},
        ]
        ymax, yticks = nice_scale(max(self._kb(x_start) + self._kl(x_start),
                                      self._kb(xmax) + self._kl(xmax)))
        chart = linien_chart(
            "Kostenverlauf nach Bestellmenge", serien,
            xmax=xmax, ymax=ymax, xticks=xticks, yticks=yticks,
            xlabel="Bestellmenge [Stück]", ylabel="Kosten / Jahr [€]",
            marker={"x": self.x_opt, "y": self.gesamtkosten,
                    "text": f"Optimum ≈ {num(round(self.x_opt))}"},
        )

        formel = formel_block(
            "Optimale Bestellmenge",
            [
                "= √(200 · Jahresbedarf · Bestellkosten / (Einstandspreis · Lagerkostensatz))",
                f"= √(200 · {num(self.jahresbedarf)} · {euro(self.bestellkosten)}"
                f" / ({euro(self.einstandspreis)} · {dez(self.lagerkostensatz)}))",
            ],
            f"{num(round(self.x_opt))} Stück",
        )
        return tiles + chart + f'<div class="formel-box">{formel}</div>'
