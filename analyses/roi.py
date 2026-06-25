from dataclasses import dataclass, field

from analyses.base import Analysis
from rendering.components import euro, formel_row, jahre, nice_scale, num, prozent, tile


@dataclass
class ROIAnalyse(Analysis):
    """ROI & Amortisationsdauer (statisch).

    ROI bezieht den ⌀ jaehrlichen *Gewinn* auf die Kapitalbasis. Die
    Amortisation nutzt den *Cashflow* = Gewinn + Abschreibung.
    kapitalbasis: 'voll' = Kapitaleinsatz, 'durchschnitt' = (Kapitaleinsatz+Restwert)/2.
    """

    kapitaleinsatz: float
    gewinne: list[float]
    abschreibung: float = 0.0
    restwert: float = 0.0
    marktzins: float = 10.0
    kapitalbasis: str = "voll"
    title: str = "ROI & Amortisation"
    subtitle: str = ""

    jahre_n: int = field(init=False, default=0)
    durchschnitt: float = field(init=False, default=0.0)
    cashflow: float = field(init=False, default=0.0)
    basis: float = field(init=False, default=0.0)
    roi: float = field(init=False, default=0.0)
    amortisationsdauer: float = field(init=False, default=0.0)

    def compute(self) -> None:
        self.jahre_n = len(self.gewinne)
        self.durchschnitt = sum(self.gewinne) / self.jahre_n
        self.cashflow = self.durchschnitt + self.abschreibung
        self.basis = (
            self.kapitaleinsatz if self.kapitalbasis == "voll"
            else (self.kapitaleinsatz + self.restwert) / 2
        )
        self.roi = self.durchschnitt / self.basis * 100
        self.amortisationsdauer = self.kapitaleinsatz / self.cashflow

    @property
    def wirtschaftlich(self) -> bool:
        return self.roi > self.marktzins

    @property
    def _basis_label(self) -> str:
        return "Kapitaleinsatz" if self.kapitalbasis == "voll" else "⌀ gebundenes Kapital"

    def _badge(self) -> tuple[str, str]:
        if self.wirtschaftlich:
            return ("✓ Wirtschaftlich sinnvoll", "ok")
        return ("✕ Nicht wirtschaftlich", "bad")

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(prozent(self.roi), "Return on Investment", accent=True)
            + tile(jahre(self.amortisationsdauer), "Amortisationsdauer")
            + tile(euro(self.durchschnitt), "⌀ Gewinn / Jahr")
            + "</div>"
        )

        formeln = (
            '<div class="formel-box">'
            + formel_row(
                "ROI",
                f"⌀ Gewinn / {self._basis_label} = {euro(self.durchschnitt)} / {euro(self.basis)}",
                prozent(self.roi),
            )
            + formel_row(
                "Amortisation",
                f"Kapitaleinsatz / (⌀ Gewinn + Abschreibung) = "
                f"{euro(self.kapitaleinsatz)} / ({euro(self.durchschnitt)} + {euro(self.abschreibung)})",
                jahre(self.amortisationsdauer),
            )
            + "</div>"
        )

        return tiles + self._chart() + formeln

    def _chart(self) -> str:
        achsmax, ticks = nice_scale(max(self.roi, self.marktzins))

        def pos(wert: float) -> float:
            return wert / achsmax * 100

        grid = "".join(f'<div class="grid" style="left:{pos(t):.2f}%"></div>' for t in ticks)

        bar_cls = "roibar" if self.wirtschaftlich else "roibar bad"
        bar = (
            f'<div class="{bar_cls}" style="width:{pos(self.roi):.2f}%">'
            f"<span>{prozent(self.roi)}</span></div>"
        )
        ref = (
            f'<div class="refline" style="left:{pos(self.marktzins):.2f}%">'
            f'<span class="reflabel">Marktzins {prozent(self.marktzins)}</span></div>'
        )

        achse = "".join(
            f'<span style="{self._tick_style(pos(t))}">{num(t)} %</span>' for t in ticks
        )

        return (
            '<div class="chart"><div class="chart-title">ROI im Vergleich zum Marktzins</div>'
            f'<div class="plot">{grid}{bar}{ref}</div>'
            f'<div class="axis">{achse}</div></div>'
        )

    @staticmethod
    def _tick_style(p: float) -> str:
        if p <= 0.01:
            return "left:0;transform:translateX(0)"
        if p >= 99.99:
            return "left:100%;transform:translateX(-100%)"
        return f"left:{p:.2f}%;transform:translateX(-50%)"
