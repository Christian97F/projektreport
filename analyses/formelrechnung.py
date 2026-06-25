import ast
import math
from dataclasses import dataclass, field
from html import escape

from analyses.base import Analysis
from rendering.components import num, tile

_FUNCS = {"sqrt": math.sqrt, "wurzel": math.sqrt, "abs": abs}
# Operator-Rangstufen für die MathML-Klammersetzung
_ADD, _MUL, _UNARY, _POW, _ATOM = 1, 2, 3, 4, 5


def _preprocess(expr: str) -> str:
    expr = expr.replace("^", "**").replace("×", "*").replace("·", "*")
    expr = expr.replace("÷", "/").replace("−", "-").replace("√", "sqrt")
    return expr.replace(",", ".")  # deutsches Dezimalkomma -> Punkt


def _eval(node, vars: dict) -> float:
    if isinstance(node, ast.Expression):
        return _eval(node.body, vars)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return float(node.value)
        raise ValueError("nur Zahlen erlaubt")
    if isinstance(node, ast.Name):
        if node.id in vars:
            return vars[node.id]
        raise ValueError(f"unbekannte Variable: {node.id}")
    if isinstance(node, ast.UnaryOp):
        v = _eval(node.operand, vars)
        return -v if isinstance(node.op, ast.USub) else +v
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in _FUNCS:
            raise ValueError("unbekannte Funktion")
        return _FUNCS[node.func.id](*[_eval(a, vars) for a in node.args])
    if isinstance(node, ast.BinOp):
        a, b = _eval(node.left, vars), _eval(node.right, vars)
        op = node.op
        if isinstance(op, ast.Add):
            return a + b
        if isinstance(op, ast.Sub):
            return a - b
        if isinstance(op, ast.Mult):
            return a * b
        if isinstance(op, ast.Div):
            return a / b
        if isinstance(op, ast.Pow):
            return a ** b
    raise ValueError("nicht erlaubter Ausdruck")


def _mlnum(v: float) -> str:
    if float(v).is_integer():
        return str(int(v))
    return f"{v:.6f}".rstrip("0").rstrip(".").replace(".", ",")


def _mrow(ml: str) -> str:
    return f"<mrow>{ml}</mrow>"


def _paren(ml: str) -> str:
    return f"<mrow><mo>(</mo>{ml}<mo>)</mo></mrow>"


def _mathml(node) -> tuple[str, int]:
    if isinstance(node, ast.Expression):
        return _mathml(node.body)
    if isinstance(node, ast.Constant):
        return f"<mn>{_mlnum(node.value)}</mn>", _ATOM
    if isinstance(node, ast.Name):
        return f"<mi>{escape(node.id)}</mi>", _ATOM
    if isinstance(node, ast.UnaryOp):
        ml, p = _mathml(node.operand)
        if p < _UNARY:
            ml = _paren(ml)
        sym = "−" if isinstance(node.op, ast.USub) else "+"
        return f"<mrow><mo>{sym}</mo>{ml}</mrow>", _UNARY
    if isinstance(node, ast.Call):
        arg, _ = _mathml(node.args[0])
        if node.func.id in ("sqrt", "wurzel"):
            return f"<msqrt>{arg}</msqrt>", _ATOM
        if node.func.id == "abs":
            return f"<mrow><mo>|</mo>{arg}<mo>|</mo></mrow>", _ATOM
        return f"<mrow><mi>{escape(node.func.id)}</mi><mo>(</mo>{arg}<mo>)</mo></mrow>", _ATOM
    if isinstance(node, ast.BinOp):
        op = node.op
        if isinstance(op, ast.Div):
            ln, _ = _mathml(node.left)
            rn, _ = _mathml(node.right)
            return f"<mfrac>{_mrow(ln)}{_mrow(rn)}</mfrac>", _ATOM
        if isinstance(op, ast.Pow):
            base, bp = _mathml(node.left)
            exp, _ = _mathml(node.right)
            if bp < _ATOM:
                base = _paren(base)
            return f"<msup>{_mrow(base)}{_mrow(exp)}</msup>", _POW
        if isinstance(op, ast.Mult):
            sym, prec, nichtkomm = "·", _MUL, False
        elif isinstance(op, ast.Add):
            sym, prec, nichtkomm = "+", _ADD, False
        else:
            sym, prec, nichtkomm = "−", _ADD, True  # Sub
        ln, lp = _mathml(node.left)
        rn, rp = _mathml(node.right)
        if lp < prec:
            ln = _paren(ln)
        if rp < prec or (rp == prec and nichtkomm):
            rn = _paren(rn)
        return f"<mrow>{ln}<mo>{sym}</mo>{rn}</mrow>", prec
    raise ValueError("nicht darstellbar")


@dataclass
class FormelAnalyse(Analysis):
    """Freie Formelrechnung mit korrekter Auswertung (Klammern, Punkt-vor-Strich,
    Exponenten ^, Wurzeln sqrt()) und schöner Darstellung als Bruch/Wurzel/Potenz.
    Je Zeile 'Name = Ausdruck'; einfache Namen sind als Variable weiterverwendbar.
    Formeln mit unbekannten Variablen werden nur dargestellt, nicht gerechnet.
    hervorheben: Namen der Ergebnisse, die oben als Kacheln erscheinen (leer = keine)."""

    zeilen: list
    hervorheben: list = field(default_factory=list)
    title: str = "Formelrechnung"
    subtitle: str = ""

    ergebnisse: list = field(init=False, default_factory=list)

    def compute(self) -> None:
        self.ergebnisse = []
        vars: dict[str, float] = {}
        for roh in self.zeilen:
            label, _, ausdruck = roh.partition("=") if "=" in roh else ("", "", roh)
            label, ausdruck = label.strip(), ausdruck.strip()
            if not ausdruck:
                continue
            try:
                baum = ast.parse(_preprocess(ausdruck), mode="eval")
                ml, _ = _mathml(baum)
            except Exception as fehler:  # noqa: BLE001  - echter Syntaxfehler
                self.ergebnisse.append((label, None, None, False, f"Syntax: {fehler}"))
                continue
            einfach = isinstance(baum.body, ast.Constant)
            try:
                wert = _eval(baum, vars)
                if label.isidentifier():
                    vars[label] = wert
            except Exception:  # noqa: BLE001  - unbekannte Variable -> rein symbolisch
                wert = None
            self.ergebnisse.append((label, ml, wert, einfach, None))

    def _body(self) -> str:
        tiles = ""
        kacheln = []
        for name in [n.strip() for n in self.hervorheben][:4]:
            treffer = next((e for e in self.ergebnisse if e[0] == name and e[2] is not None), None)
            if treffer:
                kacheln.append(tile(num(treffer[2]), name, accent=True))
        if kacheln:
            tiles = f'<div class="tiles">{"".join(kacheln)}</div>'

        zeilen = []
        for label, ml, wert, einfach, fehler in self.ergebnisse:
            if fehler:
                kopf = f"{escape(label)} = " if label else ""
                zeilen.append(f'<div class="formel-zeile fehler">{kopf}⚠ {escape(fehler)}</div>')
                continue
            lab = f"<mtext>{escape(label)}</mtext><mo>=</mo>" if label else ""
            zeige_wert = wert is not None and not einfach
            ende = f'<mo>=</mo><mn class="res">{escape(num(wert))}</mn>' if zeige_wert else ""
            zeilen.append(
                f'<div class="formel-zeile"><math display="block"><mrow>{lab}{ml}{ende}'
                f"</mrow></math></div>"
            )
        return tiles + f'<div class="formel-liste">{"".join(zeilen)}</div>'
