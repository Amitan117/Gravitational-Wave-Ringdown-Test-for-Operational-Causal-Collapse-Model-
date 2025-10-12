# GW Ringdown Test — Code + Parameters (v1)

This bundle contains the code and default parameters we used to generate the *ringdown
benchmarks* and to place **upper limits on excess ringdown damping** (ΔΓ) that
map to your model parameter Λ via
\[
\Delta\Gamma = D_{\rm qnm} = C_{\rm qnm}\,\Lambda\,\kappa_0.
\]

It is **data-agnostic**: point it at IGWN combined parameter-estimation (PE) HDF5 files
(“combined_PEDataRelease.hdf5”) that you’ve unzipped from GWOSC / PE releases.

## Contents
- `scripts/qnm.py` — Kerr (2,2,0) baseline utilities: `f_220`, `Q`, `Gamma0`.
- `scripts/reproduce_table.py` — builds the remnant summary CSV and a LaTeX table
  from one or more combined PE HDF5 files (prefers `C00:SEOBNRv5PHM` groups).
- `scripts/estimate_ul_from_ringdown.py` — turn a measured damping rate and error
  into an **upper limit on extra broadening** ΔΓ and hence on Λ
  for given `C_qnm`, `κ0`.
- `params.yaml` — default parameters (edit as needed).
- `environment.yml` — minimal conda env.
- `examples/example_run.sh` — demo: build table + compute a UL from a placeholder measurement.

## Quickstart

```bash
# 1) Create env
conda env create -f environment.yml
conda activate gw-ringdown

# 2) Build the remnant table (edit paths to your unzipped *.hdf5 files)
python scripts/reproduce_table.py /data/GW230627_015337-combined_PEDataRelease.hdf5                                       /data/GW230914_111401-combined_PEDataRelease.hdf5                                       /data/GW231226_101520-combined_PEDataRelease.hdf5                                       /data/GW240107_013215-combined_PEDataRelease.hdf5                                       --outdir outputs

# 3) Convert a measured damping rate (Gamma_meas ± sigma) into a limit on Λ
# Placeholder numbers below illustrate usage; replace with published ringdown fit values.
python scripts/estimate_ul_from_ringdown.py       --gamma0-from-table outputs/remnant_summary.csv --event GW240107_013215       --gamma-meas 250.0 --gamma-sigma 40.0       --Cqnm 1.0 --kappa0 1.0 --cl 0.90       --out outputs/UL_demo.json
```

### Notes
- `reproduce_table.py` reads **posterior samples** (`final_mass_source`, `final_spin`, `redshift`)
  and computes medians and 5–95% credible ranges.
- Kerr baselines use the paper’s fits (Berti-like): `f220(a, M)`, `Q(a)`, `Gamma0 = π f / Q`.
- The UL script assumes a **Gaussian** measurement for `Γ` and returns a
  one-sided upper limit on `ΔΓ` at confidence level `--cl`
  (default 0.90). It then maps to `Λ` via `Λ < ΔΓ / (C_qnm κ0)`.
- We keep `C_qnm` and `κ0` explicit; set them to 1.0 for conservative,
  analysis-agnostic bounds, or tune using your pipeline calibration.

— Maintainer: Ian Mastin, 2025-10-12
