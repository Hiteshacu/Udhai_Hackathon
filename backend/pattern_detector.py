"""
Pattern Detection Module - Identifies recurring patterns in Aadhaar data
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class PatternDetector:
    """Detects patterns in Aadhaar enrollment and update data"""
    
    def __init__(self, data_processor):
        self.dp = data_processor
        
    def detect_all_patterns(self) -> Dict:
        """Run all pattern detection algorithms"""
        patterns = {}
        
        try:
            patterns['urban_rural'] = self.detect_urban_rural_patterns()
        except Exception as e:
            logger.error(f"Urban/rural pattern detection failed: {e}")
            patterns['urban_rural'] = None
            
        try:
            patterns['age_groups'] = self.detect_age_group_patterns()
        except Exception as e:
            logger.error(f"Age group pattern detection failed: {e}")
            patterns['age_groups'] = None
            
        try:
            patterns['geographic'] = self.detect_geographic_clusters()
        except Exception as e:
            logger.error(f"Geographic clustering failed: {e}")
            patterns['geographic'] = None
            
        try:
            patterns['update_types'] = self.detect_update_type_patterns()
        except Exception as e:
            logger.error(f"Update type pattern detection failed: {e}")
            patterns['update_types'] = None
            
        return patterns
    
    def detect_urban_rural_patterns(self) -> Dict:
        """
        Detect differences between urban and rural areas
        Note: This is a simplified implementation. 
        Real implementation would need urban/rural classification in data.
        """
        if self.dp.merged_data is None:
            return None
            
        # For now, we'll use district population as proxy
        # Districts with pincode starting with high numbers tend to be more urban
        data = self.dp.merged_data.copy()
        
        # Simplified heuristic: larger enrollment numbers suggest urban areas
        district_summary = self.dp.get_district_data()
        
        # Calculate total enrollments and updates per district
        bio_cols = [col for col in district_summary.columns if col.startswith('bio_')]
        demo_cols = [col for col in district_summary.columns if col.startswith('demo_')]
        enrol_cols = [col for col in district_summary.columns if col.startswith('enrol_')]
        
        district_summary['total_bio'] = district_summary[bio_cols].sum(axis=1)
        district_summary['total_demo'] = district_summary[demo_cols].sum(axis=1)
        district_summary['total_enrol'] = district_summary[enrol_cols].sum(axis=1)
        
        # Top 30% by enrollment are "urban", bottom 70% are "rural"
        urban_threshold = district_summary['total_enrol'].quantile(0.70)
        
        urban_data = district_summary[district_summary['total_enrol'] >= urban_threshold]
        rural_data = district_summary[district_summary['total_enrol'] < urban_threshold]
        
        urban_bio_avg = urban_data['total_bio'].mean()
        rural_bio_avg = rural_data['total_bio'].mean()
        urban_demo_avg = urban_data['total_demo'].mean()
        rural_demo_avg = rural_data['total_demo'].mean()
        urban_enrol_avg = urban_data['total_enrol'].mean()
        rural_enrol_avg = rural_data['total_enrol'].mean()
        
        return {
            'urban_count': len(urban_data),
            'rural_count': len(rural_data),
            'urban_biometric_avg': float(urban_bio_avg),
            'rural_biometric_avg': float(rural_bio_avg),
            'urban_demographic_avg': float(urban_demo_avg),
            'rural_demographic_avg': float(rural_demo_avg),
            'urban_enrollment_avg': float(urban_enrol_avg),
            'rural_enrollment_avg': float(rural_enrol_avg),
            'bio_ratio': float(urban_bio_avg / rural_bio_avg) if rural_bio_avg > 0 else None,
            'demo_ratio': float(urban_demo_avg / rural_demo_avg) if rural_demo_avg > 0 else None,
            'enrol_ratio': float(urban_enrol_avg / rural_enrol_avg) if rural_enrol_avg > 0 else None,
            'insight': self._generate_urban_rural_insight(urban_bio_avg, rural_bio_avg, 
                                                          urban_demo_avg, rural_demo_avg,
                                                          urban_enrol_avg, rural_enrol_avg)
        }
    
    def detect_age_group_patterns(self) -> Dict:
        """Detect patterns across different age groups"""
        if self.dp.merged_data is None:
            return None
            
        data = self.dp.merged_data.copy()
        
        # Find age-related columns
        age_cols = [col for col in data.columns if 'age' in col.lower()]
        
        if not age_cols:
            return {'error': 'No age group data found'}
        
        # Aggregate by age groups
        age_summary = {}
        for col in age_cols:
            total = data[col].sum()
            age_summary[col] = {
                'total': float(total),
                'percentage': float(total / data[age_cols].sum().sum() * 100) if data[age_cols].sum().sum() > 0 else 0
            }
        
        # Find dominant age group
        dominant_group = max(age_summary.items(), key=lambda x: x[1]['total'])
        
        return {
            'age_groups': age_summary,
            'dominant_group': dominant_group[0],
            'dominant_percentage': dominant_group[1]['percentage'],
            'insight': f"The {dominant_group[0].replace('_', ' ')} accounts for {dominant_group[1]['percentage']:.1f}% of all Aadhaar activity"
        }
    
    def detect_geographic_clusters(self) -> Dict:
        """Identify geographic hotspots and cold zones"""
        if self.dp.merged_data is None:
            return None
            
        state_summary = self.dp.get_state_summary()
        
        # Calculate total activity per state
        numeric_cols = state_summary.select_dtypes(include=[np.number]).columns
        state_summary['total_activity'] = state_summary[numeric_cols].sum(axis=1)
        
        # Identify hotspots (top 25%) and cold zones (bottom 25%)
        hot_threshold = state_summary['total_activity'].quantile(0.75)
        cold_threshold = state_summary['total_activity'].quantile(0.25)
        
        hotspots = state_summary[state_summary['total_activity'] >= hot_threshold]
        cold_zones = state_summary[state_summary['total_activity'] <= cold_threshold]
        
        return {
            'hotspots': hotspots[['state', 'total_activity']].to_dict('records'),
            'cold_zones': cold_zones[['state', 'total_activity']].to_dict('records'),
            'national_avg': float(state_summary['total_activity'].mean()),
            'national_median': float(state_summary['total_activity'].median()),
            'insight': f"Top performing states are {', '.join(hotspots['state'].head(3).tolist())}"
        }
    
    def detect_update_type_patterns(self) -> Dict:
        """Compare biometric vs demographic update patterns"""
        if self.dp.merged_data is None:
            return None
            
        data = self.dp.merged_data.copy()
        
        # Sum all biometric and demographic columns
        bio_cols = [col for col in data.columns if col.startswith('bio_')]
        demo_cols = [col for col in data.columns if col.startswith('demo_')]
        
        total_bio = data[bio_cols].sum().sum()
        total_demo = data[demo_cols].sum().sum()
        total_updates = total_bio + total_demo
        
        bio_percentage = (total_bio / total_updates * 100) if total_updates > 0 else 0
        demo_percentage = (total_demo / total_updates * 100) if total_updates > 0 else 0
        
        # Find which states prefer which type
        state_data = self.dp.get_state_summary()
        state_data['bio_total'] = state_data[[col for col in state_data.columns if col.startswith('bio_')]].sum(axis=1)
        state_data['demo_total'] = state_data[[col for col in state_data.columns if col.startswith('demo_')]].sum(axis=1)
        state_data['bio_preference'] = state_data['bio_total'] / (state_data['bio_total'] + state_data['demo_total'])
        
        top_bio_states = state_data.nlargest(5, 'bio_preference')[['state', 'bio_preference']]
        top_demo_states = state_data.nsmallest(5, 'bio_preference')[['state', 'bio_preference']]
        
        return {
            'total_biometric': float(total_bio),
            'total_demographic': float(total_demo),
            'biometric_percentage': float(bio_percentage),
            'demographic_percentage': float(demo_percentage),
            'top_biometric_states': top_bio_states.to_dict('records'),
            'top_demographic_states': top_demo_states.to_dict('records'),
            'insight': f"Biometric updates account for {bio_percentage:.1f}% of all updates, while demographic updates are {demo_percentage:.1f}%"
        }
    
    def _generate_urban_rural_insight(self, urban_bio, rural_bio, urban_demo, rural_demo, urban_enrol, rural_enrol) -> str:
        """Generate natural language insight about urban/rural patterns"""
        insights = []
        
        if urban_bio > rural_bio * 1.5:
            ratio = urban_bio / rural_bio
            insights.append(f"Urban areas show {ratio:.1f}x higher biometric updates")
        elif rural_bio > urban_bio * 1.5:
            ratio = rural_bio / urban_bio
            insights.append(f"Rural areas show {ratio:.1f}x higher biometric updates")
            
        if urban_enrol < rural_enrol * 1.2:
            insights.append("Fresh enrollments are predominantly in rural regions")
        elif urban_enrol > rural_enrol * 1.2:
            insights.append("Urban areas lead in fresh enrollments")
            
        return ". ".join(insights) if insights else "Urban and rural patterns are similar"
