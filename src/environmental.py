def environmental_analysis(lifecycle):
    if lifecycle["additional_lifetime"] is None:
        return {
            "status": "NOT_VERIFIED",
            "explanation": "Environmental evidence not verified for this profile."
        }

    if lifecycle["additional_lifetime"] > 0:
        return {
            "status": "QUALITATIVE_REPAIR_ADVANTAGE",
            "explanation": (
                "The research framework treats useful-life extension as a potential "
                "environmental advantage of repair because it may delay replacement. "
                "This is qualitative only; no kg CO2e value is calculated."
            )
        }

    return {
        "status": "NOT_VERIFIED",
        "explanation": "Environmental evidence not verified for this profile."
    }
