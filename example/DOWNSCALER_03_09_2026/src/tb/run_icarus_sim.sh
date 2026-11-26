#!/usr/bin/env bash
# Compatibility entry point. Run from the DOWNSCALER project root.
set -euo pipefail
run_dir=$(mktemp -d "${TMPDIR:-/tmp}/downscaler.XXXXXXXX")
echo "Evidence: $run_dir"
make compile RUN_DIR="$run_dir" 2>&1 | tee "$run_dir/compile.log"
make regression RUN_DIR="$run_dir" 2>&1 | tee "$run_dir/regression.log"
echo "Diagnostic regression finished. See the separate functional and unchecked counts."
