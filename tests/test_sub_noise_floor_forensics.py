import numpy as np
from src.sub_noise_floor_forensics import detect_coherent_emitters, demodulate_0hz_ook_beacon


def test_sub_noise_floor_detection_and_0hz_ook_recovery():
    rng = np.random.default_rng(42)
    fs = 100000.0
    n = 100000  # 1.0 second -> 1 Hz/bin resolution
    t = np.arange(n) / fs

    # Wideband AWGN floor + 2 decoy CW beacons + 1 hidden 0 Hz OOK beacon (0xA5 = 10100101)
    noise = (rng.standard_normal(n) + 1j * rng.standard_normal(n)) * 0.18
    cw1 = 0.03 * np.exp(1j * 2.0 * np.pi * (-12500.0) * t)
    cw2 = 0.03 * np.exp(1j * 2.0 * np.pi * (21400.0) * t)

    pattern = np.tile([1, 0, 1, 0, 0, 1, 0, 1], 6)[:48]
    sps = int(fs / 50.0)
    env = np.repeat(pattern, sps)[:n].astype(float)
    hidden_0hz = (0.045 * env) * np.exp(1j * 0.63)

    iq = noise + cw1 + cw2 + hidden_0hz
    emitters = detect_coherent_emitters(iq, fs=fs, threshold_db=16.0)
    freqs = [e["freq_offset_hz"] for e in emitters]

    assert any(abs(f - (-12500.0)) <= 2.0 for f in freqs)
    assert any(abs(f - 21400.0) <= 2.0 for f in freqs)
    assert any(abs(f - 0.0) <= 2.0 for f in freqs)

    res = demodulate_0hz_ook_beacon(iq, fs=fs, cutoff_hz=100.0, baud_rate=50.0)
    assert res["hex"].startswith("A5A5")
    assert res["in_phase_snr_db"] > 8.0
