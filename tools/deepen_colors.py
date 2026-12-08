"""Make the purples of the Night schemes deep and vivid.

Every purple FOREGROUND in a scheme's attributes is pulled towards one deep
violet: darkened to about the lightness of Darcula's purple and saturated
well beyond it, with its hue kept. A lighter purple stays a little lighter,
so two purples in one scheme can still be told apart. Every other colour, the
greys, the backgrounds and the default text stay as they are, and no purple
drops below a contrast of 4.5 against the background it is read on.

A purple a scheme does not set itself comes from the scheme it is based on,
so those are read from an installed IDE and written into the scheme as
overrides. The Darcula schemes take Darcula from whichever IDE is installed.

Rider Night was built on Rider Dark, and Rider stops applying Rider Dark's
colours to a scheme that overrides some of them. So everything Rider Dark
sets is written into Rider Night, which is then built on Darcula like the
others; this is done at any strength and needs an installed Rider.

The originals are read from git (BASE), not from the working copy, so a run
never builds on an earlier run: change the strength and run it again.

Usage: python tools/deepen_colors.py [strength]     (default 1; 0 = no change)
"""
import glob
import math
import os
import re
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import install  # noqa: E402

ROOT = install.ROOT
BASE = "cbb8d1f"  # the commit that holds the schemes before any deepening
SCHEMES = ["CLion", "DataGrip", "PyCharm", "Rider", "WebStorm"]
HUES = (295, 322)    # OKLCH hue, degrees: violet to purple, short of magenta
MIN_CHROMA = 0.07    # below this a colour counts as grey
LIGHTNESS = 0.60     # OKLab lightness the purples are pulled to
SPREAD = 0.25        # share of its distance from LIGHTNESS a purple keeps
CHROMA = 0.19        # OKLCH chroma they are raised to, where the screen can show it
DEPTH = {"Rider": (0.64, 0.20)}  # schemes with a lightness and chroma of their own
MIN_CONTRAST = 4.5

ATTRIBUTE = re.compile(r'(<option name="([^"]+)">\s*<value>)(.*?)(</value>)', re.S)
FOREGROUND = re.compile(r'(<option name="FOREGROUND" value=")([0-9a-fA-F]+)(")')
BACKGROUND = re.compile(r'<option name="BACKGROUND" value="([0-9a-fA-F]+)"')


# --- colour maths (sRGB <-> OKLCH) ---

def to_rgb(value):
    value = value.zfill(6)
    return tuple(int(value[i:i + 2], 16) / 255 for i in (0, 2, 4))


def linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def gamma(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def to_oklch(rgb):
    r, g, b = (linear(c) for c in rgb)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    b2 = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(a, b2), math.atan2(b2, a)


def from_oklch(L, C, h):
    a, b = C * math.cos(h), C * math.sin(h)
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def in_gamut(L, C, h):
    return all(-1e-4 <= c <= 1 + 1e-4 for c in from_oklch(L, C, h))


def max_chroma(L, h):
    lo, hi = 0.0, 0.4
    for _ in range(24):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if in_gamut(L, mid, h) else (lo, mid)
    return lo


def luminance(rgb):
    r, g, b = (linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(rgb, back):
    hi, lo = sorted((luminance(rgb), luminance(back)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def deepen(value, back, strength, depth=(LIGHTNESS, CHROMA)):
    """The deep violet for a purple hex value, or the value itself for any other colour."""
    L, C, h = to_oklch(to_rgb(value))
    if C < MIN_CHROMA or not HUES[0] <= math.degrees(h) % 360 <= HUES[1]:
        return value
    lightness, chroma_to = depth

    def at(light):
        chroma = C + (max(C, min(chroma_to, max_chroma(light, h))) - C) * strength
        chroma = min(chroma, max_chroma(light, h))
        return tuple(min(1, max(0, gamma(max(0, c)))) for c in from_oklch(light, chroma, h))

    target = min(L, lightness + (L - lightness) * SPREAD)
    L2 = L + (target - L) * strength
    while L2 < L and contrast(at(L2), back) < MIN_CONTRAST:
        L2 = min(L, L2 + 0.01)  # keep it readable, but never lighter than it was
    out = "".join(f"{round(c * 255):02x}" for c in at(L2))
    return out.upper() if value != value.lower() else out


# --- scheme files ---

def original(ide):
    return subprocess.run(["git", "-C", ROOT, "show", f"{BASE}:{ide} Night.icls"],
                          check=True, capture_output=True).stdout.decode("utf-8")


def editor_background(text):
    block = re.search(r'<option name="TEXT">\s*<value>(.*?)</value>', text, re.S).group(1)
    return to_rgb(BACKGROUND.search(block).group(1))


def deepen_value(name, body, back, strength, changes, depth=(LIGHTNESS, CHROMA)):
    """An attribute's <value> body with its FOREGROUND deepened."""
    own = BACKGROUND.search(body)
    if name == "TEXT" or (own and luminance(to_rgb(own.group(1))) > 0.1):
        return body  # default text, or text on a light chip
    if own:
        back = to_rgb(own.group(1))  # text on its own dark chip is read against that

    def swap(match):
        new = deepen(match.group(2), back, strength, depth)
        if new.lower() != match.group(2).lower():
            changes[match.group(2).lower().zfill(6)] = new.lower()
        return match.group(1) + new + match.group(3)
    return FOREGROUND.sub(swap, body)


def ide_dir(name):
    """The installed IDE of that name; for a Darcula scheme any of the five will do."""
    found = {}
    for path in install.install_dirs():
        info = install.product_info(path)
        if info:
            found.setdefault(info.get("name", "").removeprefix("JetBrains "), path)
    others = [found[n] for n in SCHEMES if n in found and n != "Rider"]
    if name in found:
        return found[name]
    if name == "Rider" or not others:
        sys.exit(f"{name} Night needs an installed {name} to read its parent scheme from.")
    return others[0]


def parent_attributes(ide):
    """name -> <value> body of every attribute the scheme's parent sets."""
    home = ide_dir(ide)
    jars = glob.glob(os.path.join(install.build_ui_themes.ide_lib(home), "..", "**", "*.jar"),
                     recursive=True)
    sources = []
    for jar in sorted(jars):
        try:
            z = zipfile.ZipFile(jar)
        except zipfile.BadZipFile:
            continue
        names = set(z.namelist())
        if "DefaultColorSchemesManager.xml" in names:
            text = z.read("DefaultColorSchemesManager.xml").decode("utf-8")
            sources.append((0, text[text.index('<scheme name="Darcula"'):]))
        for entry in names:
            if entry.endswith(".xml") and (entry.startswith("META-INF/") or "/" not in entry):
                for tag in re.findall(r"<additionalTextAttributes[^>]*>",
                                      z.read(entry).decode("utf-8", "ignore")):
                    file = re.search(r'file="([^"]+)"', tag).group(1)
                    if 'scheme="Darcula"' in tag and file in names:
                        sources.append((1, z.read(file).decode("utf-8")))
    if not sources:
        sys.exit(f"No colour scheme found under {home}")
    found = {}
    for _, text in sorted(sources, key=lambda s: s[0]):
        for match in ATTRIBUTE.finditer(text):
            found[match.group(2)] = match.group(3)
    return found


def rider_dark():
    """Rider Dark as the installed Rider ships it."""
    home = ide_dir("Rider")
    for jar in glob.glob(os.path.join(install.build_ui_themes.ide_lib(home), "..", "**", "*.jar"),
                         recursive=True):
        try:
            z = zipfile.ZipFile(jar)
        except zipfile.BadZipFile:
            continue
        if "colorSchemes/RiderDark.xml" in z.namelist():
            return z.read("colorSchemes/RiderDark.xml").decode("utf-8")
    sys.exit(f"Rider Dark not found under {home}")


def tag(option):
    return "<option " + " ".join(f'{k}="{v}"' for k, v in option.attrib.items()) + " />"


def own_names(text, section):
    block = text.split(f"<{section}>")[1].split(f"</{section}>")[0]
    return set(re.findall(r'^    <option name="([^"]+)"', block, re.M))


def flatten(text, back, strength, changes, depth):
    """Rider Night with all that Rider Dark sets written into it, built on Darcula."""
    parent = ET.fromstring(rider_dark())
    colors = [f"    {tag(o)}\n" for o in parent.find("colors")
              if o.get("name") not in own_names(text, "colors")]
    own = own_names(text, "attributes")
    blocks = []
    for option in parent.find("attributes"):
        name, value = option.get("name"), option.find("value")
        if name in own:
            continue
        if value is None or not len(value):
            blocks.append(f"    {tag(option)}\n" if value is None else
                          f'    <option name="{name}">\n      <value />\n    </option>\n')
            continue
        body = deepen_value(name, "".join(tag(o) for o in value), back, strength, changes, depth)
        blocks.append(override(name, body))
    text = text.replace('parent_scheme="Rider Dark"', 'parent_scheme="Darcula"')
    text = text.replace("  </colors>", "".join(colors) + "  </colors>")
    return text.replace("  </attributes>", "".join(blocks) + "  </attributes>"), len(blocks)


def override(name, body):
    lines = "\n".join("        " + o for o in re.findall(r"<option [^>]*/>", body))
    return f'    <option name="{name}">\n      <value>\n{lines}\n      </value>\n    </option>\n'


def run(ide, strength):
    text = original(ide)
    text = text.replace("\r\n", "\n")  # written back with the platform's line ends
    back = editor_background(text)
    changes = {}
    depth = DEPTH.get(ide, (LIGHTNESS, CHROMA))
    text = ATTRIBUTE.sub(lambda m: m.group(1) + deepen_value(m.group(2), m.group(3), back, strength,
                                                             changes, depth) + m.group(4), text)
    if ide == "Rider":
        text, added = flatten(text, back, strength, changes, depth)
    own = own_names(text, "attributes")
    blocks = []
    for name, body in sorted(parent_attributes(ide).items()):
        if name in own:
            continue
        new = deepen_value(name, body, back, strength, changes, depth)
        if new != body:
            blocks.append(override(name, new))
    added = len(blocks) if ide != "Rider" else added + len(blocks)
    text = text.replace("  </attributes>", "".join(blocks) + "  </attributes>")
    with open(os.path.join(ROOT, f"{ide} Night.icls"), "w", encoding="utf-8") as f:
        f.write(text)
    print(f"{ide} Night: {len(changes)} purples deepened"
          + (f", {added} taken over from its parent scheme" if added else ""))
    return changes


def main():
    strength = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    for ide in SCHEMES:
        run(ide, strength)


if __name__ == "__main__":
    main()
