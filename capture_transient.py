"""
capture_transient.py
Zbieranie transientu startowego Holybro 433 MHz
"""

import adi
import numpy as np
import time
import os
from collections import deque

from utils.config import *

# =======================
# WYBÓR RADIA
# =======================
RADIO_ID = input("Podaj ID radia (np. radio_A, radio_B): ").strip()

SAVE_DIR = os.path.join("dataset", RADIO_ID)
os.makedirs(SAVE_DIR, exist_ok=True)

print(f"\nZapisywanie do: {SAVE_DIR}")

# =======================
# SDR INIT
# =======================
sdr = adi.ad9361(uri=URI)

sdr.rx_enabled_channels = [0]
sdr.sample_rate = FS
sdr.rx_rf_bandwidth = BW
sdr.rx_lo = LO

sdr.gain_control_mode_chan0 = "manual"
sdr.rx_hardwaregain_chan0 = GAIN

sdr.rx_buffer_size = RX_BUFFER_SIZE

print("\nSDR skonfigurowany")
print(f"LO = {LO/1e6:.2f} MHz | FS = {FS/1e6:.1f} MSPS | BW = {BW/1e6:.1f} MHz | GAIN = {GAIN} dB")

# =======================
# BASELINE MEASUREMENT
# =======================
print("\n--- Pomiar baseline (NIE WŁĄCZAJ RADIA) ---")

energies = []

for _ in range(200):
    iq = sdr.rx()
    energy = np.mean(np.abs(iq) ** 2)
    energies.append(energy)

baseline_mean = np.mean(energies)

print(f"Baseline mean energy: {baseline_mean:.3f}")
print("\nCzekam na transient... WŁĄCZ RADIO PO CHWILI")

# =======================
# TRIGGER LOOP
# =======================
pre_buffer = deque(maxlen=PRE_BUFFERS)
capture = []

start_time = time.time()
prev_energy = baseline_mean
trigger_count = 0
triggered = False
post_count = 0

while True:
    iq = sdr.rx()
    energy = np.mean(np.abs(iq) ** 2)

    # ARMING TIME
    if time.time() - start_time < ARM_TIME:
        prev_energy = energy
        continue

    delta = energy - prev_energy
    prev_energy = energy

    if not triggered:
        pre_buffer.append(iq)

        if delta > 0.3:
            trigger_count += 1
        else:
            trigger_count = 0

        if trigger_count >= 2:
            print(f"\n>>> TRIGGER <<<  ΔE = {delta:.3f}")
            triggered = True
            capture.extend(pre_buffer)

    else:
        capture.append(iq)
        post_count += 1

        if post_count >= POST_BUFFERS:
            break

# =======================
# SAVE RESULT
# =======================
capture = np.concatenate(capture)

timestamp = time.strftime("%Y%m%d_%H%M%S")
filename = f"t_{timestamp}.npy"
filepath = os.path.join(SAVE_DIR, filename)

np.save(filepath, capture)

print("\nZAPIS ZAKOŃCZONY")
print("Plik:", filepath)
print("Liczba próbek:", len(capture))
