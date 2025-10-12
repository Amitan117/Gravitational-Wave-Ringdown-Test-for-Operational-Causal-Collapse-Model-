#!/usr/bin/env python3
"""Estimate a one-sided UL on ΔΓ and Λ from a measured (Gamma_meas ± sigma)."""
import argparse, json, pathlib
import numpy as np
import pandas as pd
from scipy.stats import norm

def z_one_sided(cl: float) -> float:
    # one-sided quantile: Φ(z) = cl
    return float(norm.ppf(cl))

def main():
    ap = argparse.ArgumentParser()
    g0 = ap.add_mutually_exclusive_group(required=True)
    g0.add_argument("--gamma0", type=float, help="Baseline Γ0 in s^-1 (from GR Kerr baseline)." )
    g0.add_argument("--gamma0-from-table", type=str, help="CSV from reproduce_table.py to get Γ0 by event.")
    ap.add_argument("--event", type=str, help="Event name when using --gamma0-from-table (e.g., GW240107_013215)." )
    ap.add_argument("--gamma-meas", type=float, required=True, help="Measured damping rate Γ_meas in s^-1.")
    ap.add_argument("--gamma-sigma", type=float, required=True, help="1σ uncertainty on Γ_meas in s^-1.")
    ap.add_argument("--Cqnm", type=float, default=1.0, help="Mode coefficient C_qnm (dimensionless)." )
    ap.add_argument("--kappa0", type=float, default=1.0, help="Instrument/projection factor κ0 (dimensionless)." )
    ap.add_argument("--cl", type=float, default=0.90, help="One-sided confidence level (default 0.90)." )
    ap.add_argument("--out", type=str, required=True, help="Path to write JSON results." )
    args = ap.parse_args()

    if args.gamma0_from_table:
        df = pd.read_csv(args.gamma0_from_table)
        if not args.event:
            raise SystemExit("--event required with --gamma0-from-table.")
        row = df.loc[df['event'] == args.event]
        if row.empty:
            raise SystemExit(f"Event {args.event} not found in table.")
        gamma0 = float(row['Gamma0_sinv'].values[0])
    else:
        gamma0 = args.gamma0

    zc = z_one_sided(args.cl)
    dGamma_UL = max(0.0, args.gamma_meas - gamma0 + zc * args.gamma_sigma)
    if args.Cqnm * args.kappa0 <= 0:
        raise SystemExit("Cqnm and kappa0 must be positive.")
    Lambda_UL = dGamma_UL / (args.Cqnm * args.kappa0)

    out = {
        "inputs": {
            "gamma0": gamma0,
            "gamma_meas": args.gamma_meas,
            "gamma_sigma": args.gamma_sigma,
            "Cqnm": args.Cqnm,
            "kappa0": args.kappa0,
            "cl": args.cl,
        },
        "results": {
            "z_one_sided": zc,
            "DeltaGamma_UL": dGamma_UL,
            "Lambda_UL": Lambda_UL,
        }
    }
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
