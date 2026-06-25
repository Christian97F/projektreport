import io
import os
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright


def _browser_pfad_setzen() -> None:
    """Findet den Chromium-Browser auch in der gepackten EXE: bevorzugt einen
    mitgelieferten (neben/in der EXE unter 'ms-playwright'), sonst den im
    User-Cache (%LOCALAPPDATA%\\ms-playwright)."""
    if os.environ.get("PLAYWRIGHT_BROWSERS_PATH"):
        return  # vom Nutzer/System gesetzt -> respektieren
    kandidaten = []
    if getattr(sys, "frozen", False):
        kandidaten.append(Path(getattr(sys, "_MEIPASS", "")) / "ms-playwright")
        kandidaten.append(Path(sys.executable).parent / "ms-playwright")
    kandidaten.append(Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright")
    for pfad in kandidaten:
        if pfad and pfad.exists():
            os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(pfad)
            return


class Renderer:
    """Haelt einen offenen Chromium-Browser fuer schnelle, wiederholte Renders
    (z.B. Live-Vorschau in der GUI). In-Memory, schreibt keine Dateien."""

    def __init__(self, scale: int = 2):
        self.scale = scale
        _browser_pfad_setzen()
        self._pw = sync_playwright().start()
        self._browser = self._pw.chromium.launch()

    def png_bytes(self, html: str) -> bytes:
        page = self._browser.new_page(device_scale_factor=self.scale)
        try:
            page.set_content(html, wait_until="load")
            roh = page.screenshot(omit_background=True, full_page=True)
        finally:
            page.close()
        return _auf_inhalt_zuschneiden(roh)

    def close(self) -> None:
        self._browser.close()
        self._pw.stop()

    def __enter__(self) -> "Renderer":
        return self

    def __exit__(self, *_exc) -> None:
        self.close()


def html_zu_png_bytes(html: str, scale: int = 2) -> bytes:
    """Einmal-Render fuer Skripte/CLI (oeffnet und schliesst den Browser)."""
    with Renderer(scale) as renderer:
        return renderer.png_bytes(html)


def _auf_inhalt_zuschneiden(png: bytes) -> bytes:
    bild = Image.open(io.BytesIO(png)).convert("RGBA")
    box = bild.getchannel("A").getbbox()
    if box:
        bild = bild.crop(box)
    puffer = io.BytesIO()
    bild.save(puffer, format="PNG")
    return puffer.getvalue()
