from dataclasses import dataclass, field

from analyses.base import Analysis
from rendering.charts import stapel_balken
from rendering.components import euro, formel_block, prozent, tile


@dataclass
class DeckungsbeitragAnalyse(Analysis):
    """Deckungsbeitragsrechnung: DB = Umsatz − variable Kosten,
    Betriebsergebnis = DB − Fixkosten."""

    umsatzerloese: float
    variable_kosten: float
    fixkosten: float
    title: str = "Deckungsbeitragsrechnung"
    subtitle: str = ""

    db: float = field(init=False, default=0.0)
    betriebsergebnis: float = field(init=False, default=0.0)
    db_quote: float = field(init=False, default=0.0)

    def compute(self) -> None:
        self.db = self.umsatzerloese - self.variable_kosten
        self.betriebsergebnis = self.db - self.fixkosten
        self.db_quote = self.db / self.umsatzerloese * 100

    def _badge(self) -> tuple[str, str]:
        return ("Gewinnzone", "ok") if self.betriebsergebnis >= 0 else ("Verlustzone", "bad")

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(euro(self.db), "Deckungsbeitrag", accent=True)
            + tile(euro(self.betriebsergebnis), "Betriebsergebnis")
            + tile(prozent(self.db_quote), "DB-Quote")
            + "</div>"
        )

        chart = ""
        if self.betriebsergebnis >= 0:
            chart = stapel_balken("Umsatz-Aufteilung", [
                {"label": "variable Kosten", "wert": self.variable_kosten,
                 "farbe": "var(--orange)", "anzeige": euro(self.variable_kosten)},
                {"label": "Fixkosten", "wert": self.fixkosten,
                 "farbe": "var(--text3)", "anzeige": euro(self.fixkosten)},
                {"label": "Betriebsergebnis", "wert": self.betriebsergebnis,
                 "farbe": "var(--green)", "anzeige": euro(self.betriebsergebnis)},
            ])

        formel = (
            formel_block("Deckungsbeitrag",
                         [f"= Umsatz − variable Kosten = {euro(self.umsatzerloese)} − {euro(self.variable_kosten)}"],
                         euro(self.db))
            + formel_block("Betriebsergebnis",
                           [f"= Deckungsbeitrag − Fixkosten = {euro(self.db)} − {euro(self.fixkosten)}"],
                           euro(self.betriebsergebnis))
        )
        return tiles + chart + f'<div class="formel-box">{formel}</div>'
