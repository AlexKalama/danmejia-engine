"""Dan's note: effects sit low under the voice, felt but never in your face. Every effect loses 5 dB, then is capped so no single one can approach the voice (voice loud moments are about -13 dBFS RMS)."""
import numpy as np
TRIM_DB, PEAK_CAP_DB, RMS_CAP_DB = -5.0, -16.0, -25.0
def tame(y, sr=48000):
    y = y * 10 ** (TRIM_DB / 20)
    if not len(y): return y
    m = y.mean(axis=1) if y.ndim == 2 else y; k = max(int(.03 * sr), 1); c = np.cumsum(np.concatenate([[0.0], m.astype(np.float64) ** 2]))
    r = float(np.sqrt(max(((c[k:] - c[:-k]) / k).max(), 1e-12))) if len(m) > k else float(np.sqrt(np.mean(m ** 2) + 1e-12)); p = float(np.abs(y).max()) + 1e-12
    return y * min(1.0, 10 ** (PEAK_CAP_DB / 20) / p, 10 ** (RMS_CAP_DB / 20) / r)
