# Usage Examples

This directory contains example files and demos for the AI Interview Assistant.

## Available Examples

### 1. Demo Script (`run_demo.py`)

Runs a simulated interview to demonstrate the system capabilities.

```bash
python examples/run_demo.py
```

This will:
- Load an interview template
- Create a mock assessment
- Generate a sample report
- Save output to `reports/` directory

### 2. Sample Report (`sample_report.json`)

Example of a complete interview assessment report showing:
- Candidate information
- Overall scores and recommendation
- Dimension-by-dimension assessment
- Notable quotes and evidence
- Follow-up questions

## Running Your First Interview

### Step 1: Start the Web Application

```bash
python web_app_fixed.py
```

### Step 2: Open Browser

Navigate to `http://localhost:5000`

### Step 3: Configure Interview

1. Enter candidate name
2. Select position/template
3. Choose voice or text mode
4. Click "Start Interview"

### Step 4: Conduct Interview

- AI will ask questions from the template
- Respond via voice (microphone) or text
- Interview progresses through sections
- Real-time assessment happens in background

### Step 5: Review Report

- Report automatically generated at end
- Available in `reports/` directory
- View HTML report in browser

## Customizing Interviews

### Create Custom Template

1. Copy an existing template from `templates/interviews/`
2. Modify questions and rubric
3. Save with new name
4. Select in web interface

### Example Template Structure

```yaml
name: "Custom Interview"
position: "Your Position"
duration_minutes: 45

sections:
  - name: "Technical Skills"
    questions:
      - text: "Your question here?"
        dimension: "technical_knowledge"

rubric_dimensions:
  - name: "technical_knowledge"
    weight: 1.5
    scoring_guide:
      1: "Poor"
      5: "Excellent"
```

## Tips for Best Results

1. **Use a quiet environment** - Reduces transcription errors
2. **Speak clearly** - Improves voice recognition
3. **Allow microphone access** - Required for voice mode
4. **Use Chrome/Edge** - Best WebRTC support
5. **Check API quotas** - Ensure Gemini/Azure have available quota

## Troubleshooting

**Voice not working?**
- Check browser microphone permissions
- Try text mode as fallback
- Verify Azure Speech credentials

**Interview not starting?**
- Check console for errors
- Verify all API keys in `.env`
- Ensure template exists

**Report not generating?**
- Check `reports/` directory permissions
- Verify Gemini API quota
- Review console logs

## Support

For more help:
- See main [README.md](../README.md)
- Check [Setup Guide](../docs/SETUP_GUIDE.md)
- Review [Architecture docs](../docs/ARCHITECTURE.md)
