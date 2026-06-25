from dataclasses import dataclass
from html import escape

from analyses.base import Analysis


@dataclass
class AchtDAnalyse(Analysis):
    """8D-Report: strukturierte Problemlösung in acht Disziplinen.
    schritte: Liste aus (Titel, Inhalt)."""

    schritte: list
    title: str = "8D-Report"
    subtitle: str = ""

    def compute(self) -> None:  # nichts zu rechnen
        pass

    def _badge(self) -> tuple[str, str]:
        return (f"{len(self.schritte)} Disziplinen", "ok")

    def _body(self) -> str:
        zeilen = "".join(
            f"<tr><td>D{i}</td><td>{escape(titel)}</td><td>{escape(inhalt)}</td></tr>"
            for i, (titel, inhalt) in enumerate(self.schritte, 1)
        )
        return (
            '<table class="nw-table d8-table"><thead><tr><th>#</th><th>Disziplin</th>'
            f"<th>Inhalt / Ergebnis</th></tr></thead><tbody>{zeilen}</tbody></table>"
        )
