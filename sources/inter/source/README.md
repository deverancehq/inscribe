# Inter design sources

- `Inter-Roman.glyphspackage`, `Inter-Italic.glyphspackage`: designs in [Glyphs](https://glyphsapp.com) format.
- `features/`: hand-written OpenType features. Glyphs generates the rest inside each package.

Compile the variable fonts from this folder:

```bash
pip install fontmake
```

```bash
fontmake -g Inter-Roman.glyphspackage -o variable --output-path ../../../dist/Inter-Roman.ttf
```

```bash
fontmake -g Inter-Italic.glyphspackage -o variable --output-path ../../../dist/Inter-Italic.ttf
```
