from dataclasses import dataclass, field
from html import escape

from analyses.base import Analysis
from rendering.components import nice_scale, num, tick_style, tile


def _komma(wert: float, stellen: int = 2) -> str:
    return f"{wert:,.{stellen}f}".replace(",", "X").replace(".", ",").replace("X", ".")


@dataclass
class NutzwertAnalyse(Analysis):
    """Gewichtete Entscheidungsmatrix (Nutzwertanalyse).

    alternativen: Namen der Alternativen.
    kriterien: Liste aus (Kriterium, [Gewicht, Bewertung je Alternative]).
    Nutzwert = Σ (Gewichtsanteil × Bewertung); hoechster Nutzwert gewinnt.
    """

    alternativen: list
    kriterien: list
    title: str = "Nutzwertanalyse"
    subtitle: str = ""

    krit_namen: list = field(init=False, default_factory=list)
    gewichte: list = field(init=False, default_factory=list)
    matrix: list = field(init=False, default_factory=list)
    anteile: list = field(init=False, default_factory=list)
    nutzwerte: list = field(init=False, default_factory=list)
    sieger: int = field(init=False, default=0)

    def compute(self) -> None:
        n = len(self.alternativen)
        self.krit_namen, self.gewichte, self.matrix = [], [], []
        for name, zahlen in self.kriterien:
            if len(zahlen) != 1 + n:
                raise ValueError(
                    f"Kriterium '{name}': erwartet Gewicht + {n} Bewertungen, "
                    f"bekommen {len(zahlen)} Werte."
                )
            self.krit_namen.append(name)
            self.gewichte.append(zahlen[0])
            self.matrix.append(zahlen[1:])

        summe = sum(self.gewichte) or 1.0
        self.anteile = [g / summe for g in self.gewichte]
        self.nutzwerte = [
            sum(self.anteile[i] * self.matrix[i][j] for i in range(len(self.krit_namen)))
            for j in range(n)
        ]
        self.sieger = max(range(n), key=lambda j: self.nutzwerte[j])

    def _badge(self) -> tuple[str, str]:
        return (f"Empfehlung: {self.alternativen[self.sieger]}", "ok")

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(_komma(self.nutzwerte[self.sieger]), "Höchster Nutzwert", accent=True)
            + tile(str(len(self.alternativen)), "Alternativen")
            + tile(str(len(self.krit_namen)), "Kriterien")
            + "</div>"
        )
        return tiles + self._chart() + self._tabelle()

    def _chart(self) -> str:
        achsmax, ticks = nice_scale(max(self.nutzwerte))
        reihenfolge = sorted(range(len(self.alternativen)), key=lambda j: -self.nutzwerte[j])

        rows = []
        for j in reihenfolge:
            breite = self.nutzwerte[j] / achsmax * 100
            cls = "nw-fill top" if j == self.sieger else "nw-fill"
            rows.append(
                f'<div class="nw-row"><div class="nw-name">{escape(self.alternativen[j])}</div>'
                f'<div class="nw-track"><div class="{cls}" style="width:{breite:.1f}%">'
                f"<span>{_komma(self.nutzwerte[j])}</span></div></div></div>"
            )

        achse = "".join(
            f'<span style="{tick_style(t / achsmax * 100)}">{num(t)}</span>' for t in ticks
        )
        return (
            '<div class="chart"><div class="chart-title">Nutzwert je Alternative</div>'
            f'<div class="nw-plot">{"".join(rows)}'
            f'<div class="nw-axis"><div></div><div class="ticks">{achse}</div></div></div></div>'
        )

    def _tabelle(self) -> str:
        def win(j: int) -> str:
            return " class=\"win\"" if j == self.sieger else ""

        kopf = "".join(
            f"<th{win(j)}>{escape(a)}</th>" for j, a in enumerate(self.alternativen)
        )
        zeilen = []
        for i, name in enumerate(self.krit_namen):
            zellen = "".join(
                f"<td{win(j)}>{num(self.matrix[i][j])}</td>"
                for j in range(len(self.alternativen))
            )
            zeilen.append(
                f"<tr><td>{escape(name)}</td>"
                f"<td>{num(round(self.anteile[i] * 100))} %</td>{zellen}</tr>"
            )
        fuss = "".join(
            f"<td{win(j)}>{_komma(self.nutzwerte[j])}</td>"
            for j in range(len(self.alternativen))
        )
        return (
            '<table class="nw-table"><thead><tr><th>Kriterium</th><th>Gewicht</th>'
            f"{kopf}</tr></thead><tbody>{''.join(zeilen)}</tbody>"
            f'<tfoot><tr><td>Nutzwert</td><td></td>{fuss}</tr></tfoot></table>'
        )
