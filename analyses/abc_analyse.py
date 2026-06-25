from dataclasses import dataclass, field
from html import escape

from analyses.base import Analysis
from rendering.components import euro, num, prozent, tile


@dataclass
class ABCAnalyse(Analysis):
    """ABC-Analyse: Positionen nach Wertanteil klassifizieren.
    A bis 80 % kumuliert, B bis 95 %, C der Rest. positionen: (Name, [Wert])."""

    positionen: list
    title: str = "ABC-Analyse"
    subtitle: str = ""

    bewertet: list = field(init=False, default_factory=list)
    gesamt: float = field(init=False, default=0.0)
    anzahl_a: int = field(init=False, default=0)
    anteil_a: float = field(init=False, default=0.0)

    def compute(self) -> None:
        eintraege = [(str(name), werte[0]) for name, werte in self.positionen]
        eintraege.sort(key=lambda e: -e[1])
        self.gesamt = sum(w for _n, w in eintraege) or 1.0
        self.bewertet = []
        kum = 0.0
        for name, wert in eintraege:
            kum += wert
            kum_pct = kum / self.gesamt * 100
            klasse = "A" if kum_pct <= 80 else ("B" if kum_pct <= 95 else "C")
            self.bewertet.append((name, wert, wert / self.gesamt * 100, kum_pct, klasse))
        self.anzahl_a = sum(1 for b in self.bewertet if b[4] == "A")
        self.anteil_a = sum(b[1] for b in self.bewertet if b[4] == "A") / self.gesamt * 100

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(str(self.anzahl_a), "A-Artikel", accent=True)
            + tile(prozent(self.anteil_a), "Wertanteil A")
            + tile(str(len(self.bewertet)), "Positionen")
            + "</div>"
        )
        zeilen = []
        for i, (name, wert, anteil, kum, klasse) in enumerate(self.bewertet, 1):
            zeilen.append(
                f'<div class="rl-row"><span class="rl-nr">{i}</span>'
                f'<span class="rl-name">{escape(name)}</span>'
                f'<span class="rl-meta">{euro(wert)} · {prozent(anteil)} · Σ {prozent(kum)}</span>'
                f'<span class="rl-badge abc-{klasse}">Klasse {klasse}</span></div>'
            )
        return tiles + f'<div class="risk-list">{"".join(zeilen)}</div>'
