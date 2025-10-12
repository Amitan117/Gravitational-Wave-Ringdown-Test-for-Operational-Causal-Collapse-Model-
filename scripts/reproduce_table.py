#!/usr/bin/env python3
"""Build remnant summary table from IGWN combined PE HDF5 (SEOBNRv5PHM preferred)."""
import argparse, pathlib, re, sys
import h5py, numpy as np, pandas as pd
from qnm import f220_Hz, Q_220, Gamma0_sinv

ANALYSIS_PREFERRED = "C00:SEOBNRv5PHM"
DATASET_ALIASES = {
    "final_mass_source": ["final_mass_source", "posteriors/final_mass_source"],
    "final_spin": ["final_spin", "posteriors/final_spin"],
    "redshift": ["redshift", "posteriors/redshift"],
}

def _find_group(h5):
    keys = list(h5.keys())
    prefer = [k for k in keys if ANALYSIS_PREFERRED in k]
    if prefer: return h5[prefer[0]]
    # search one level deeper
    for k in keys:
        g = h5[k]
        if isinstance(g, h5py.Group):
            subs = [sk for sk in g.keys() if ANALYSIS_PREFERRED in sk]
            if subs: return g[subs[0]]
    # fallback
    for k in keys:
        if isinstance(h5[k], h5py.Group): return h5[k]
    raise RuntimeError("No analysis group found.")

def _get_ds(group, logical):
    aliases = DATASET_ALIASES[logical]
    for a in aliases:
        if a in group: return group[a][...]
        # nested path try
        parts = a.split("/"); g = group; ok = True
        for p in parts:
            if p in g: g = g[p]
            else: ok = False; break
        if ok and hasattr(g, "__array__"): return g[...]
    # loose match
    for k in group.keys():
        if logical in k: return group[k][...]
    raise KeyError(f"Dataset '{logical}' not found in group '{group.name}'.")

def _evname(p: pathlib.Path) -> str:
    m = re.search(r"(GW\d{6}_\d{6})", p.name)
    return m.group(1) if m else p.stem

def summarize(h5path: pathlib.Path) -> dict:
    with h5py.File(h5path, "r") as h5:
        grp = _find_group(h5)
        z  = _get_ds(grp, "redshift")
        mf = _get_ds(grp, "final_mass_source")
        af = _get_ds(grp, "final_spin")
    q = lambda x: (np.median(x), np.quantile(x, 0.05), np.quantile(x, 0.95))
    z_med, z_lo, z_hi = q(z)
    mf_med, mf_lo, mf_hi = q(mf)
    af_med, af_lo, af_hi = q(af)
    mf_det_med = (1.0 + z_med) * mf_med
    return {
        "event": _evname(h5path),
        "model": "C00:SEOBNRv5PHM",
        "z_med": z_med, "z_lo": z_lo, "z_hi": z_hi,
        "Mf_source_med": mf_med, "Mf_source_lo": mf_lo, "Mf_source_hi": mf_hi,
        "af_med": af_med, "af_lo": af_lo, "af_hi": af_hi,
        "Mf_det_med": mf_det_med,
        "f220_Hz": f220_Hz(af_med, mf_det_med),
        "Q": Q_220(af_med),
        "Gamma0_sinv": Gamma0_sinv(af_med, mf_det_med),
    }

def to_latex(df: pd.DataFrame) -> str:
    lines = []
    for r in df.itertuples(index=False):
        lines.append(
            f"{r.event} & v5PHM & "
            f"{r.z_med:.3f} \\,[{r.z_lo:.3f},\\,{r.z_hi:.3f}] & "
            f"{r.Mf_source_med:.1f} \\,[{r.Mf_source_lo:.1f},\\,{r.Mf_source_hi:.1f}] & "
            f"{r.af_med:.3f} \\,[{r.af_lo:.3f},\\,{r.af_hi:.3f}] & "
            f"{r.Mf_det_med:.1f} & "
            f"{r.f220_Hz:.1f} & "
            f"{r.Gamma0_sinv:.1f} \\")
    header = ("\\begin{tabular}{@{}l l c c c c c c@{}}\n"
              "\\toprule\n"
              "Event & Model & $z$ & $M_f^{\\rm source}[M_\\odot]$ & $a_f$ & $M_f^{\\rm det}[M_\\odot]$ & $f_{220}$ [Hz] & $\\Gamma_0$ [s$^{-1}$] \\ \\n"
              "\\midrule\n")
    footer = "\\bottomrule\n\\end{tabular}\n"
    return header + "\n".join(lines) + "\n" + footer

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("hdf5", nargs="+", help="Path(s) to combined PE *.hdf5 (unzipped)")
    ap.add_argument("--outdir", default="outputs", help="Output directory (default: outputs)")
    args = ap.parse_args()
    out = pathlib.Path(args.outdir); out.mkdir(parents=True, exist_ok=True)
    rows = []
    for p in args.hdf5:
        try:
            rows.append(summarize(pathlib.Path(p)))
        except Exception as e:
            print(f"[WARN] Skipping {p}: {e}", file=sys.stderr)
    if not rows:
        print("[ERROR] No events processed.", file=sys.stderr); sys.exit(2)
    cols = ["event","model","z_med","z_lo","z_hi","Mf_source_med","Mf_source_lo","Mf_source_hi",
            "af_med","af_lo","af_hi","Mf_det_med","f220_Hz","Q","Gamma0_sinv"]
    df = pd.DataFrame(rows)[cols]
    (out / "remnant_summary.csv").write_text(df.to_csv(index=False))
    (out / "table_ringdown_benchmarks.tex").write_text(to_latex(df))
    print(f"[OK] Wrote {out/'remnant_summary.csv'}\n[OK] Wrote {out/'table_ringdown_benchmarks.tex'}")

if __name__ == "__main__":
    main()
