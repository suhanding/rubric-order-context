"""Check input integrity and compare rebuilt outputs with the release."""
import hashlib
import json
from pathlib import Path
import sys

import pandas as pd
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]


def verify_manifest():
    files = json.loads((ROOT / "manifest.json").read_text())
    for name, digest in files.items():
        path = ROOT / name
        assert path.resolve().is_relative_to(ROOT) and path.is_file(), name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name


def compare(directory):
    for folder, extensions in (("results", {".csv"}), ("tables", {".tex", ".md"}),
                               ("figures", {".pdf"})):
        expected = {p.name for p in (ROOT / folder).iterdir() if p.suffix in extensions}
        actual = {p.name for p in (directory / folder).iterdir()}
        assert expected == actual, (folder, expected ^ actual)
        for name in sorted(expected):
            a, b = ROOT / folder / name, directory / folder / name
            if a.suffix == ".csv":
                pd.testing.assert_frame_equal(pd.read_csv(a), pd.read_csv(b),
                                              atol=1e-10, rtol=0, obj=name)
            elif a.suffix == ".pdf":
                left, right = (PdfReader(p).pages[0] for p in (a, b))
                assert left.mediabox == right.mediabox and left.extract_text() == right.extract_text(), name
                assert left.get_contents().get_data() == right.get_contents().get_data(), name
            else:
                assert a.read_bytes() == b.read_bytes(), name
    print("All regenerated CSVs, figures, and tables match the release")


if __name__ == "__main__":
    verify_manifest()
    if len(sys.argv) == 2:
        compare(Path(sys.argv[1]))
