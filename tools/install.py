"""Install the Night schemes and UI themes into every JetBrains IDE found.

Works on Windows and macOS. For each installed IDE that has a Night scheme
(CLion, DataGrip, PyCharm, Rider, WebStorm), it copies the scheme into the
IDE's colors folder and its UI theme plugin into the plugins folder. The IDE
picks them up on its next start; then choose the "<IDE> Night UI" theme under
Settings | Appearance & Behavior | Appearance.

Usage: python3 tools/install.py
"""
import glob
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_ui_themes  # noqa: E402

ROOT = build_ui_themes.ROOT
NAMES = {ide for ide, *_ in build_ui_themes.THEMES}


def install_dirs():
    home = os.path.expanduser("~")
    if sys.platform == "darwin":
        patterns = ["/Applications/*.app", f"{home}/Applications/*.app",
                    f"{home}/Applications/JetBrains Toolbox/*.app"]
    else:
        local = os.environ.get("LOCALAPPDATA", "")
        patterns = [f"{local}/Programs/*", f"{local}/JetBrains/Toolbox/apps/*/*",
                    "C:/Program Files/JetBrains/*"]
    for pattern in patterns:
        yield from glob.glob(pattern)


def config_root():
    if sys.platform == "darwin":
        return os.path.expanduser("~/Library/Application Support/JetBrains")
    return os.path.join(os.environ["APPDATA"], "JetBrains")


def product_info(ide_dir):
    for path in (os.path.join(ide_dir, "Contents", "Resources", "product-info.json"),
                 os.path.join(ide_dir, "product-info.json")):
        if os.path.isfile(path):
            return json.load(open(path, encoding="utf-8"))
    return None


def main():
    ides = []
    for ide_dir in install_dirs():
        info = product_info(ide_dir)
        name = info and info.get("name", "").removeprefix("JetBrains ")
        if name in NAMES:
            ides.append((name, info["dataDirectoryName"], ide_dir))
    if not ides:
        sys.exit("No CLion, DataGrip, PyCharm, Rider or WebStorm installation found.")

    jars = build_ui_themes.build_all(ides[0][2])
    busy = []
    for name, data_dir, _ in ides:
        config = os.path.join(config_root(), data_dir)
        for sub in ("colors", "plugins"):
            os.makedirs(os.path.join(config, sub), exist_ok=True)
        try:
            shutil.copy2(os.path.join(ROOT, f"{name} Night.icls"), os.path.join(config, "colors"))
            shutil.copy2(jars[name], os.path.join(config, "plugins"))
        except OSError:
            busy.append(name)
            continue
        print(f"Installed {name} Night into {config}")
    if busy:
        print(f"Could not replace the theme in {', '.join(busy)} while it runs: "
              "quit it and run this again.")
    print("Restart each IDE, then pick its '<IDE> Night UI' theme under "
          "Settings | Appearance & Behavior | Appearance.")


if __name__ == "__main__":
    main()
