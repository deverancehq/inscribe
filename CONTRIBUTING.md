# Contributing

- Branch from `develop` and open pull requests against it. `main` only holds releases.
  Both are protected: changes land through a pull request with a green CI.
- Do not edit the `.ttf` files in `sources/`. Change `config/`, `scripts/` or `sources/*/source/`.
- Build and check before opening a pull request (see [Build](README.md#build)).
- If glyphs change, redraw the images: `.venv/bin/python scripts/preview.py`.
- Pull request titles follow [Conventional Commits](https://www.conventionalcommits.org):
  `feat:` bumps the minor version, `fix:` the patch. The title becomes the changelog line.

To release, run `python3 scripts/release.py` on `develop` twice:

1. The first run opens the version bump pull request against `develop`. Squash it.
2. The second run opens the pull request from `develop` to `main`. Use a merge commit.
   Merging it tags the version and publishes the fonts.
Contributions are licensed under the [SIL Open Font License 1.1](OFL.txt).
