"""
Gemini Integration - AI-powered query processing and insights
"""
import google.generativeai as genai
from typing import Dict, Optional
import logging
from config import Config
import json

logger = logging.getLogger(__name__)


class GeminiAnalyzer:
    """Handles Gemini API integration for intelligent trend analysis"""
    
    def __init__(self):
        """Initialize Gemini API"""
        if not Config.GEMINI_API_KEY:
            logger.warning("Gemini API key not configured!")
            self.model = None
            return
        
        try:
            genai.configure(api_key=Config.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            logger.info("Gemini API initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini: {e}")
            self.model = None
    
    def analyze_query(self, user_message: str, data_context: Optional[Dict] = None) -> Dict:
        """
        Analyze user query and determine what visualization/analysis to perform
        
        Returns:
            Dict with keys: 'response', 'chart_type', 'parameters'
        """
        if not self.model:
            return {
                'response': "AI analysis unavailable. Please configure GEMINI_API_KEY.",
                'chart_type': None,
                'parameters': {}
            }
        
        # Build context-aware prompt
        prompt = self._build_prompt(user_message, data_context)
        
        try:
            response = self.model.generate_content(prompt)
            parsed = self._parse_response(response.text)
            return parsed
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            return {
                'response': f"Error processing query: {str(e)}",
                'chart_type': None,
                'parameters': {}
            }
    
    def _build_prompt(self, user_message: str, data_context: Optional[Dict]) -> str:
        """Build context-aware prompt for Gemini"""
        
        context_info = ""
        if data_context:
            context_info = f"""
Available Data Context:
- Total states: {data_context.get('num_states', 'Unknown')}
- Total records: {data_context.get('num_records', 'Unknown')}
- Date range: {data_context.get('date_range', 'Unknown')}
- Available metrics: {', '.join(data_context.get('metrics', []))}
"""
        
        prompt = f"""You are an AI assistant analyzing Aadhaar enrollment and update data for India.

{context_info}

User Query: {user_message}

Your task:
1. Understand what the user wants to know
2. Provide a clear, informative response
3. Suggest the most appropriate visualization

Respond in this JSON format:
{{
    "response": "Your detailed explanation here",
    "chart_type": "one of: bar_chart, line_chart, heatmap, india_map, age_distribution, comparison, time_series, or null",
    "parameters": {{
        "states": ["state names if specific states mentioned"],
        "metric": "enrollment/biometric/demographic",
        "time_period": "monthly/yearly if time-based",
        "top_n": number if showing top items
    }}
}}

Guidelines:
- Be conversational and helpful
- Explain trends in simple terms
- Mention insights about regional patterns
- For state comparisons, suggest india_map or bar_chart
- For time trends, suggest line_chart or time_series
- Keep responses concise but informative (2-3 sentences)
"""
        return prompt
    
    def _parse_response(self, response_text: str) -> Dict:
        """Parse Gemini's JSON response"""
        try:
            # Try to extract JSON from response
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx >= 0 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                parsed = json.loads(json_str)
                return parsed
            else:
                # Fallback if no JSON found
                return {
                    'response': response_text,
                    'chart_type': None,
                    'parameters': {}
                }
        except json.JSONDecodeError:
            logger.warning("Failed to parse JSON from Gemini response")
            return {
                'response': response_text,
                'chart_type': None,
                'parameters': {}
            }
    
    def generate_chart_summary(self, chart_type: str, data_summary: Dict) -> str:
        """Generate natural language summary for a chart"""
        if not self.model:
            return "Chart generated successfully."
        
        prompt = f"""Generate a brief, engaging summary for this data visualization:

Chart Type: {chart_type}
Data Summary: {json.dumps(data_summary, indent=2)}

Provide a 1-2 sentence insight that highlights the key finding or trend.
Be specific with numbers and comparisons.
"""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return "Analysis complete."
    
    def suggest_followup_questions(self, current_query: str, chart_type: str) -> list:
        """Suggest relevant follow-up questions"""
        if not self.model:
            return []
        
        prompt = f"""Based on this query about Aadhaar data: "{current_query}"
And the visualization type: {chart_type}

Suggest 3 relevant follow-up questions the user might want to ask.
Return only the questions, one per line, without numbering.
Keep questions concise and specific.
"""
        
        try:
            response = self.model.generate_content(prompt)
            questions = [q.strip() for q in response.text.strip().split('\n') if q.strip()]
            return questions[:3]
        except Exception as e:
            logger .error(f"Error generating follow-ups: {e}")
            return []
    def generate_dashboard_insight(self, states: list, data_summary: Dict) -> str:
        """Generate detailed research summary for dashboard"""
        if not self.model:
            return None
            
        prompt = f"""Analyze the Aadhaar data for {', '.join(states)} and provide a detailed research summary.

Data Summary:
{json.dumps(data_summary, indent=2)}

Analysis Requirements:
1. **Executive Summary**: High-level overview of the Aadhaar adoption in these states.
2. **Key Demographics**: Analyze age group distributions and significant patterns.
3. **Enrollment vs Updates**: Compare fresh enrollments against biometric/demographic updates.
4. **Major Insights**: Bullet points highlighting 3-4 distinct trends or anomalies.

Format your response in Markdown:
- Use clear headings (##)
- Use bold text for emphasis
- Keep it professional and analytical
- Ensure the text is substantial (approx. 200-300 words)
"""
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"Error generating dashboard insight: {e}")
            return None
    
    def parse_map_query(self, query: str) -> dict:
        """
        Use Gemini AI to parse natural language map queries intelligently.
        
        Args:
            query: Natural language query from user
            
        Returns:
            Dict with extracted parameters: state, age_range, intent, action
        """
        if not self.model:
            logger.warning("Gemini model not available for query parsing")
            return {
                'success': False,
                'error': 'AI query parsing unavailable'
            }
        
        prompt = f"""You are a query parser for an Aadhaar enrollment dataset visualization system.

Dataset Information:
- Coverage: All Indian states and union territories
- Districts: Available for each state
- Age Groups: Only 3 brackets available:
  * 0-5 years (enrol_age_0_5)
  * 5-17 years (enrol_age_5_17)  
  * 18+ years (enrol_age_18_greater)
- Metrics: Total enrollment counts per district

User Query: "{query}"

Task: Extract structured parameters from the query.

IMPORTANT RULES:
1. State names must be exact (e.g., "Karnataka", "Maharashtra", "Tamil Nadu")
2. For age queries:
   - "youth", "young adults", "18-27", "20-30" → age_range: {{"min": 18, "max": 120}}
   - "children", "kids", "0-17" → age_range: {{"min": 0, "max": 17}}
   - "elderly", "senior", "60+" → age_range: {{"min": 18, "max": 120}}
   - If no age mentioned → age_range: null
3. Intent types: "age_range_query", "district_ranking", "state_overview", "general"
4. Action types: "expand_state" (for single state), "show_districts", "compare_states"
5. Interpretation should be detailed and informative (2-3 sentences explaining what will be shown)

Return ONLY valid JSON (no markdown, no code blocks):
{{
  "success": true,
  "state": "Exact state name or null",
  "age_range": {{"min": 0, "max": 120}} or null,
  "intent": "intent type",
  "action": "action type",
  "interpretation": "Detailed 2-3 sentence interpretation explaining what data will be shown, why it's relevant, and what insights to expect"
}}

Examples:
Query: "Show me youth in Karnataka"
→ {{
  "success": true, 
  "state": "Karnataka", 
  "age_range": {{"min": 18, "max": 120}}, 
  "intent": "age_range_query", 
  "action": "expand_state", 
  "interpretation": "Displaying enrollment data for people aged 18 and above across all districts in Karnataka. This demographic represents the working-age population and young adults. You'll see district-wise breakdown ranked by enrollment numbers, helping identify areas with highest youth registration."
}}

Query: "children in Maharashtra"  
→ {{
  "success": true, 
  "state": "Maharashtra", 
  "age_range": {{"min": 0, "max": 17}}, 
  "intent": "age_range_query", 
  "action": "expand_state", 
  "interpretation": "Showing enrollment counts for children aged 0-17 years across Maharashtra's districts. This includes both infants (0-5) and school-age children (5-17). The data reveals which districts have higher child population registration, useful for education and healthcare planning."
}}

Query: "districts in Tamil Nadu"
→ {{
  "success": true, 
  "state": "Tamil Nadu", 
  "age_range": null, 
  "intent": "district_ranking", 
  "action": "expand_state", 
  "interpretation": "Presenting complete enrollment data for all districts in Tamil Nadu across all age groups. You'll see a comprehensive ranking of districts by total enrollment numbers, highlighting urban vs rural registration patterns and identifying districts with highest Aadhaar penetration."
}}
"""
        
        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith('```'):
                lines = response_text.split('\n')
                response_text = '\n'.join(lines[1:-1])
            
            # Parse JSON
            parsed = json.loads(response_text)
            
            logger.info(f"Gemini parsed query: {parsed}")
            return parsed
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini JSON response: {e}")
            logger.error(f"Response was: {response.text}")
            return {
                'success': False,
                'error': 'Failed to parse AI response',
                'raw_response': response.text if 'response' in locals() else None
            }
        except Exception as e:
            logger.error(f"Gemini query parsing error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
