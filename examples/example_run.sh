#!/usr/bin/env bash
set -euo pipefail

# Example pipeline (edit the HDF5 paths to your unzipped PE files)
OUT=outputs
mkdir -p "$OUT"

python scripts/reproduce_table.py       /path/to/GW230627_015337-combined_PEDataRelease.hdf5       /path/to/GW230914_111401-combined_PEDataRelease.hdf5       /path/to/GW231226_101520-combined_PEDataRelease.hdf5       /path/to/GW240107_013215-combined_PEDataRelease.hdf5       --outdir "$OUT"

# Convert a placeholder measurement (Γ_meas ± σ) into an UL on ΔΓ and hence Λ
# Replace 250.0, 40.0 with published numbers for a specific event.
python scripts/estimate_ul_from_ringdown.py       --gamma0-from-table "$OUT"/remnant_summary.csv --event GW240107_013215       --gamma-meas 250.0 --gamma-sigma 40.0       --Cqnm 1.0 --kappa0 1.0 --cl 0.90       --out "$OUT"/UL_demo.json
