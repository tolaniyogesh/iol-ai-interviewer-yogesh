import pytest
from src.assessment import Rubric, DimensionScore, EvidenceCollector

def test_rubric_creation():
    rubric = Rubric(name="Test Rubric", dimensions={}, weights={})
    
    scoring_guide = {
        1: "Poor",
        2: "Below Average",
        3: "Average",
        4: "Good",
        5: "Excellent"
    }
    
    rubric.add_dimension("technical_knowledge", scoring_guide, weight=1.5)
    
    assert "technical_knowledge" in rubric.dimensions
    assert rubric.weights["technical_knowledge"] == 1.5
    assert rubric.get_dimension_description("technical_knowledge", 5) == "Excellent"

def test_weighted_score_calculation():
    rubric = Rubric(name="Test Rubric", dimensions={}, weights={})
    rubric.add_dimension("tech", {}, weight=2.0)
    rubric.add_dimension("comm", {}, weight=1.0)
    
    scores = [
        DimensionScore(dimension_name="tech", score=4, justification="Good"),
        DimensionScore(dimension_name="comm", score=5, justification="Excellent")
    ]
    
    weighted = rubric.calculate_weighted_score(scores)
    expected = (4 * 2.0 + 5 * 1.0) / (2.0 + 1.0)
    
    assert abs(weighted - expected) < 0.01

def test_recommendation():
    rubric = Rubric(name="Test", dimensions={}, weights={})
    
    assert rubric.get_recommendation(4.7) == "Strong Hire"
    assert rubric.get_recommendation(3.8) == "Hire"
    assert rubric.get_recommendation(2.8) == "No Hire"
    assert rubric.get_recommendation(2.0) == "Strong No Hire"

def test_evidence_collector():
    collector = EvidenceCollector()
    
    collector.add_evidence(
        quote="I have 5 years of Python experience",
        dimension="technical_knowledge",
        context="Experience question"
    )
    
    evidence = collector.get_evidence_for_dimension("technical_knowledge")
    assert len(evidence) == 1
    assert evidence[0].quote == "I have 5 years of Python experience"
    
    summary = collector.get_evidence_summary()
    assert summary["total_evidence"] == 1
    assert "technical_knowledge" in summary["dimensions_covered"]
