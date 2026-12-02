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

For the matching UI theme, build the plugins once from any installed 2025.3+
IDE, then install the one for your IDE:

```
python tools/build_ui_themes.py "%LOCALAPPDATA%\Programs\PyCharm"
```

1. **Settings | Plugins**, the gear menu, **Install Plugin from Disk...**, and
   pick `dist/<IDE> Night UI.jar`.
2. Restart, then pick **<IDE> Night** under **Settings | Appearance & Behavior
   | Appearance | Theme**. The theme switches the editor scheme with it.
