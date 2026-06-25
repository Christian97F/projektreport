from dataclasses import dataclass, field

from analyses.base import Analysis
from rendering.charts import balken_chart
from rendering.components import euro, formel_row, nice_scale, prozent, tile


@dataclass
class RentabilitaetAnalyse(Analysis):
    """Rentabilitätskennzahlen: Eigenkapital-, Gesamtkapital- und Umsatzrentabilität."""

    jahresgewinn: float
    eigenkapital: float
    gesamtkapital: float
    umsatzerloese: float
    fremdkapitalzinsen: float = 0.0
    title: str = "Rentabilitätskennzahlen"
    subtitle: str = ""

    ek_rent: float = field(init=False, default=0.0)
    gk_rent: float = field(init=False, default=0.0)
    umsatz_rent: float = field(init=False, default=0.0)

    def compute(self) -> None:
        self.ek_rent = self.jahresgewinn / self.eigenkapital * 100
        self.gk_rent = (self.jahresgewinn + self.fremdkapitalzinsen) / self.gesamtkapital * 100
        self.umsatz_rent = self.jahresgewinn / self.umsatzerloese * 100

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(prozent(self.ek_rent), "EK-Rentabilität", accent=True)
            + tile(prozent(self.gk_rent), "GK-Rentabilität")
            + tile(prozent(self.umsatz_rent), "Umsatzrentabilität")
            + "</div>"
        )
        werte = [
            ("EK-Rentabilität", self.ek_rent),
            ("GK-Rentabilität", self.gk_rent),
            ("Umsatzrentabilität", self.umsatz_rent),
        ]
        bestwert = max(v for _n, v in werte)
        achsmax, xticks = nice_scale(max(bestwert, 1))
        eintraege = [(n, v, prozent(v), v == bestwert) for n, v in werte]
        chart = balken_chart("Rentabilitäten im Vergleich", eintraege, achsmax, xticks)

        formel = (
            '<div class="formel-box">'
            + formel_row("EK-Rentabilität",
                         f"Jahresgewinn / Eigenkapital · 100 = {euro(self.jahresgewinn)} / {euro(self.eigenkapital)} · 100",
                         prozent(self.ek_rent))
            + formel_row("GK-Rentabilität",
                         f"(Jahresgewinn + FK-Zinsen) / Gesamtkapital · 100 = "
                         f"({euro(self.jahresgewinn)} + {euro(self.fremdkapitalzinsen)}) / {euro(self.gesamtkapital)} · 100",
                         prozent(self.gk_rent))
            + formel_row("Umsatzrentabilität",
                         f"Jahresgewinn / Umsatz · 100 = {euro(self.jahresgewinn)} / {euro(self.umsatzerloese)} · 100",
                         prozent(self.umsatz_rent))
            + "</div>"
        )
        return tiles + chart + formel
