from typing import List, Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel

class Evidence(BaseModel):
    quote: str
    dimension: str
    timestamp: datetime
    context: Optional[str] = None
    sentiment: Optional[str] = None

class EvidenceCollector:
    def __init__(self):
        self.evidence_items: List[Evidence] = []
        self.dimension_evidence: Dict[str, List[Evidence]] = {}
    
    def add_evidence(self, quote: str, dimension: str, context: Optional[str] = None, sentiment: Optional[str] = None):
        evidence = Evidence(
            quote=quote,
            dimension=dimension,
            timestamp=datetime.now(),
            context=context,
            sentiment=sentiment
        )
        
        self.evidence_items.append(evidence)
        
        if dimension not in self.dimension_evidence:
            self.dimension_evidence[dimension] = []
        self.dimension_evidence[dimension].append(evidence)
    
    def get_evidence_for_dimension(self, dimension: str) -> List[Evidence]:
        return self.dimension_evidence.get(dimension, [])
    
    def get_all_evidence(self) -> List[Evidence]:
        return self.evidence_items
    
    def get_notable_quotes(self, limit: int = 5) -> List[str]:
        sorted_evidence = sorted(
            self.evidence_items,
            key=lambda e: len(e.quote),
            reverse=True
        )
        return [e.quote for e in sorted_evidence[:limit]]
    
    def get_evidence_by_sentiment(self, sentiment: str) -> List[Evidence]:
        return [e for e in self.evidence_items if e.sentiment == sentiment]
    
    def get_evidence_summary(self) -> Dict[str, Any]:
        return {
            "total_evidence": len(self.evidence_items),
            "dimensions_covered": list(self.dimension_evidence.keys()),
            "evidence_per_dimension": {
                dim: len(items) for dim, items in self.dimension_evidence.items()
            }
        }
    
    def clear(self):
        self.evidence_items.clear()
        self.dimension_evidence.clear()
