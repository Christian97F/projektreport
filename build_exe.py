"""Baut die Projektreport-EXE mit PyInstaller — ohne Konsole, mit Playwright.

Aufruf:
    python build_exe.py            # portabel: Browser ins Bundle (groß, läuft überall)
    python build_exe.py --klein    # ohne Browser (klein; Zielrechner braucht
                                    #   einmalig: playwright install chromium)

Ergebnis: dist/Projektreport/  (komplett weitergeben/ausführen).
"""

import os
import subprocess
import sys
from pathlib import Path


def main() -> None:
    klein = "--klein" in sys.argv

    cmd = [
        sys.executable, "-m", "PyInstaller", "--noconfirm",
        "--windowed",                 # keine Konsole
        "--name", "Projektreport",
        "--collect-all", "playwright",  # Playwright-Treiber (node.exe) mitnehmen
        "main.py",
    ]

    icon = Path("assets/icon.ico")
    if icon.exists():
        cmd[-1:-1] = ["--icon", str(icon), "--add-data", f"{icon};assets"]

    if not klein:
        cache = Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright"
        shells = sorted(cache.glob("chromium_headless_shell-*"))
        if not shells:
            sys.exit("Kein chromium_headless_shell gefunden — zuerst: playwright install chromium")
        shell = shells[-1]
        cmd[-1:-1] = ["--add-data", f"{shell};ms-playwright/{shell.name}"]

    print("Befehl:", " ".join(cmd))
    subprocess.run(cmd, check=True)
    print("\nFertig -> dist/Projektreport/Projektreport.exe")
    if klein:
        print("Hinweis: Zielrechner braucht einmalig 'playwright install chromium'.")


if __name__ == "__main__":
    main()
