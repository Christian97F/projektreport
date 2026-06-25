from collections import defaultdict
from dataclasses import dataclass, field
from html import escape

from analyses.base import Analysis
from rendering.components import tile

GROESSE = 5
_BAND_LABEL = {"gering": "gering", "mittel": "mittel", "hoch": "hoch", "sehr": "sehr hoch"}


def _band(wert: int) -> str:
    if wert <= 4:
        return "gering"
    if wert <= 9:
        return "mittel"
    if wert <= 15:
        return "hoch"
    return "sehr"


def _klemme(v: int) -> int:
    return max(1, min(GROESSE, int(v)))


@dataclass
class RisikomatrixAnalyse(Analysis):
    """Risikomatrix 5×5: Risikowert = Eintrittswahrscheinlichkeit × Schadensausmaß.

    risiken: Liste aus (Beschreibung, Wahrscheinlichkeit 1-5, Schaden 1-5).
    """

    risiken: list
    title: str = "Risikomatrix"
    subtitle: str = ""

    bewertet: list = field(init=False, default_factory=list)
    max_wert: int = field(init=False, default=0)
    anzahl_hoch: int = field(init=False, default=0)

    def compute(self) -> None:
        self.bewertet = []
        for name, w, s in self.risiken:
            w, s = _klemme(w), _klemme(s)
            wert = w * s
            self.bewertet.append((str(name), w, s, wert, _band(wert)))
        self.max_wert = max((b[3] for b in self.bewertet), default=0)
        self.anzahl_hoch = sum(1 for b in self.bewertet if b[3] > 9)

    def _badge(self) -> tuple[str, str]:
        if self.max_wert > 15:
            return ("Kritische Risiken", "bad")
        if self.max_wert > 9:
            return ("Hohe Risiken", "bad")
        return ("Risiken überschaubar", "ok")

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(str(len(self.bewertet)), "Risiken erfasst")
            + tile(str(self.anzahl_hoch), "hoch / sehr hoch")
            + tile(str(self.max_wert), "höchster Risikowert", accent=True)
            + "</div>"
        )
        return tiles + self._matrix() + self._liste()

    def _matrix(self) -> str:
        zellen: dict[tuple[int, int], list[int]] = defaultdict(list)
        for i, (_n, w, s, _wert, _b) in enumerate(self.bewertet, 1):
            zellen[(w, s)].append(i)

        felder = []
        for s in range(GROESSE, 0, -1):
            felder.append(f'<div class="rm-axis-y">{s}</div>')
            for w in range(1, GROESSE + 1):
                marker = "".join(f'<span class="rm-mark">{i}</span>' for i in zellen.get((w, s), []))
                felder.append(f'<div class="rm-cell rm-{_band(w * s)}">{marker}</div>')
        felder.append('<div class="rm-corner"></div>')
        for w in range(1, GROESSE + 1):
            felder.append(f'<div class="rm-axis-x">{w}</div>')

        legende = "".join(
            f'<span><i class="rm-{key}"></i>{label} ({rng})</span>'
            for key, label, rng in (
                ("gering", "gering", "1–4"),
                ("mittel", "mittel", "5–9"),
                ("hoch", "hoch", "10–15"),
                ("sehr", "sehr hoch", "16–25"),
            )
        )
        return (
            '<div class="chart"><div class="chart-title">Eintrittswahrscheinlichkeit × Schadensausmaß</div>'
            '<div class="riskmatrix">'
            '<div class="rm-ytitle">Schadensausmaß →</div>'
            f'<div class="rm-grid">{"".join(felder)}</div>'
            '<div class="rm-xtitle">Eintrittswahrscheinlichkeit →</div>'
            "</div>"
            f'<div class="rm-legend">{legende}</div></div>'
        )

    def _liste(self) -> str:
        zeilen = []
        for i, (name, w, s, wert, band) in enumerate(self.bewertet, 1):
            zeilen.append(
                f'<div class="rl-row"><span class="rl-nr">{i}</span>'
                f'<span class="rl-name">{escape(name)}</span>'
                f'<span class="rl-meta">W {w} · S {s}</span>'
                f'<span class="rl-badge rm-{band}">{wert} · {_BAND_LABEL[band]}</span></div>'
            )
        return f'<div class="risk-list">{"".join(zeilen)}</div>'
