from dataclasses import dataclass, field

from analyses.base import Analysis
from rendering.components import euro, prozent, tile


@dataclass
class ZuschlagskalkulationAnalyse(Analysis):
    """Differenzierende Zuschlagskalkulation mit beliebig vielen Fertigungsstellen.
    fertigungsstellen: (Name, [Löhne, FGK%, Maschinenkosten?])."""

    fertigungsmaterial: float
    mgk: float
    fertigungsstellen: list
    sondereinzelkosten: float
    vwgk: float
    vtgk: float
    gewinn: float
    skonto: float
    rabatt: float
    title: str = "Zuschlagskalkulation"
    subtitle: str = ""

    fst: list = field(init=False, default_factory=list)
    w: dict = field(init=False, default_factory=dict)

    def compute(self) -> None:
        self.fst = []
        for name, zahlen in self.fertigungsstellen:
            loehne = zahlen[0]
            fgk = zahlen[1] if len(zahlen) > 1 else 0.0
            masch = zahlen[2] if len(zahlen) > 2 else 0.0
            kosten = loehne * (1 + fgk / 100) + masch
            self.fst.append((str(name), loehne, fgk, masch, kosten))

        w = self.w
        w["materialkosten"] = self.fertigungsmaterial * (1 + self.mgk / 100)
        w["fertigungskosten"] = sum(f[4] for f in self.fst)
        w["herstellkosten"] = w["materialkosten"] + w["fertigungskosten"] + self.sondereinzelkosten
        w["selbstkosten"] = w["herstellkosten"] * (1 + (self.vwgk + self.vtgk) / 100)
        w["barverkaufspreis"] = w["selbstkosten"] * (1 + self.gewinn / 100)
        w["zielverkaufspreis"] = w["barverkaufspreis"] / (1 - self.skonto / 100)
        w["angebotspreis"] = w["zielverkaufspreis"] / (1 - self.rabatt / 100)

    def _body(self) -> str:
        w = self.w
        tiles = (
            '<div class="tiles">'
            + tile(euro(w["angebotspreis"]), "Angebotspreis", accent=True)
            + tile(euro(w["selbstkosten"]), "Selbstkosten")
            + tile(euro(w["barverkaufspreis"]), "Barverkaufspreis")
            + "</div>"
        )

        def zeile(label, betrag, summe=False):
            cls = ' class="sum"' if summe else ""
            return f"<tr{cls}><td>{label}</td><td>{euro(betrag)}</td></tr>"

        mat = self.fertigungsmaterial
        rows = (
            zeile("Fertigungsmaterial", mat)
            + zeile(f"+ Materialgemeinkosten ({prozent(self.mgk)})", mat * self.mgk / 100)
            + zeile("= Materialkosten", w["materialkosten"], True)
        )
        for name, loehne, fgk, masch, _k in self.fst:
            rows += zeile(f"Fertigungslöhne {name}", loehne)
            rows += zeile(f"+ Fertigungsgemeinkosten {name} ({prozent(fgk)})", loehne * fgk / 100)
            if masch:
                rows += zeile(f"+ Maschinenkosten {name}", masch)
        rows += (
            zeile("+ Sondereinzelkosten", self.sondereinzelkosten)
            + zeile("= Herstellkosten", w["herstellkosten"], True)
            + zeile(f"+ Verwaltungs-/Vertriebs-GK ({prozent(self.vwgk + self.vtgk)})",
                    w["herstellkosten"] * (self.vwgk + self.vtgk) / 100)
            + zeile("= Selbstkosten", w["selbstkosten"], True)
            + zeile(f"+ Gewinn ({prozent(self.gewinn)})", w["selbstkosten"] * self.gewinn / 100)
            + zeile("= Barverkaufspreis", w["barverkaufspreis"], True)
            + zeile(f"+ Kundenskonto ({prozent(self.skonto)})",
                    w["zielverkaufspreis"] - w["barverkaufspreis"])
            + zeile("= Zielverkaufspreis", w["zielverkaufspreis"], True)
            + zeile(f"+ Kundenrabatt ({prozent(self.rabatt)})",
                    w["angebotspreis"] - w["zielverkaufspreis"])
            + zeile("= Angebotspreis", w["angebotspreis"], True)
        )
        tabelle = (
            '<table class="nw-table"><thead><tr><th>Kalkulationsschritt</th><th>Betrag</th></tr></thead>'
            f"<tbody>{rows}</tbody></table>"
        )
        return tiles + tabelle
