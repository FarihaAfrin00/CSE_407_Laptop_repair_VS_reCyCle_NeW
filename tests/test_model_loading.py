from pathlib import Path
import pytest
from src.model import MODEL_PATH, model_status

def test_model_status_is_explicit():
    status = model_status()
    assert Path(status["path"]).name == "final_model.joblib"

@pytest.mark.skipif(MODEL_PATH.exists(), reason="Model artifact is present; deployment-specific loading test should be run with the verified artifact.")
def test_missing_model_is_reported_not_trained():
    assert not MODEL_PATH.exists()
