"""Setup script for data quality ML test framework."""
from setuptools import setup, find_packages

setup(
    name="data-quality-ml-test-framework",
    version="1.0.0",
    description="Enterprise-grade test automation framework for data quality and ML pipelines",
    author="Software QA Test Architect",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "pytest>=7.4.3",
        "pytest-html>=4.1.1",
        "pytest-asyncio>=0.21.1",
        "pytest-cov>=4.1.0",
        "great-expectations>=0.18.8",
        "sqlalchemy>=2.0.23",
        "psycopg2-binary>=2.9.9",
        "evidently>=0.4.14",
        "pandas>=2.1.3",
        "numpy>=1.26.2",
        "httpx>=0.25.2",
        "requests>=2.31.0",
        "allure-pytest>=2.13.2",
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0.1",
    ],
)

