# Luma parser preview

Luma parses a small recipe language for describing experiments. It turns a recipe into a Python `Experiment` with fields such as the selected families, seed, and count. It rejects unknown options and out-of-range values.

This preview only parses recipes. An `import` in a recipe selects an allowed family name; it does not load a Python module. The preview does not run experiments, generate datasets, or measure model reasoning. There is no packaged installer or separate CLI.

## Quick start

In the extracted source directory, run this with Python 3.12. No packages to install and no network access required.

```sh
python3 -E -B -S - <<'PY'
from pathlib import Path
from luma.language import parse

recipe = Path("examples/preview.luma").read_text(encoding="utf-8")
spec = parse(recipe)
print(f"families={','.join(spec.families)} seed={spec.seed} count={spec.count}")
PY
```

Expected output:

```text
families=logic seed=42 count=4
```

See the [synthetic recipe](examples/preview.luma). To run the parser tests:

```sh
python3 -E -B -S -m unittest discover -s tests -v
```

The tests exercise valid recipes, defaults, and selected invalid inputs. They are not a benchmark or a security review.

## License and provenance

The preview is licensed under the [MIT License](LICENSE). Luma was developed by UniversoGalactico with code generated using ChatGPT. The example and test inputs are synthetic and do not depend on datasets.
