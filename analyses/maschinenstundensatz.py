from dataclasses import dataclass, field

from analyses.base import Analysis
from rendering.components import dez, euro, num, tile


@dataclass
class MaschinenstundensatzAnalyse(Analysis):
    """Maschinenstundensatz = jährliche Maschinenkosten / jährliche Laufstunden."""

    kalk_abschreibung: float
    kalk_zinsen: float
    raumkosten: float
    energiekosten: float
    instandhaltung: float
    laufstunden: float
    title: str = "Maschinenstundensatz"
    subtitle: str = ""

    positionen: list = field(init=False, default_factory=list)
    summe: float = field(init=False, default=0.0)
    satz: float = field(init=False, default=0.0)

    def compute(self) -> None:
        self.positionen = [
            ("Kalk. Abschreibung", self.kalk_abschreibung),
            ("Kalk. Zinsen", self.kalk_zinsen),
            ("Raumkosten", self.raumkosten),
            ("Energiekosten", self.energiekosten),
            ("Instandhaltung", self.instandhaltung),
        ]
        self.summe = sum(b for _n, b in self.positionen)
        self.satz = self.summe / self.laufstunden

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(f"{dez(self.satz)} €/h", "Maschinenstundensatz", accent=True)
            + tile(euro(self.summe), "jährl. Maschinenkosten")
            + tile(f"{num(self.laufstunden)} h", "Laufstunden / Jahr")
            + "</div>"
        )
        zeilen = "".join(
            f"<tr><td>{name}</td><td>{euro(betrag)}</td></tr>" for name, betrag in self.positionen
        )
        tabelle = (
            '<table class="nw-table"><thead><tr><th>Kostenart</th><th>€ / Jahr</th></tr></thead>'
            f"<tbody>{zeilen}</tbody>"
            f'<tfoot><tr><td>Summe</td><td>{euro(self.summe)}</td></tr></tfoot></table>'
        )
        formel = (
            '<div class="formel-box"><div class="formel-row"><b>Maschinenstundensatz</b> = '
            f"jährl. Maschinenkosten / Laufstunden = {euro(self.summe)} / {num(self.laufstunden)} h = "
            f'<span class="r">{dez(self.satz)} €/h</span></div></div>'
        )
        return tiles + tabelle + formel
