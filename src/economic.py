def economic_analysis(repair_cost, replacement_cost):
    if repair_cost is not None and replacement_cost is not None:
        if replacement_cost > 0:
            ratio = repair_cost / replacement_cost
        else:
            ratio = None

        if repair_cost < replacement_cost:
            signal = "REPAIR"
        elif replacement_cost < repair_cost:
            signal = "REPLACE"
        else:
            signal = "EQUAL_COST"

        explanation = (
            f"Repair cost is {repair_cost:,.0f} BDT and replacement cost is "
            f"{replacement_cost:,.0f} BDT. "
            f"The repair/replacement ratio is {ratio:.2%}."
            if ratio is not None else
            "Replacement cost is zero, so a ratio is not meaningful."
        )
        return {
            "repair_cost": repair_cost, "replacement_cost": replacement_cost,
            "ratio": ratio, "signal": signal, "status": "COMPLETE",
            "explanation": explanation
        }

    if repair_cost is not None:
        return {
            "repair_cost": repair_cost, "replacement_cost": replacement_cost,
            "ratio": None, "signal": "REPAIR_COST_ONLY",
            "status": "REPAIR_COST_ONLY",
            "explanation": "Only the repair cost is available; an economic comparison with replacement is incomplete."
        }

    if replacement_cost is not None:
        return {
            "repair_cost": repair_cost, "replacement_cost": replacement_cost,
            "ratio": None, "signal": "REPLACEMENT_COST_ONLY",
            "status": "REPLACEMENT_COST_ONLY",
            "explanation": "Only the replacement cost is available; an economic comparison with repair is incomplete."
        }

    return {
        "repair_cost": None, "replacement_cost": None, "ratio": None,
        "signal": "NO_EVIDENCE", "status": "NO_COST",
        "explanation": "Repair and replacement costs were not provided, so the economic comparison is incomplete."
    }
