# Production Deployment Checklist

Use this checklist before deploying to production.

## Pre-Deployment Checklist

### Configuration
- [ ] .env file created with all required credentials
- [ ] GEMINI_API_KEY configured and tested
- [ ] AZURE_SPEECH_KEY configured and tested
- [ ] AZURE_SPEECH_REGION matches your Azure resource
- [ ] LOG_LEVEL set to WARNING or ERROR for production
- [ ] Debug mode disabled in web_app_fixed.py

### Dependencies
- [ ] All dependencies installed: pip install -r requirements.txt
- [ ] Virtual environment activated
- [ ] Python version 3.9 or higher confirmed

### Directories
- [ ] reports/ directory exists with write permissions
- [ ] recordings/ directory exists with write permissions
- [ ] transcripts/ directory exists with write permissions

### Testing
- [ ] Application starts without errors
- [ ] Web interface accessible at http://localhost:5000
- [ ] Voice input works (microphone access granted)
- [ ] Text input works as fallback
- [ ] Interview completes successfully
- [ ] Report generates correctly
- [ ] Azure Speech API responds correctly
- [ ] Gemini API responds correctly

### Security
- [ ] .env file NOT committed to git (in .gitignore)
- [ ] No API keys hardcoded in source files
- [ ] HTTPS enabled for production deployment
- [ ] CORS configured properly
- [ ] Rate limiting considered
- [ ] Input validation enabled

### Documentation
- [ ] README.md reviewed and accurate
- [ ] SETUP_GUIDE.md reviewed and accurate
- [ ] ARCHITECTURE.md reviewed and accurate
- [ ] All documentation in English
- [ ] No broken links in documentation

## Deployment Steps

### 1. Environment Setup

```bash
# Create production environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Install production server
pip install gunicorn eventlet
```

### 2. Configure Production Settings

Edit web_app_fixed.py for production:

```python
# Change debug mode
if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)  # Set debug=False
```

### 3. Run with Production Server

```bash
# Using Gunicorn with eventlet worker
gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 web_app_fixed:app
```

### 4. Enable HTTPS (Production)

Use a reverse proxy like Nginx:

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://localhost:5000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

## Post-Deployment Verification

### Functional Tests
- [ ] Access web interface via production URL
- [ ] Start a test interview
- [ ] Verify voice input works
- [ ] Verify text input works
- [ ] Complete full interview
- [ ] Verify report generation
- [ ] Check report content accuracy

### Performance Tests
- [ ] Response time acceptable (less than 2 seconds)
- [ ] Audio streaming smooth (no lag)
- [ ] Multiple concurrent users supported
- [ ] Memory usage stable
- [ ] No memory leaks over time

### Monitoring
- [ ] Application logs accessible
- [ ] Error logging working
- [ ] API usage tracking enabled
- [ ] Uptime monitoring configured

## API Quotas

### Gemini API
- **Free Tier**: 60 requests per minute
- **Monitor**: Check usage at Google AI Studio
- **Action**: Upgrade if quota exceeded

### Azure Speech Services
- **Free Tier**: 5 hours per month
- **Monitor**: Check usage in Azure Portal
- **Action**: Upgrade to Standard tier if needed

## Troubleshooting

### Application Won't Start
1. Check Python version: python --version
2. Verify dependencies: pip list
3. Check .env file exists and has correct format
4. Review console logs for errors

### API Errors
1. Verify API keys are correct
2. Check API quotas not exceeded
3. Verify network connectivity
4. Check API service status pages

### Voice Not Working
1. Verify HTTPS enabled (required for microphone access)
2. Check browser permissions
3. Test with different browser
4. Verify Azure Speech credentials

### Reports Not Generating
1. Check reports/ directory permissions
2. Verify Gemini API quota available
3. Check console logs for errors
4. Ensure interview completes fully

## Maintenance

### Daily
- [ ] Check application logs for errors
- [ ] Monitor API usage and quotas
- [ ] Verify application is accessible

### Weekly
- [ ] Review generated reports for quality
- [ ] Check disk space usage
- [ ] Review and archive old reports
- [ ] Update dependencies if needed

### Monthly
- [ ] Review API costs
- [ ] Update documentation if needed
- [ ] Test disaster recovery procedures
- [ ] Review and rotate API keys

## Security Best Practices

1. **Never commit .env file** - Always in .gitignore
2. **Rotate API keys** - Every 90 days minimum
3. **Use HTTPS** - Required for production
4. **Validate input** - Sanitize all user inputs
5. **Rate limiting** - Prevent abuse
6. **Monitor logs** - Watch for suspicious activity
7. **Regular updates** - Keep dependencies current
8. **Backup data** - Regular backups of reports

## Support Contacts

### Azure Support
- Portal: https://portal.azure.com
- Documentation: https://docs.microsoft.com/azure

### Google AI Support
- AI Studio: https://makersuite.google.com
- Documentation: https://ai.google.dev

## Final Sign-Off

Before going live:

- [ ] All checklist items completed
- [ ] Testing completed successfully
- [ ] Documentation reviewed
- [ ] Team trained on system
- [ ] Support procedures documented
- [ ] Rollback plan prepared
- [ ] Monitoring configured
- [ ] Backup procedures tested

**Deployment Date**: _____________

**Deployed By**: _____________

**Verified By**: _____________

---

**Ready for Production**
