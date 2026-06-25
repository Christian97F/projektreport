import io
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

import analyses.catalog  # noqa: F401  - registriert alle Analysen
from analyses import registry
from report import Grafik
from rendering.exporter import Renderer

BG_VORSCHAU = "#c8ccd4"


def _icon_pfad() -> str | None:
    basis = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    pfad = basis / "assets" / "icon.ico"
    return str(pfad) if pfad.exists() else None


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Projektreport – Grafik-Generator")
        root.geometry("1080x720")
        root.minsize(940, 600)
        ico = _icon_pfad()
        if ico:
            try:
                root.iconbitmap(ico)
            except tk.TclError:
                pass

        self._renderer: Renderer | None = None
        self._png: bytes | None = None
        self._tkimg: ImageTk.PhotoImage | None = None
        self._eintraege: dict[str, object] = {}
        self._auswahl_maps: dict[str, dict[str, str]] = {}

        self._specs = registry.alle()
        self._bereit = [s for s in self._specs if s.bereit]
        self._nach_label = {s.label: s for s in self._bereit}

        self._theme = tk.StringVar(value="light")
        self._auswahl = tk.StringVar(value=self._bereit[0].label)

        self._baue_layout()
        self._baue_formular()
        root.protocol("WM_DELETE_WINDOW", self._beenden)
        root.after(150, self.aktualisiere)

    # ---------- Layout ----------
    def _baue_layout(self) -> None:
        aussen = ttk.Frame(self.root)
        aussen.pack(side="left", fill="y")
        canvas = tk.Canvas(aussen, width=384, highlightthickness=0)
        leiste = ttk.Scrollbar(aussen, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=leiste.set)
        leiste.pack(side="right", fill="y")
        canvas.pack(side="left", fill="y")

        links = ttk.Frame(canvas, padding=16)
        canvas.create_window((0, 0), window=links, anchor="nw", width=366)
        links.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        self._canvas = canvas

        ttk.Label(links, text="Analyse", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        box = ttk.Combobox(links, textvariable=self._auswahl, state="readonly",
                           values=[s.label for s in self._bereit])
        box.pack(fill="x", pady=(2, 12))
        box.bind("<<ComboboxSelected>>", lambda _e: self._wechsle_analyse())

        theme_zeile = ttk.Frame(links)
        theme_zeile.pack(fill="x", pady=(0, 12))
        ttk.Label(theme_zeile, text="Stil:").pack(side="left")
        for wert, text in (("light", "Hell"), ("dark", "Dunkel")):
            ttk.Radiobutton(theme_zeile, text=text, value=wert, variable=self._theme,
                            command=self.aktualisiere).pack(side="left", padx=(8, 0))

        self._formular = ttk.LabelFrame(links, text="Werte", padding=12)
        self._formular.pack(fill="x")

        knoepfe = ttk.Frame(links)
        knoepfe.pack(fill="x", pady=14)
        ttk.Button(knoepfe, text="Vorschau aktualisieren", command=self.aktualisiere).pack(fill="x")
        ttk.Button(knoepfe, text="Als PNG exportieren …", command=self.exportiere).pack(fill="x", pady=(8, 0))

        self._status = ttk.Label(links, text="", foreground="#5c6677", wraplength=330)
        self._status.pack(anchor="w", pady=(4, 4))

        rahmen = tk.Frame(self.root, bg=BG_VORSCHAU)
        rahmen.pack(side="right", fill="both", expand=True)
        self._vorschau = tk.Label(rahmen, bg=BG_VORSCHAU)
        self._vorschau.pack(fill="both", expand=True, padx=14, pady=14)
        rahmen.bind("<Configure>", lambda _e: self._zeichne())
        self._scroll_binden(canvas)

    def _wheel(self, e) -> None:
        self._canvas.yview_scroll(int(-e.delta / 120), "units")

    def _scroll_binden(self, widget) -> None:
        """Mausrad scrollt den linken Bereich — außer über Text/Combobox,
        die ihren eigenen Inhalt bzw. das offene Dropdown scrollen sollen."""
        if not isinstance(widget, (tk.Text, ttk.Combobox)):
            widget.bind("<MouseWheel>", self._wheel)
        for kind in widget.winfo_children():
            self._scroll_binden(kind)

    def _baue_formular(self) -> None:
        for kind in self._formular.winfo_children():
            kind.destroy()
        self._eintraege.clear()
        self._auswahl_maps.clear()
        spec = self._aktueller_spec()
        for feld in spec.felder:
            ttk.Label(self._formular, text=feld.label).pack(anchor="w")
            if feld.kind in ("risiken", "matrix", "textmatrix", "zeilen"):
                eintrag = tk.Text(self._formular, height=6, width=1, font=("Consolas", 9),
                                  wrap="none")
                eintrag.insert("1.0", feld.default)
            elif feld.kind == "auswahl":
                labels = [anzeige for _w, anzeige in feld.optionen]
                eintrag = ttk.Combobox(self._formular, state="readonly", values=labels)
                standard = next((a for w, a in feld.optionen if w == feld.default), labels[0])
                eintrag.set(standard)
                eintrag.bind("<<ComboboxSelected>>", lambda _e: self.aktualisiere())
                self._auswahl_maps[feld.name] = {a: w for w, a in feld.optionen}
            else:
                eintrag = ttk.Entry(self._formular)
                eintrag.insert(0, feld.default)
            eintrag.pack(fill="x", pady=(1, 0))
            if feld.hinweis:
                ttk.Label(self._formular, text=feld.hinweis, foreground="#9099b8",
                          font=("Segoe UI", 8)).pack(anchor="w", pady=(0, 8))
            else:
                ttk.Label(self._formular, text="").pack(pady=(0, 4))
            self._eintraege[feld.name] = eintrag
        self._scroll_binden(self._formular)

    # ---------- Logik ----------
    def _aktueller_spec(self) -> registry.AnalyseSpec:
        return self._nach_label[self._auswahl.get()]

    def _wechsle_analyse(self) -> None:
        self._baue_formular()
        self.aktualisiere()

    def _hole_renderer(self) -> Renderer:
        if self._renderer is None:
            self._status.config(text="Starte Render-Browser …")
            self.root.update_idletasks()
            self._renderer = Renderer()
        return self._renderer

    def _werte(self) -> dict[str, str]:
        werte = {}
        for name, widget in self._eintraege.items():
            roh = self._lies(widget)
            if name in self._auswahl_maps:
                roh = self._auswahl_maps[name].get(roh, roh)
            werte[name] = roh
        return werte

    @staticmethod
    def _lies(widget) -> str:
        if isinstance(widget, tk.Text):
            return widget.get("1.0", "end-1c")
        return widget.get()

    def aktualisiere(self) -> None:
        try:
            analyse = self._aktueller_spec().baue(self._werte())
            self._png = Grafik(analyse, theme=self._theme.get()).png_bytes(self._hole_renderer())
            self._status.config(text="Vorschau aktuell.", foreground="#15803d")
            self._zeichne()
        except (ValueError, ZeroDivisionError) as fehler:
            self._status.config(text=f"Eingabe prüfen: {fehler}", foreground="#b91c1c")
        except Exception as fehler:  # noqa: BLE001
            self._status.config(text=f"Fehler: {fehler}", foreground="#b91c1c")

    def _zeichne(self) -> None:
        if not self._png:
            return
        bild = Image.open(io.BytesIO(self._png))
        platz_b = max(self._vorschau.winfo_width() - 8, 200)
        platz_h = max(self._vorschau.winfo_height() - 8, 200)
        bild.thumbnail((platz_b, platz_h), Image.LANCZOS)
        self._tkimg = ImageTk.PhotoImage(bild)
        self._vorschau.config(image=self._tkimg)

    def exportiere(self) -> None:
        self.aktualisiere()
        if not self._png:
            return
        pfad = filedialog.asksaveasfilename(
            defaultextension=".png", filetypes=[("PNG-Bild", "*.png")],
            initialfile=f"{self._aktueller_spec().key}.png",
        )
        if not pfad:
            return
        with open(pfad, "wb") as datei:
            datei.write(self._png)
        messagebox.showinfo("Export", f"Gespeichert:\n{pfad}")

    def _beenden(self) -> None:
        if self._renderer is not None:
            self._renderer.close()
        self.root.destroy()


def main() -> None:
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
