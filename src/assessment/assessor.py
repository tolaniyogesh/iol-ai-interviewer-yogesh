import json
from typing import List, Dict, Any, Optional
from loguru import logger
from .rubric import Rubric, DimensionScore
from .evidence_collector import EvidenceCollector
from ..llm.base import BaseLLMProvider, Message

class Assessor:
    def __init__(self, llm_provider: BaseLLMProvider, rubric: Rubric):
        self.llm_provider = llm_provider
        self.rubric = rubric
        self.evidence_collector = EvidenceCollector()
        self.dimension_scores: List[DimensionScore] = []
    
    async def assess_response(self, question: str, response: str, dimension: str) -> DimensionScore:
        try:
            scoring_guide = self.rubric.dimensions.get(dimension, {})
            
            prompt = self._create_assessment_prompt(question, response, dimension, scoring_guide)
            
            messages = [
                Message(role="system", content="You are an expert technical interviewer assessing candidate responses."),
                Message(role="user", content=prompt)
            ]
            
            assessment_text = await self.llm_provider.generate(messages)
            
            score_data = self._parse_assessment(assessment_text)
            
            dimension_score = DimensionScore(
                dimension_name=dimension,
                score=score_data["score"],
                justification=score_data["justification"],
                evidence=[response[:200]]
            )
            
            self.dimension_scores.append(dimension_score)
            
            self.evidence_collector.add_evidence(
                quote=response[:200],
                dimension=dimension,
                context=question,
                sentiment=score_data.get("sentiment", "neutral")
            )
            
            logger.info(f"Assessed {dimension}: Score {dimension_score.score}/5")
            return dimension_score
        
        except Exception as e:
            logger.error(f"Error assessing response: {e}")
            raise
    
    async def assess_overall(self, conversation_history: List[Dict[str, str]]) -> Dict[str, Any]:
        try:
            prompt = self._create_overall_assessment_prompt(conversation_history)
            
            messages = [
                Message(role="system", content="You are an expert technical interviewer providing final assessment."),
                Message(role="user", content=prompt)
            ]
            
            assessment_text = await self.llm_provider.generate(messages)
            
            overall_assessment = self._parse_overall_assessment(assessment_text)
            
            weighted_score = self.rubric.calculate_weighted_score(self.dimension_scores)
            recommendation = self.rubric.get_recommendation(weighted_score)
            
            return {
                "weighted_score": weighted_score,
                "recommendation": recommendation,
                "dimension_scores": [score.dict() for score in self.dimension_scores],
                "strengths": overall_assessment.get("strengths", []),
                "concerns": overall_assessment.get("concerns", []),
                "notable_quotes": self.evidence_collector.get_notable_quotes(),
                "follow_up_questions": overall_assessment.get("follow_up_questions", [])
            }
        
        except Exception as e:
            logger.error(f"Error in overall assessment: {e}")
            raise
    
    def _create_assessment_prompt(self, question: str, response: str, dimension: str, scoring_guide: Dict[int, str]) -> str:
        guide_text = "\n".join([f"Score {score}: {desc}" for score, desc in scoring_guide.items()])
        
        return f"""Assess the following interview response for the dimension: {dimension}

Question: {question}

Candidate Response: {response}

Scoring Guide:
{guide_text}

Provide your assessment in the following JSON format:
{{
    "score": <1-5>,
    "justification": "<detailed justification>",
    "sentiment": "<positive/neutral/negative>"
}}"""
    
    def _create_overall_assessment_prompt(self, conversation_history: List[Dict[str, str]]) -> str:
        conversation_text = "\n\n".join([
            f"{msg['role'].upper()}: {msg['content']}"
            for msg in conversation_history
        ])
        
        return f"""Based on the entire interview conversation, provide an overall assessment.

Conversation:
{conversation_text}

Provide your assessment in the following JSON format:
{{
    "strengths": ["strength 1", "strength 2", ...],
    "concerns": ["concern 1", "concern 2", ...],
    "follow_up_questions": ["question 1", "question 2", ...]
}}"""
    
    def _parse_assessment(self, assessment_text: str) -> Dict[str, Any]:
        try:
            assessment_text = assessment_text.strip()
            if assessment_text.startswith("```json"):
                assessment_text = assessment_text[7:]
            if assessment_text.startswith("```"):
                assessment_text = assessment_text[3:]
            if assessment_text.endswith("```"):
                assessment_text = assessment_text[:-3]
            
            assessment_text = assessment_text.strip()
            
            data = json.loads(assessment_text)
            
            if "score" not in data:
                data["score"] = 3
            if "justification" not in data:
                data["justification"] = "Assessment completed"
            
            data["score"] = max(1, min(5, int(data["score"])))
            
            return data
        
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse assessment JSON: {e}. Using default values.")
            return {
                "score": 3,
                "justification": assessment_text,
                "sentiment": "neutral"
            }
    
    def _parse_overall_assessment(self, assessment_text: str) -> Dict[str, Any]:
        try:
            assessment_text = assessment_text.strip()
            if assessment_text.startswith("```json"):
                assessment_text = assessment_text[7:]
            if assessment_text.startswith("```"):
                assessment_text = assessment_text[3:]
            if assessment_text.endswith("```"):
                assessment_text = assessment_text[:-3]
            
            assessment_text = assessment_text.strip()
            
            data = json.loads(assessment_text)
            
            return data
        
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse overall assessment JSON: {e}. Using defaults.")
            return {
                "strengths": ["Assessment completed"],
                "concerns": [],
                "follow_up_questions": []
            }
    
    def get_dimension_scores(self) -> List[DimensionScore]:
        return self.dimension_scores
    
    def get_evidence_summary(self) -> Dict[str, Any]:
        return self.evidence_collector.get_evidence_summary()
    
    def reset(self):
        self.dimension_scores.clear()
        self.evidence_collector.clear()
