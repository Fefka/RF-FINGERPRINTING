"""
svm_classifier.py
Klasyfikator SVM do RF fingerprinting

Używa dystansowo-niezależnych cech z extract_impulse_features.
"""

import os
import sys
import numpy as np
import joblib
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report

from extract_impulse_features import extract_impulse_features, FEATURE_NAMES

# ======================
# WCZYTANIE DATASETU
# ======================
DATASET_DIR = "dataset"

X = []
y = []
label_names = []
skipped = 0

for label, radio in enumerate(sorted(os.listdir(DATASET_DIR))):
    radio_dir = os.path.join(DATASET_DIR, radio)
    if not os.path.isdir(radio_dir):
        continue

    label_names.append(radio)

    for fname in os.listdir(radio_dir):
        if fname.endswith(".npy"):
            fpath = os.path.join(radio_dir, fname)
            try:
                features = extract_impulse_features(fpath)

                # Sprawdzenie NaN / Inf
                if np.any(np.isnan(features)) or np.any(np.isinf(features)):
                    print(f"  [SKIP] {fpath} — NaN/Inf w cechach")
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
print(f"Liczba cech:       {X.shape[1]}")
print(f"Klasy:             {label_names}")
print(f"Cechy:             {FEATURE_NAMES}")

if X.shape[0] < 4:
    print("\nZa mało próbek do klasyfikacji!")
    sys.exit(1)

# ======================
# NORMALIZACJA
# ======================
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# ======================
# TRAIN / TEST SPLIT
# ======================
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

# ======================
# SVM (LINEAR)
# ======================
clf = SVC(kernel="linear", C=1.0)
clf.fit(X_train, y_train)

# ======================
# EWALUACJA
# ======================
y_pred = clf.predict(X_test)

acc = accuracy_score(y_test, y_pred)
cm = confusion_matrix(y_test, y_pred)

print("\n=== WYNIKI TEST SET ===")
print(f"Accuracy: {acc:.3f}")
print("Confusion matrix:\n", cm)

print("\nClassification report:")
print(classification_report(y_test, y_pred, target_names=label_names))

# ======================
# WAŻNOŚĆ CECH (SVM LINEAR)
# ======================
if len(label_names) == 2:
    # Binarny SVM → coef_ ma kształt (1, n_features)
    importance = np.abs(clf.coef_[0])
    sorted_idx = np.argsort(importance)[::-1]

    print("=== WAŻNOŚĆ CECH (|waga SVM|) ===")
    for idx in sorted_idx:
        print(f"  {FEATURE_NAMES[idx]:25s}  {importance[idx]:.4f}")

# ======================
# CROSS-VALIDATION
# ======================
cv_folds = min(5, min(np.bincount(y)))
if cv_folds >= 2:
    cv_scores = cross_val_score(clf, X_scaled, y, cv=cv_folds)
    print(f"\n=== CROSS-VALIDATION ({cv_folds}-fold) ===")
    print("CV scores:", cv_scores)
    print(f"Mean CV accuracy: {cv_scores.mean():.3f}")
else:
    print("\nZa mało próbek na cross-validation.")

# ======================
# ZAPIS MODELU
# ======================
os.makedirs("models", exist_ok=True)
joblib.dump(clf, "models/svm_model.pkl")
joblib.dump(scaler, "models/scaler.pkl")
print("\nModel zapisany do models/svm_model.pkl")
print("Scaler zapisany do models/scaler.pkl")
