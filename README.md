# IntelliJ Themes

Dark editor colour schemes for JetBrains IDEs, one per IDE.

| Scheme | IDE | Based on |
| --- | --- | --- |
| [CLion Night](CLion%20Night.icls) | CLion | Darcula |
| [DataGrip Night](DataGrip%20Night.icls) | DataGrip | Darcula |
| [PyCharm Night](PyCharm%20Night.icls) | PyCharm | Darcula |
| [Rider Night](Rider%20Night.icls) | Rider | Rider Dark (bundled with Rider only) |
| [WebStorm Night](WebStorm%20Night.icls) | WebStorm | Darcula |

The schemes set colours only, so the editor font and line spacing come from
**Settings | Editor | Font**.

Each scheme also has a matching UI theme, so the tool windows, tabs and
popups share the editor's background. It is Islands Dark with its greys moved
onto the scheme's background and its accent set per IDE (PyCharm orange,
Rider purple, WebStorm teal, CLion and DataGrip blue). The theme is a small
plugin that carries its scheme with it.

Rider Night and WebStorm Night set the editor background and surrounding
colours (gutter, hints, guides, popups) and take their code colours from the
scheme they are based on.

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
