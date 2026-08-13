"""
Data Validation & Quality Rules
Implements: 2.14-2.24 Dataset validation, profiling, and quality assessment
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Any
import json
from datetime import datetime
import sys
sys.path.append(str(Path(__file__).resolve().parents[1]))
from config.settings import VALIDATION_RULES, OUTPUT_DIR


class DataValidator:
    """
    Comprehensive data validation system
    Implements: 2.14 Dataset Intake & Source Validation
    """
    
    def __init__(self, validation_rules: Dict = None):
        self.rules = validation_rules or VALIDATION_RULES
        self.validation_results = []
    
    def validate_schema(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate dataset schema and structure"""
        results = {
            "passed": True,
            "errors": [],
            "warnings": [],
            "info": {}
        }
        
        # Check required columns
        missing_cols = set(self.rules["required_columns"]) - set(df.columns)
        if missing_cols:
            results["passed"] = False
            results["errors"].append(f"Missing required columns: {missing_cols}")
        
        # Check data types
        results["info"]["dtypes"] = df.dtypes.to_dict()
        results["info"]["shape"] = df.shape
        results["info"]["columns"] = list(df.columns)
        
        return results
    
    def validate_numeric_ranges(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate numeric column ranges
        Implements: 2.24 Data Consistency & Validation Rules
        """
        results = {
            "passed": True,
            "violations": []
        }
        
        for col, (min_val, max_val) in self.rules["numeric_ranges"].items():
            if col in df.columns:
                out_of_range = df[
                    (df[col] < min_val) | (df[col] > max_val)
                ].shape[0]
                
                if out_of_range > 0:
                    results["violations"].append({
                        "column": col,
                        "count": out_of_range,
                        "percentage": round(out_of_range / len(df) * 100, 2),
                        "min_allowed": min_val,
                        "max_allowed": max_val,
                        "actual_min": df[col].min(),
                        "actual_max": df[col].max()
                    })
                    results["passed"] = False
        
        return results
    
    def validate_categorical_values(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate categorical column values"""
        results = {
            "passed": True,
            "violations": []
        }
        
        for col, allowed_values in self.rules["categorical_values"].items():
            if col in df.columns:
                invalid_values = set(df[col].dropna().unique()) - set(allowed_values)
                
                if invalid_values:
                    results["violations"].append({
                        "column": col,
                        "invalid_values": list(invalid_values),
                        "allowed_values": allowed_values
                    })
                    results["passed"] = False
        
        return results
    
    def profile_data_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Comprehensive data quality profiling
        Implements: 2.16 Dataset Profiling & Quality Assessment
        """
        profile = {
            "timestamp": datetime.now().isoformat(),
            "row_count": len(df),
            "column_count": len(df.columns),
            "memory_usage_mb": round(df.memory_usage(deep=True).sum() / 1024**2, 2),
            "missing_data": {},
            "duplicates": {},
            "data_types": {},
            "numeric_summary": {},
            "categorical_summary": {}
        }
        
        # Missing data analysis (2.18 Missing Value Detection & Imputation)
        for col in df.columns:
            null_count = df[col].isnull().sum()
            if null_count > 0:
                profile["missing_data"][col] = {
                    "count": int(null_count),
                    "percentage": round(null_count / len(df) * 100, 2)
                }
        
        # Duplicate analysis (2.20 Duplicate Detection & Record Deduplication)
        duplicate_count = df.duplicated().sum()
        profile["duplicates"] = {
            "exact_duplicates": int(duplicate_count),
            "percentage": round(duplicate_count / len(df) * 100, 2) if len(df) > 0 else 0
        }
        
        # Data type summary (2.19 Data Type Enforcement & Standardisation)
        profile["data_types"] = df.dtypes.astype(str).to_dict()
        
        # Numeric column summaries
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            profile["numeric_summary"][col] = {
                "mean": round(df[col].mean(), 2),
                "median": round(df[col].median(), 2),
                "std": round(df[col].std(), 2),
                "min": round(df[col].min(), 2),
                "max": round(df[col].max(), 2),
                "q25": round(df[col].quantile(0.25), 2),
                "q75": round(df[col].quantile(0.75), 2)
            }
        
        # Categorical column summaries
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            value_counts = df[col].value_counts()
            profile["categorical_summary"][col] = {
                "unique_count": int(df[col].nunique()),
                "top_5_values": value_counts.head(5).to_dict()
            }
        
        return profile
    
    def detect_anomalies(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Statistical anomaly detection
        Implements: 2.36 Anomaly Detection & Risk Identification
        """
        anomalies = {
            "timestamp": datetime.now().isoformat(),
            "anomalies_detected": []
        }
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            # Z-score method for outlier detection (2.23)
            mean = df[col].mean()
            std = df[col].std()
            
            if std > 0:
                z_scores = np.abs((df[col] - mean) / std)
                outliers = df[z_scores > 3]
                
                if len(outliers) > 0:
                    anomalies["anomalies_detected"].append({
                        "column": col,
                        "method": "z-score",
                        "threshold": 3.0,
                        "count": len(outliers),
                        "percentage": round(len(outliers) / len(df) * 100, 2),
                        "severity": "HIGH" if len(outliers) / len(df) > 0.05 else "MEDIUM"
                    })
        
        return anomalies
    
    def generate_validation_report(self, df: pd.DataFrame, output_path: Path = None) -> Dict[str, Any]:
        """Generate comprehensive validation report"""
        report = {
            "validation_timestamp": datetime.now().isoformat(),
            "dataset_info": {
                "rows": len(df),
                "columns": len(df.columns)
            },
            "schema_validation": self.validate_schema(df),
            "range_validation": self.validate_numeric_ranges(df),
            "categorical_validation": self.validate_categorical_values(df),
            "data_profile": self.profile_data_quality(df),
            "anomaly_detection": self.detect_anomalies(df)
        }
        
        # Save report if path provided
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            
            print(f"✓ Validation report saved to: {output_path}")
        
        return report


def validate_dataset(file_path: str, rules: Dict = None) -> Dict[str, Any]:
    """
    Main validation function
    Implements: 2.14 Dataset Intake & Source Validation
    """
    print(f"\n{'='*70}")
    print("DATASET VALIDATION & QUALITY ASSESSMENT")
    print(f"{'='*70}\n")
    
    # Load data
    df = pd.read_csv(file_path)
    print(f"✓ Loaded dataset: {file_path}")
    print(f"  Shape: {df.shape}")
    
    # Initialize validator
    validator = DataValidator(rules)
    
    # Generate report
    report_path = OUTPUT_DIR / f"validation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    report = validator.generate_validation_report(df, report_path)
    
    # Print summary
    print(f"\n{'='*70}")
    print("VALIDATION SUMMARY")
    print(f"{'='*70}")
    print(f"Schema Valid: {report['schema_validation']['passed']}")
    print(f"Range Valid: {report['range_validation']['passed']}")
    print(f"Categorical Valid: {report['categorical_validation']['passed']}")
    print(f"Missing Data Fields: {len(report['data_profile']['missing_data'])}")
    print(f"Duplicate Records: {report['data_profile']['duplicates']['exact_duplicates']}")
    print(f"Anomalies Detected: {len(report['anomaly_detection']['anomalies_detected'])}")
    print(f"{'='*70}\n")
    
    return report


if __name__ == "__main__":
    # Example usage
    from config.settings import RAW_DATA_DIR
    
    dataset_path = RAW_DATA_DIR / "deliverypulse_raw.csv"
    report = validate_dataset(dataset_path)
