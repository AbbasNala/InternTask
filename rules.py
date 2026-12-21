from itertools import combinations
from Schema import DeckExtraction, MetricClaim

TOLERANCE = 0.15  # 15% tolerance for rounding differences

def is_same_period(a: MetricClaim, b: MetricClaim) -> bool:
    if a.period and b.period:
        return a.period.strip().lower() == b.period.strip().lower()
    return True  # If one/both omit period, compare conservatively

def check_metric_group(
    category: str,
    claims: list[MetricClaim],
    normalize_revenue: bool = False,
) -> list[dict]:
    conflicts = []

    for a, b in combinations(claims, 2):
        # Rule 1: Never flag actual vs. projection as a conflict
        if {a.basis, b.basis} == {"actual", "projection"}:
            continue

        # Skip comparisons across explicitly different timeframes (e.g., 2026 vs 2027)
        if not is_same_period(a, b):
            continue

        val_a, val_b = a.value, b.value

        # Rule 2: Reconcile ARR vs. MRR by converting MRR * 12 to annual basis
        if normalize_revenue:
            if a.metric_type == "MRR":
                val_a = a.value * 12
            if b.metric_type == "MRR":
                val_b = b.value * 12

        if max(val_a, val_b) == 0:
            continue

        pct_diff = abs(val_a - val_b) / max(val_a, val_b)
        if pct_diff > TOLERANCE:
            conflicts.append({
                "category": category,
                "reason": f"Values differ by {pct_diff:.0%} after normalization",
                "claim_1": a.model_dump(),
                "claim_2": b.model_dump(),
            })

    return conflicts

def audit_extraction(extraction: DeckExtraction) -> dict:
    conflicts = []
    conflicts.extend(check_metric_group("revenue", extraction.revenue, normalize_revenue=True))
    conflicts.extend(check_metric_group("users", extraction.users))
    conflicts.extend(check_metric_group("funding_ask", extraction.funding_ask))

    return {
        "extracted_claims": extraction.model_dump(),
        "conflicts_found": len(conflicts),
        "conflicts": conflicts,
    }
