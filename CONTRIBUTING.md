# Contributing

- Never edit `sources/`. Change `config/` or `scripts/`.
- Build and check before opening a pull request (see [Build](README.md#build)).
- If glyphs change, redraw the images: `.venv/bin/python scripts/preview.py`.
- Pull request titles follow [Conventional Commits](https://www.conventionalcommits.org):
  `feat:` bumps the minor version, `fix:` the patch. The title becomes the changelog line.

To release, run `python3 scripts/release.py` on `main`. It opens the release pull request; merging it tags the version and publishes the fonts.
Contributions are licensed under the [SIL Open Font License 1.1](OFL.txt).
