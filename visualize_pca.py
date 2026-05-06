"""
visualize_pca.py
Wizualizacja PCA cech RF fingerprinting

Pokazuje projekcję cech na 2 główne składowe (PC1, PC2)
oraz loadings — które cechy mają największy wpływ na separację.
"""

import os
import numpy as np
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from extract_impulse_features import extract_impulse_features, FEATURE_NAMES

# ======================
# WCZYTANIE DATASETU
# ======================
DATASET_DIR = "dataset"

X = []
y = []
radio_names = []
skipped = 0

for label, radio in enumerate(sorted(os.listdir(DATASET_DIR))):
    radio_dir = os.path.join(DATASET_DIR, radio)
    if not os.path.isdir(radio_dir):
        continue

    radio_names.append(radio)

    for fname in os.listdir(radio_dir):
        if fname.endswith(".npy"):
            fpath = os.path.join(radio_dir, fname)
            try:
                features = extract_impulse_features(fpath)
                if np.any(np.isnan(features)) or np.any(np.isinf(features)):
                    skipped += 1
                    continue
                X.append(features)
                y.append(label)
            except Exception as e:
                print(f"  [SKIP] {fpath} — {e}")
                skipped += 1

X = np.array(X)
y = np.array(y)

print(f"Załadowano próbek: {X.shape[0]} (pominięto: {skipped})")
print(f"Liczba cech: {X.shape[1]}")

# ======================
# NORMALIZACJA + PCA
# ======================
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

pca = PCA(n_components=2)
X_pca = pca.fit_transform(X_scaled)

print(f"Explained variance: PC1={pca.explained_variance_ratio_[0]:.3f}, "
      f"PC2={pca.explained_variance_ratio_[1]:.3f}")

# ======================
# WYKRES 1: PCA SCATTER
# ======================
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

ax1 = axes[0]
colors = plt.cm.Set1(np.linspace(0, 1, len(radio_names)))

for label_id in np.unique(y):
    idx = y == label_id
    ax1.scatter(
        X_pca[idx, 0],
        X_pca[idx, 1],
        label=radio_names[label_id],
        alpha=0.8,
        s=60,
        color=colors[label_id],
        edgecolors='k',
        linewidths=0.5
    )

ax1.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]:.1%})")
ax1.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]:.1%})")
ax1.set_title("RF Fingerprinting – PCA")
ax1.legend()
ax1.grid(alpha=0.3)

# ======================
# WYKRES 2: PCA LOADINGS
# ======================
ax2 = axes[1]
loadings = pca.components_.T  # (n_features, 2)

for i, name in enumerate(FEATURE_NAMES):
    ax2.arrow(0, 0, loadings[i, 0], loadings[i, 1],
              head_width=0.03, head_length=0.02, fc='steelblue', ec='steelblue')
    ax2.text(loadings[i, 0] * 1.15, loadings[i, 1] * 1.15,
             name, fontsize=8, ha='center')

ax2.set_xlabel("PC1")
ax2.set_ylabel("PC2")
ax2.set_title("PCA Loadings – wpływ cech")
ax2.grid(alpha=0.3)
ax2.set_xlim(-1, 1)
ax2.set_ylim(-1, 1)
ax2.set_aspect('equal')

plt.tight_layout()
plt.show()
