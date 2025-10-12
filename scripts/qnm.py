# scripts/qnm.py — Kerr (2,2,0) baseline utilities
import numpy as np

# Seconds per solar mass
GMsun_over_c3_seconds = 4.92549095e-6

def tM_seconds(M_det_Msun: float) -> float:
    """Geometrized time M (seconds) for detector-frame mass in M_sun."""
    return M_det_Msun * GMsun_over_c3_seconds

def f220_Hz(a_f: float, M_det_Msun: float) -> float:
    """Kerr 220 frequency (Hz) using the fit used in Paper 5."""
    tM = tM_seconds(M_det_Msun)
    return (1.0 - 0.63 * (1.0 - a_f)**0.3) / (2.0 * np.pi * tM)

def Q_220(a_f: float) -> float:
    """Quality factor for the 220 mode."""
    return 2.0 * (1.0 - a_f) ** (-0.45)

def Gamma0_sinv(a_f: float, M_det_Msun: float) -> float:
    """Baseline GR damping rate (s^-1) for the 220 mode: Γ0 = π f / Q."""
    f = f220_Hz(a_f, M_det_Msun)
    Q = Q_220(a_f)
    return np.pi * f / Q
