"""
preview.py
Podgląd obwiedni transjetu startowego z pliku .npy
"""

import argparse
import numpy as np
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(
        description="Podgląd obwiedni transjetu IQ z pliku .npy"
    )
    parser.add_argument("file", help="Ścieżka do pliku .npy z danymi IQ")
    args = parser.parse_args()

    iq = np.load(args.file)
    env = np.abs(iq)

    plt.figure(figsize=(10, 4))
    plt.plot(env, linewidth=0.5)
    plt.title(f"Envelope transjetu — {args.file}")
    plt.xlabel("Sample")
    plt.ylabel("|IQ|")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
