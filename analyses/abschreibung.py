from dataclasses import dataclass, field

from analyses.base import Analysis
from rendering.charts import linien_chart
from rendering.components import euro, formel_block, jahre, nice_scale, num, tile


@dataclass
class AbschreibungAnalyse(Analysis):
    """Lineare Abschreibung: AfA = (Anschaffungskosten − Restwert) / Nutzungsdauer.
    Restwert = 0 ergibt die Variante ohne Resterlös."""

    anschaffungskosten: float
    resterloes: float = 0.0
    nutzungsdauer: int = 5
    title: str = "Lineare Abschreibung"
    subtitle: str = ""

    afa: float = field(init=False, default=0.0)
    buchwerte: list = field(init=False, default_factory=list)

    def compute(self) -> None:
        n = int(self.nutzungsdauer)
        self.afa = (self.anschaffungskosten - self.resterloes) / n
        self.buchwerte = [self.anschaffungskosten - self.afa * k for k in range(n + 1)]

    def _body(self) -> str:
        n = int(self.nutzungsdauer)
        tiles = (
            '<div class="tiles">'
            + tile(euro(self.afa), "Jährliche AfA", accent=True)
            + tile(jahre(n, 0), "Nutzungsdauer")
            + tile(euro(self.resterloes), "Restwert am Ende")
            + "</div>"
        )

        ymax, yticks = nice_scale(self.anschaffungskosten)
        chart = linien_chart(
            "Buchwertverlauf",
            [{"name": "Buchwert", "klasse": "line-1",
              "punkte": [(k, self.buchwerte[k]) for k in range(n + 1)]}],
            xmax=n, ymax=ymax, xticks=list(range(n + 1)), yticks=yticks,
            xlabel="Jahr", ylabel="Buchwert [€]",
        )

        zeilen = "".join(
            f"<tr><td>Jahr {k}</td><td>{euro(0 if k == 0 else self.afa)}</td>"
            f"<td>{euro(self.buchwerte[k])}</td></tr>"
            for k in range(n + 1)
        )
        tabelle = (
            '<table class="nw-table"><thead><tr><th>Zeitpunkt</th><th>AfA</th>'
            f"<th>Buchwert</th></tr></thead><tbody>{zeilen}</tbody></table>"
        )

        formel = formel_block(
            "Jährliche AfA",
            [
                "= (Anschaffungskosten − Restwert) / Nutzungsdauer",
                f"= ({euro(self.anschaffungskosten)} − {euro(self.resterloes)}) / {n} Jahre",
            ],
            euro(self.afa),
        )
        return tiles + chart + tabelle + f'<div class="formel-box">{formel}</div>'
