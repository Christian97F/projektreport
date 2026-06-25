from pathlib import Path

from analyses.base import Analysis
from rendering.exporter import Renderer, html_zu_png_bytes
from rendering.theme import graphic_document


class Grafik:
    """Rendert eine Analyse zu einer eigenstaendigen, randlosen Grafik.

    HTML ist nur Zwischenschritt und wird nicht auf die Platte geschrieben;
    PNG entsteht in-memory und wird erst beim `save_png` gespeichert.
    Mit `renderer` kann ein offener Browser fuer schnelle Wiederholungen
    durchgereicht werden (GUI-Vorschau).
    """

    def __init__(self, analyse: Analysis, theme: str = "light", scale: int = 2):
        self.analyse = analyse
        self.theme = theme
        self.scale = scale

    def html(self) -> str:
        return graphic_document(self.analyse.render_graphic(), self.theme)

    def png_bytes(self, renderer: Renderer | None = None) -> bytes:
        if renderer is not None:
            return renderer.png_bytes(self.html())
        return html_zu_png_bytes(self.html(), scale=self.scale)

    def save_png(self, pfad: str | Path, renderer: Renderer | None = None) -> Path:
        pfad = Path(pfad)
        pfad.write_bytes(self.png_bytes(renderer))
        return pfad
