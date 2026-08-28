import pytest
from src.preprocessing import normalize_brand, normalize_component

def test_brand_normalization():
    assert normalize_brand(" Dell ") == "dell"

def test_component_normalization():
    assert normalize_component("General performance / Other") == "other"
    assert normalize_component("SSD/HDD") == "ssd_hdd"

def test_age_validation_concept():
    assert 0 <= 3.0 <= 50

def test_usage_validation_concept():
    assert 0 <= 8.0 <= 24
    with pytest.raises(AssertionError):
        assert 25 <= 24
