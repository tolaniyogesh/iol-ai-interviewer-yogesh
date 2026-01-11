# Contributing to AI Interview Assistant

Thank you for your interest in contributing to the AI Interview Assistant project!

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/ai-interview-assistant.git`
3. Create a branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Run tests: `pytest`
6. Commit your changes: `git commit -m "Add your feature"`
7. Push to your fork: `git push origin feature/your-feature-name`
8. Create a Pull Request

## Development Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest pytest-asyncio pytest-cov black flake8 mypy

# Run tests
pytest

# Format code
black src/ tests/

# Lint code
flake8 src/ tests/
```

## Code Style

- Follow PEP 8 guidelines
- Use type hints where possible
- Write docstrings for all public functions and classes
- Keep functions focused and small
- Use meaningful variable names

## Testing

- Write unit tests for new features
- Ensure all tests pass before submitting PR
- Aim for >80% code coverage
- Include integration tests for complex features

## Pull Request Process

1. Update README.md with details of changes if needed
2. Update documentation in `docs/` if applicable
3. Add tests for new functionality
4. Ensure CI/CD pipeline passes
5. Request review from maintainers

## Reporting Issues

- Use GitHub Issues
- Provide clear description
- Include steps to reproduce
- Add relevant logs or screenshots
- Specify your environment (OS, Python version, etc.)

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Maintain professional communication

Thank you for contributing!
