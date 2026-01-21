# 🧪 Data Quality & ML Test Automation Framework

**Test Automation for Data Engineering & ML Pipelines**

[![CI/CD](https://github.com/yourusername/data-quality-ml-test-framework/workflows/Data%20Quality%20%26%20ML%20Test%20Suite/badge.svg)](https://github.com/yourusername/data-quality-ml-test-framework/actions)
[![Python](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/)
[![pytest](https://img.shields.io/badge/pytest-7.4.3-green.svg)](https://pytest.org/)

## 🎯 Overview

This framework provides comprehensive test automation for data quality, ML model validation, and API correctness in enterprise data pipelines. It bridges **Data Engineering**, **Machine Learning**, and **Quality Assurance** to ensure end-to-end trust in data-driven systems.

### Key Capabilities

- ✅ **Raw Data Quality**: Schema validation, missing value detection, volume anomaly detection
- ✅ **Warehouse Integrity**: Referential integrity, fact metrics, negative value detection
- ✅ **ML Output Validation**: YOLO confidence thresholds, class distribution, detection presence
- ✅ **Drift & Anomaly Detection**: Evidently AI-powered drift monitoring
- ✅ **API Correctness**: FastAPI endpoint validation, response schema checks
- ✅ **End-to-End Trust**: Full pipeline validation (Raw → Warehouse → ML → API)

---

## 🏗️ Architecture

### Test Stack

| Layer | Tool | Justification |
|-------|------|---------------|
| **Test Runner** | pytest | Industry standard, scalable, CI-friendly |
| **Data Quality** | Great Expectations | Best-in-class for data validation & drift |
| **ML Testing** | Evidently AI | Drift, data quality & ML monitoring |
| **API Testing** | pytest + httpx | Async-friendly, FastAPI-native |
| **DB Validation** | SQLAlchemy + pytest | Schema & metric assertions |
| **Reporting** | pytest-html + Allure | Portfolio-grade reports |
| **CI Ready** | GitHub Actions | Recruiter-recognized |

### Project Structure

```
data-quality-ml-test-framework/
├── README.md
├── requirements.txt
├── pytest.ini
├── .env
│
├── config/
│   ├── db_config.py          # Database connection management
│   ├── api_config.py         # API client configuration
│   └── expectations_config.yml  # Great Expectations config
│
├── data_quality/
│   ├── raw_data_tests/       # Raw data validation
│   │   ├── test_schema_validation.py
│   │   ├── test_missing_values.py
│   │   └── test_volume_anomalies.py
│   │
│   └── warehouse_tests/      # Warehouse integrity
│       ├── test_referential_integrity.py
│       ├── test_fact_metrics.py
│       └── test_negative_values.py
│
├── ml_tests/                 # ML validation
│   ├── test_yolo_outputs.py
│   ├── test_confidence_thresholds.py
│   ├── test_class_distribution.py
│   └── drift/
│       └── test_image_feature_drift.py
│
├── api_tests/                # API endpoint tests
│   ├── test_health.py
│   ├── test_top_products.py
│   ├── test_channel_activity.py
│   ├── test_visual_content.py
│   └── test_search.py
│
├── monitoring/
│   ├── evidently_report.py   # Evidently AI drift reports
│   └── data_drift_dashboard.html
│
├── tests/
│   └── test_e2e_trust.py     # End-to-end pipeline validation
│
├── reports/                  # Test reports & coverage
│   ├── test_results.html
│   └── allure-results/
│
└── ci/
    └── github-actions.yml     # CI/CD pipeline
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 12+ (for warehouse tests)
- Access to FastAPI service (for API tests)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/data-quality-ml-test-framework.git
   cd data-quality-ml-test-framework
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env .env
   # Edit .env with your database and API credentials
   ```

### Configuration

Edit `.env` file with your settings:

```env
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=telegram_data
DB_USER=postgres
DB_PASSWORD=your_password

# API Configuration
API_BASE_URL=http://localhost:8000
API_TIMEOUT=30

# Test Configuration
VOLUME_ANOMALY_THRESHOLD=0.5      # 50% change triggers alert
CONFIDENCE_THRESHOLD=0.25         # Minimum YOLO confidence
MIN_DETECTION_PERCENTAGE=0.7      # 70% images must have detections
```

---

## 📊 Test Execution

### Run All Tests

```bash
pytest -v --html=reports/test_results.html
```

### Run by Category

```bash
# Data quality tests only
pytest data_quality/ -v -m data_quality

# ML tests only
pytest ml_tests/ -v -m ml

# API tests only
pytest api_tests/ -v -m api

# E2E tests
pytest tests/ -v -m e2e

# Drift tests
pytest ml_tests/drift/ -v -m drift
```

### Generate Reports

```bash
# HTML report
pytest --html=reports/test_results.html --self-contained-html

# Coverage report
pytest --cov=. --cov-report=html:reports/coverage

# Allure report
pytest --alluredir=reports/allure-results
allure serve reports/allure-results
```

---

## 🧪 Test Categories

### 1. Data Quality Tests

#### Raw Data Validation
- **Schema Validation**: Ensures required columns exist and have correct types
- **Missing Values**: Detects null/empty values in critical fields
- **Volume Anomalies**: Identifies daily message count spikes/drops (>50% threshold)

**Example Assertions:**
- `message_id`, `channel_name`, `message_date` must not be null
- No negative `views` or `forwards`
- No future-dated messages
- Daily volume change < configurable threshold

#### Warehouse Integrity
- **Referential Integrity**: Validates foreign key relationships
- **Fact Metrics**: Ensures aggregations match raw data
- **Negative Values**: Detects invalid negative counts

### 2. ML Testing

#### YOLO Output Validation
- **Confidence Thresholds**: All detections ≥ 0.25 confidence
- **Valid Class Labels**: Categories ∈ {promotional, product_display, lifestyle, other}
- **Detection Presence**: At least 70% of images have ≥1 detection
- **Class Distribution**: No single class dominates >90%

#### Drift Detection
- **Category Distribution Drift**: Detects >10% change in category distribution
- **Confidence Score Drift**: Monitors average confidence changes
- **Evidently AI Reports**: HTML dashboard for drift visualization

### 3. API Testing

#### Endpoint Validation
- **Health Checks**: API availability and status
- **Response Schema**: Validates JSON structure
- **Business Logic**: Ensures API responses match warehouse data
- **Pagination**: Validates limit/offset parameters

**Example Test:**
```python
def test_visual_content_stats(client):
    response = client.get("/api/reports/visual-content")
    assert response.status_code == 200
    data = response.json()
    assert "image_categories" in data
    assert data["image_categories"]["promotional"] >= 0
```

### 4. End-to-End Trust Test

Validates complete data flow:
```
Raw JSON → PostgreSQL → dbt marts → YOLO → API
```

**Checks:**
- Row count consistency across layers
- Metric alignment (warehouse vs API)
- ML enrichment coverage
- Data integrity throughout pipeline

---

## 📈 Monitoring & Reporting

### Evidently AI Drift Dashboard

Generate drift reports:

```bash
python monitoring/evidently_report.py
```

This creates `monitoring/data_drift_dashboard.html` with:
- Image category distribution drift
- Confidence score drift
- Detection count drift
- Data quality metrics

### Test Reports

- **HTML Report**: `reports/test_results.html` (self-contained)
- **Coverage Report**: `reports/coverage/index.html`
- **Allure Report**: `reports/allure-results/` (requires Allure CLI)

---

## 🔄 CI/CD Integration

### GitHub Actions

The framework includes a complete CI/CD pipeline (`.github/workflows/test.yml`):

- **Triggers**: Push, PR, scheduled (daily), manual
- **Services**: PostgreSQL container for testing
- **Steps**:
  1. Install dependencies
  2. Run data quality tests
  3. Run ML tests
  4. Run API tests
  5. Run E2E tests
  6. Generate reports
  7. Upload artifacts

### Local CI Simulation

```bash
# Run full test suite (simulates CI)
pytest -v --cov=. --cov-report=html --html=reports/test_results.html
```

---

## 🎓 Portfolio Value

This framework demonstrates:

1. **Enterprise Test Architecture**: Scalable, maintainable test structure
2. **Data Engineering Expertise**: SQLAlchemy, Great Expectations, warehouse validation
3. **ML Testing Proficiency**: Model validation, drift detection, confidence thresholds
4. **API Testing Skills**: FastAPI, httpx, schema validation
5. **CI/CD Best Practices**: GitHub Actions, automated reporting
6. **Fintech-Grade Anomaly Detection**: Applied to medical/telegram data

### Key Differentiators

- ✅ **Bridges Data + ML + QA**: Rare combination of skills
- ✅ **Production-Ready**: Error handling, skip logic, comprehensive assertions
- ✅ **Portfolio-Grade**: Professional structure, documentation, CI/CD
- ✅ **Recruiter-Recognized**: Industry-standard tools (pytest, Great Expectations, Evidently)

---

## 🛠️ Customization

### Adding New Tests

1. **Data Quality Test**
   ```python
   # data_quality/raw_data_tests/test_custom.py
   @pytest.mark.data_quality
   def test_custom_validation(db_session):
       # Your test logic
   ```

2. **ML Test**
   ```python
   # ml_tests/test_custom_ml.py
   @pytest.mark.ml
   def test_custom_ml_validation(db_session):
       # Your test logic
   ```

3. **API Test**
   ```python
   # api_tests/test_custom_api.py
   @pytest.mark.api
   def test_custom_endpoint(client):
       # Your test logic
   ```

### Configuring Thresholds

Edit `.env`:
```env
VOLUME_ANOMALY_THRESHOLD=0.5      # Adjust anomaly sensitivity
CONFIDENCE_THRESHOLD=0.25         # Adjust ML confidence threshold
MIN_DETECTION_PERCENTAGE=0.7      # Adjust detection coverage requirement
```

---

## 📝 Test Examples

### Data Quality Test
```python
def test_no_negative_views(db_session):
    """Ensure views count is never negative."""
    query = text("""
        SELECT COUNT(*) as negative_count
        FROM fact_messages
        WHERE views < 0
    """)
    result = db_session.execute(query).fetchone()
    assert result.negative_count == 0
```

### ML Test
```python
def test_confidence_scores_above_threshold(db_session, confidence_threshold):
    """Validate all YOLO detections meet minimum confidence threshold."""
    query = text("""
        SELECT COUNT(*) as low_confidence_count
        FROM yolo_detections
        WHERE confidence_score < :threshold
    """)
    result = db_session.execute(query, {"threshold": confidence_threshold}).fetchone()
    assert result.low_confidence_count == 0
```

### API Test
```python
def test_visual_content_stats(client):
    """Test visual content statistics endpoint."""
    response = client.get("/api/reports/visual-content")
    assert response.status_code == 200
    data = response.json()
    assert "image_categories" in data
```

---

## 🐛 Troubleshooting

### Database Connection Issues
- Verify `.env` configuration
- Check PostgreSQL is running
- Test connection: `python -c "from config.db_config import db_config; db_config.test_connection()"`

### API Tests Failing
- Ensure FastAPI service is running
- Verify `API_BASE_URL` in `.env`
- Check API health: `curl http://localhost:8000/health`

### Missing Dependencies
```bash
pip install -r requirements.txt --upgrade
```

### Skip Tests for Missing Tables
Tests automatically skip if tables don't exist (using `pytest.skip()`).

---

## 📚 References

- [pytest Documentation](https://docs.pytest.org/)
- [Great Expectations](https://greatexpectations.io/)
- [Evidently AI](https://www.evidentlyai.com/)
- [SQLAlchemy](https://www.sqlalchemy.org/)
- [httpx](https://www.python-httpx.org/)

---

## 📄 License

MIT License - see LICENSE file for details

---

## 👤 Author

**Software QA Test Architect - Senait Gebreab**  
Enterprise Data & ML Systems

---

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

