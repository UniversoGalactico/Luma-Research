"""Standard-library tests for the parser preview; all inputs are synthetic."""

from pathlib import Path
import unittest

from luma.core import Invalid
from luma.language import Experiment, parse


ROOT = Path(__file__).resolve().parents[1]


def recipe(*fields, imports=("logic",)):
    return "\n".join((
        *(f"import {family}" for family in imports),
        "experiment Toy:",
        *fields,
        "end",
    ))


class RecipeTests(unittest.TestCase):
    def test_documented_example_and_defaults(self):
        source = (ROOT / "examples" / "preview.luma").read_text(encoding="utf-8")
        self.assertEqual(
            parse(source),
            Experiment(
                families=("logic",), seed=42, count=4, difficulty="easy",
                max_attempts=20, max_per_structure=2, holdout=(),
                eval_percent=20, selection="balanced", pool_factor=3, coverage="report",
            ),
        )

    def test_comments_and_explicit_options(self):
        spec = parse(recipe(
            "seed = 7 # repeatable", "count = 6", "holdout = planning",
            "selection = stratified", "coverage = strict",
            imports=("planning", "logic"),
        ))
        self.assertEqual(spec.families, ("logic", "planning"))
        self.assertEqual(spec.holdout, ("planning",))
        self.assertEqual((spec.seed, spec.count), (7, 6))
        self.assertEqual((spec.selection, spec.coverage), ("stratified", "strict"))

    def test_seed_and_count_bounds(self):
        for seed, count in ((0, 1), (999999999999, 10000)):
            with self.subTest(seed=seed, count=count):
                spec = parse(recipe(f"seed = {seed}", f"count = {count}"))
                self.assertEqual((spec.seed, spec.count), (seed, count))
        for count in (0, 10001):
            with self.subTest(count=count), self.assertRaisesRegex(Invalid, "count: out of range"):
                parse(recipe("seed = 0", f"count = {count}"))

    def test_unknown_and_duplicate_imports(self):
        for imports in (("notafamily",), ("logic", "logic")):
            with self.subTest(imports=imports), self.assertRaisesRegex(Invalid, "unknown or duplicate import"):
                parse(recipe("seed = 2", "count = 1", imports=imports))

    def test_required_fields(self):
        for field in ("seed = 2", "count = 1"):
            with self.subTest(field=field), self.assertRaisesRegex(Invalid, "seed and count required"):
                parse(recipe(field))

    def test_unknown_and_duplicate_fields(self):
        for field in ("size = 5", "count = 2"):
            with self.subTest(field=field), self.assertRaisesRegex(Invalid, "unknown or duplicate field"):
                parse(recipe("seed = 2", "count = 1", field))

    def test_unknown_difficulty(self):
        with self.assertRaisesRegex(Invalid, "invalid difficulty"):
            parse(recipe("seed = 2", "count = 1", "difficulty = expert"))

    def test_holdout_has_workable_membership(self):
        for holdout, message in (
            ("planning", "invalid holdout"),
            ("logic", "at least one training family required"),
        ):
            with self.subTest(holdout=holdout), self.assertRaisesRegex(Invalid, message):
                parse(recipe("seed = 2", "count = 1", f"holdout = {holdout}"))

    def test_missing_end_and_content_after_end(self):
        source = recipe("seed = 2", "count = 1")
        with self.assertRaisesRegex(Invalid, "missing experiment or end"):
            parse(source.rsplit("\n", 1)[0])
        with self.assertRaisesRegex(Invalid, "^line 6: content after end"):
            parse(source + "\ncount = 2")

    def test_source_limit_counts_bytes(self):
        source = recipe("seed = 2", "count = 1") + "\n# "
        # Two UTF-8 bytes per accent. Comments do not affect the recipe.
        spare = 32768 - len(source.encode("utf-8"))
        at_limit = source + "é" * (spare // 2) + " " * (spare % 2)
        self.assertEqual(parse(at_limit).count, 1)
        with self.assertRaisesRegex(Invalid, "source exceeds 32 KiB"):
            parse(at_limit + " ")


if __name__ == "__main__":
    unittest.main()
