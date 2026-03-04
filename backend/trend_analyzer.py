"""
Trend Analyzer - Identifies patterns and trends in Aadhaar data
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)


class TrendAnalyzer:
    """Analyzes data to identify trends and patterns"""
    
    def __init__(self, data_processor, gemini_analyzer=None):
        self.dp = data_processor
        self.gemini = gemini_analyzer
    
    def discover_all_trends(self) -> Dict:
        """
        Analyze entire dataset and discover all trends, patterns, and anomalies.
        This is the main method called by the AI Discover button.
        
        Returns:
            Dict with patterns, anomalies, insights, and recommendations
        """
        logger.info("Starting comprehensive AI trend analysis...")
        
        if self.dp.merged_data is None or self.dp.merged_data.empty:
            return {'success': False, 'error': 'No data available for analysis'}
        
        try:
            # Detect all patterns
            patterns = []
            patterns.append(self._analyze_state_performance())
            patterns.extend(self._analyze_age_patterns())
            patterns.append(self._analyze_district_variation())
            
            # Remove None values
            patterns = [p for p in patterns if p is not None]
            
            # Detect anomalies
            anomalies = self._detect_statistical_anomalies()
            
            # Generate AI insights
            insights = self._generate_ai_insights(patterns, anomalies)
            
            total_trends = len(patterns) + len(anomalies) + len(insights)
            
            logger.info(f"Discovered {total_trends} trends: {len(patterns)} patterns, {len(anomalies)} anomalies, {len(insights)} insights")
            
            return {
                'success': True,
                'total_trends': total_trends,
                'categories': {
                    'patterns': patterns,
                    'anomalies': anomalies,
                    'insights': insights
                }
            }
        except Exception as e:
            logger.error(f"Error in trend discovery: {e}")
            return {'success': False, 'error': str(e)}
    
    def _analyze_state_performance(self) -> Dict:
        """Analyze state-level enrollment performance"""
        try:
            enrol_cols = [c for c in self.dp.merged_data.columns if c.startswith('enrol_age_')]
            if not enrol_cols:
                return None
            
            # Calculate state totals
            state_totals = self.dp.merged_data.groupby('state')[enrol_cols].sum()
            state_totals['total'] = state_totals.sum(axis=1)
            state_totals = state_totals.sort_values('total', ascending=False)
            
            top_5 = state_totals.head(5)
            bottom_5 = state_totals.tail(5)
            
            bottom_avg = bottom_5['total'].mean()
            top_avg = top_5['total'].mean()
            
            # Avoid division by zero
            if bottom_avg > 0:
                gap_percent = ((top_avg - bottom_avg) / bottom_avg * 100)
            else:
                gap_percent = 100.0  # Default if bottom is zero
            
            return {
                'id': 'state_performance_gap',
                'type': 'pattern',
                'category': 'geographic',
                'title': 'State Performance Disparity',
                'description': f'Top 5 states have {gap_percent:.1f}% higher enrollment than bottom 5 states',
                'severity': 'high' if gap_percent > 50 else 'medium',
                'affected_count': len(state_totals),
                'visualization': {
                    'type': 'state_comparison',
                    'data': {
                        'top_states': top_5.index.tolist(),
                        'bottom_states': bottom_5.index.tolist(),
                        'all_states': {k: int(v) for k, v in state_totals['total'].to_dict().items()}
                    }
                },
                'recommendation': 'Study best practices from top-performing states and implement in lower-performing regions'
            }
        except Exception as e:
            logger.error(f"Error analyzing state performance: {e}")
            return None
    
    def _analyze_age_patterns(self) -> List[Dict]:
        """Analyze age group enrollment patterns"""
        patterns = []
        try:
            age_cols = {
                'Children (0-5)': 'enrol_age_0_5',
                'Children (5-17)': 'enrol_age_5_17',
                'Adults (18+)': 'enrol_age_18_greater'
            }
            
            available = {k: v for k, v in age_cols.items() if v in self.dp.merged_data.columns}
            if len(available) < 2:
                return patterns
            
            # Aggregate by state for visualization
            state_agg = self.dp.merged_data.groupby('state')[list(available.values())].sum()
            national_totals = state_agg.sum()
            
            min_group = national_totals.idxmin()
            max_group = national_totals.idxmax()
            
            # Map back to display names
            col_to_name = {v: k for k, v in available.items()}
            min_name = col_to_name[min_group]
            max_name = col_to_name[max_group]
            
            min_val = national_totals[min_group]
            max_val = national_totals[max_group]
            
            gap_percent = ((max_val - min_val) / min_val * 100) if min_val > 0 else 0
            
            if gap_percent > 20:
                # Prepare state-level data for map
                state_data = state_agg[max_group].to_dict()
                
                patterns.append({
                    'id': 'age_group_disparity',
                    'type': 'pattern',
                    'category': 'demographic',
                    'title': 'Age Group Enrollment Gap',
                    'description': f'{max_name} has {gap_percent:.1f}% more enrollments than {min_name}',
                    'severity': 'high' if gap_percent > 50 else 'medium',
                    'affected_count': len(state_agg),
                    'visualization': {
                        'type': 'age_distribution',
                        'data': {
                            'dominant_group': max_name,
                            'gap_percent': gap_percent,
                            'state_data': {k: int(v) for k, v in state_data.items()}
                        }
                    },
                    'recommendation': f'Focus enrollment campaigns on {min_group} demographic'
                })
        except Exception as e:
            logger.error(f"Error analyzing age patterns: {e}")
        
        return patterns
    
    def _analyze_district_variation(self) -> Dict:
        """Analyze district-level variation using aggregated data"""
        try:
            enrol_cols = [c for c in self.dp.merged_data.columns if c.startswith('enrol_age_')]
            if not enrol_cols:
                return None
            
            # Aggregate by district first
            district_agg = self.dp.merged_data.groupby(['state', 'district'])[enrol_cols].sum()
            district_agg['total_enrol'] = district_agg.sum(axis=1)
            district_agg = district_agg.reset_index()
            
            mean_enrol = district_agg['total_enrol'].mean()
            std_enrol = district_agg['total_enrol'].std()
            
            high_districts = district_agg[district_agg['total_enrol'] > mean_enrol + std_enrol]
            low_districts = district_agg[district_agg['total_enrol'] < mean_enrol - std_enrol]
            
            return {
                'id': 'district_variation',
                'type': 'pattern',
                'category': 'geographic',
                'title': 'District-Level Performance Variation',
                'description': f'{len(high_districts)} districts significantly above average',
                'severity': 'medium',
                'affected_count': len(high_districts) + len(low_districts),
                'visualization': {
                    'type': 'district_heatmap',
                    'data': {
                        'high_districts': high_districts[['state', 'district']].head(10).to_dict('records'),
                        'low_districts': low_districts[['state', 'district']].head(10).to_dict('records')
                    }
                },
                'recommendation': 'Investigate success factors in high-performing districts for replication'
            }
        except Exception as e:
            logger.error(f"Error analyzing district variation: {e}")
            return None
    
    def _detect_statistical_anomalies(self) -> List[Dict]:
        """Detect statistical anomalies using aggregated district data"""
        anomalies = []
        try:
            from scipy import stats
            
            enrol_cols = [c for c in self.dp.merged_data.columns if c.startswith('enrol_age_')]
            if not enrol_cols:
                return anomalies
            
            # Aggregate by district
            district_agg = self.dp.merged_data.groupby(['state', 'district'])[enrol_cols].sum()
            district_agg['total_enrol'] = district_agg.sum(axis=1)
            district_agg = district_agg.reset_index()
            
            # Use z-score on AGGREGATED totals
            z_scores = np.abs(stats.zscore(district_agg['total_enrol']))
            
            # Filter significant outliers (> 3 std dev)
            outlier_indices = np.where(z_scores > 3)[0]
            
            # Sort by z-score and take top 5 unique districts
            sorted_indices = sorted(outlier_indices, key=lambda i: z_scores[i], reverse=True)[:5]
            
            for idx in sorted_indices:
                row = district_agg.iloc[idx]
                z_score = z_scores[idx]
                mean_val = district_agg['total_enrol'].mean()
                
                is_positive = row['total_enrol'] > mean_val
                
                anomalies.append({
                    'id': f'anomaly_{row["state"]}_{row["district"]}'.replace(' ', '_'),
                    'type': 'anomaly',
                    'category': 'statistical',
                    'title': f'{"Exceptional" if is_positive else "Low"} Enrollment: {row["district"]}',
                    'description': f'{row["district"]}, {row["state"]} is {z_score:.1f} standard deviations {"above" if is_positive else "below"} average',
                    'severity': 'high',
                    'visualization': {
                        'type': 'anomaly_highlight',
                        'data': {
                            'state': row['state'],
                            'district': row['district'],
                            'value': int(row['total_enrol']),
                            'is_positive': 'positive' if is_positive else 'negative'
                        }
                    },
                    'recommendation': f'Investigate {"success factors" if is_positive else "barriers"} in {row["district"]}'
                })
        except Exception as e:
            logger.error(f"Error detecting anomalies: {e}")
        
        return anomalies
    
    def _generate_ai_insights(self, patterns: List[Dict], anomalies: List[Dict]) -> List[Dict]:
        """Use Gemini to generate actionable insights"""
        insights = []
        
        if not self.gemini or not hasattr(self.gemini, 'model') or not self.gemini.model:
            logger.warning("Gemini not available, generating basic insights")
            return self._generate_basic_insights(patterns, anomalies)
        
        try:
            summary = f"""Aadhaar Enrollment Analysis:

Patterns: {len(patterns)}
{chr(10).join([f"- {p['title']}" for p in patterns[:3]])}

Anomalies: {len(anomalies)}
{chr(10).join([f"- {a['title']}" for a in anomalies[:2]])}

Generate 2-3 key actionable insights for policymakers. Format:
Title: [insight]
Recommendation: [action]"""
            
            response = self.gemini.model.generate_content(summary)
            # Parse response into structured insights
            insights = self._parse_gemini_insights(response.text)
            
        except Exception as e:
            logger.error(f"Error generating AI insights: {e}")
            insights = self._generate_basic_insights(patterns, anomalies)
        
        return insights[:3]
    
    def _generate_basic_insights(self, patterns: List[Dict], anomalies: List[Dict]) -> List[Dict]:
        """Generate basic insights without Gemini"""
        insights = []
        
        if patterns:
            insights.append({
                'id': 'insight_patterns',
                'type': 'insight',
                'category': 'summary',
                'title': 'Multiple Performance Gaps Identified',
                'description': f'Analysis reveals {len(patterns)} distinct patterns requiring attention',
                'severity': 'medium',
                'recommendation': 'Prioritize addressing high-severity patterns first'
            })
        
        if anomalies:
            insights.append({
                'id': 'insight_anomalies',
                'type': 'insight',
                'category': 'summary',
                'title': 'Statistical Outliers Detected',
                'description': f'{len(anomalies)} districts show unusual enrollment patterns',
                'severity': 'medium',
                'recommendation': 'Investigate both positive and negative outliers for learnings'
            })
        
        return insights
    
    def _parse_gemini_insights(self, text: str) -> List[Dict]:
        """Parse Gemini response into structured insights"""
        insights = []
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        
        current = None
        for line in lines:
            if line.lower().startswith('title:') or (line[0].isdigit() and '. ' in line):
                if current:
                    insights.append(current)
                title = line.split(':', 1)[1].strip() if ':' in line else line.strip('0123456789. ')
                current = {
                    'id': f'insight_{len(insights) + 1}',
                    'type': 'insight',
                    'category': 'ai_generated',
                    'title': title,
                    'description': '',
                    'severity': 'low',
                    'recommendation': ''
                }
            elif current and line.lower().startswith('recommendation:'):
                current['recommendation'] = line.split(':', 1)[1].strip()
            elif current and not line.lower().startswith(('title:', 'recommendation:')):
                current['description'] += ' ' + line
        
        if current:
            insights.append(current)
        
        return insights

    def get_suggested_trends(self) -> List[Dict[str, str]]:
        """Get pre-identified trending patterns for display"""
        return [
            {
                "id": "top_states_growth",
                "title": "📈 Top 5 States by Enrollment Growth",
                "description": "States with highest Aadhaar enrollment rates"
            },
            {
                "id": "age_distribution",
                "title": "👥 Age Group Distribution Patterns",
                "description": "Enrollment patterns across different age groups"
            },
            {
                "id": "district_hotspots",
                "title": "📍 District-wise Adoption Hotspots",
                "description": "Districts with highest concentration of enrollments"
            },
            {
                "id": "monthly_trends",
                "title": "⏱️ Monthly Enrollment Trends",
                "description": "Time-series analysis of enrollment patterns"
            },
            {
                "id": "bio_vs_demo",
                "title": "🔄 Biometric vs Demographic Updates",
                "description": "Comparison of update types across regions"
            },
            {
                "id": "state_comparison",
                "title": "📊 State-wise Comparison",
                "description": "Compare enrollment metrics across all states"
            },
            {
                "id": "geographic_heatmap",
                "title": "🗺️ Geographic Distribution Heatmap",
                "description": "India map showing state-wise enrollment density"
            },
            {
                "id": "pincode_analysis",
                "title": "🎯 Pincode-level Concentration",
                "description": "Detailed pincode-wise enrollment analysis"
            }
        ]
    
    def analyze_growth_rates(self) -> pd.DataFrame:
        """Calculate growth rates for states"""
        temporal_data = self.dp.get_temporal_data()
        
        if len(temporal_data) < 2:
            return pd.DataFrame()
        
        # Calculate growth for enrollment metrics
        enrol_cols = [col for col in temporal_data.columns if 'enrol_' in col and col != 'month']
        
        if not enrol_cols:
            return pd.DataFrame()
        
        first_month = temporal_data.iloc[0][enrol_cols].sum()
        last_month = temporal_data.iloc[-1][enrol_cols].sum()
        
        growth_rate = ((last_month - first_month) / first_month * 100) if first_month > 0 else 0
        
        return pd.DataFrame({
            'metric': ['Total Enrollment'],
            'first_period': [first_month],
            'last_period': [last_month],
            'growth_rate': [growth_rate]
        })
    
    def get_age_distribution(self) -> pd.DataFrame:
        """Get age group distribution summary"""
        summary = self.dp.get_state_summary()
        
        age_cols = [col for col in summary.columns if 'age' in col.lower()]
        
        if not age_cols:
            return pd.DataFrame()
        
        age_dist = summary[['state'] + age_cols]
        return age_dist
    
    def get_top_districts(self, n: int = 20) -> pd.DataFrame:
        """Get top districts by total enrollment"""
        district_data = self.dp.get_district_data()
        
        # Calculate total enrollment
        enrol_cols = [col for col in district_data.columns if 'enrol_' in col]
        
        if enrol_cols:
            district_data['total_enrollment'] = district_data[enrol_cols].sum(axis=1)
            top_districts = district_data.nlargest(n, 'total_enrollment')[
                ['state', 'district', 'total_enrollment']
            ]
            return top_districts
        
        return pd.DataFrame()
    
    def compare_bio_demo(self) -> pd.DataFrame:
        """Compare biometric vs demographic updates"""
        summary = self.dp.get_state_summary()
        
        bio_cols = [col for col in summary.columns if col.startswith('bio_') and 'age' in col]
        demo_cols = [col for col in summary.columns if col.startswith('demo_') and 'age' in col]
        
        if bio_cols and demo_cols:
            summary['total_bio'] = summary[bio_cols].sum(axis=1)
            summary['total_demo'] = summary[demo_cols].sum(axis=1)
            summary['bio_demo_ratio'] = summary['total_bio'] / (summary['total_demo'] + 1)
            
            comparison = summary[['state', 'total_bio', 'total_demo', 'bio_demo_ratio']].copy()
            comparison = comparison.sort_values('bio_demo_ratio', ascending=False)
            return comparison
        
        return pd.DataFrame()
    
    def get_monthly_trends(self) -> pd.DataFrame:
        """Get monthly trend data for visualization"""
        temporal = self.dp.get_temporal_data()
        
        # Sum all enrollment columns by month
        enrol_cols = [col for col in temporal.columns if 'enrol_' in col]
        
        if enrol_cols:
            temporal['total_enrollment'] = temporal[enrol_cols].sum(axis=1)
            monthly = temporal[['month', 'total_enrollment']].copy()
            return monthly
        
        return pd.DataFrame()
    
    def get_state_rankings(self, metric: str = 'total') -> pd.DataFrame:
        """Rank states by specified metric"""
        summary = self.dp.get_state_summary()
        
        # Calculate total for all numeric columns
        numeric_cols = summary.select_dtypes(include=[np.number]).columns
        summary['total'] = summary[numeric_cols].sum(axis=1)
        
        if metric not in summary.columns:
            metric = 'total'
        
        rankings = summary[['state', metric]].sort_values(metric, ascending=False).reset_index(drop=True)
        rankings['rank'] = range(1, len(rankings) + 1)
        
        return rankings[['rank', 'state', metric]]
    
    def detect_anomalies(self, threshold: float = 2.0) -> pd.DataFrame:
        """Detect anomalies in the data using statistical methods"""
        summary = self.dp.get_state_summary()
        numeric_cols = summary.select_dtypes(include=[np.number]).columns
        
        anomalies = []
        for col in numeric_cols:
            mean = summary[col].mean()
            std = summary[col].std()
            
            if std > 0:
                outliers = summary[abs(summary[col] - mean) > threshold * std]
                for _, row in outliers.iterrows():
                    anomalies.append({
                        'state': row['state'],
                        'metric': col,
                        'value': row[col],
                        'mean': mean,
                        'std_devs': abs(row[col] - mean) / std
                    })
        
        return pd.DataFrame(anomalies)
