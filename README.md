# IntelliJ Themes

Dark editor colour schemes for JetBrains IDEs, one per IDE.

| Scheme | IDE | Based on |
| --- | --- | --- |
| [CLion Night](CLion%20Night.icls) | CLion | Darcula |
| [DataGrip Night](DataGrip%20Night.icls) | DataGrip | Darcula |
| [PyCharm Night](PyCharm%20Night.icls) | PyCharm | Darcula |
| [Rider Night](Rider%20Night.icls) | Rider | Darcula, with Rider Dark's colours written into it |
| [WebStorm Night](WebStorm%20Night.icls) | WebStorm | Darcula |

The schemes set colours only, so the editor font and line spacing come from
**Settings | Editor | Font**.

Each scheme also has a matching UI theme, so the tool windows, tabs and
popups share the editor's background. It is Islands Dark with its greys moved
onto the scheme's background and its accent set per IDE (PyCharm orange,
Rider purple, WebStorm teal, CLion and DataGrip blue). The theme is a small
plugin that carries its scheme with it.

The purples are a deep, saturated violet in place of the pastel purples of
the schemes they are based on; the other code colours are those schemes' own.
`tools/deepen_colors.py` makes the purples so: it takes each scheme as it was
before, darkens and saturates every purple text colour, and writes into the
scheme the purples it would otherwise inherit. Rider Night also gets every
other colour of Rider Dark written into it, because Rider stops applying
Rider Dark's colours to a scheme that overrides some of them. Run it with a
strength to have the purples deeper or lighter, then install again:

```
python3 tools/deepen_colors.py 0.7
```

The default is 1, and 0 gives the original purples back. It reads the
inherited colours from an installed IDE, and Rider Night needs Rider itself.

## Install

1. **Settings | Editor | Color Scheme**, then the gear menu next to the scheme
   list, **Import Scheme...**, and pick the `.icls` file.
2. Select the imported scheme and **Apply**.

To install the schemes and their UI themes into every CLion, DataGrip,
PyCharm, Rider and WebStorm on the machine at once (Windows or macOS):

```
python3 tools/install.py
```

Quit the IDEs first on Windows, where a running IDE keeps its theme file
locked. Then start each IDE and pick **<IDE> Night UI** under **Settings |
Appearance & Behavior | Appearance | Theme**; the theme switches the editor
scheme with it.

With Settings Sync on, install on every machine that syncs: an IDE that lacks
the theme plugin syncs it back to disabled on the others.
