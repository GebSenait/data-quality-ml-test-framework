# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the root directory:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=telegram_data
DB_USER=postgres
DB_PASSWORD=your_password

API_BASE_URL=http://localhost:8000
API_TIMEOUT=30

VOLUME_ANOMALY_THRESHOLD=0.5
CONFIDENCE_THRESHOLD=0.25
MIN_DETECTION_PERCENTAGE=0.7
```

### 3. Run Tests

```bash
# All tests
pytest -v

# Specific category
pytest -v -m data_quality
pytest -v -m ml
pytest -v -m api
pytest -v -m e2e

# With HTML report
pytest -v --html=reports/test_results.html --self-contained-html
```

### 4. Generate Drift Report

```bash
python monitoring/evidently_report.py
```

## 📊 Test Categories

- **Data Quality**: `data_quality/` - Raw data and warehouse validation
- **ML Tests**: `ml_tests/` - YOLO outputs and drift detection
- **API Tests**: `api_tests/` - FastAPI endpoint validation
- **E2E Tests**: `tests/` - End-to-end pipeline validation

## 🔧 Common Commands

```bash
# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest data_quality/raw_data_tests/test_schema_validation.py -v

# Run with markers
pytest -v -m "data_quality and not warehouse"

# Generate Allure report
pytest --alluredir=reports/allure-results
allure serve reports/allure-results
```

## 📝 Notes

- Tests automatically skip if database tables don't exist
- Ensure PostgreSQL is running for warehouse tests
- Ensure FastAPI service is running for API tests
- Check `.env` configuration if connection issues occur

