"""
Anomaly Detection Module - Identifies unusual patterns and outliers
"""
import pandas as pd
import numpy as np
from typing import Dict, List
from scipy import stats
import logging

logger = logging.getLogger(__name__)


class AnomalyDetector:
    """Detects anomalies and outliers in Aadhaar data"""
    
    def __init__(self, data_processor):
        self.dp = data_processor
        
    def detect_all_anomalies(self, threshold: float = 2.5) -> Dict:
        """Run all anomaly detection methods"""
        anomalies = {}
        
        try:
            anomalies['state_anomalies'] = self.detect_state_anomalies(threshold)
        except Exception as e:
            logger.error(f"State anomaly detection failed: {e}")
            anomalies['state_anomalies'] = None
            
        try:
            anomalies['temporal_anomalies'] = self.detect_temporal_anomalies(threshold)
        except Exception as e:
            logger.error(f"Temporal anomaly detection failed: {e}")
            anomalies['temporal_anomalies'] = None
            
        try:
            anomalies['district_anomalies'] = self.detect_district_anomalies(threshold)
        except Exception as e:
            logger.error(f"District anomaly detection failed: {e}")
            anomalies['district_anomalies'] = None
            
        return anomalies
    
    def detect_state_anomalies(self, threshold: float = 2.5) -> List[Dict]:
        """Detect states with anomalous enrollment/update patterns using Z-score"""
        if self.dp.merged_data is None:
            return []
            
        state_summary = self.dp.get_state_summary()
        numeric_cols = state_summary.select_dtypes(include=[np.number]).columns
        state_summary['total_activity'] = state_summary[numeric_cols].sum(axis=1)
        
        # Calculate Z-scores
        mean = state_summary['total_activity'].mean()
        std = state_summary['total_activity'].std()
        state_summary['z_score'] = (state_summary['total_activity'] - mean) / std
        
        # Find anomalies
        anomalies = state_summary[abs(state_summary['z_score']) > threshold]
        
        result = []
        for _, row in anomalies.iterrows():
            result.append({
                'state': row['state'],
                'total_activity': float(row['total_activity']),
                'z_score': float(row['z_score']),
                'severity': 'high' if abs(row['z_score']) > 3 else 'medium',
                'type': 'spike' if row['z_score'] > 0 else 'drop',
                'deviation_percentage': float(abs((row['total_activity'] - mean) / mean * 100))
            })
            
        return result
    
    def detect_temporal_anomalies(self, threshold: float = 2.5) -> List[Dict]:
        """Detect unusual spikes or drops in monthly data"""
        if self.dp.merged_data is None:
            return []
            
        temporal_data = self.dp.get_temporal_data()
        
        # Calculate month-over-month change
        numeric_cols = temporal_data.select_dtypes(include=[np.number]).columns
        temporal_data['total'] = temporal_data[numeric_cols].sum(axis=1)
        temporal_data['pct_change'] = temporal_data['total'].pct_change() * 100
        
        # Find anomalies
        mean_change = temporal_data['pct_change'].mean()
        std_change = temporal_data['pct_change'].std()
        temporal_data['z_score'] = (temporal_data['pct_change'] - mean_change) / std_change
        
        anomalies = temporal_data[abs(temporal_data['z_score']) > threshold]
        
        result = []
        for _, row in anomalies.iterrows():
            result.append({
                'month': str(row['month']),
                'total_activity': float(row['total']),
                'change_percentage': float(row['pct_change']),
                'z_score': float(row['z_score']),
                'type': 'surge' if row['pct_change'] > 0 else 'decline'
            })
            
        return result
    
    def detect_district_anomalies(self, threshold: float = 2.5) -> List[Dict]:
        """Detect districts with unusual patterns"""
        if self.dp.merged_data is None:
            return []
            
        district_data = self.dp.get_district_data()
        numeric_cols = district_data.select_dtypes(include=[np.number]).columns
        district_data['total_activity'] = district_data[numeric_cols].sum(axis=1)
        
        # Calculate IQR-based outliers
        Q1 = district_data['total_activity'].quantile(0.25)
        Q3 = district_data['total_activity'].quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - (threshold * IQR)
        upper_bound = Q3 + (threshold * IQR)
        
        anomalies = district_data[
            (district_data['total_activity'] < lower_bound) | 
            (district_data['total_activity'] > upper_bound)
        ]
        
        result = []
        for _, row in anomalies.iterrows():
            result.append({
                'state': row['state'],
                'district': row['district'],
                'total_activity': float(row['total_activity']),
                'type': 'high' if row['total_activity'] > upper_bound else 'low',
                'deviation_from_median': float(row['total_activity'] - district_data['total_activity'].median())
            })
            
        # Limit to top 20 anomalies
        result = sorted(result, key=lambda x: abs(x['deviation_from_median']), reverse=True)[:20]
        
        return result
