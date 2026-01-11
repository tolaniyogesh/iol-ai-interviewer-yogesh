from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class DimensionScore(BaseModel):
    dimension_name: str
    score: int = Field(ge=1, le=5)
    justification: str
    evidence: List[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.now)

class Rubric(BaseModel):
    name: str
    dimensions: Dict[str, Dict[int, str]] = Field(default_factory=dict)
    weights: Dict[str, float] = Field(default_factory=dict)
    
    def add_dimension(self, dimension_name: str, scoring_guide: Dict[int, str], weight: float = 1.0):
        self.dimensions[dimension_name] = scoring_guide
        self.weights[dimension_name] = weight
    
    def get_dimension_description(self, dimension_name: str, score: int) -> Optional[str]:
        if dimension_name in self.dimensions:
            return self.dimensions[dimension_name].get(score)
        return None
    
    def calculate_weighted_score(self, scores: List[DimensionScore]) -> float:
        total_weighted_score = 0.0
        total_weight = 0.0
        
        for score in scores:
            if score.dimension_name in self.weights:
                weight = self.weights[score.dimension_name]
                total_weighted_score += score.score * weight
                total_weight += weight
        
        if total_weight == 0:
            return 0.0
        
        return total_weighted_score / total_weight
    
    def get_recommendation(self, weighted_score: float) -> str:
        if weighted_score >= 4.5:
            return "Strong Hire"
        elif weighted_score >= 3.5:
            return "Hire"
        elif weighted_score >= 2.5:
            return "No Hire"
        else:
            return "Strong No Hire"
    
    def list_dimensions(self) -> List[str]:
        return list(self.dimensions.keys())
    
    def validate_score(self, dimension_name: str, score: int) -> bool:
        if dimension_name not in self.dimensions:
            return False
        return 1 <= score <= 5
