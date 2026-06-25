"""Zentraler Katalog aller Analysen. Neue Analyse = hier einen AnalyseSpec
registrieren (Klasse + Formularfelder). Geplante Analysen stehen mit
`bereit=False` schon drin und erscheinen in der GUI ausgegraut."""

from analyses.abc_analyse import ABCAnalyse
from analyses.abschreibung import AbschreibungAnalyse
from analyses.acht_d import AchtDAnalyse
from analyses.annuitaet import AnnuitaetAnalyse
from analyses.bestellmenge import BestellmengeAnalyse
from analyses.break_even import BreakEvenAnalyse
from analyses.deckungsbeitrag import DeckungsbeitragAnalyse
from analyses.fmea import FMEAAnalyse
from analyses.formelrechnung import FormelAnalyse
from analyses.gewinnvergleich import GewinnvergleichAnalyse
from analyses.ishikawa import IshikawaAnalyse
from analyses.kapitalbedarf import KapitalbedarfAnalyse
from analyses.liquiditaet import LiquiditaetAnalyse
from analyses.make_or_buy import MakeOrBuyAnalyse
from analyses.maschinenstundensatz import MaschinenstundensatzAnalyse
from analyses.nutzwert import NutzwertAnalyse
from analyses.personalbedarf import BruttoPersonalbedarfAnalyse, NettoPersonalbedarfAnalyse
from analyses.rechenblatt import RechenblattAnalyse
from analyses.registry import AnalyseSpec, Feld, register
from analyses.rentabilitaet import RentabilitaetAnalyse
from analyses.risiko import RisikomatrixAnalyse
from analyses.roi import ROIAnalyse
from analyses.skonto_kredit import SkontoKreditAnalyse
from analyses.zuschlagskalkulation import ZuschlagskalkulationAnalyse

register(AnalyseSpec(
    key="roi",
    label="ROI & Amortisation",
    cls=ROIAnalyse,
    felder=(
        Feld("kapitaleinsatz", "Kapitaleinsatz", "money", "12000", "Investitionssumme in €"),
        Feld("gewinne", "Gewinn / Jahr", "liste", "1200, 1500, 1800, 2050, 2300",
             "jährlicher Gewinn je Nutzungsjahr (für ROI), kommagetrennt"),
        Feld("abschreibung", "Abschreibung / Jahr", "money", "2000",
             "für Amortisation: Cashflow = Gewinn + Abschreibung"),
        Feld("restwert", "Restwert", "money", "2000", "nur für ⌀ gebundenes Kapital"),
        Feld("marktzins", "Marktzins", "percent", "10", "Vergleichszins in %"),
        Feld("kapitalbasis", "ROI-Kapitalbasis", "auswahl", "voll",
             "worauf der ROI bezogen wird", optionen=(
                 ("voll", "Kapitaleinsatz (Formelsammlung)"),
                 ("durchschnitt", "⌀ gebundenes Kapital (AK+RW)/2"),
             )),
        Feld("subtitle", "Untertitel", "text", "Anschaffung 3D-Drucker", "optional"),
    ),
))

register(AnalyseSpec(
    key="make_or_buy",
    label="Make-or-Buy (kritische Menge)",
    cls=MakeOrBuyAnalyse,
    felder=(
        Feld("kf_eigen", "Fixkosten Eigenfertigung", "money", "6450", "in €"),
        Feld("kv_eigen", "variable Stückkosten Eigenfertigung", "money", "53", "€/Stück"),
        Feld("kf_fremd", "Fixkosten Fremdbezug", "money", "0", "in € (oft 0)"),
        Feld("kv_fremd", "variable Stückkosten Fremdbezug", "money", "67", "€/Stück"),
        Feld("planmenge", "Planmenge", "zahl", "400", "benötigte Stückzahl"),
        Feld("ampel", "Ergebnis-Farbe (Blase)", "auswahl", "immer_gruen",
             "wann die Blase grün/rot ist", optionen=(
                 ("immer_gruen", "immer grün"),
                 ("immer_rot", "immer rot"),
                 ("eigen_gruen", "Eigenfertigung günstiger = grün"),
                 ("fremd_gruen", "Fremdbezug günstiger = grün"),
             )),
        Feld("subtitle", "Untertitel", "text", "Gehäuse: fertigen oder zukaufen?", "optional"),
    ),
))

register(AnalyseSpec(
    key="risiko",
    label="Risikomatrix",
    cls=RisikomatrixAnalyse,
    felder=(
        Feld("risiken", "Risiken", "risiken",
             "Lieferverzug Bauteile; 4; 4\n"
             "Personalausfall; 2; 5\n"
             "Budgetüberschreitung; 3; 3\n"
             "Technische Machbarkeit; 2; 4\n"
             "Schnittstellenfehler; 3; 2",
             "je Zeile: Beschreibung; Wahrscheinlichkeit (1–5); Schaden (1–5)"),
        Feld("subtitle", "Untertitel", "text", "Projektrisiken Abschlussprojekt", "optional"),
    ),
))

register(AnalyseSpec(
    key="nutzwert",
    label="Nutzwertanalyse",
    cls=NutzwertAnalyse,
    felder=(
        Feld("alternativen", "Alternativen", "textliste", "Lieferant A, Lieferant B, Lieferant C",
             "kommagetrennt"),
        Feld("kriterien", "Kriterien", "matrix",
             "Preis; 40; 8; 6; 7\n"
             "Qualität; 35; 6; 9; 7\n"
             "Lieferzeit; 25; 7; 5; 9",
             "je Zeile: Kriterium; Gewicht; Bewertung je Alternative (1–10)"),
        Feld("subtitle", "Untertitel", "text", "Lieferantenauswahl", "optional"),
    ),
))

register(AnalyseSpec(
    key="maschinenstundensatz",
    label="Maschinenstundensatz",
    cls=MaschinenstundensatzAnalyse,
    felder=(
        Feld("kalk_abschreibung", "Kalk. Abschreibung", "money", "9000", "€ / Jahr"),
        Feld("kalk_zinsen", "Kalk. Zinsen", "money", "1500", "€ / Jahr"),
        Feld("raumkosten", "Raumkosten", "money", "2400", "€ / Jahr"),
        Feld("energiekosten", "Energiekosten", "money", "3600", "€ / Jahr"),
        Feld("instandhaltung", "Instandhaltung", "money", "2000", "€ / Jahr"),
        Feld("laufstunden", "Laufstunden", "zahl", "1600", "h / Jahr"),
        Feld("subtitle", "Untertitel", "text", "CNC-Fräse", "optional"),
    ),
))

register(AnalyseSpec(
    key="abschreibung",
    label="Lineare Abschreibung",
    cls=AbschreibungAnalyse,
    felder=(
        Feld("anschaffungskosten", "Anschaffungskosten", "money", "24000", "in €"),
        Feld("resterloes", "Restwert / Resterlös", "money", "4000", "0 = ohne Resterlös"),
        Feld("nutzungsdauer", "Nutzungsdauer", "int", "5", "Jahre"),
        Feld("subtitle", "Untertitel", "text", "Maschine", "optional"),
    ),
))

register(AnalyseSpec(
    key="break_even",
    label="Break-even-Point",
    cls=BreakEvenAnalyse,
    felder=(
        Feld("fixkosten", "Fixkosten", "money", "50000", "in €"),
        Feld("verkaufspreis", "Verkaufspreis", "money", "80", "€/Stück"),
        Feld("variable_stueckkosten", "variable Stückkosten", "money", "30", "€/Stück"),
        Feld("subtitle", "Untertitel", "text", "Gewinnzonenrechnung", "optional"),
    ),
))

register(AnalyseSpec(
    key="gewinnvergleich",
    label="Gewinnvergleichsrechnung",
    cls=GewinnvergleichAnalyse,
    felder=(
        Feld("varianten", "Varianten", "matrix",
             "Variante A; 120000; 95000\n"
             "Variante B; 140000; 118000\n"
             "Variante C; 100000; 72000",
             "je Zeile: Name; Erlöse; Kosten"),
        Feld("subtitle", "Untertitel", "text", "Anlagenvergleich", "optional"),
    ),
))

register(AnalyseSpec(
    key="brutto_personal",
    label="Bruttopersonalbedarf",
    cls=BruttoPersonalbedarfAnalyse,
    felder=(
        Feld("einheiten", "Einheiten", "zahl", "1200", "Stück / Periode"),
        Feld("zeit_je_einheit", "Zeit je Einheit", "zahl", "2.5", "Stunden"),
        Feld("arbeitszeit", "Arbeitszeit je MA", "zahl", "170", "Stunden / Periode"),
        Feld("ausfallzuschlag", "Ausfallzuschlag", "percent", "12", "in %"),
        Feld("subtitle", "Untertitel", "text", "Fertigung Baugruppe", "optional"),
    ),
))

register(AnalyseSpec(
    key="netto_personal",
    label="Nettopersonalbedarf",
    cls=NettoPersonalbedarfAnalyse,
    felder=(
        Feld("bruttobedarf", "Bruttobedarf", "zahl", "20", "Mitarbeitende"),
        Feld("bestand", "Aktueller Bestand", "zahl", "16", "Mitarbeitende"),
        Feld("zugaenge", "Geplante Zugänge", "zahl", "1", "Einstellungen"),
        Feld("abgaenge", "Geplante Abgänge", "zahl", "2", "Kündigungen/Rente"),
        Feld("subtitle", "Untertitel", "text", "Personalplanung", "optional"),
    ),
))

register(AnalyseSpec(
    key="bestellmenge",
    label="Optimale Bestellmenge",
    cls=BestellmengeAnalyse,
    felder=(
        Feld("jahresbedarf", "Jahresbedarf", "zahl", "10000", "Stück / Jahr"),
        Feld("bestellkosten", "Bestellkosten", "money", "80", "€ je Bestellung"),
        Feld("einstandspreis", "Einstandspreis", "money", "25", "€/Stück"),
        Feld("lagerkostensatz", "Lagerkostensatz", "percent", "12", "% p.a."),
        Feld("subtitle", "Untertitel", "text", "Andlersche Formel", "optional"),
    ),
))

register(AnalyseSpec(
    key="fmea",
    label="FMEA",
    cls=FMEAAnalyse,
    felder=(
        Feld("fehler", "Fehlerarten", "matrix",
             "Lötstelle kalt; 7; 4; 6\n"
             "Maßabweichung; 5; 3; 4\n"
             "Falsche Bestückung; 8; 2; 3\n"
             "Gratbildung; 4; 5; 5\n"
             "Kurzschluss; 9; 2; 7",
             "je Zeile: Fehler; Bedeutung; Auftreten; Entdeckung (je 1–10)"),
        Feld("subtitle", "Untertitel", "text", "Baugruppe Steuerplatine", "optional"),
    ),
))

register(AnalyseSpec(
    key="acht_d",
    label="8D-Report",
    cls=AchtDAnalyse,
    felder=(
        Feld("schritte", "Disziplinen", "textmatrix",
             "Team; QS: M. Weber · Fertigung: L. Sahin · Einkauf: T. Krause\n"
             "Problembeschreibung; 4,2 % Ausschuss (87 Stk) in Charge 2026-14, "
             "kalte Lötstellen an Steckverbinder J3\n"
             "Sofortmaßnahmen; Charge gesperrt, 100 %-Sichtprüfung, Ersatzlieferung am 12.06.\n"
             "Fehlerursachen; Löttemperatur 20 °C zu niedrig (5-Why), Wartung Lötbad überfällig\n"
             "Abstellmaßnahmen; Solltemperatur auf 245 °C korrigiert, Wartungsintervall halbiert\n"
             "Einführung; Maßnahmen ab 15.06. wirksam, Ausschuss Folgecharge 0,3 %\n"
             "Wiederholung verhindern; Temperaturüberwachung mit Alarm, FMEA aktualisiert\n"
             "Würdigung; Team am 20.06. anerkannt, Lessons Learned dokumentiert",
             "je Zeile: Titel; Inhalt  (Reihenfolge = D1…D8)"),
        Feld("subtitle", "Untertitel", "text", "Reklamation Charge 2026-14", "optional"),
    ),
))

register(AnalyseSpec(
    key="zuschlagskalkulation",
    label="Zuschlagskalkulation",
    cls=ZuschlagskalkulationAnalyse,
    felder=(
        Feld("fertigungsmaterial", "Fertigungsmaterial", "money", "5000", "in €"),
        Feld("mgk", "Materialgemeinkosten", "percent", "10", "% v. Material"),
        Feld("fertigungsstellen", "Fertigungsstellen", "matrix",
             "FST 1 Bestückung; 5000; 120; 1200\nFST 2 Montage; 3000; 80; 0",
             "je Zeile: Name; Löhne; FGK %; Maschinenkosten (optional)"),
        Feld("sondereinzelkosten", "Sondereinzelkosten", "money", "500", "in €"),
        Feld("vwgk", "Verwaltungsgemeinkosten", "percent", "12", "% v. Herstellkosten"),
        Feld("vtgk", "Vertriebsgemeinkosten", "percent", "8", "% v. Herstellkosten"),
        Feld("gewinn", "Gewinnaufschlag", "percent", "15", "in %"),
        Feld("skonto", "Kundenskonto", "percent", "3", "in %"),
        Feld("rabatt", "Kundenrabatt", "percent", "10", "in %"),
        Feld("subtitle", "Untertitel", "text", "Auftrag Sondergehäuse", "optional"),
    ),
))

register(AnalyseSpec(
    key="skonto_kredit",
    label="Skonto vs. Kredit",
    cls=SkontoKreditAnalyse,
    felder=(
        Feld("rechnungsbetrag", "Rechnungsbetrag", "money", "230000", "in €"),
        Feld("skontosatz", "Skontosatz", "percent", "2.5", "in %"),
        Feld("skontofrist", "Skontofrist", "int", "8", "Tage"),
        Feld("zahlungsziel", "Zahlungsziel", "int", "28", "Tage"),
        Feld("kreditzins", "Kreditzins", "percent", "9.5", "% p.a."),
        Feld("subtitle", "Untertitel", "text", "Anlagenkauf", "optional"),
    ),
))

register(AnalyseSpec(
    key="rentabilitaet",
    label="Rentabilitätskennzahlen",
    cls=RentabilitaetAnalyse,
    felder=(
        Feld("jahresgewinn", "Jahresgewinn", "money", "45000", "in €"),
        Feld("eigenkapital", "Eigenkapital", "money", "200000", "in €"),
        Feld("gesamtkapital", "Gesamtkapital", "money", "500000", "in €"),
        Feld("umsatzerloese", "Umsatzerlöse", "money", "750000", "in €"),
        Feld("fremdkapitalzinsen", "Fremdkapitalzinsen", "money", "15000",
             "für GK-Rentabilität (Gewinn + FK-Zinsen)"),
        Feld("subtitle", "Untertitel", "text", "Geschäftsjahr 2025", "optional"),
    ),
))

register(AnalyseSpec(
    key="deckungsbeitrag",
    label="Deckungsbeitragsrechnung",
    cls=DeckungsbeitragAnalyse,
    felder=(
        Feld("umsatzerloese", "Umsatzerlöse", "money", "400000", "in €"),
        Feld("variable_kosten", "variable Kosten", "money", "240000", "in €"),
        Feld("fixkosten", "Fixkosten", "money", "100000", "in €"),
        Feld("subtitle", "Untertitel", "text", "Produktlinie", "optional"),
    ),
))

register(AnalyseSpec(
    key="abc_analyse",
    label="ABC-Analyse",
    cls=ABCAnalyse,
    felder=(
        Feld("positionen", "Positionen", "matrix",
             "Steuerplatine; 48000\nGehäuse; 22000\nNetzteil; 15000\n"
             "Kabelsatz; 6000\nSchrauben; 2500\nAufkleber; 800",
             "je Zeile: Artikel; Wert"),
        Feld("subtitle", "Untertitel", "text", "Materialwertanalyse", "optional"),
    ),
))

register(AnalyseSpec(
    key="annuitaet",
    label="Annuitätendarlehen",
    cls=AnnuitaetAnalyse,
    felder=(
        Feld("darlehen", "Darlehenssumme", "money", "100000", "in €"),
        Feld("zinssatz", "Zinssatz", "percent", "5", "% p.a."),
        Feld("laufzeit", "Laufzeit", "int", "8", "Jahre"),
        Feld("subtitle", "Untertitel", "text", "Investitionskredit", "optional"),
    ),
))

register(AnalyseSpec(
    key="liquiditaet",
    label="Liquiditätsgrade",
    cls=LiquiditaetAnalyse,
    felder=(
        Feld("fluessige_mittel", "Flüssige Mittel", "money", "40000", "in €"),
        Feld("forderungen", "Forderungen", "money", "80000", "in €"),
        Feld("vorraete", "Vorräte", "money", "120000", "in €"),
        Feld("kurzfr_verbindlichkeiten", "Kurzfr. Verbindlichkeiten", "money", "100000", "in €"),
        Feld("subtitle", "Untertitel", "text", "Stichtag 31.12.", "optional"),
    ),
))

register(AnalyseSpec(
    key="kapitalbedarf",
    label="Kapitalbedarfsplan",
    cls=KapitalbedarfAnalyse,
    felder=(
        Feld("tagesausgaben", "⌀ Tagesausgaben", "money", "3500", "€ / Tag"),
        Feld("vorleistungsdauer", "Vorleistungsdauer", "int", "45", "Tage"),
        Feld("anlagekapital", "Anlagekapital", "money", "180000", "einmalig in €"),
        Feld("subtitle", "Untertitel", "text", "Gründungsplanung", "optional"),
    ),
))

register(AnalyseSpec(
    key="ishikawa",
    label="Ishikawa-Diagramm",
    cls=IshikawaAnalyse,
    felder=(
        Feld("problem", "Problem (Wirkung)", "text", "Hohe Ausschussquote", "der Kopf der Gräte"),
        Feld("ursachen", "Ursachen", "textmatrix",
             "Mensch; Schulung fehlt, Konzentration\n"
             "Maschine; Verschleiß, Kalibrierung\n"
             "Methode; Prozess unklar, Taktung\n"
             "Material; Toleranzen, Lieferant\n"
             "Messung; Prüfmittel, Stichprobe\n"
             "Umwelt; Temperatur, Staub",
             "je Zeile: Kategorie; Ursache1, Ursache2, …"),
        Feld("subtitle", "Untertitel", "text", "Ausschussanalyse", "optional"),
    ),
))

register(AnalyseSpec(
    key="rechenblatt",
    label="Eigene Berechnung / Vergleich",
    cls=RechenblattAnalyse,
    felder=(
        Feld("title", "Titel", "text", "Kostenvergleich Varianten", "frei wählbar"),
        Feld("spalten", "Spalten / Optionen", "textliste", "Variante A, Variante B",
             "kommagetrennt, je Spalte ein Vergleich"),
        Feld("posten", "Posten", "matrix",
             "Material; 1200; 1500\n+ Fertigung; 800; 600\n+ Montage; 400; 350\n− Rabatt; 200; 150",
             "je Zeile: [Operator] Bezeichnung; Wert je Spalte — Operator (+ − × ÷) "
             "vor die Bezeichnung, gemischt möglich, Dezimal mit Komma"),
        Feld("diagramm", "Diagramm", "auswahl", "balken", "optional visualisieren", optionen=(
            ("balken", "Balkendiagramm"),
            ("keins", "kein Diagramm"),
        )),
        Feld("subtitle", "Untertitel", "text", "", "optional"),
    ),
))

register(AnalyseSpec(
    key="formelrechnung",
    label="Formelrechnung",
    cls=FormelAnalyse,
    felder=(
        Feld("title", "Titel", "text", "Formelrechnung", "frei wählbar"),
        Feld("zeilen", "Formeln", "zeilen",
             "a = 12\nb = 4\nSumme = a + b\nVerhältnis = (a + b) / (a - b)\n"
             "Fläche = a^2\nDiagonale = sqrt(a^2 + b^2)\nKraft = m * a",
             "je Zeile 'Name = Ausdruck'; ^ Potenz, sqrt() Wurzel, ( ) Klammern, "
             "/ wird als Bruch dargestellt; einfache Namen sind weiterverwendbar; "
             "Formeln ohne Werte werden nur dargestellt"),
        Feld("hervorheben", "Oben anzeigen", "textliste", "Fläche, Diagonale",
             "Namen der Ergebnisse als Kacheln, kommagetrennt — leer = nichts"),
        Feld("subtitle", "Untertitel", "text", "", "optional"),
    ),
))
