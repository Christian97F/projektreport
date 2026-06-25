from dataclasses import dataclass, field

from analyses.base import Analysis
from rendering.charts import linien_chart
from rendering.components import dez, euro, formel_block, nice_scale, prozent, tile


@dataclass
class AnnuitaetAnalyse(Analysis):
    """Annuitätendarlehen: gleichbleibende Jahresrate.
    Annuität = Darlehen · KWF, KWF = qⁿ·(q−1) / (qⁿ−1), q = 1 + i."""

    darlehen: float
    zinssatz: float
    laufzeit: int
    title: str = "Annuitätendarlehen"
    subtitle: str = ""

    annuitaet: float = field(init=False, default=0.0)
    gesamtzinsen: float = field(init=False, default=0.0)
    plan: list = field(init=False, default_factory=list)

    def compute(self) -> None:
        i = self.zinssatz / 100
        q = 1 + i
        n = int(self.laufzeit)
        kwf = q ** n * (q - 1) / (q ** n - 1)
        self.annuitaet = self.darlehen * kwf

        rest = self.darlehen
        self.plan = [(0, 0.0, 0.0, rest)]
        for jahr in range(1, n + 1):
            zins = rest * i
            tilgung = self.annuitaet - zins
            rest = max(rest - tilgung, 0.0)
            self.plan.append((jahr, zins, tilgung, rest))
        self.gesamtzinsen = self.annuitaet * n - self.darlehen

    def _body(self) -> str:
        n = int(self.laufzeit)
        tiles = (
            '<div class="tiles">'
            + tile(euro(self.annuitaet), "Jährliche Annuität", accent=True)
            + tile(euro(self.gesamtzinsen), "Gesamtzinsen")
            + tile(prozent(self.zinssatz), "Zinssatz p.a.")
            + "</div>"
        )

        ymax, yticks = nice_scale(self.darlehen)
        chart = linien_chart(
            "Restschuldverlauf",
            [{"name": "Restschuld", "klasse": "line-1",
              "punkte": [(p[0], p[3]) for p in self.plan]}],
            xmax=n, ymax=ymax, xticks=list(range(n + 1)), yticks=yticks,
            xlabel="Jahr", ylabel="Restschuld [€]",
        )

        zeilen = "".join(
            f"<tr><td>Jahr {j}</td><td>{euro(z)}</td><td>{euro(t)}</td><td>{euro(r)}</td></tr>"
            for j, z, t, r in self.plan[1:]
        )
        tabelle = (
            '<table class="nw-table"><thead><tr><th>Jahr</th><th>Zinsen</th>'
            f"<th>Tilgung</th><th>Restschuld</th></tr></thead><tbody>{zeilen}</tbody></table>"
        )

        formel = formel_block(
            "Annuität",
            [
                "= Darlehen · KWF,  KWF = qⁿ·(q−1) / (qⁿ−1)",
                f"= {euro(self.darlehen)} · KWF  (q = {dez(1 + self.zinssatz / 100, 4)}, n = {n})",
            ],
            f"{euro(self.annuitaet)} / Jahr",
        )
        return tiles + chart + tabelle + f'<div class="formel-box">{formel}</div>'
