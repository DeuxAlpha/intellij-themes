"""Build one UI theme plugin per IDE from its Night editor scheme.

Each theme is JetBrains' Islands Dark with its greys moved onto the scheme's
own editor background and its blue accent swapped for the scheme's accent, so
the tool windows, tabs and popups match the editor. The theme switches to its
editor scheme when picked.

Usage: python tools/build_ui_themes.py <path to any installed 2025.3+ IDE>
(tools/install.py builds and installs in one step.)
Output: dist/<IDE> Night UI.jar, to drop into the IDE's plugins folder.
"""
import glob
import json
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# name, plugin id suffix, tint per grey step (r, g, b), accent palette
THEMES = [
    ("CLion", "clion", (0.00, 0.00, 0.00), "blue"),
    ("DataGrip", "datagrip", (0.10, 0.10, 0.45), "blue"),
    ("PyCharm", "pycharm", (0.00, 0.15, 0.35), "orange"),
    ("Rider", "rider", (0.35, 0.00, 0.35), "purple"),
    ("WebStorm", "webstorm", (0.00, 0.30, 0.20), "teal"),
]

# Islands Dark greys as steps above its editor background (gray-10).
GREY_STEPS = {"gray-10": 0, "gray-20": 8, "gray-30": 13, "gray-40": 26,
              "gray-50": 39, "gray-60": 51}
# Literal greys Islands Dark uses in its "ui" section, mapped to a step.
LITERALS = {"#1E1F22": "gray-20", "#2B2D30": "gray-30",
            "#393B40": "gray-40", "#43454A": "gray-50"}
# Blue tokens that are links, not accents; they stay blue.
KEEP_BLUE = {"text-link", "popup-completion-match-text", "got-it-text-link"}


def editor_background(icls):
    text = open(icls, encoding="utf-8").read()
    block = re.search(r'<option name="TEXT">\s*<value>(.*?)</value>', text, re.S).group(1)
    value = re.search(r'name="BACKGROUND" value="([0-9a-fA-F]+)"', block).group(1)
    return tuple(int(value.zfill(6)[i:i + 2], 16) for i in (0, 2, 4))


def scheme_parent(icls):
    head = open(icls, encoding="utf-8").read(500)
    return re.search(r'parent_scheme="([^"]+)"', head).group(1)


def hexrgb(rgb):
    return "#" + "".join(f"{max(0, min(255, round(c))):02X}" for c in rgb)


def grey(base, step, tint):
    return hexrgb(b + step + step * t for b, t in zip(base, tint))


def ide_lib(ide_dir):
    """The IDE's lib folder: <install>/lib on Windows and Linux, <app>/Contents/lib on macOS."""
    for lib in (os.path.join(ide_dir, "Contents", "lib"), os.path.join(ide_dir, "lib")):
        if os.path.isdir(lib):
            return lib
    sys.exit(f"No lib folder under {ide_dir}")


def load_islands(ide_dir):
    for jar in glob.glob(os.path.join(ide_lib(ide_dir), "*.jar")):
        with zipfile.ZipFile(jar) as z:
            if "themes/islands/ManyIslandsDark.theme.json" in z.namelist():
                return json.loads(z.read("themes/islands/ManyIslandsDark.theme.json"))
    sys.exit(f"Islands Dark theme not found under {ide_dir}")


def swap(value, mapping):
    if isinstance(value, dict):
        return {k: swap(v, mapping) for k, v in value.items()}
    if isinstance(value, str):
        return mapping.get(value.upper(), mapping.get(value, value))
    return value


def build(islands, ide, slug, tint, accent):
    icls = os.path.join(ROOT, f"{ide} Night.icls")
    base = editor_background(icls)
    theme = json.loads(json.dumps(islands))
    theme["name"] = f"{ide} Night UI"
    theme["author"] = "IntelliJ Themes"
    # A scheme built on Darcula ships inside the plugin. One built on a scheme of
    # a bundled plugin (Rider Dark) cannot: that scheme is not loaded yet when
    # plugin schemes are, so the theme names it and the scheme is imported instead.
    bundle = scheme_parent(icls) == "Darcula"
    theme["editorScheme"] = f"/{ide} Night.xml" if bundle else f"{ide} Night"

    colors = theme["colors"]
    greys = {name: grey(base, step, tint) for name, step in GREY_STEPS.items()}
    colors.update(greys)
    colors["transparent"] = greys["gray-10"] + "00"
    colors["tab-file-color-mask-bg"] = greys["gray-20"] + "80"
    if accent != "blue":
        for key, value in colors.items():
            if key not in KEEP_BLUE and isinstance(value, str) and value.startswith("blue-"):
                colors[key] = accent + value[4:]
    theme["ui"] = swap(theme["ui"], {lit: greys[g] for lit, g in LITERALS.items()})

    plugin_xml = f"""<idea-plugin>
  <id>intellij-themes.night.{slug}</id>
  <name>{ide} Night UI</name>
  <version>1.0.0</version>
  <vendor>IntelliJ Themes</vendor>
  <description>The {ide} Night colour scheme with a matching dark UI theme based on Islands Dark.</description>
  <idea-version since-build="253"/>
  <depends>com.intellij.modules.platform</depends>
  <extensions defaultExtensionNs="com.intellij">
    <themeProvider id="intellij-themes.night.{slug}" path="/{ide}Night.theme.json"/>
  </extensions>
</idea-plugin>
"""
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    out = os.path.join(ROOT, "dist", f"{ide} Night UI.jar")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("META-INF/plugin.xml", plugin_xml)
        z.writestr(f"{ide}Night.theme.json", json.dumps(theme, indent=2))
        if bundle:
            z.write(icls, f"{ide} Night.xml")
    print(f"{os.path.basename(out)}  editor {hexrgb(base)}  frame {greys['gray-30']}  accent {accent}")
    return out


def build_all(ide_dir):
    islands = load_islands(ide_dir)
    return {ide: build(islands, ide, slug, tint, accent) for ide, slug, tint, accent in THEMES}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    build_all(sys.argv[1])


if __name__ == "__main__":
    main()
