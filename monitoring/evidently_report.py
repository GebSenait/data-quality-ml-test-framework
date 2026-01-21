"""Evidently AI drift monitoring and reporting."""
import os
import pandas as pd
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from evidently import ColumnMapping
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset, DataQualityPreset
from config.db_config import db_config


def generate_drift_report():
    """Generate Evidently AI drift report comparing baseline vs current data."""
    
    # Connect to database
    engine = db_config.get_engine()
    
    # Fetch baseline data (older than 7 days)
    baseline_query = """
        SELECT 
            image_category,
            confidence_score,
            detection_date
        FROM yolo_detections
        WHERE detection_date < CURRENT_DATE - INTERVAL '7 days'
        ORDER BY detection_date DESC
        LIMIT 10000
    """
    
    # Fetch current data (last 7 days)
    current_query = """
        SELECT 
            image_category,
            confidence_score,
            detection_date
        FROM yolo_detections
        WHERE detection_date >= CURRENT_DATE - INTERVAL '7 days'
        ORDER BY detection_date DESC
        LIMIT 10000
    """
    
    try:
        baseline_df = pd.read_sql(baseline_query, engine)
        current_df = pd.read_sql(current_query, engine)
        
        if baseline_df.empty or current_df.empty:
            print("Warning: Insufficient data for drift analysis")
            return None
        
        # Prepare data for Evidently
        column_mapping = ColumnMapping()
        column_mapping.categorical_features = ['image_category']
        column_mapping.numerical_features = ['confidence_score']
        column_mapping.datetime_features = ['detection_date']
        
        # Generate report
        report = Report(metrics=[
            DataDriftPreset(),
            DataQualityPreset()
        ])
        
        report.run(
            reference_data=baseline_df,
            current_data=current_df,
            column_mapping=column_mapping
        )
        
        # Save HTML report
        report_path = "monitoring/data_drift_dashboard.html"
        report.save_html(report_path)
        
        print(f"Drift report generated: {report_path}")
        return report_path
        
    except Exception as e:
        print(f"Error generating drift report: {e}")
        return None


if __name__ == "__main__":
    generate_drift_report()

