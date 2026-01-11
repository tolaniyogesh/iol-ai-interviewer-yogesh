from typing import Dict, Any, List
from datetime import datetime

class ReportFormatter:
    def format_markdown(self, data: Dict[str, Any]) -> str:
        sections = []
        
        sections.append(self._format_header_md(data))
        sections.append(self._format_summary_md(data))
        sections.append(self._format_recommendation_md(data))
        sections.append(self._format_dimension_scores_md(data))
        sections.append(self._format_strengths_concerns_md(data))
        sections.append(self._format_notable_quotes_md(data))
        sections.append(self._format_follow_up_questions_md(data))
        sections.append(self._format_transcript_md(data))
        
        return "\n\n".join(sections)
    
    def _format_header_md(self, data: Dict[str, Any]) -> str:
        return f"""# Interview Assessment Report

**Candidate:** {data.get('candidate_name', 'Unknown')}  
**Position:** {data.get('position', 'Unknown')}  
**Date:** {data.get('interview_date', 'N/A')}  
**Duration:** {data.get('duration_seconds', 0) // 60} minutes

---"""
    
    def _format_summary_md(self, data: Dict[str, Any]) -> str:
        overall = data.get('overall_assessment', {})
        weighted_score = overall.get('weighted_score', 0.0)
        
        return f"""## Overall Summary

**Weighted Score:** {weighted_score:.2f} / 5.0  
**Recommendation:** {overall.get('recommendation', 'No Hire')}"""
    
    def _format_recommendation_md(self, data: Dict[str, Any]) -> str:
        overall = data.get('overall_assessment', {})
        recommendation = overall.get('recommendation', 'No Hire')
        
        recommendation_text = {
            "Strong Hire": "🟢 **Strong Hire** - Exceptional candidate who exceeds expectations",
            "Hire": "🟡 **Hire** - Solid candidate who meets requirements",
            "No Hire": "🟠 **No Hire** - Candidate does not meet requirements",
            "Strong No Hire": "🔴 **Strong No Hire** - Candidate significantly below requirements"
        }
        
        return f"""## Recommendation

{recommendation_text.get(recommendation, recommendation)}"""
    
    def _format_dimension_scores_md(self, data: Dict[str, Any]) -> str:
        overall = data.get('overall_assessment', {})
        dimension_scores = overall.get('dimension_scores', [])
        
        if not dimension_scores:
            return "## Dimension Scores\n\nNo dimension scores available."
        
        lines = ["## Dimension Scores\n"]
        
        for score in dimension_scores:
            dimension = score.get('dimension_name', 'Unknown')
            score_value = score.get('score', 0)
            justification = score.get('justification', 'No justification provided')
            
            stars = "⭐" * score_value + "☆" * (5 - score_value)
            
            lines.append(f"### {dimension}")
            lines.append(f"**Score:** {stars} ({score_value}/5)")
            lines.append(f"**Justification:** {justification}\n")
        
        return "\n".join(lines)
    
    def _format_strengths_concerns_md(self, data: Dict[str, Any]) -> str:
        overall = data.get('overall_assessment', {})
        strengths = overall.get('strengths', [])
        concerns = overall.get('concerns', [])
        
        lines = ["## Key Strengths\n"]
        
        if strengths:
            for strength in strengths:
                lines.append(f"- {strength}")
        else:
            lines.append("- No strengths identified")
        
        lines.append("\n## Areas of Concern\n")
        
        if concerns:
            for concern in concerns:
                lines.append(f"- {concern}")
        else:
            lines.append("- No concerns identified")
        
        return "\n".join(lines)
    
    def _format_notable_quotes_md(self, data: Dict[str, Any]) -> str:
        overall = data.get('overall_assessment', {})
        quotes = overall.get('notable_quotes', [])
        
        if not quotes:
            return "## Notable Quotes\n\nNo notable quotes captured."
        
        lines = ["## Notable Quotes\n"]
        
        for i, quote in enumerate(quotes, 1):
            lines.append(f"{i}. \"{quote}\"")
        
        return "\n".join(lines)
    
    def _format_follow_up_questions_md(self, data: Dict[str, Any]) -> str:
        overall = data.get('overall_assessment', {})
        questions = overall.get('follow_up_questions', [])
        
        if not questions:
            return "## Suggested Follow-up Questions\n\nNo follow-up questions suggested."
        
        lines = ["## Suggested Follow-up Questions\n"]
        
        for i, question in enumerate(questions, 1):
            lines.append(f"{i}. {question}")
        
        return "\n".join(lines)
    
    def _format_transcript_md(self, data: Dict[str, Any]) -> str:
        transcript = data.get('transcript', '')
        
        if not transcript:
            return "## Interview Transcript\n\nNo transcript available."
        
        return f"""## Interview Transcript

```
{transcript}
```"""
    
    def format_html(self, data: Dict[str, Any]) -> str:
        overall = data.get('overall_assessment', {})
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Interview Report - {data.get('candidate_name', 'Unknown')}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #34495e;
            margin-top: 30px;
        }}
        .info-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 15px;
            margin: 20px 0;
        }}
        .info-item {{
            padding: 10px;
            background-color: #ecf0f1;
            border-radius: 4px;
        }}
        .info-label {{
            font-weight: bold;
            color: #7f8c8d;
            font-size: 0.9em;
        }}
        .recommendation {{
            padding: 20px;
            border-radius: 8px;
            margin: 20px 0;
            font-size: 1.2em;
            font-weight: bold;
            text-align: center;
        }}
        .strong-hire {{
            background-color: #d4edda;
            color: #155724;
            border: 2px solid #28a745;
        }}
        .hire {{
            background-color: #fff3cd;
            color: #856404;
            border: 2px solid #ffc107;
        }}
        .no-hire {{
            background-color: #f8d7da;
            color: #721c24;
            border: 2px solid #dc3545;
        }}
        .dimension-score {{
            margin: 15px 0;
            padding: 15px;
            background-color: #f8f9fa;
            border-left: 4px solid #3498db;
            border-radius: 4px;
        }}
        .score-stars {{
            color: #f39c12;
            font-size: 1.2em;
        }}
        ul {{
            line-height: 1.8;
        }}
        .quote {{
            font-style: italic;
            padding: 10px 20px;
            border-left: 3px solid #95a5a6;
            margin: 10px 0;
            background-color: #ecf0f1;
        }}
        .transcript {{
            background-color: #2c3e50;
            color: #ecf0f1;
            padding: 20px;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            white-space: pre-wrap;
            max-height: 400px;
            overflow-y: auto;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Interview Assessment Report</h1>
        
        <div class="info-grid">
            <div class="info-item">
                <div class="info-label">Candidate</div>
                <div>{data.get('candidate_name', 'Unknown')}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Position</div>
                <div>{data.get('position', 'Unknown')}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Date</div>
                <div>{data.get('interview_date', 'N/A')}</div>
            </div>
            <div class="info-item">
                <div class="info-label">Duration</div>
                <div>{data.get('duration_seconds', 0) // 60} minutes</div>
            </div>
        </div>
        
        <h2>Overall Recommendation</h2>
        <div class="recommendation {self._get_recommendation_class(overall.get('recommendation', 'No Hire'))}">
            {overall.get('recommendation', 'No Hire')}
            <br>
            <span style="font-size: 0.8em;">Weighted Score: {overall.get('weighted_score', 0.0):.2f} / 5.0</span>
        </div>
        
        <h2>Dimension Scores</h2>
        {self._format_dimension_scores_html(overall.get('dimension_scores', []))}
        
        <h2>Key Strengths</h2>
        <ul>
            {self._format_list_html(overall.get('strengths', []))}
        </ul>
        
        <h2>Areas of Concern</h2>
        <ul>
            {self._format_list_html(overall.get('concerns', []))}
        </ul>
        
        <h2>Notable Quotes</h2>
        {self._format_quotes_html(overall.get('notable_quotes', []))}
        
        <h2>Suggested Follow-up Questions</h2>
        <ul>
            {self._format_list_html(overall.get('follow_up_questions', []))}
        </ul>
        
        <h2>Interview Transcript</h2>
        <div class="transcript">{data.get('transcript', 'No transcript available.')}</div>
    </div>
</body>
</html>"""
        
        return html
    
    def _get_recommendation_class(self, recommendation: str) -> str:
        if recommendation == "Strong Hire":
            return "strong-hire"
        elif recommendation == "Hire":
            return "hire"
        else:
            return "no-hire"
    
    def _format_dimension_scores_html(self, scores: List[Dict[str, Any]]) -> str:
        if not scores:
            return "<p>No dimension scores available.</p>"
        
        html_parts = []
        for score in scores:
            dimension = score.get('dimension_name', 'Unknown')
            score_value = score.get('score', 0)
            justification = score.get('justification', 'No justification provided')
            
            stars = "⭐" * score_value + "☆" * (5 - score_value)
            
            html_parts.append(f"""
            <div class="dimension-score">
                <strong>{dimension}</strong>
                <div class="score-stars">{stars} ({score_value}/5)</div>
                <p>{justification}</p>
            </div>
            """)
        
        return "\n".join(html_parts)
    
    def _format_list_html(self, items: List[str]) -> str:
        if not items:
            return "<li>None identified</li>"
        return "\n".join([f"<li>{item}</li>" for item in items])
    
    def _format_quotes_html(self, quotes: List[str]) -> str:
        if not quotes:
            return "<p>No notable quotes captured.</p>"
        return "\n".join([f'<div class="quote">"{quote}"</div>' for quote in quotes])
