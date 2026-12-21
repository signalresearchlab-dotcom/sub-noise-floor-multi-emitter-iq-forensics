# Sub-Noise-Floor Multi-Emitter & Coherent Baseband IQ Forensics

**Author:** Shahnawaz Khurram — Principal RF & DSP Reverse-Engineering Engineer, Signal Research Lab (SRL)

## Executive Summary
An end-to-end Electronic Warfare (EW) / SIGINT reverse-engineering case study demonstrating how a **50-baud On-Off Keyed (`OOK`) / Morse beacon** buried at **`0.000 Hz` (`DC`)** under **wideband Rayleigh AWGN (`-12.04 dBFS`, `CV = 0.52272`)** and masked by **three high-SNR decoy CW beacons** was detected, isolated, phase-aligned, and demodulated.

## Key Forensic Findings (`weak.cf32` — `1,000,000` Samples @ `1.0 MHz`)

| Emitter ID | Baseband Offset (`Hz`) | Coherent `1 Hz` SNR (`dB`) | Signal Classification | Role / Physical Signature |
| :--- | :--- | :--- | :--- | :--- |
| **E1** | `-88,330.0 Hz` | `+45.23 dB` | Unmodulated CW Beacon #1 | High-SNR decoy carrier (`0` phase flips) |
| **E2** | **`0.000 Hz`** | **`+24.40 dB`** | **50-Baud OOK / Keyed CW** | **True hidden payload (`+0.6304 rad`, `+13.55 dB` isolated SNR, `HEX: FC3FA3E7FF00`)** |
| **E3** | `+11,294.0 Hz` | `+42.11 dB` | Unmodulated CW Beacon #2 | High-SNR decoy carrier (`0` phase flips) |
| **E4** | `+147,210.0 Hz` | `+42.40 dB` | Unmodulated CW Beacon #3 | High-SNR decoy carrier (`0` phase flips) |

## Visual Forensic Dashboards
### 1. Full 1 Hz/Bin Coherent FFT (`+60 dB` Gain) & Phase Lock
![Coherent FFT Forensics](results/full_1hz_coherent_forensics.png)

### 2. Hidden `0.000 Hz` Baseband Waveform, Constellation & Bitstream Recovery
![Master Demodulation Dashboard](results/WEAK_CF32_FINAL_MASTER_DASHBOARD.png)

## Quickstart & Unit Tests
```bash
pip install numpy pytest
pytest -v
```

## Consulting, Custom R&D & Collaboration

![Signal Research Lab — Consulting & Collaboration](https://raw.githubusercontent.com/signalresearchlab-dotcom/sub-noise-floor-multi-emitter-iq-forensics/main/SIGNAL_RESEARCH_LAB_SERVICES.png)
