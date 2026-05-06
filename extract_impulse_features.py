"""
extract_impulse_features.py
Ekstrakcja cech dystansowo-niezależnych z transjentów startowych RF.

Wszystkie cechy to stosunki, statystyki kształtu lub wartości fazowe —
żadna nie zależy od bezwzględnej amplitudy sygnału.
"""

import os
import numpy as np
from scipy.stats import kurtosis

from utils.config import IMPULSE_PRE, IMPULSE_POST

# ======================
# NAZWY CECH
# ======================
FEATURE_NAMES = [
    # Grupa 1 – znormalizowany kształt obwiedni
    "crest_factor",       # peak / RMS
    "normalized_std",     # std(env) / mean(env)  (CV)
    "envelope_kurtosis",  # kurtosis obwiedni

    # Grupa 2 – czasy narastania / opadania
    "rise_time_samples",  # 10% → 90% peak (próbki)
    "fall_time_samples",  # 90% → 10% peak po peaku (próbki)

    # Grupa 3 – cechy fazowe
    "phase_jitter_p95",   # percentyl 95 |Δφ|
    "phase_diff_std",     # std(Δφ)

    # Grupa 4 – cechy częstotliwościowe
    "spectral_flatness",  # geom_mean(PSD) / arith_mean(PSD)
    "spectral_centroid",  # znormalizowany centroid widma
]


def extract_impulse_features(
    filename,
    pre=IMPULSE_PRE,
    post=IMPULSE_POST,
    fs=2e6
):
    """
    Ekstrakcja 9 cech dystansowo-niezależnych z transjetu startowego.

    Parameters
    ----------
    filename : str
        Ścieżka do pliku .npy z danymi IQ.
    pre : int
        Liczba próbek przed pikiem do wycięcia impulsu.
    post : int
        Liczba próbek po piku do wycięcia impulsu.
    fs : float
        Częstotliwość próbkowania [Hz].

    Returns
    -------
    np.ndarray
        Wektor 9 cech.
    """
    # ======================
    # WALIDACJA I LOAD IQ
    # ======================
    if not os.path.exists(filename):
        raise FileNotFoundError(f"Brak pliku: {filename}")

    iq = np.load(filename)

    if len(iq) < pre + post:
        raise ValueError(
            f"Za krótki sygnał ({len(iq)} próbek), "
            f"wymagane minimum {pre + post}"
        )

    # ======================
    # WYCIĘCIE IMPULSU
    # ======================
    env = np.abs(iq)
    peak_idx = np.argmax(env)

    start = max(0, peak_idx - pre)
    end = min(len(iq), peak_idx + post)

    impulse = iq[start:end]
    env_imp = np.abs(impulse)

    # Pozycja peak w wyciętym fragmencie
    local_peak_idx = np.argmax(env_imp)
    peak_val = env_imp[local_peak_idx]

    # ======================
    # GRUPA 1: ZNORMALIZOWANY KSZTAŁT OBWIEDNI
    # ======================
    rms = np.sqrt(np.mean(env_imp ** 2))
    mean_amp = np.mean(env_imp)

    crest_factor = peak_val / rms if rms > 0 else 0.0
    normalized_std = np.std(env_imp) / mean_amp if mean_amp > 0 else 0.0
    envelope_kurtosis = kurtosis(env_imp, fisher=True)

    # ======================
    # GRUPA 2: CZASY NARASTANIA / OPADANIA
    # ======================
    p10 = 0.1 * peak_val
    p90 = 0.9 * peak_val

    # Rise time: 10% → 90% (przed / w okolicach peaku)
    try:
        t10 = np.where(env_imp[:local_peak_idx + 1] >= p10)[0][0]
        t90 = np.where(env_imp[:local_peak_idx + 1] >= p90)[0][0]
        rise_time_samples = float(t90 - t10)
    except IndexError:
        rise_time_samples = 0.0

    # Fall time: 90% → 10% (po peaku)
    try:
        post_peak = env_imp[local_peak_idx:]
        ft90 = np.where(post_peak <= p90)[0][0]
        ft10 = np.where(post_peak <= p10)[0][0]
        fall_time_samples = float(ft10 - ft90)
    except IndexError:
        fall_time_samples = 0.0

    # ======================
    # GRUPA 3: CECHY FAZOWE
    # ======================
    phase = np.unwrap(np.angle(impulse))
    dphi = np.diff(phase)

    phase_jitter_p95 = np.percentile(np.abs(dphi), 95)
    phase_diff_std = np.std(dphi)

    # ======================
    # GRUPA 4: CECHY CZĘSTOTLIWOŚCIOWE
    # ======================
    # PSD z okna impulsu
    windowed = impulse * np.hanning(len(impulse))
    fft_vals = np.fft.fft(windowed)
    psd = np.abs(fft_vals[:len(fft_vals) // 2]) ** 2

    # Spectral flatness: geometric_mean / arithmetic_mean
    # Używamy log trick żeby uniknąć underflow
    psd_clean = psd[psd > 0]
    if len(psd_clean) > 0:
        log_mean = np.mean(np.log(psd_clean + 1e-30))
        spectral_flatness = np.exp(log_mean) / (np.mean(psd_clean) + 1e-30)
    else:
        spectral_flatness = 0.0

    # Spectral centroid (znormalizowany do 0–1)
    freqs = np.linspace(0, fs / 2, len(psd))
    psd_sum = np.sum(psd)
    if psd_sum > 0:
        spectral_centroid = np.sum(freqs * psd) / psd_sum / (fs / 2)
    else:
        spectral_centroid = 0.5

    # ======================
    # FEATURE VECTOR
    # ======================
    feature_vector = np.array([
        crest_factor,
        normalized_std,
        envelope_kurtosis,
        rise_time_samples,
        fall_time_samples,
        phase_jitter_p95,
        phase_diff_std,
        spectral_flatness,
        spectral_centroid,
    ])

    return feature_vector


# ======================
# PRZYKŁADOWE UŻYCIE
# ======================
if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        path = sys.argv[1]
    else:
        # Domyślnie: pierwszy plik z dataset/A
        dataset_a = os.path.join("dataset", "A")
        files = [f for f in os.listdir(dataset_a) if f.endswith(".npy")]
        if not files:
            print("Brak plików .npy w dataset/A")
            sys.exit(1)
        path = os.path.join(dataset_a, files[0])

    print(f"Plik: {path}")
    fv = extract_impulse_features(path)

    print("\nFeature vector:")
    for name, val in zip(FEATURE_NAMES, fv):
        print(f"  {name:25s} = {val:.6f}")
