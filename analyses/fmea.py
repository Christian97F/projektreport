from dataclasses import dataclass, field
from html import escape

from analyses.base import Analysis
from rendering.components import tile

_BAND_LABEL = {"gering": "gering", "mittel": "mittel", "hoch": "hoch", "sehr": "kritisch"}
_SCHWELLE = 100  # RPZ darüber gilt als kritisch / handlungsbedürftig


def _band(rpz: int) -> str:
    if rpz <= 50:
        return "gering"
    if rpz <= 100:
        return "mittel"
    if rpz <= 200:
        return "hoch"
    return "sehr"


@dataclass
class FMEAAnalyse(Analysis):
    """FMEA: Risikoprioritätszahl RPZ = Bedeutung × Auftreten × Entdeckung (je 1–10).
    fehler: Liste aus (Beschreibung, [B, A, E])."""

    fehler: list
    title: str = "FMEA"
    subtitle: str = ""

    bewertet: list = field(init=False, default_factory=list)
    max_rpz: int = field(init=False, default=0)
    kritisch: int = field(init=False, default=0)

    def compute(self) -> None:
        self.bewertet = []
        for name, werte in self.fehler:
            if len(werte) != 3:
                raise ValueError(f"Fehler '{name}': erwartet 'B; A; E' (drei Werte).")
            b, a, e = (int(w) for w in werte)
            rpz = b * a * e
            self.bewertet.append((str(name), b, a, e, rpz, _band(rpz)))
        self.bewertet.sort(key=lambda r: -r[4])
        self.max_rpz = max((r[4] for r in self.bewertet), default=0)
        self.kritisch = sum(1 for r in self.bewertet if r[4] > _SCHWELLE)

    def _badge(self) -> tuple[str, str]:
        if self.max_rpz > 200:
            return ("Kritische Fehler", "bad")
        if self.max_rpz > _SCHWELLE:
            return ("Hohe RPZ", "bad")
        return ("RPZ im Griff", "ok")

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(str(self.max_rpz), "höchste RPZ", accent=True)
            + tile(str(self.kritisch), f"kritisch (RPZ > {_SCHWELLE})")
            + tile(str(len(self.bewertet)), "Fehlerarten")
            + "</div>"
        )
        zeilen = []
        for i, (name, b, a, e, rpz, band) in enumerate(self.bewertet, 1):
            zeilen.append(
                f'<div class="rl-row"><span class="rl-nr">{i}</span>'
                f'<span class="rl-name">{escape(name)}</span>'
                f'<span class="rl-meta">B {b} · A {a} · E {e}</span>'
                f'<span class="rl-badge rm-{band}">{rpz} · {_BAND_LABEL[band]}</span></div>'
            )
        return tiles + f'<div class="risk-list">{"".join(zeilen)}</div>'
