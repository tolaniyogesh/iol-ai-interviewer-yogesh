import yaml
from pathlib import Path
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class RubricDimension(BaseModel):
    name: str
    description: str
    weight: float = 1.0
    scoring_guide: Dict[int, str] = Field(default_factory=dict)

class InterviewTemplate(BaseModel):
    name: str
    position: str
    description: str
    duration_minutes: int = 60
    sections: List[Dict[str, Any]] = Field(default_factory=list)
    rubric_dimensions: List[RubricDimension] = Field(default_factory=list)
    opening_statement: Optional[str] = None
    closing_statement: Optional[str] = None

class TemplateLoader:
    def __init__(self, templates_dir: Path):
        self.templates_dir = templates_dir
        self.interviews_dir = templates_dir / "interviews"
        self.rubrics_dir = templates_dir / "rubrics"

    def load_interview_template(self, template_name: str) -> InterviewTemplate:
        template_path = self.interviews_dir / f"{template_name}.yaml"
        if not template_path.exists():
            raise FileNotFoundError(f"Interview template not found: {template_path}")
        
        with open(template_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        return InterviewTemplate(**data)

    def load_rubric(self, rubric_name: str) -> List[RubricDimension]:
        rubric_path = self.rubrics_dir / f"{rubric_name}.yaml"
        if not rubric_path.exists():
            raise FileNotFoundError(f"Rubric not found: {rubric_path}")
        
        with open(rubric_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        return [RubricDimension(**dim) for dim in data.get('dimensions', [])]

    def list_templates(self) -> List[str]:
        if not self.interviews_dir.exists():
            return []
        return [f.stem for f in self.interviews_dir.glob("*.yaml")]

    def list_rubrics(self) -> List[str]:
        if not self.rubrics_dir.exists():
            return []
        return [f.stem for f in self.rubrics_dir.glob("*.yaml")]
