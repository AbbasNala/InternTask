from typing import Literal, Optional
from pydantic import BaseModel


# value, metric_type, basis, period, slide_number, exact_quote
class MetricClaim(BaseModel):
    value : float
    metric_type : Literal["ARR", "MRR", "users", "funding_ask", "other"]
    basis: Literal["actual", "projection", "unspecified"]
    period: Optional[str] = None
    slide_number: int
    exact_quote:str
    
class DeckExtraction(BaseModel):
    revenue: list[MetricClaim] = []
    users: list[MetricClaim] = []
    funding_ask: list[MetricClaim] = []

if __name__ == "__main__":
    # Example usage    
    hello = MetricClaim(value=1000000, metric_type="ARR", basis="actual", period=None, slide_number=1, exact_quote="Our ARR is projected to reach $1M by 2027.")

    bye = DeckExtraction(revenue=[hello], users=[hello], funding_ask=[hello])

print(hello.model_dump_json(indent=4))
print(bye.model_dump_json(indent=4))
