"""Recompute the paper's numerical and display outputs."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import agreement_levels
import bootstrap_results
import make_figures
import make_tables
import matched_order
import multiple_testing
import request_diagnostics
import rq1_order
import rq2_surrounding
import rq3_agreement

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
args = parser.parse_args()
results, figures, tables = (args.output / name for name in ("results", "figures", "tables"))
for directory in (results, figures, tables):
    directory.mkdir(parents=True, exist_ok=True)
for analysis in (rq1_order, matched_order, rq2_surrounding, rq3_agreement, agreement_levels):
    analysis.run(results)
bootstrap_results.run(results)
multiple_testing.run(results, tables)
request_diagnostics.run(results, tables)
make_figures.run(results, figures)
make_tables.agreement_table(results, tables)
make_tables.design_tables(results, tables)
make_tables.agreement_levels(results, tables)
