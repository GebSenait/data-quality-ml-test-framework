# Contributing to Data Quality & ML Test Framework

Thank you for your interest in contributing! This document provides guidelines for contributing to the framework.

## Development Setup

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/data-quality-ml-test-framework.git`
3. Create a virtual environment: `python -m venv venv`
4. Activate it: `source venv/bin/activate` (Windows: `venv\Scripts\activate`)
5. Install dependencies: `pip install -r requirements.txt`
6. Create `.env` file from `.env.example`

## Adding New Tests

### Data Quality Tests

Place in `data_quality/raw_data_tests/` or `data_quality/warehouse_tests/`:

```python
@pytest.mark.data_quality
def test_your_validation(db_session):
    # Your test logic
```

### ML Tests

Place in `ml_tests/`:

```python
@pytest.mark.ml
def test_your_ml_validation(db_session):
    # Your test logic
```

### API Tests

Place in `api_tests/`:

```python
@pytest.mark.api
def test_your_endpoint(client):
    # Your test logic
```

## Code Style

- Follow PEP 8
- Use type hints where appropriate
- Add docstrings to all functions
- Keep functions focused and testable

## Running Tests

Before submitting:

```bash
# Run all tests
pytest -v

# Run specific category
pytest -v -m data_quality

# Check coverage
pytest --cov=. --cov-report=html
```

## Pull Request Process

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Make your changes
3. Add tests for new functionality
4. Ensure all tests pass
5. Update README if needed
6. Submit pull request with clear description

## Test Requirements

- All new tests must have clear docstrings
- Tests should handle missing tables gracefully (use `pytest.skip()`)
- Include assertions with descriptive error messages
- Follow existing test patterns

## Questions?

Open an issue for discussion or questions.

