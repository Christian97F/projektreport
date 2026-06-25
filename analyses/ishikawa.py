import math
from dataclasses import dataclass, field
from html import escape

from analyses.base import Analysis

_W, _H = 720, 380
_X0, _X1, _CY = 40, 580, 190


@dataclass
class IshikawaAnalyse(Analysis):
    """Ishikawa-/Ursache-Wirkungs-Diagramm (Fischgräte).
    problem: Wirkung (Kopf). ursachen: (Kategorie, "Ursache1, Ursache2, …").
    Ursachen werden als Unter-Gräten an die Haupt-Gräte gezeichnet."""

    problem: str
    ursachen: list
    title: str = "Ishikawa-Diagramm"
    subtitle: str = ""

    kategorien: list = field(init=False, default_factory=list)

    def compute(self) -> None:
        self.kategorien = [
            (str(kat), [u.strip() for u in str(txt).split(",") if u.strip()][:3])
            for kat, txt in self.ursachen
        ]

    def _bone(self, ax: float, oben: bool, kat: str, ursachen: list) -> str:
        tip_x, tip_y = ax - 56, _CY + (-132 if oben else 132)
        teile = [f'<line class="fb-bone" x1="{tip_x:.0f}" y1="{tip_y:.0f}" x2="{ax:.0f}" y2="{_CY}"/>']
        teile.append(
            f'<text class="fb-cat" x="{tip_x:.0f}" y="{tip_y + (-9 if oben else 18):.0f}" '
            f'text-anchor="middle">{escape(kat)}</text>'
        )
        for k, u in enumerate(ursachen):
            f = 0.40 + 0.20 * k
            px = ax + (tip_x - ax) * f
            py = _CY + (tip_y - _CY) * f
            teile.append(f'<line class="fb-sub" x1="{px:.0f}" y1="{py:.0f}" x2="{px - 26:.0f}" y2="{py:.0f}"/>')
            teile.append(f'<text x="{px - 30:.0f}" y="{py + 3:.0f}" text-anchor="end">{escape(u)}</text>')
        return "".join(teile)

    def _body(self) -> str:
        oben = self.kategorien[0::2]
        unten = self.kategorien[1::2]

        teile = [
            f'<line class="fb-spine" x1="{_X0}" y1="{_CY}" x2="{_X1}" y2="{_CY}"/>',
            f'<polygon class="fb-head" points="{_X1},{_CY - 8} {_X1 + 12},{_CY} {_X1},{_CY + 8}"/>',
            f'<rect class="fb-head" x="{_X1 + 8}" y="{_CY - 26}" width="120" height="52" rx="9"/>',
        ]
        worte = self.problem.split()
        mitte = math.ceil(len(worte) / 2)
        z1, z2 = " ".join(worte[:mitte]), " ".join(worte[mitte:])
        teile.append(
            f'<text class="fb-head-text" x="{_X1 + 68}" y="{_CY - 3}" text-anchor="middle">{escape(z1)}</text>'
            f'<text class="fb-head-text" x="{_X1 + 68}" y="{_CY + 13}" text-anchor="middle">{escape(z2)}</text>'
        )

        for j, (kat, urs) in enumerate(oben):
            ax = _X0 + (_X1 - _X0) * (j + 1) / (len(oben) + 1)
            teile.append(self._bone(ax, True, kat, urs))
        for j, (kat, urs) in enumerate(unten):
            ax = _X0 + (_X1 - _X0) * (j + 1) / (len(unten) + 1)
            teile.append(self._bone(ax, False, kat, urs))

        svg = (
            f'<svg class="fishbone" viewBox="0 0 {_W} {_H}" preserveAspectRatio="xMidYMid meet">'
            + "".join(teile) + "</svg>"
        )
        return f'<div class="chart"><div class="chart-title">Ursache-Wirkungs-Diagramm</div>{svg}</div>'
