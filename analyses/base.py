from abc import ABC, abstractmethod
from html import escape


class Analysis(ABC):
    """Basis fuer jede Projektwochen-Analyse.

    Template Method: `render_graphic()` ist fest (berechnen -> in Grafik-Karte
    verpacken). Pro Analyse werden nur `compute()` und `_body()` implementiert;
    `_badge()` ist optional ueberschreibbar.
    """

    title: str
    subtitle: str = ""

    @abstractmethod
    def compute(self) -> None:
        """Berechnet alle Kennzahlen und legt sie auf der Instanz ab."""

    @abstractmethod
    def _body(self) -> str:
        """Liefert den inneren HTML-Inhalt der Grafik (ohne Karten-Rahmen)."""

    def _badge(self) -> tuple[str, str] | None:
        """Optional: (Text, 'ok'|'bad') fuer ein Status-Label im Kopf."""
        return None

    def render_graphic(self) -> str:
        self.compute()
        badge = self._badge()
        badge_html = (
            f'<span class="badge {badge[1]}">{escape(badge[0])}</span>' if badge else ""
        )
        sub = f'<div class="g-sub">{escape(self.subtitle)}</div>' if self.subtitle else ""
        return f"""<div class="graphic">
  <div class="g-head">
    <div><div class="g-title">{escape(self.title)}</div>{sub}</div>
    {badge_html}
  </div>
  {self._body()}
</div>"""
