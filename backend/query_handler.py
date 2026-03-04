"""
Query Handler - Smart state detection and query processing
"""
import re
from typing import List, Dict, Optional, Tuple
import logging

# State name variations and mappings
STATE_VARIATIONS = {
    'karnataka': 'Karnataka',
    'maharashtra': 'Maharashtra',
    'tamil nadu': 'Tamil Nadu',
    'tamilnadu': 'Tamil Nadu',
    'uttar pradesh': 'Uttar Pradesh',
    'up': 'Uttar Pradesh',
    'madhya pradesh': 'Madhya Pradesh',
    'mp': 'Madhya Pradesh',
    'west bengal': 'West Bengal',
    'rajasthan': 'Rajasthan',
    'bihar': 'Bihar',
    'andhra pradesh': 'Andhra Pradesh',
    'telangana': 'Telangana',
    'kerala': 'Kerala',
    'gujarat': 'Gujarat',
    'odisha': 'Odisha',
    'punjab': 'Punjab',
    'haryana': 'Haryana',
    'assam': 'Assam',
    'jharkhand': 'Jharkhand',
    'chhattisgarh': 'Chhattisgarh',
    'uttarakhand': 'Uttarakhand',
    'himachal pradesh': 'Himachal Pradesh',
    'tripura': 'Tripura',
    'meghalaya': 'Meghalaya',
    'manipur': 'Manipur',
    'nagaland': 'Nagaland',
    'goa': 'Goa',
    'arunachal pradesh': 'Arunachal Pradesh',
    'mizoram': 'Mizoram',
    'sikkim': 'Sikkim',
    'delhi': 'Delhi',
    'jammu and kashmir': 'Jammu and Kashmir',
    'ladakh': 'Ladakh'
}

def extract_age_range(query: str) -> Optional[Tuple[int, int]]:
    """
    Extract age range from natural language query.
    
    Supports patterns like:
    - "18-27" or "18 - 27"
    - "18 to 27"
    - "age 18-27"
    - "between 18 and 27"
    - "from 18 to 27"
    
    Args:
        query: Natural language query string
        
    Returns:
        Tuple of (min_age, max_age) or None if no age range found
    """
    query_lower = query.lower()
    
    # Pattern 1: "18-27" or "18 - 27"
    pattern1 = r'(\d+)\s*-\s*(\d+)'
    match = re.search(pattern1, query_lower)
    if match:
        min_age = int(match.group(1))
        max_age = int(match.group(2))
        return (min_age, max_age)
    
    # Pattern 2: "18 to 27" or "from 18 to 27"
    pattern2 = r'(?:from\s+)?(\d+)\s+to\s+(\d+)'
    match = re.search(pattern2, query_lower)
    if match:
        min_age = int(match.group(1))
        max_age = int(match.group(2))
        return (min_age, max_age)
    
    # Pattern 3: "between 18 and 27"
    pattern3 = r'between\s+(\d+)\s+and\s+(\d+)'
    match = re.search(pattern3, query_lower)
    if match:
        min_age = int(match.group(1))
        max_age = int(match.group(2))
        return (min_age, max_age)
    
    # Pattern 4: "age 18-27"
    pattern4 = r'age\s+(\d+)\s*-\s*(\d+)'
    match = re.search(pattern4, query_lower)
    if match:
        min_age = int(match.group(1))
        max_age = int(match.group(2))
        return (min_age, max_age)
    
    # Special keywords
    if 'children' in query_lower or 'kids' in query_lower:
        return (0, 17)
    elif 'youth' in query_lower or 'young' in query_lower:
        return (18, 29)
    elif 'adult' in query_lower:
        return (18, 59)
    elif 'senior' in query_lower or 'elderly' in query_lower or 'old' in query_lower:
        return (60, 120)
    
    return None

logger = logging.getLogger(__name__)


class QueryHandler:
    """Handles intelligent query processing and state detection"""
    
    # Indian states and UTs (lowercase for matching)
    INDIAN_STATES = [
        'andhra pradesh', 'arunachal pradesh', 'assam', 'bihar', 'chhattisgarh',
        'goa', 'gujarat', 'haryana', 'himachal pradesh', 'jharkhand', 'karnataka',
        'kerala', 'madhya pradesh', 'maharashtra', 'manipur', 'meghalaya',
        'mizoram', 'nagaland', 'odisha', 'punjab', 'rajasthan', 'sikkim',
        'tamil nadu', 'telangana', 'tripura', 'uttar pradesh', 'uttarakhand',
        'west bengal', 'andaman and nicobar islands', 'chandigarh',
        'dadra and nagar haveli and daman and diu', 'delhi', 'jammu and kashmir',
        'ladakh', 'lakshadweep', 'puducherry'
    ]
    
    # Shortened state name aliases
    STATE_ALIASES = {
        'ap': 'andhra pradesh',
        'up': 'uttar pradesh',
        'mp': 'madhya pradesh',
        'hp': 'himachal pradesh',
        'tn': 'tamil nadu',
        'wb': 'west bengal',
        'delhi': 'delhi',
        'mumbai': 'maharashtra',
        'bangalore': 'karnataka',
        'chennai': 'tamil nadu',
        'kolkata': 'west bengal',
        'hyderabad': 'telangana',
        'ahmedabad': 'gujarat',
        'pune': 'maharashtra'
    }
    
    def __init__(self, data_processor, gemini_analyzer=None):
        self.dp = data_processor
        self.gemini = gemini_analyzer
        # Get actual states from data
        if self.dp.merged_data is not None:
            self.actual_states = set(self.dp.merged_data['state'].str.strip().str.lower().unique())
        else:
            self.actual_states = set(self.INDIAN_STATES)
    
    def detect_states(self, query: str) -> List[str]:
        """Detect state names in user query"""
        query_lower = query.lower()
        detected_states = []
        
        # Check for aliases first
        for alias, state in self.STATE_ALIASES.items():
            if re.search(r'\b' + re.escape(alias) + r'\b', query_lower):
                detected_states.append(state)
        
        # Check for full state names
        for state in self.INDIAN_STATES:
            if state in query_lower and state not in detected_states:
                detected_states.append(state)
        
        # Match against actual states in data
        matched_states = []
        for detected in detected_states:
            for actual in self.actual_states:
                if detected in actual or actual in detected:
                    matched_states.append(actual.title())
                    break
        
        return list(set(matched_states))  # Remove duplicates
    
    def detect_query_type(self, query: str) -> str:
        """Detect the type of query"""
        query_lower = query.lower()
        
        # Keywords for different query types
        comparison_keywords = ['compare', 'vs', 'versus', 'difference', 'between']
        map_keywords = ['map', 'geographic', 'geography', 'spatial', 'region']
        trend_keywords = ['trend', 'over time', 'growth', 'change', 'monthly', 'yearly']
        top_keywords = ['top', 'best', 'highest', 'largest', 'most']
        age_keywords = ['age', 'demographic', 'age group', 'elderly', 'youth', 'children']
        district_keywords = ['district', 'area', 'locality', 'local']
        
        if any(kw in query_lower for kw in comparison_keywords):
            return 'comparison'
        elif any(kw in query_lower for kw in map_keywords):
            return 'map'
        elif any(kw in query_lower for kw in trend_keywords):
            return 'trend'
        elif any(kw in query_lower for kw in top_keywords):
            return 'ranking'
        elif any(kw in query_lower for kw in age_keywords):
            return 'age_analysis'
        elif any(kw in query_lower for kw in district_keywords):
            return 'district_analysis'
        else:
            return 'general'

    def process_state_query(self, states: List[str], query_type: str) -> Dict:
        """Process state-specific query and return data + multiple visualization params"""
        
        if not states:
            return None
        
        logger.info(f"Processing {query_type} query for states: {states}")
        
        # Get state data
        summary = self.dp.get_state_summary()
        
        # Filter for requested states
        state_data = summary[summary['state'].isin(states)]
        
        if state_data.empty:
            return {
                'error': f"No data found for state(s): {', '.join(states)}",
                'charts': []
            }
        
        # Calculate totals for each state
        numeric_cols = state_data.select_dtypes(include=['number']).columns
        state_data = state_data.copy()
        state_data['total'] = state_data[numeric_cols].sum(axis=1)
        
        # Build multi-chart response
        charts = []
        
        # 1. Primary Chart: State comparison or Metric breakdown
        if len(states) > 1:
            charts.append({
                'type': 'comparison',
                'title': f'Comparison: {", ".join(states)}',
                'parameters': {'states': states, 'metric': 'total'},
                'data': state_data.to_dict('records')
            })
        else:
            charts.append({
                'type': 'bar_chart',
                'title': f'Metrics for {states[0]}',
                'parameters': {'states': states, 'metric': 'total'},
                'data': state_data.to_dict('records')
            })
            
        # 2. Secondary Chart: Age Distribution
        age_cols = [col for col in state_data.columns if 'age' in col.lower()]
        if age_cols:
            charts.append({
                'type': 'age_distribution',
                'title': f'Age Demographics',
                'parameters': {'states': states},
                'data': state_data.to_dict('records')
            })
            
        # 3. Tertiary Chart: District Analysis OR Trends
        if len(states) == 1:
            district_data = self.dp.get_district_data(states[0])
            if not district_data.empty:
                dist_numeric = district_data.select_dtypes(include=['number']).columns
                district_data['total'] = district_data[dist_numeric].sum(axis=1)
                top_districts = district_data.nlargest(10, 'total')
                charts.append({
                    'type': 'bar_chart',
                    'title': f'Top 10 Districts in {states[0]}',
                    'parameters': {'district_mode': True, 'states': states},
                    'data': top_districts.to_dict('records')
                })
        
        return self._build_dashboard_response(state_data, states, charts)
    
    def _build_dashboard_response(self, state_data, states, charts):
        """Build detailed markdown response for dashboard"""
        
        # Prepare data summary for Gemini
        data_summary = state_data.to_dict('records')
        
        # Try to get AI insight if available
        ai_response = None
        if self.gemini:
            ai_response = self.gemini.generate_dashboard_insight(states, data_summary)
            
        if ai_response:
            return {
                'response': ai_response,
                'charts': charts
            }
            
        # Fallback to basic stats if AI fails
        response_lines = [f"# Analysis for {', '.join(states)} (Basic View)"]
        
        for _, row in state_data.iterrows():
            state_name = row['state']
            total = row['total']
            response_lines.append(f"\n## {state_name}")
            response_lines.append(f"**Total Enrollment/Updates**: {total:,.0f}")
            
            # Additional insights
            age_cols = [col for col in state_data.columns if 'age' in col.lower()]
            if age_cols:
                response_lines.append("\n### Key Metrics:")
                for col in age_cols[:3]:
                    val = row[col]
                    clean_name = col.replace('_', ' ').replace('bio ', '').replace('demo ', '').replace('enrol ', '').title()
                    response_lines.append(f"- **{clean_name}**: {val:,.0f}")
        
        return {
            'response': '\n'.join(response_lines),
            'charts': charts
        }

