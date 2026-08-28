from src.decision_engine import assess_decision
from src.economic import economic_analysis
from src.lifecycle import lifecycle_analysis
from src.environmental import environmental_analysis

def ml(decision, confidence, level="HIGH"):
    return {
        "decision": decision,
        "confidence": confidence,
        "confidence_level": level,
        "p_repair": confidence if decision == "REPAIR" else 1-confidence,
        "p_replace": 1-confidence if decision == "REPAIR" else confidence,
    }

def test_valid_repair_type_example():
    e = economic_analysis(1000, 2400)
    d = assess_decision(ml("REPAIR", 0.7249), e)
    assert d["final_decision"] == "REPAIR"
    assert d["decision_source"] == "ML + ECONOMIC_EVIDENCE"

def test_valid_replace_type_example():
    e = economic_analysis(5000, 4000)
    d = assess_decision(ml("REPLACE", 0.80), e)
    assert d["final_decision"] == "REPLACE"

def test_missing_repair_cost():
    e = economic_analysis(None, 2400)
    d = assess_decision(ml("REPAIR", 0.80), e)
    assert e["signal"] == "REPLACEMENT_COST_ONLY"
    assert d["final_decision"] == "REPAIR"

def test_missing_replacement_cost():
    e = economic_analysis(1000, None)
    d = assess_decision(ml("REPAIR", 0.80), e)
    assert e["signal"] == "REPAIR_COST_ONLY"
    assert d["final_decision"] == "REPAIR"

def test_conflict_requires_more_information():
    e = economic_analysis(5000, 4000)
    d = assess_decision(ml("REPAIR", 0.80), e)
    assert d["final_decision"] == "MORE_INFORMATION_NEEDED"

def test_low_confidence_requires_more_information():
    e = economic_analysis(None, None)
    d = assess_decision(ml("REPAIR", 0.55, "LOW"), e)
    assert d["final_decision"] == "MORE_INFORMATION_NEEDED"

def test_lifecycle_framework():
    evidence = {"lifetime_rows": [{"detail": "3 - 4 Years"}]}
    l = lifecycle_analysis(evidence, 4)
    assert l["support"][3] is True
    assert l["support"][5] is False
    assert l["support"][7] is False
    env = environmental_analysis(l)
    assert env["status"] == "QUALITATIVE_REPAIR_ADVANTAGE"
