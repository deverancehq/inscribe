# Inter Mono design sources

`make_mono.py` draws Inter Mono from the Inter 18pt static fonts in `source/`.

Compile from this folder; the fonts land in `../fonts/`:

```bash
pip install 'fonttools[woff]' skia-pathops ttfautohint-py brotli pillow
```

```bash
sh build.sh
```
