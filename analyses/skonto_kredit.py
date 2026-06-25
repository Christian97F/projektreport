from dataclasses import dataclass, field

from analyses.base import Analysis
from rendering.components import euro, formel_block, num, prozent, tile


@dataclass
class SkontoKreditAnalyse(Analysis):
    """Lohnt sich ein kurzfristiger Kredit, um Skonto zu ziehen?
    Vergleich Skonto-Ersparnis gegen Kreditzinsen."""

    rechnungsbetrag: float
    skontosatz: float
    skontofrist: int
    zahlungsziel: int
    kreditzins: float
    title: str = "Skonto vs. Kredit"
    subtitle: str = ""

    ersparnis: float = field(init=False, default=0.0)
    ueberweisung: float = field(init=False, default=0.0)
    laufzeit: int = field(init=False, default=0)
    zinsen: float = field(init=False, default=0.0)
    netto: float = field(init=False, default=0.0)

    def compute(self) -> None:
        self.ersparnis = self.rechnungsbetrag * self.skontosatz / 100
        self.ueberweisung = self.rechnungsbetrag - self.ersparnis
        self.laufzeit = int(self.zahlungsziel - self.skontofrist)
        self.zinsen = self.ueberweisung * self.kreditzins / 100 * self.laufzeit / 360
        self.netto = self.ersparnis - self.zinsen

    def _badge(self) -> tuple[str, str]:
        if self.netto > 0:
            return ("Skonto ziehen lohnt sich", "ok")
        return ("Skonto ziehen lohnt nicht", "bad")

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(euro(self.netto), "Netto-Ersparnis", accent=True)
            + tile(euro(self.ersparnis), "Skonto-Ersparnis")
            + tile(euro(self.zinsen), f"Kreditzinsen ({self.laufzeit} Tage)")
            + "</div>"
        )
        formel = (
            formel_block(
                "Skonto-Ersparnis",
                [f"= {euro(self.rechnungsbetrag)} · {prozent(self.skontosatz)}"],
                euro(self.ersparnis),
            )
            + formel_block(
                "Kreditzinsen",
                [
                    "= Kreditsumme · Zins · Tage / 360",
                    f"= {euro(self.ueberweisung)} · {prozent(self.kreditzins)} · {self.laufzeit} / 360",
                ],
                euro(self.zinsen),
            )
            + formel_block(
                "Netto-Ersparnis",
                [f"= {euro(self.ersparnis)} − {euro(self.zinsen)}"],
                euro(self.netto),
            )
        )
        return tiles + f'<div class="formel-box">{formel}</div>'
