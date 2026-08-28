def assess_decision(ml, economic):
    confidence_level = ml["confidence_level"]
    ml_decision = ml["decision"]
    economic_signal = economic["signal"]

    if confidence_level == "LOW":
        return {
            "final_decision": "MORE_INFORMATION_NEEDED",
            "decision_source": "INSUFFICIENT_EVIDENCE",
            "reason": "Model confidence is low. More information or human review is required."
        }

    if economic_signal in ["REPAIR", "REPLACE"]:
        if ml_decision == economic_signal:
            return {
                "final_decision": ml_decision,
                "decision_source": "ML + ECONOMIC_EVIDENCE",
                "reason": f"ML predicts {ml_decision} and complete economic evidence also supports {economic_signal}."
            }
        return {
            "final_decision": "MORE_INFORMATION_NEEDED",
            "decision_source": "CONFLICTING_EVIDENCE",
            "reason": "ML prediction conflicts with the available economic evidence. Human review is required."
        }

    return {
        "final_decision": ml_decision,
        "decision_source": "ML",
        "reason": f"ML prediction: {ml_decision}."
    }
