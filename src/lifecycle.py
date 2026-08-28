import re

def _midpoint(text):
    if text is None:
        return None
    s = str(text)
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s)]
    if not nums:
        return None
    if len(nums) >= 2:
        return (nums[0] + nums[1]) / 2.0
    return nums[0]

def lifecycle_analysis(evidence, laptop_age):
    rows = evidence.get("lifetime_rows", [])
    additional = None
    source_text = None
    if rows:
        source_text = rows[0].get("detail")
        additional = _midpoint(source_text)

    support = {
        3: additional is not None and additional >= 3,
        5: additional is not None and additional >= 5,
        7: additional is not None and additional >= 7,
    }
    expected_total = None if additional is None else laptop_age + additional
    if additional is None:
        signal = "NO_LIFECYCLE_EVIDENCE"
    elif additional >= 7:
        signal = "STRONG_REPAIR_LIFETIME_SIGNAL"
    elif additional >= 5:
        signal = "REPAIR_SUPPORTS_5_YEAR_HORIZON"
    elif additional >= 3:
        signal = "REPAIR_SUPPORTS_3_YEAR_HORIZON"
    elif additional > 0:
        signal = "LIMITED_REPAIR_LIFETIME_SIGNAL"
    else:
        signal = "NO_LIFECYCLE_EVIDENCE"

    return {
        "additional_lifetime": additional,
        "source_text": source_text,
        "expected_total_life": expected_total,
        "support": support,
        "signal": signal,
    }
