"""
Verify the exported final_model.joblib against the notebook's Cell 51 metrics.

IMPORTANT:
This script does not retrain the model.
It requires the original final Cell 51 test set to be exported from Colab as:
    verification_test.csv
with the three ML feature columns, ml_target, and optional original row index.

Expected:
Accuracy  0.9231
Precision 1.0000
Recall    0.8000
F1        0.8889
ROC-AUC   1.0000
Threshold 0.53

It exits non-zero and prints WARNING if the exported artifact does not reproduce
the expected metrics.
"""

from pathlib import Path
import sys
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "models" / "final_model.joblib"
TEST = ROOT / "data" / "verification_test.csv"

THRESHOLD = 0.53
FEATURES = ["brand_normalized", "component", "vendor"]
EXPECTED = {
    "accuracy": 0.9231,
    "precision": 1.0000,
    "recall": 0.8000,
    "f1": 0.8889,
    "roc_auc": 1.0000,
}

if not MODEL.exists():
    print("WARNING: models/final_model.joblib is missing.")
    sys.exit(2)

if not TEST.exists():
    print("WARNING: data/verification_test.csv is missing.")
    print("Export X_test_final + y_test_final from the existing Cell 51 runtime before verification.")
    sys.exit(2)

pipe = joblib.load(MODEL)
df = pd.read_csv(TEST)

missing = [c for c in FEATURES + ["ml_target"] if c not in df.columns]
if missing:
    print("WARNING: verification_test.csv is missing:", missing)
    sys.exit(2)

x = df[FEATURES].copy()
y = df["ml_target"].astype(int)
prob = pipe.predict_proba(x)[:, 1]
pred = (prob >= THRESHOLD).astype(int)

metrics = {
    "accuracy": accuracy_score(y, pred),
    "precision": precision_score(y, pred, zero_division=0),
    "recall": recall_score(y, pred, zero_division=0),
    "f1": f1_score(y, pred, zero_division=0),
    "roc_auc": roc_auc_score(y, prob),
}

print("=" * 70)
print("FINAL MODEL VERIFICATION")
print("=" * 70)
for k in EXPECTED:
    print(f"{k:10s} expected={EXPECTED[k]:.4f} actual={metrics[k]:.4f}")

print(f"threshold  expected={THRESHOLD:.2f} actual={THRESHOLD:.2f}")

failed = [
    k for k in EXPECTED
    if abs(metrics[k] - EXPECTED[k]) > 1e-4
]

if failed:
    print("\nWARNING: MODEL VERIFICATION FAILED.")
    print("Mismatch:", failed)
    print("Do NOT mark the application production-ready.")
    sys.exit(1)

print("\nMODEL VERIFICATION PASSED.")
print("The exported artifact reproduces the Cell 51 expected metrics on the supplied verification test set.")
