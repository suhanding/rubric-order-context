"""Offline checks on the release contents, attribution links and label extracts."""
import json
from pathlib import Path
import re
import unittest

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


class ArtifactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = set(json.loads((ROOT / "manifest.json").read_bytes()))

    def test_local_documentation_links(self):
        for name in self.files:
            if not name.endswith(".md"):
                continue
            doc = ROOT / name
            for url in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if url.startswith("https://"):
                    continue
                with self.subTest(document=name, url=url):
                    path, _, fragment = url.partition("#")
                    target = (doc.parent / path).resolve() if path else doc
                    rel = target.relative_to(ROOT).as_posix()
                    self.assertIn(rel, self.files | {"manifest.json"})
                    self.assertTrue(target.is_file())
                    if fragment:
                        headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M)
                        self.assertIn(fragment, [h.lower().replace(" ", "-") for h in headings])

    def test_numerical_inputs(self):
        datasets = ("aeollm2", "helpsteer2", "ruverbench")
        expected = {f"data/{group}/{dataset}.csv.gz"
                    for group in ("order", "surrounding") for dataset in datasets}
        expected.update("data/aeollm2_stats/" + stem + ".csv" for stem in (
            "matched_order_pairs", "order_accuracy", "order_pairs", "reordering_runs",
            "surrounding_accuracy", "surrounding_order_accuracy"))
        expected.update({"data/helpsteer2_labels.csv.gz", "data/ruverbench_labels.csv",
                         "data/request_diagnostics.csv", "data/README.md"})
        self.assertEqual({name for name in self.files if name.startswith("data/")}, expected)

    def test_label_projections(self):
        for dataset, suffix, unit, size, maximum in (
            ("ruverbench", ".csv", "cluster_id", 1615, 1),
            ("helpsteer2", ".csv.gz", "record_id", 5190, 4),
        ):
            with self.subTest(dataset=dataset):
                labels = pd.read_csv(ROOT / "data" / (dataset + "_labels" + suffix))
                keys = [unit, "target_id"]
                self.assertEqual(list(labels), [*keys, "label"])
                self.assertEqual(len(labels), size)
                self.assertFalse(labels.isna().any().any() or labels.duplicated(keys).any())
                self.assertTrue(labels.label.isin(range(maximum + 1)).all())
                scores = pd.read_csv(ROOT / "data/order" / (dataset + ".csv.gz"), usecols=[*keys, "model"])
                self.assertEqual(scores.model.nunique(), 6)
                self.assertFalse(scores.duplicated([*keys, "model"]).any())
                pd.testing.assert_series_equal(scores[keys].value_counts().sort_index(),
                                               (6 * labels[keys].value_counts()).sort_index())
                if dataset == "ruverbench":
                    sources = labels.cluster_id.str.split("_").str[0]
                    self.assertEqual(sources.value_counts().to_dict(), {"DRB2": 1160, "RB": 122, "RR": 333})
                else:
                    self.assertEqual(set(labels.target_id), {
                        "helpfulness", "correctness", "coherence", "complexity", "verbosity"})
                    self.assertEqual(labels.record_id.nunique(), 1038)


if __name__ == "__main__":
    unittest.main()
