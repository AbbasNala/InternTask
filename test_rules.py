from Schema import DeckExtraction, MetricClaim
from rules import audit_extraction

mock_deck = DeckExtraction(
    revenue=[
        MetricClaim(value=50000, metric_type="MRR", basis="actual", period="2026", slide_number=2, exact_quote="$50K MRR"),
        MetricClaim(value=600000, metric_type="ARR", basis="actual", period="2026", slide_number=5, exact_quote="$600K ARR"),
        MetricClaim(value=2400000, metric_type="ARR", basis="projection", period="2027", slide_number=9, exact_quote="$2.4M ARR projected"),
    ],
    users=[
        MetricClaim(value=12000, metric_type="users", basis="actual", period="2026", slide_number=2, exact_quote="12,000 active users"),
        MetricClaim(value=30000, metric_type="users", basis="actual", period="2026", slide_number=6, exact_quote="30,000 active users"),
    ],
    funding_ask=[
        MetricClaim(value=20000000, metric_type="funding_ask", basis="unspecified", period=None, slide_number=1, exact_quote="Raising ₹2 crore"),
    ],
)

result = audit_extraction(mock_deck)
print(f"Conflicts found: {result['conflicts_found']}")
for c in result["conflicts"]:
    print(f"- [{c['category']}] {c['reason']} (Slide {c['claim_1']['slide_number']} vs Slide {c['claim_2']['slide_number']})")
