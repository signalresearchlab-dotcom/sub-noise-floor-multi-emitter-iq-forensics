"""
Sub-Noise-Floor Multi-Emitter & Coherent Baseband IQ Forensics
Signal Research Lab (SRL) — Shahnawaz Khurram
"""
from __future__ import annotations
import math
import numpy as np


def detect_coherent_emitters(iq: np.ndarray, fs: float, threshold_db: float = 16.0) -> list[dict]:
    """Perform 1 Hz/bin full-capture coherent FFT (+60 dB processing gain) to uncover sub-noise-floor emitters."""
    x = np.asarray(iq, dtype=np.complex128)
    n = len(x)
    win = np.hanning(n)
    spec = np.fft.fftshift(np.fft.fft(x * win))
    freqs = np.fft.fftshift(np.fft.fftfreq(n, d=1.0 / fs))
    mag_db = 20.0 * np.log10(np.abs(spec) / (np.sum(win) / 2.0) + 1e-30)
    floor_db = float(np.median(mag_db))

    above = np.where(mag_db > floor_db + threshold_db)[0]
    emitters: list[dict] = []
    if len(above) > 0:
        splits = np.where(np.diff(above) > 10)[0] + 1
        for grp in np.split(above, splits):
            pk = grp[int(np.argmax(mag_db[grp]))]
            emitters.append({
                "freq_offset_hz": round(float(freqs[pk]), 2),
                "peak_dbfs": round(float(mag_db[pk]), 2),
                "coherent_snr_db": round(float(mag_db[pk] - floor_db), 2),
                "occupied_bins": int(len(grp)),
            })
    return emitters


def demodulate_0hz_ook_beacon(iq: np.ndarray, fs: float, cutoff_hz: float = 100.0, baud_rate: float = 50.0) -> dict:
    """Isolate 0 Hz baseband channel via Hamming LPF, phase-align onto In-Phase axis, and slice symbols."""
    x = np.asarray(iq, dtype=np.complex128)
    taps = 4001
    idx = np.arange(taps) - (taps - 1) / 2.0
    lpf = np.sinc(2.0 * cutoff_hz / fs * idx) * np.hamming(taps)
    lpf /= np.sum(lpf)

    decim = max(1, int(round(fs / 500.0)))
    fs_bb = fs / decim
    x_bb = np.convolve(x, lpf, mode="same")[::decim][4:-4]

    theta0 = float(np.angle(np.mean(x_bb)))
    x_rot = x_bb * np.exp(-1j * theta0)
    i_sig = x_rot.real
    q_noise = x_rot.imag

    sps = max(1, int(round(fs_bb / baud_rate)))
    n_sym = len(i_sig) // sps
    syms = np.mean(i_sig[: n_sym * sps].reshape(n_sym, sps), axis=1)
    thresh = 0.5 * (float(np.percentile(syms, 85)) + float(np.percentile(syms, 15)))
    bits = (syms > thresh).astype(np.uint8)
    packed = np.packbits(bits[: (len(bits) // 8) * 8])

    snr_db = 10.0 * math.log10(max(float(np.var(i_sig)) / max(float(np.var(q_noise)), 1e-12), 1e-6))
    return {
        "carrier_phase_rad": round(theta0, 4),
        "in_phase_snr_db": round(snr_db, 2),
        "symbol_count": int(n_sym),
        "bits": "".join(map(str, bits)),
        "hex": packed.tobytes().hex().upper(),
    }
