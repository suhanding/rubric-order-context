#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
temporary=$(mktemp -d)
trap 'rm -rf -- "$temporary"' EXIT
export MPLCONFIGDIR="$temporary/matplotlib"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python_bin=${PYTHON:-python}
if (( $# > 1 )); then
    echo 'Usage: bash analysis/reproduce.sh [output-directory]' >&2
    exit 2
fi
output=${1:-"$temporary/rebuilt"}
if [[ -e "$output" && ( ! -d "$output" || -n "$(ls -A -- "$output")" ) ]]; then
    echo 'The output directory must be empty.' >&2
    exit 2
fi
"$python_bin" "$root/checks/verify_reproduction.py"
"$python_bin" "$root/analysis/run.py" "$output"
"$python_bin" "$root/checks/verify_claims.py" "$output/results"
"$python_bin" "$root/checks/verify_reproduction.py" "$output"
