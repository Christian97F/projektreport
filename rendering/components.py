from html import escape


def num(value: float) -> str:
    """Tausenderpunkt, Dezimalkomma, nur so viele Nachkommastellen wie noetig."""
    if value == int(value):
        return f"{int(value):,}".replace(",", ".")
    return f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def euro(value: float) -> str:
    return f"{num(value)} €"


def prozent(value: float, stellen: int = 1) -> str:
    return f"{value:,.{stellen}f}".replace(",", "X").replace(".", ",").replace("X", ".") + " %"


def jahre(value: float, stellen: int = 2) -> str:
    return f"{value:,.{stellen}f}".replace(".", ",") + " Jahre"


def dez(value: float, stellen: int = 2) -> str:
    return f"{value:,.{stellen}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def tick_style(p: float) -> str:
    """Inline-Style fuer eine Achsenbeschriftung an Position p (0-100 %),
    Randmarken buendig statt ueber den Rand hinaus."""
    if p <= 0.01:
        return "left:0;transform:translateX(0)"
    if p >= 99.99:
        return "left:100%;transform:translateX(-100%)"
    return f"left:{p:.2f}%;transform:translateX(-50%)"


def tile(wert: str, label: str, accent: bool = False) -> str:
    cls = "tile accent" if accent else "tile"
    return (
        f'<div class="{cls}"><div class="v">{escape(wert)}</div>'
        f'<div class="l">{escape(label)}</div></div>'
    )


def nice_scale(maxwert: float, ziel_intervalle: int = 4) -> tuple[float, list[float]]:
    """Liefert (Achsenmaximum, Tick-Liste) mit runden Schritten (1/2/5·10ⁿ)
    und etwas Headroom. Funktioniert fuer Prozente wie fuer grosse Zahlen."""
    import math

    if maxwert <= 0:
        return 1.0, [0.0, 1.0]
    grob = maxwert / ziel_intervalle
    exp = math.floor(math.log10(grob))
    basis = grob / 10 ** exp
    faktor = next(m for m in (1, 2, 5, 10) if basis <= m)
    schritt = faktor * 10 ** exp
    achsmax = math.ceil(maxwert / schritt) * schritt
    if achsmax <= maxwert * 1.05:
        achsmax += schritt
    ticks = []
    t = 0.0
    while t <= achsmax + schritt * 1e-9:
        ticks.append(round(t, 6))
        t += schritt
    return achsmax, ticks


def formel_row(label: str, term: str, ergebnis: str) -> str:
    return (
        f'<div class="formel-row"><b>{escape(label)}</b> = {escape(term)} = '
        f'<span class="r">{escape(ergebnis)}</span></div>'
    )


def formel_block(label: str, zeilen: list[str], ergebnis: str) -> str:
    """Mehrzeilige Rechnung: jede `=`-Stufe eine Zeile, Folgezeilen (z.B. der
    Nenner) eingerueckt. Verhindert haessliche Umbrueche bei langen Formeln."""
    teile = [f'<span class="fb-label">{escape(label)}</span>']
    for z in zeilen:
        cls = "fb-zeile" if z.startswith("=") else "fb-zeile fb-cont"
        teile.append(f'<div class="{cls}">{escape(z)}</div>')
    teile.append(f'<div class="fb-zeile">= <span class="r">{escape(ergebnis)}</span></div>')
    return f'<div class="formel-row formel-block">{"".join(teile)}</div>'
