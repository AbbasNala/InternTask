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
