"""
ONE-TIME EXPORT — RUN THIS IN THE EXISTING GOOGLE COLAB NOTEBOOK
AFTER CELL 51 HAS SUCCESSFULLY COMPLETED.

This script DOES NOT train or refit the model.
It exports the already-fitted `final_pipeline` created by Cell 51.

Required existing notebook objects:
    final_pipeline
    PRIMARY_FEATURES
    FROZEN_THRESHOLD
    RANDOM_STATE
    X_test_final
    y_test_final
    test_probability
    test_prediction
    test_accuracy
    test_precision
    test_recall
    test_f1
    test_roc_auc

The final fitted pipeline is:
    ColumnTransformer
        categorical:
            SimpleImputer(strategy="most_frequent")
            OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        +
    LogisticRegression(
        max_iter=5000,
        class_weight="balanced",
        random_state=42
    )

The validated feature order is:
    brand_normalized
    component
    vendor

Frozen threshold:
    0.53
"""

import os
import joblib

EXPECTED_FEATURES = [
    "brand_normalized",
    "component",
    "vendor",
]

EXPECTED_THRESHOLD = 0.53
EXPECTED_RANDOM_STATE = 42
EXPECTED_METRICS = {
    "accuracy": 0.9231,
    "precision": 1.0000,
    "recall": 0.8000,
    "f1": 0.8889,
    "roc_auc": 1.0000,
}

missing = [
    name for name in [
        "final_pipeline",
        "PRIMARY_FEATURES",
        "FROZEN_THRESHOLD",
        "RANDOM_STATE",
        "test_accuracy",
        "test_precision",
        "test_recall",
        "test_f1",
        "test_roc_auc",
    ]
    if name not in globals()
]

if missing:
    raise RuntimeError(
        "STOP. Required Cell 51 objects are missing: "
        + ", ".join(missing)
        + ". Do not invent or retrain. Run Cell 51 successfully in the existing notebook runtime first."
    )

if PRIMARY_FEATURES != EXPECTED_FEATURES:
    raise RuntimeError(
        f"STOP. PRIMARY_FEATURES={PRIMARY_FEATURES!r}, expected {EXPECTED_FEATURES!r}."
    )

if FROZEN_THRESHOLD != EXPECTED_THRESHOLD:
    raise RuntimeError(
        f"STOP. FROZEN_THRESHOLD={FROZEN_THRESHOLD}, expected {EXPECTED_THRESHOLD}."
    )

if RANDOM_STATE != EXPECTED_RANDOM_STATE:
    raise RuntimeError(
        f"STOP. RANDOM_STATE={RANDOM_STATE}, expected {EXPECTED_RANDOM_STATE}."
    )

model = final_pipeline.named_steps["model"]
if model.__class__.__name__ != "LogisticRegression":
    raise RuntimeError("STOP. final_pipeline does not contain LogisticRegression.")

if model.max_iter != 5000:
    raise RuntimeError(f"STOP. max_iter={model.max_iter}, expected 5000.")

if model.class_weight != "balanced":
    raise RuntimeError(f"STOP. class_weight={model.class_weight!r}, expected 'balanced'.")

if model.random_state != 42:
    raise RuntimeError(f"STOP. random_state={model.random_state}, expected 42.")

# Confirm Cell 51's already-computed metrics before exporting.
actual = {
    "accuracy": float(test_accuracy),
    "precision": float(test_precision),
    "recall": float(test_recall),
    "f1": float(test_f1),
    "roc_auc": float(test_roc_auc),
}

for key, expected in EXPECTED_METRICS.items():
    if abs(actual[key] - expected) > 1e-4:
        raise RuntimeError(
            f"STOP. Cell 51 metric mismatch for {key}: "
            f"actual={actual[key]:.4f}, expected={expected:.4f}."
        )

output_path = "/content/final_model.joblib"
joblib.dump(final_pipeline, output_path)

print("=" * 70)
print("ONE-TIME FINAL MODEL EXPORT COMPLETE")
print("=" * 70)
print("Artifact:", output_path)
print("Model: LogisticRegression")
print("Features:", EXPECTED_FEATURES)
print("Threshold:", EXPECTED_THRESHOLD)
print("random_state:", EXPECTED_RANDOM_STATE)
print("class_weight:", model.class_weight)
print("max_iter:", model.max_iter)
print("Cell 51 metrics verified:", actual)
print("=" * 70)
