from dataclasses import dataclass, field
from typing import Type

from analyses.base import Analysis


@dataclass(frozen=True)
class Feld:
    """Beschreibt ein Eingabefeld einer Analyse fuer das GUI-Formular."""

    name: str            # == Konstruktor-Argument der Analyse-Klasse
    label: str
    kind: str            # 'money'|'percent'|'zahl'|'int'|'liste'|'text'|'risiken'|'auswahl'
    default: str = ""
    hinweis: str = ""
    optionen: tuple[tuple[str, str], ...] = ()  # nur 'auswahl': (wert, anzeige)


@dataclass(frozen=True)
class AnalyseSpec:
    key: str
    label: str
    cls: Type[Analysis] | None
    felder: tuple[Feld, ...] = ()
    bereit: bool = True

    def baue(self, werte: dict[str, str]) -> Analysis:
        if not self.bereit or self.cls is None:
            raise RuntimeError(f"Analyse '{self.label}' ist noch nicht verfuegbar.")
        kwargs = {f.name: parse_feld(f, werte.get(f.name, f.default)) for f in self.felder}
        return self.cls(**kwargs)


_REGISTRY: dict[str, AnalyseSpec] = {}


def register(spec: AnalyseSpec) -> None:
    _REGISTRY[spec.key] = spec


def alle() -> list[AnalyseSpec]:
    return list(_REGISTRY.values())


def hole(key: str) -> AnalyseSpec:
    return _REGISTRY[key]


def parse_feld(feld: Feld, text: str):
    text = text.strip()
    if feld.kind in ("text", "auswahl"):
        return text
    if feld.kind == "liste":
        roh = text.replace(";", ",").replace(" ", ",")
        return [_zahl(t) for t in roh.split(",") if t.strip()]
    if feld.kind == "textliste":
        return [t.strip() for t in text.split(",") if t.strip()]
    if feld.kind == "zeilen":
        return [z.strip() for z in text.splitlines() if z.strip()]
    if feld.kind == "matrix":
        zeilen = []
        for zeile in text.splitlines():
            zeile = zeile.strip()
            if not zeile:
                continue
            teile = [t.strip() for t in zeile.split(";")]
            zeilen.append((teile[0], [_zahl(t) for t in teile[1:] if t.strip()]))
        return zeilen
    if feld.kind == "textmatrix":
        eintraege = []
        for zeile in text.splitlines():
            zeile = zeile.strip()
            if not zeile:
                continue
            if ";" in zeile:
                label, rest = zeile.split(";", 1)
                eintraege.append((label.strip(), rest.strip()))
            else:
                eintraege.append((zeile, ""))
        return eintraege
    if feld.kind == "risiken":
        risiken = []
        for zeile in text.splitlines():
            zeile = zeile.strip()
            if not zeile:
                continue
            teile = [t.strip() for t in zeile.replace("\t", ";").split(";")]
            if len(teile) < 3:
                raise ValueError(f"Risiko-Zeile braucht 'Name; W; S': {zeile!r}")
            risiken.append((teile[0], int(_zahl(teile[1])), int(_zahl(teile[2]))))
        return risiken
    if feld.kind == "int":
        return int(_zahl(text))
    return _zahl(text)  # money | percent | zahl


def _zahl(text: str) -> float:
    bereinigt = text.replace("€", "").replace("%", "").replace(".", "").replace(",", ".").strip()
    return float(bereinigt)
