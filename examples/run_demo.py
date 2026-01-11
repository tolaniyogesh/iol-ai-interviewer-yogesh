#!/usr/bin/env python3
"""
Demo script for AI Interview Assistant

This script demonstrates how to use the AI Interview Assistant programmatically.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import Settings, TemplateLoader
from src.llm import LLMFactory
from src.assessment import Rubric
from src.reports import ReportGenerator

async def demo_assessment():
    """Demonstrate the assessment framework without a live interview."""
    
    print("=" * 80)
    print("AI Interview Assistant - Demo Mode")
    print("=" * 80)
    print()
    
    settings = Settings.from_env()
    settings.ensure_directories()
    
    print("1. Loading interview template...")
    template_loader = TemplateLoader(settings.storage.templates_dir)
    template = template_loader.load_interview_template("backend-engineer")
    print(f"   ✓ Loaded template: {template.name}")
    print(f"   ✓ Position: {template.position}")
    print(f"   ✓ Duration: {template.duration_minutes} minutes")
    print(f"   ✓ Sections: {len(template.sections)}")
    print()
    
    print("2. Building rubric...")
    rubric = Rubric(name=template.name, dimensions={}, weights={})
    for dim in template.rubric_dimensions:
        rubric.add_dimension(dim.name, dim.scoring_guide, dim.weight)
    print(f"   ✓ Dimensions: {', '.join(rubric.list_dimensions())}")
    print()
    
    print("3. Creating mock assessment data...")
    mock_assessment = {
        "candidate_name": "Demo Candidate",
        "position": template.position,
        "interview_date": "2024-01-09T10:30:00",
        "duration_seconds": 3420,
        "overall_assessment": {
            "weighted_score": 4.2,
            "recommendation": "Hire",
            "dimension_scores": [
                {
                    "dimension_name": "technical_knowledge",
                    "score": 4,
                    "justification": "Strong technical knowledge demonstrated",
                    "evidence": ["Sample evidence 1"],
                    "timestamp": "2024-01-09T10:35:00"
                },
                {
                    "dimension_name": "problem_solving",
                    "score": 5,
                    "justification": "Exceptional problem-solving skills",
                    "evidence": ["Sample evidence 2"],
                    "timestamp": "2024-01-09T10:45:00"
                }
            ],
            "strengths": [
                "Strong technical foundation",
                "Excellent problem-solving",
                "Clear communication"
            ],
            "concerns": [
                "Limited experience with some newer technologies"
            ],
            "notable_quotes": [
                "I believe in writing clean, maintainable code..."
            ],
            "follow_up_questions": [
                "Can you describe your experience with microservices?"
            ]
        },
        "transcript": "ASSISTANT: Hello! Welcome to the interview...\nUSER: Thank you for having me..."
    }
    print("   ✓ Mock assessment created")
    print()
    
    print("4. Generating reports...")
    report_generator = ReportGenerator(settings.storage.reports_dir)
    
    json_report = report_generator.generate_report(
        mock_assessment, "Demo_Candidate", format="json"
    )
    print(f"   ✓ JSON report: {json_report}")
    
    md_report = report_generator.generate_report(
        mock_assessment, "Demo_Candidate", format="markdown"
    )
    print(f"   ✓ Markdown report: {md_report}")
    
    html_report = report_generator.generate_report(
        mock_assessment, "Demo_Candidate", format="html"
    )
    print(f"   ✓ HTML report: {html_report}")
    print()
    
    print("=" * 80)
    print("Demo completed successfully!")
    print("=" * 80)
    print()
    print("Next steps:")
    print("1. Configure your API keys in .env file")
    print("2. Start the web application: python web_app_fixed.py")
    print("3. Open http://localhost:5000 in your browser")
    print()

if __name__ == "__main__":
    asyncio.run(demo_assessment())
