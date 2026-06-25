from dataclasses import dataclass, field

from analyses.base import Analysis
from rendering.charts import balken_chart
from rendering.components import euro, formel_row, nice_scale, prozent, tile


@dataclass
class LiquiditaetAnalyse(Analysis):
    """Liquiditätsgrade I–III (in %)."""

    fluessige_mittel: float
    forderungen: float
    vorraete: float
    kurzfr_verbindlichkeiten: float
    title: str = "Liquiditätsgrade"
    subtitle: str = ""

    l1: float = field(init=False, default=0.0)
    l2: float = field(init=False, default=0.0)
    l3: float = field(init=False, default=0.0)

    def compute(self) -> None:
        k = self.kurzfr_verbindlichkeiten
        self.l1 = self.fluessige_mittel / k * 100
        self.l2 = (self.fluessige_mittel + self.forderungen) / k * 100
        self.l3 = (self.fluessige_mittel + self.forderungen + self.vorraete) / k * 100

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(prozent(self.l1), "Liquidität 1. Grades", accent=True)
            + tile(prozent(self.l2), "Liquidität 2. Grades")
            + tile(prozent(self.l3), "Liquidität 3. Grades")
            + "</div>"
        )
        werte = [("1. Grades", self.l1), ("2. Grades", self.l2), ("3. Grades", self.l3)]
        achsmax, xticks = nice_scale(max(self.l3, 1))
        eintraege = [(n, v, prozent(v), n == "3. Grades") for n, v in werte]
        chart = balken_chart("Liquiditätsgrade", eintraege, achsmax, xticks)

        kfv = euro(self.kurzfr_verbindlichkeiten)
        formel = (
            '<div class="formel-box">'
            + formel_row("Liquidität 1. Grades",
                         f"flüssige Mittel / kurzfr. Verbindlichkeiten · 100 = {euro(self.fluessige_mittel)} / {kfv} · 100",
                         prozent(self.l1))
            + formel_row("Liquidität 2. Grades",
                         f"(flüssige Mittel + Forderungen) / kurzfr. Verbindlichkeiten · 100",
                         prozent(self.l2))
            + formel_row("Liquidität 3. Grades",
                         f"Umlaufvermögen / kurzfr. Verbindlichkeiten · 100",
                         prozent(self.l3))
            + "</div>"
        )
        return tiles + chart + formel
