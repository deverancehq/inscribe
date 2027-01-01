<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/header-dark.svg">
  <img alt="Inscribe" src="docs/img/header-light.svg">
</picture>

<p align="center">
  The typeface of Deverance: sans, display and mono.
</p>

<p align="center">
  <a href="https://github.com/deverancehq/inscribe/releases/latest">Download</a> ·
  <a href="docs/sans/README.md">Sans</a> ·
  <a href="docs/display/README.md">Display</a> ·
  <a href="docs/mono/README.md">Mono</a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/overview-dark.svg">
  <img alt="Inscribe Sans, Display and Mono" src="docs/img/overview-light.svg">
</picture>

## Families

| Family | For | Weights |
|---|---|---|
| [Inscribe Sans](docs/sans/README.md) | Interfaces and reading | 100–900, variable, with italic |
| [Inscribe Display](docs/display/README.md) | Headlines and large sizes | 100–900, variable, with italic |
| [Inscribe Mono](docs/mono/README.md) | Code and terminals | Regular and Bold, with italics |

## Easy to tell apart

A tailed `l`, a serifed `I`, a slashed zero, open digits and a spurred `G`, on by default.
No feature settings to turn on.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/changes-sans-dark.svg">
  <img alt="Original glyphs next to Inscribe glyphs" src="docs/img/changes-sans-light.svg">
</picture>

## Install

Download the zip from the [latest release](https://github.com/deverancehq/inscribe/releases/latest) and unzip it.

- **Linux:** copy the `.ttf` files to `~/.local/share/fonts` and run `fc-cache`.
- **macOS:** open each `.ttf` and choose Install Font.
- **Windows:** right-click each `.ttf` and choose Install.

## Web

```css
@font-face {
  font-family: "Inscribe Sans";
  src: url("InscribeSans-Variable.woff2") format("woff2");
  font-weight: 100 900;
  font-display: swap;
}
```

## Build

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

```bash
.venv/bin/python scripts/build.py && .venv/bin/python scripts/check.py
```

Fonts land in `fonts/`. Open [`specimen/index.html`](specimen/index.html) to try them.
Each family is one file in [`config/`](config).

## Credits

Inscribe is made by Deverance and builds on [Inter](https://github.com/rsms/inter) by Rasmus
Andersson and the Inter Project Authors, and on [Inter Mono](https://github.com/Joyouou/inter-mono),
a monospaced adaptation of Inter made by Claude, an AI model by Anthropic. Inscribe is not
affiliated with or endorsed by either project.

[Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[SIL Open Font License 1.1](OFL.txt)
