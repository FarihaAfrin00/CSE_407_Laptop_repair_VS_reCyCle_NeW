"""
Run ONCE in the same Colab runtime after Cell 51 if you want the local
verification script to reproduce Cell 51 exactly.

This exports the already-created untouched test features and labels.
It does NOT train anything.
"""

import pandas as pd
import os

required = ["X_test_final", "y_test_final", "PRIMARY_FEATURES"]
missing = [x for x in required if x not in globals()]
if missing:
    raise RuntimeError(
        "Required Cell 51 objects are missing: " + ", ".join(missing)
    )

out = X_test_final[PRIMARY_FEATURES].copy()
out["ml_target"] = y_test_final.to_numpy()
path = "/content/verification_test.csv"
out.to_csv(path, index=False)

print("Created:", path)
print("Rows:", len(out))
print("Columns:", out.columns.tolist())
