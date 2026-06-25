import math
from dataclasses import dataclass, field

from analyses.base import Analysis
from rendering.components import euro, formel_block, formel_row, nice_scale, num, tile

_NAME = {"eigen": "Eigenfertigung", "fremd": "Fremdbezug"}


@dataclass
class MakeOrBuyAnalyse(Analysis):
    """Make-or-Buy ueber die kritische Menge (Kostenvergleich, Modul 8).

    Kritische Menge = (Kf_eigen − Kf_fremd) / (kv_fremd − kv_eigen).
    Unterhalb ist die fixkostenaermere, oberhalb die variabel guenstigere
    Variante im Vorteil.
    """

    kf_eigen: float
    kv_eigen: float
    kf_fremd: float
    kv_fremd: float
    planmenge: float
    ampel: str = "immer_gruen"
    title: str = "Make-or-Buy"
    subtitle: str = ""

    nenner: float = field(init=False, default=0.0)
    kritische_menge: float | None = field(init=False, default=None)
    k_eigen: float = field(init=False, default=0.0)
    k_fremd: float = field(init=False, default=0.0)
    guenstiger: str = field(init=False, default="")
    ersparnis: float = field(init=False, default=0.0)

    def compute(self) -> None:
        self.nenner = self.kv_fremd - self.kv_eigen
        if self.nenner != 0:
            menge = (self.kf_eigen - self.kf_fremd) / self.nenner
            self.kritische_menge = menge if menge > 0 else None
        else:
            self.kritische_menge = None
        self.k_eigen = self.kf_eigen + self.kv_eigen * self.planmenge
        self.k_fremd = self.kf_fremd + self.kv_fremd * self.planmenge
        self.guenstiger = "eigen" if self.k_eigen < self.k_fremd else "fremd"
        self.ersparnis = abs(self.k_eigen - self.k_fremd)

    def _badge(self) -> tuple[str, str]:
        text = f"{_NAME[self.guenstiger]} günstiger · −{euro(self.ersparnis)}"
        return (text, self._ampel())

    def _ampel(self) -> str:
        if self.ampel == "immer_rot":
            return "bad"
        if self.ampel == "eigen_gruen":
            return "ok" if self.guenstiger == "eigen" else "bad"
        if self.ampel == "fremd_gruen":
            return "ok" if self.guenstiger == "fremd" else "bad"
        return "ok"  # immer_gruen

    def _body(self) -> str:
        krit = (f"≈ {num(math.ceil(self.kritische_menge))} Stück"
                if self.kritische_menge else "—")
        tiles = (
            '<div class="tiles">'
            + tile(krit, "Kritische Menge", accent=True)
            + tile(euro(self.k_eigen), f"Eigenfertigung bei {num(self.planmenge)} Stk")
            + tile(euro(self.k_fremd), f"Fremdbezug bei {num(self.planmenge)} Stk")
            + "</div>"
        )

        formeln = '<div class="formel-box">'
        if self.kritische_menge:
            formeln += formel_block(
                "Kritische Menge",
                [
                    "= (Fixkosten Eigenfertigung − Fixkosten Fremdbezug)",
                    "÷ (variable Stückkosten Fremdbezug − variable Stückkosten Eigenfertigung)",
                    f"= ({euro(self.kf_eigen)} − {euro(self.kf_fremd)})"
                    f" ÷ ({euro(self.kv_fremd)} − {euro(self.kv_eigen)})",
                ],
                f"{num(round(self.kritische_menge, 1))} Stück",
            )
        formeln += formel_row(
            f"Kosten {_NAME['eigen']}",
            f"{euro(self.kf_eigen)} + {euro(self.kv_eigen)}/Stk · {num(self.planmenge)} Stk",
            euro(self.k_eigen),
        )
        formeln += formel_row(
            f"Kosten {_NAME['fremd']}",
            f"{euro(self.kf_fremd)} + {euro(self.kv_fremd)}/Stk · {num(self.planmenge)} Stk",
            euro(self.k_fremd),
        )
        formeln += "</div>"

        return tiles + self._chart() + formeln

    def _chart(self) -> str:
        referenz = max(self.planmenge, self.kritische_menge or 0)
        xmax, xticks = nice_scale(referenz)
        ende_eigen = self.kf_eigen + self.kv_eigen * xmax
        ende_fremd = self.kf_fremd + self.kv_fremd * xmax
        ymax, yticks = nice_scale(max(ende_eigen, ende_fremd))

        w, h, ml, mr, mt, mb = 660, 300, 64, 20, 22, 46
        px0, px1, py0, py1 = ml, w - mr, mt, h - mb

        def fx(menge: float) -> float:
            return px0 + menge / xmax * (px1 - px0)

        def fy(kosten: float) -> float:
            return py1 - kosten / ymax * (py1 - py0)

        grid, achse_x, achse_y = [], [], []
        for t in xticks:
            x = fx(t)
            grid.append(f'<line class="grid-line" x1="{x:.1f}" y1="{py0}" x2="{x:.1f}" y2="{py1}"/>')
            achse_x.append(f'<text x="{x:.1f}" y="{py1 + 16}" text-anchor="middle">{num(t)}</text>')
        for t in yticks:
            y = fy(t)
            grid.append(f'<line class="grid-line" x1="{px0}" y1="{y:.1f}" x2="{px1}" y2="{y:.1f}"/>')
            achse_y.append(f'<text x="{px0 - 8}" y="{y + 4:.1f}" text-anchor="end">{num(t)}</text>')

        linien = (
            f'<polyline class="line-eigen" points="{fx(0):.1f},{fy(self.kf_eigen):.1f} '
            f'{fx(xmax):.1f},{fy(ende_eigen):.1f}"/>'
            f'<polyline class="line-fremd" points="{fx(0):.1f},{fy(self.kf_fremd):.1f} '
            f'{fx(xmax):.1f},{fy(ende_fremd):.1f}"/>'
        )

        marker = ""
        if self.kritische_menge and 0 < self.kritische_menge <= xmax:
            xk = self.kritische_menge
            yk = self.kf_eigen + self.kv_eigen * xk
            cx, cy = fx(xk), fy(yk)
            marker = (
                f'<line class="krit-line" x1="{cx:.1f}" y1="{py1}" x2="{cx:.1f}" y2="{cy:.1f}"/>'
                f'<circle class="krit-dot" cx="{cx:.1f}" cy="{cy:.1f}" r="4"/>'
                f'<text class="krit-label" x="{cx + 8:.1f}" y="{cy - 8:.1f}">'
                f'≈ {num(math.ceil(xk))} Stück</text>'
            )

        achsen = (
            f'<line class="axis-line" x1="{px0}" y1="{py1}" x2="{px1}" y2="{py1}"/>'
            f'<line class="axis-line" x1="{px0}" y1="{py0}" x2="{px0}" y2="{py1}"/>'
            f'<text x="{px1}" y="{py1 + 32}" text-anchor="end">Menge [Stück]</text>'
            f'<text x="{px0}" y="{py0 - 6}" text-anchor="start">Kosten [€]</text>'
        )

        svg = (
            f'<svg class="costchart" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid meet">'
            + "".join(grid) + achsen + linien + marker
            + "".join(achse_x) + "".join(achse_y) + "</svg>"
        )
        legende = (
            '<div class="legend">'
            '<span><i style="background:var(--accent)"></i>Eigenfertigung</span>'
            '<span><i style="background:var(--orange)"></i>Fremdbezug</span></div>'
        )
        return (
            '<div class="chart"><div class="chart-title" style="margin-bottom:8px">'
            "Kostenverlauf: Eigenfertigung vs. Fremdbezug</div>"
            f"{legende}{svg}</div>"
        )
