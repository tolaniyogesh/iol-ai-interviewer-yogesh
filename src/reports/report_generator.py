import json
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
from loguru import logger
from .report_formatter import ReportFormatter

class ReportGenerator:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.formatter = ReportFormatter()
    
    def generate_report(
        self,
        assessment_data: Dict[str, Any],
        candidate_name: str,
        format: str = "json"
    ) -> str:
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_name = candidate_name.replace(" ", "_")
            
            if format == "json":
                output_path = self.output_dir / f"{safe_name}_{timestamp}.json"
                self._generate_json_report(assessment_data, output_path)
            elif format == "markdown":
                output_path = self.output_dir / f"{safe_name}_{timestamp}.md"
                self._generate_markdown_report(assessment_data, output_path)
            elif format == "html":
                output_path = self.output_dir / f"{safe_name}_{timestamp}.html"
                self._generate_html_report(assessment_data, output_path)
            else:
                raise ValueError(f"Unsupported format: {format}")
            
            logger.info(f"Generated report: {output_path}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error generating report: {e}")
            raise
    
    def _generate_json_report(self, data: Dict[str, Any], output_path: Path):
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def _generate_markdown_report(self, data: Dict[str, Any], output_path: Path):
        markdown_content = self.formatter.format_markdown(data)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
    
    def _generate_html_report(self, data: Dict[str, Any], output_path: Path):
        html_content = self.formatter.format_html(data)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def generate_transcript(self, transcript_text: str, candidate_name: str) -> str:
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_name = candidate_name.replace(" ", "_")
            
            transcript_dir = self.output_dir.parent / "transcripts"
            transcript_dir.mkdir(parents=True, exist_ok=True)
            
            output_path = transcript_dir / f"{safe_name}_{timestamp}_transcript.txt"
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(transcript_text)
            
            logger.info(f"Generated transcript: {output_path}")
            return str(output_path)
        
        except Exception as e:
            logger.error(f"Error generating transcript: {e}")
            raise
    
    def generate_summary_report(self, assessment_data: Dict[str, Any]) -> Dict[str, Any]:
        overall = assessment_data.get("overall_assessment", {})
        
        summary = {
            "candidate": assessment_data.get("candidate_name", "Unknown"),
            "position": assessment_data.get("position", "Unknown"),
            "date": assessment_data.get("interview_date", ""),
            "duration_minutes": assessment_data.get("duration_seconds", 0) // 60,
            "recommendation": overall.get("recommendation", "No Hire"),
            "weighted_score": overall.get("weighted_score", 0.0),
            "key_strengths": overall.get("strengths", [])[:3],
            "key_concerns": overall.get("concerns", [])[:3],
        }
        
        return summary
