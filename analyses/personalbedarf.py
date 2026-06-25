import math
from dataclasses import dataclass, field

from analyses.base import Analysis
from rendering.components import dez, formel_block, num, prozent, tile


@dataclass
class BruttoPersonalbedarfAnalyse(Analysis):
    """Bruttopersonalbedarf = Einheiten · Zeit je Einheit / Arbeitszeit · (1 + Ausfallzuschlag)."""

    einheiten: float
    zeit_je_einheit: float
    arbeitszeit: float
    ausfallzuschlag: float = 0.0
    title: str = "Bruttopersonalbedarf"
    subtitle: str = ""

    brutto: float = field(init=False, default=0.0)
    mitarbeitende: int = field(init=False, default=0)

    def compute(self) -> None:
        arbeitsstunden = self.einheiten * self.zeit_je_einheit
        self.brutto = arbeitsstunden / self.arbeitszeit * (1 + self.ausfallzuschlag / 100)
        self.mitarbeitende = math.ceil(self.brutto)

    def _badge(self) -> tuple[str, str]:
        return (f"{self.mitarbeitende} Mitarbeitende", "ok")

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(str(self.mitarbeitende), "Mitarbeitende (gerundet)", accent=True)
            + tile(dez(self.brutto), "rechnerischer Bedarf")
            + tile(f"{num(self.einheiten)}", "Einheiten")
            + "</div>"
        )
        formel = formel_block(
            "Bruttobedarf",
            [
                "= Einheiten · Zeit je Einheit / Arbeitszeit · (1 + Ausfallzuschlag)",
                f"= {num(self.einheiten)} · {dez(self.zeit_je_einheit)} h / {num(self.arbeitszeit)} h"
                f" · (1 + {prozent(self.ausfallzuschlag)})",
            ],
            f"{dez(self.brutto)}  ⇒  {self.mitarbeitende} MA",
        )
        return tiles + f'<div class="formel-box">{formel}</div>'


@dataclass
class NettoPersonalbedarfAnalyse(Analysis):
    """Nettopersonalbedarf = Bruttobedarf − Bestand − Zugänge + Abgänge."""

    bruttobedarf: float
    bestand: float
    zugaenge: float = 0.0
    abgaenge: float = 0.0
    title: str = "Nettopersonalbedarf"
    subtitle: str = ""

    netto: float = field(init=False, default=0.0)

    def compute(self) -> None:
        self.netto = self.bruttobedarf - self.bestand - self.zugaenge + self.abgaenge

    def _badge(self) -> tuple[str, str]:
        if self.netto > 0:
            return (f"Einstellungsbedarf: {num(math.ceil(self.netto))}", "bad")
        if self.netto < 0:
            return (f"Überdeckung: {num(abs(round(self.netto)))}", "ok")
        return ("Bedarf gedeckt", "ok")

    def _body(self) -> str:
        tiles = (
            '<div class="tiles">'
            + tile(dez(self.netto, 1), "Nettobedarf (MA)", accent=True)
            + tile(dez(self.bruttobedarf, 1), "Bruttobedarf")
            + tile(dez(self.bestand, 1), "aktueller Bestand")
            + "</div>"
        )
        formel = formel_block(
            "Nettobedarf",
            [
                "= Bruttobedarf − Bestand − Zugänge + Abgänge",
                f"= {dez(self.bruttobedarf, 1)} − {dez(self.bestand, 1)}"
                f" − {dez(self.zugaenge, 1)} + {dez(self.abgaenge, 1)}",
            ],
            dez(self.netto, 1) + " MA",
        )
        return tiles + f'<div class="formel-box">{formel}</div>'
