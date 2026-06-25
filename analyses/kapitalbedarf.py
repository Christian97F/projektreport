from dataclasses import dataclass, field

from analyses.base import Analysis
from rendering.charts import stapel_balken
from rendering.components import euro, formel_block, num, tile


@dataclass
class KapitalbedarfAnalyse(Analysis):
    """Kapitalbedarfsplan: laufender Kapitalbedarf = ⌀ Tagesausgaben · Vorleistungsdauer,
    plus einmaliges Anlagekapital."""

    tagesausgaben: float
    vorleistungsdauer: int
    anlagekapital: float
    title: str = "Kapitalbedarfsplan"
    subtitle: str = ""

    laufend: float = field(init=False, default=0.0)
    gesamt: float = field(init=False, default=0.0)

    def compute(self) -> None:
        self.laufend = self.tagesausgaben * self.vorleistungsdauer
        self.gesamt = self.laufend + self.anlagekapital

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(euro(self.gesamt), "Gesamtkapitalbedarf", accent=True)
            + tile(euro(self.laufend), "laufender Bedarf")
            + tile(euro(self.anlagekapital), "Anlagekapital")
            + "</div>"
        )
        chart = stapel_balken("Zusammensetzung", [
            {"label": "Anlagekapital", "wert": self.anlagekapital,
             "farbe": "var(--accent)", "anzeige": euro(self.anlagekapital)},
            {"label": "laufender Bedarf", "wert": self.laufend,
             "farbe": "var(--orange)", "anzeige": euro(self.laufend)},
        ])
        formel = formel_block(
            "Laufender Kapitalbedarf",
            [
                "= ⌀ Tagesausgaben · Vorleistungsdauer",
                f"= {euro(self.tagesausgaben)} · {num(self.vorleistungsdauer)} Tage",
            ],
            euro(self.laufend),
        )
        return tiles + chart + f'<div class="formel-box">{formel}</div>'
