"""
test_connection.py
Test połączenia z płytką ADRV9361 przez SDR.
"""

import adi
from utils.config import URI

try:
    sdr = adi.ad9361(uri=URI)
    print("Połączono z ADRV9361")
    print(f"  RX LO:       {sdr.rx_lo}")
    print(f"  TX LO:       {sdr.tx_lo}")
    print(f"  Sample rate: {sdr.sample_rate}")
except Exception as e:
    print(f"BŁĄD połączenia: {e}")
