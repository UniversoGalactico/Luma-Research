# Luma parser preview

Luma is an experimental parser for declarative problem recipes. This source preview validates recipe syntax and options. It does not include a CLI, a generation pipeline, datasets, or benchmark results.

## Quick start

Run this example from the extracted directory with Python 3.12. No dependencies or network access are required.

```sh
python3 -B -S - <<'PY'
from luma.core import Invalid
from luma.language import parse

recipe = """import logic
experiment PublicationSmoke:
  seed = 42
  count = 4
end
"""
recipe_spec = parse(recipe)
assert recipe_spec.families == ("logic",)
assert recipe_spec.seed == 42
assert recipe_spec.count == 4
try:
    parse(recipe.replace("import logic", "import missing_module"))
except Invalid:
    pass
else:
    raise AssertionError("unknown import was accepted")
print("parser smoke: OK")
PY
```

Expected: `parser smoke: OK`. This checks one valid recipe and rejection of an unknown import, not full parser coverage, mathematical correctness, or generated data.

## License and provenance

This preview is licensed under the [MIT License](LICENSE). Luma was developed by UniversoGalactico with code generated using ChatGPT. The example is synthetic.
