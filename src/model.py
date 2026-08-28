from pathlib import Path
import joblib
import pandas as pd

from .preprocessing import MODEL_FEATURES, normalize_brand, normalize_component

MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "final_model.joblib"
THRESHOLD = 0.53

def model_status():
    return {"exists": MODEL_PATH.exists(), "path": str(MODEL_PATH)}

def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Missing fitted model artifact: {MODEL_PATH}. "
            "Run scripts/export_final_model_from_colab.py in the existing Colab runtime."
        )
    return joblib.load(MODEL_PATH)

def predict(profile):
    model = load_model()
    x = pd.DataFrame([{
        "brand_normalized": normalize_brand(profile.get("brand")),
        "component": normalize_component(profile.get("component")),
        "vendor": profile.get("vendor") or "unknown",
    }])[MODEL_FEATURES]

    probabilities = model.predict_proba(x)[0]
    classes = list(model.classes_)
    p_repair = float(probabilities[classes.index(1)])
    p_replace = float(probabilities[classes.index(0)])
    decision = "REPAIR" if p_repair >= THRESHOLD else "REPLACE"
    confidence = max(p_repair, p_replace)

    if confidence >= 0.75:
        level = "HIGH"
    elif confidence >= 0.60:
        level = "MEDIUM"
    else:
        level = "LOW"

    return {
        "p_repair": p_repair,
        "p_replace": p_replace,
        "decision": decision,
        "confidence": confidence,
        "confidence_level": level,
        "threshold": THRESHOLD,
        "model": "LOGISTIC_REGRESSION",
        "features_used": MODEL_FEATURES,
    }
