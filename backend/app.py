"""
Flask Backend Server for Aadhaar Trends Analysis
"""
from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
import logging
from pathlib import Path
import traceback
import numpy as np

from config import Config
from data_processor import DataProcessor
from trend_analyzer import TrendAnalyzer
from gemini_integration import GeminiAnalyzer
from visualization_engine import VisualizationEngine
from query_handler import QueryHandler
from pattern_detector import PatternDetector
from anomaly_detector import AnomalyDetector

# Initialize Flask app
app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize components
Config.init_app()
data_processor = DataProcessor()
trend_analyzer = None  # Will be initialized after data loads
gemini_analyzer = GeminiAnalyzer()
viz_engine = VisualizationEngine()
query_handler = None  # Will be initialized after data loads
pattern_detector = None  # Will be initialized after data loads
anomaly_detector = None  # Will be initialized after data loads

# Global flag for data loading
data_loaded = False



@app.route('/')
def index():
    """Serve the main frontend page"""
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'data_loaded': data_loaded,
        'gemini_configured': gemini_analyzer.model is not None
    })


@app.route('/api/init', methods=['POST'])
def initialize_data():
    """Initialize and load all data"""
    global data_loaded, trend_analyzer
    
    try:
        logger.info("Starting data initialization...")
        data_processor.load_all_data()
        trend_analyzer = TrendAnalyzer(data_processor, gemini_analyzer)
        data_loaded = True
        
        # Get basic stats
        summary = data_processor.get_state_summary()
        
        return jsonify({
            'success': True,
            'message': 'Data loaded successfully',
            'stats': {
                'total_states': len(summary),
                'total_records': len(data_processor.merged_data) if data_processor.merged_data is not None else 0
            }
        })
    except Exception as e:
        logger.error(f"Data initialization failed: {e}")
        logger.error(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/trends', methods=['GET'])
def get_trends():
    """Get suggested trending patterns"""
    global trend_analyzer
    
    if not data_loaded:
        # Try to initialize
        try:
            data_processor.load_all_data()
            trend_analyzer = TrendAnalyzer(data_processor, gemini_analyzer)
        except Exception as e:
            return jsonify({'error': 'Data not loaded'}), 503
    
    try:
        trends = trend_analyzer.get_suggested_trends()
        return jsonify({
            'success': True,
            'trends': trends
        })
    except Exception as e:
        logger.error(f"Error getting trends: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/trends/discover', methods=['POST'])
def discover_trends():
    """
    AI-powered comprehensive trend discovery.
    Analyzes entire dataset to find patterns, anomalies, and insights.
    """
    global trend_analyzer
    
    if not data_loaded or trend_analyzer is None:
        return jsonify({
            'success': False,
            'error': 'Data not loaded. Please initialize data first.'
        }), 503
    
    try:
        logger.info("Starting AI trend discovery...")
        
        # Call the comprehensive trend discovery method
        results = trend_analyzer.discover_all_trends()
        
        if not results.get('success'):
            return jsonify(results), 500
        
        logger.info(f"Trend discovery complete: {results['total_trends']} trends found")
        
        return jsonify(results)
        
    except Exception as e:
        logger.error(f"Error in trend discovery: {e}")
        logger.error(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/chat', methods=['POST'])
def chat():
    """Process chat messages and generate responses"""
    global trend_analyzer, query_handler
    
    if not data_loaded:
        return jsonify({
            'response': 'Please wait, loading data...',
            'action': 'init_required'
        })
    
    try:
        data = request.json
        user_message = data.get('message', '')
        
        logger.info(f"Processing query: {user_message}")
        
        # Step 1: Detect states in query
        detected_states = query_handler.detect_states(user_message)
        query_type = query_handler.detect_query_type(user_message)
        
        logger.info(f"Detected states: {detected_states}, Query type: {query_type}")
        
        # Step 2: If states detected, use query handler
        if detected_states:
            state_response = query_handler.process_state_query(detected_states, query_type)
            
            if state_response and not state_response.get('error'):
                # Generate visualizations (Multi-chart support)
                generated_charts = []
                
                if state_response.get('charts'):
                    for chart_conf in state_response['charts']:
                        try:
                            url = generate_state_visualization(
                                chart_conf['type'],
                                chart_conf['parameters'],
                                chart_conf['data']
                            )
                            if url:
                                generated_charts.append({
                                    'url': url,
                                    'title': chart_conf.get('title', 'Visualization'),
                                    'type': chart_conf['type']
                                })
                        except Exception as e:
                            logger.error(f"Failed to generate chart {chart_conf.get('type')}: {e}")

                # Backward compatibility for single chart
                chart_url = None
                if state_response.get('chart_type'):
                    chart_url = generate_state_visualization(
                        state_response['chart_type'],
                        state_response.get('parameters', {}),
                        state_response.get('data', [])
                    )
                
                return jsonify({
                    'success': True,
                    'response': state_response['response'],
                    'chart_url': chart_url, # Legacy support
                    'charts': generated_charts, # New Dashboard support
                    'chart_type': state_response.get('chart_type'),
                    'parameters': state_response.get('parameters', {}),
                    'detected_states': detected_states,
                    'is_dashboard': True # Flag for frontend
                })
        
        # Step 3: Try Gemini AI for complex queries
        summary = data_processor.get_state_summary()
        context = {
            'num_states': len(summary),
            'num_records': len(data_processor.merged_data),
            'metrics': list(summary.select_dtypes(include=['number']).columns)
        }
        
        try:
            ai_response = gemini_analyzer.analyze_query(user_message, context)
            
            # Check if Gemini returned an error
            if 'Error processing query' in ai_response.get('response', ''):
                raise Exception("Gemini API unavailable")
            
            # Generate visualization if requested
            chart_url = None
            if ai_response.get('chart_type'):
                chart_url = generate_visualization(ai_response)
            
            return jsonify({
                'success': True,
                'response': ai_response.get('response', 'Analysis complete.'),
                'chart_url': chart_url,
                'chart_type': ai_response.get('chart_type'),
                'parameters': ai_response.get('parameters', {})
            })
            
        except Exception as gemini_error:
            logger.warning(f"Gemini unavailable, using fallback: {gemini_error}")
            
            # Step 4: Fallback - Direct data analysis
            fallback_response = generate_fallback_response(user_message, query_type)
            return jsonify(fallback_response)
        
    except Exception as e:
        logger.error(f"Chat error: {e}")
        logger.error(traceback.format_exc())
        return jsonify({
            'success': False,
            'response': f'Error processing your request: {str(e)}'
        }), 500



@app.route('/api/visualize', methods=['POST'])
def visualize():
    """Generate specific visualization"""
    if not data_loaded:
        return jsonify({'error': 'Data not loaded'}), 503
    
    try:
        params = request.json
        chart_type = params.get('chart_type')
        trend_id = params.get('trend_id')
        
        logger.info(f"Generating visualization: {chart_type or trend_id}")
        
        # Handle trend-based visualization
        if trend_id:
            chart_url = generate_trend_visualization(trend_id)
        else:
            chart_url = generate_visualization(params)
        
        return jsonify({
            'success': True,
            'chart_url': chart_url
        })
        
    except Exception as e:
        logger.error(f"Visualization error: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500


@app.route('/api/analytics/patterns', methods=['GET', 'POST'])
def get_patterns():
    """Get detected patterns in the data"""
    global pattern_detector
    
    if not data_loaded or pattern_detector is None:
        return jsonify({'error': 'Analytics not initialized'}), 503
    
    try:
        # Get all patterns
        patterns = pattern_detector.detect_all_patterns()
        
        # Use Gemini to explain patterns
        if gemini_analyzer.model and patterns:
            explanation = gemini_analyzer.model.generate_content(
                f"""Analyze these data patterns and provide a concise executive summary:

{patterns}

Provide 3-4 key bullet points highlighting the most important patterns discovered.
Be specific with numbers and comparisons."""
            )
            patterns['ai_summary'] = explanation.text
        
        return jsonify({
            'success': True,
            'patterns': patterns
        })
        
    except Exception as e:
        logger.error(f"Pattern detection error: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500


@app.route('/api/analytics/anomalies', methods=['GET', 'POST'])
def get_anomalies():
    """Get detected anomalies in the data"""
    global anomaly_detector
    
    if not data_loaded or anomaly_detector is None:
        return jsonify({'error': 'Analytics not initialized'}), 503
    
    try:
        data = request.json or {}
        threshold = data.get('threshold', 2.5)
        
        # Get all anomalies
        anomalies = anomaly_detector.detect_all_anomalies(threshold)
        
        # Use Gemini to explain anomalies
        if gemini_analyzer.model and anomalies:
            explanation = gemini_analyzer.model.generate_content(
                f"""Analyze these anomalies in Aadhaar data and provide insights:

{anomalies}

For each significant anomaly, suggest:
1. Possible cause
2. Whether this is concerning or expected
3. Recommended action (if any)

Keep it concise and actionable."""
            )
            anomalies['ai_analysis'] = explanation.text
        
        return jsonify({
            'success': True,
            'anomalies': anomalies,
            'threshold': threshold
        })
        
    except Exception as e:
        logger.error(f"Anomaly detection error: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500


@app.route('/api/map/india', methods=['GET'])
def get_india_map():
    """Get India map data for choropleth visualization with comprehensive statistics"""
    global data_processor
    
    if not data_loaded or data_processor is None:
        return jsonify({'error': 'Data not loaded'}), 503
    
    try:
        # Get comprehensive map visualization data
        map_data = data_processor.get_map_visualization_data()
        
        # Get enrollment statistics
        stats = data_processor.get_enrollment_statistics()
        
        # Get state rankings
        rankings = data_processor.get_state_rankings('total')
        top_5_states = rankings.head(5).to_dict('records')
        bottom_5_states = rankings.tail(5).to_dict('records')
        
        return jsonify({
            'success': True,
            'map_data': map_data,
            'statistics': {
                'total_enrollment': stats['total_enrollment'],
                'total_states': stats['total_states'],
                'average_per_state': stats['average_per_state'],
                'max_enrollment': int(map_data['max_value']),
                'min_enrollment': int(map_data['min_value'])
            },
            'rankings': {
                'top_5': top_5_states,
                'bottom_5': bottom_5_states
            }
        })
        
    except Exception as e:
        logger.error(f"India map error: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500


@app.route('/api/map/state/<state_name>', methods=['GET'])
def get_state_details(state_name):
    """Get detailed data for a specific state including district breakdown"""
    global data_processor
    
    if not data_loaded or data_processor is None:
        return jsonify({'error': 'Data not loaded'}), 503
    
    try:
        # Get district-level data for the state
        district_data = data_processor.get_district_data(state_name)
        
        if district_data.empty:
            return jsonify({'error': f'No data found for state: {state_name}'}), 404
        
        # Calculate district totals
        numeric_cols = district_data.select_dtypes(include=[np.number]).columns
        district_data['total'] = district_data[numeric_cols].sum(axis=1)
        
        # Sort by total and get top districts
        top_districts = district_data.nlargest(10, 'total')[['district', 'total']].to_dict('records')
        
        # Calculate state total
        state_total = district_data['total'].sum()
        
        return jsonify({
            'success': True,
            'state': state_name,
            'total_enrollment': int(state_total),
            'total_districts': len(district_data),
            'top_districts': top_districts,
            'district_data': district_data[['district', 'total']].to_dict('records')
        })
        
    except Exception as e:
        logger.error(f"State details error: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500


@app.route('/api/trends/age-range', methods=['POST'])
def age_range_query():
    """
    Process natural language queries for age-range based analysis.
    Example: "18-27 people in Karnataka"
    """
    global data_processor, query_handler
    
    if not data_loaded or data_processor is None:
        return jsonify({'error': 'Data not loaded'}), 503
    
    try:
        data = request.json
        query = data.get('query', '')
        
        logger.info(f"Processing age-range query: {query}")
        
        # Import extract_age_range function
        from query_handler import extract_age_range
        
        # Extract age range from query
        age_range = extract_age_range(query)
        
        if not age_range:
            return jsonify({
                'success': False,
                'error': 'Could not extract age range from query. Try formats like "18-27" or "youth"'
            }), 400
        
        # Detect state from query
        detected_states = query_handler.detect_states(query) if query_handler else []
        
        if not detected_states:
            return jsonify({
                'success': False,
                'error': 'Could not detect state from query. Please specify a state name.'
            }), 400
        
        state_name = detected_states[0]  # Use first detected state
        min_age, max_age = age_range
        
        # Get age-range filtered data
        result = data_processor.get_age_range_data(state_name, min_age, max_age)
        
        if not result['success']:
            return jsonify(result), 404
        
        # Add query interpretation
        result['query_interpretation'] = {
            'original_query': query,
            'detected_state': state_name,
            'age_range': f'{min_age}-{max_age}',
            'min_age': min_age,
            'max_age': max_age
        }
        
        logger.info(f"Age-range query successful: {state_name}, ages {min_age}-{max_age}, {len(result['districts'])} districts")
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Age-range query error: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500


@app.route('/api/map/query', methods=['POST'])
def intelligent_map_query():
    """
    AI-powered map query endpoint using Gemini for intelligent parsing.
    Handles any natural language query about states, districts, and demographics.
    """
    global data_processor, gemini_analyzer
    
    if not data_loaded or data_processor is None:
        return jsonify({'error': 'Data not loaded'}), 503
    
    try:
        data = request.json
        query = data.get('query', '')
        
        logger.info(f"Processing AI map query: {query}")
        
        # Use Gemini to parse the query
        parsed = gemini_analyzer.parse_map_query(query)
        
        if not parsed.get('success'):
            return jsonify({
                'success': False,
                'error': parsed.get('error', 'Could not understand query'),
                'suggestion': 'Try asking about a specific state, like "Show youth in Karnataka"'
            }), 400
        
        state = parsed.get('state')
        age_range = parsed.get('age_range')
        
        if not state:
            return jsonify({
                'success': False,
                'error': 'Could not identify state from query',
                'suggestion': 'Please mention a state name, like Karnataka, Maharashtra, etc.',
                'ai_interpretation': parsed.get('interpretation')
            }), 400
        
        # Get data based on whether age range is specified
        if age_range and age_range.get('min') is not None:
            # Age-range query
            result = data_processor.get_age_range_data(
                state,
                age_range['min'],
                age_range['max']
            )
        else:
            # General state query - get all districts
            district_data = data_processor.get_district_data(state)
            
            if district_data.empty:
                return jsonify({
                    'success': False,
                    'error': f'No data found for state: {state}'
                }), 404
            
            # Calculate totals
            numeric_cols = district_data.select_dtypes(include=[np.number]).columns
            district_data['total_enrollment'] = district_data[numeric_cols].sum(axis=1)
            district_data = district_data.sort_values('total_enrollment', ascending=False)
            
            # Format result
            districts = []
            for _, row in district_data.iterrows():
                districts.append({
                    'district': row['district'],
                    'total_enrollment': int(row['total_enrollment']),
                    'count': int(row['total_enrollment'])
                })
            
            result = {
                'success': True,
                'state': state,
                'total_count': int(district_data['total_enrollment'].sum()),
                'district_count': len(districts),
                'districts': districts
            }
        
        # Add AI interpretation
        result['ai_interpretation'] = {
            'original_query': query,
            'detected_state': state,
            'age_range': age_range,
            'intent': parsed.get('intent'),
            'action': parsed.get('action'),
            'interpretation': parsed.get('interpretation')
        }
        
        logger.info(f"AI query successful: {state}, intent: {parsed.get('intent')}")
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"AI map query error: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500


@app.route('/api/images/<path:filename>')
def serve_image(filename):
    """Serve generated images"""
    return send_from_directory(Config.IMAGES_DIR, filename)


def generate_visualization(params: dict) -> str:
    """Generate visualization based on parameters"""
    chart_type = params.get('chart_type')
    
    if chart_type == 'bar_chart':
        data = data_processor.get_state_summary()
        metric = params.get('parameters', {}).get('metric', 'total')
        
        # Find appropriate metric column
        numeric_cols = data.select_dtypes(include=['number']).columns
        data['total'] = data[numeric_cols].sum(axis=1)
        
        filename = viz_engine.generate_filename('bar_chart')
        filepath = viz_engine.create_bar_chart(
            data, 'state', 'total',
            f'Top States by {metric.title()}',
            filename
        )
        return f'/api/images/{filename}'
    
    elif chart_type == 'line_chart' or chart_type == 'time_series':
        temporal_data = trend_analyzer.get_monthly_trends()
        filename = viz_engine.generate_filename('line_chart')
        filepath = viz_engine.create_line_chart(
            temporal_data, 'month', 'total_enrollment',
            'Monthly Enrollment Trends',
            filename
        )
        return f'/api/images/{filename}'
    
    elif chart_type == 'heatmap':
        data = data_processor.get_state_summary()
        filename = viz_engine.generate_filename('heatmap')
        filepath = viz_engine.create_heatmap(
            data, 'State-wise Metrics Heatmap', filename
        )
        return f'/api/images/{filename}'
    
    elif chart_type == 'india_map':
        data = data_processor.get_state_summary()
        numeric_cols = data.select_dtypes(include=['number']).columns
        data['total'] = data[numeric_cols].sum(axis=1)
        
        filename = viz_engine.generate_filename('india_map') + '.html'
        filepath = viz_engine.create_india_map(
            data, 'total', 'India State-wise Enrollment Map', filename
        )
        return f'/api/images/{filename}'
    
    elif chart_type == 'age_distribution':
        age_data = trend_analyzer.get_age_distribution()
        filename = viz_engine.generate_filename('age_dist')
        filepath = viz_engine.create_age_distribution(
            age_data, 'Age Group Distribution by State', filename
        )
        return f'/api/images/{filename}'
    
    elif chart_type == 'comparison':
        states = params.get('parameters', {}).get('states', [])
        if not states:
            # Default to top 5 states
            summary = data_processor.get_state_summary()
            numeric_cols = summary.select_dtypes(include=['number']).columns
            summary['total'] = summary[numeric_cols].sum(axis=1)
            states = summary.nlargest(5, 'total')['state'].tolist()
        
        data = data_processor.get_state_summary()
        metrics = [col for col in data.columns if 'age' in col.lower()][:3]
        
        filename = viz_engine.generate_filename('comparison')
        filepath = viz_engine.create_comparison_chart(
            data, states, metrics, f'State Comparison: {", ".join(states)}', filename
        )
        return f'/api/images/{filename}'
    
    return None


def generate_trend_visualization(trend_id: str) -> str:
    """Generate visualization for a specific trend"""
    
    if trend_id == 'top_states_growth':
        data = data_processor.get_state_summary()
        numeric_cols = data.select_dtypes(include=['number']).columns
        data['total'] = data[numeric_cols].sum(axis=1)
        
        filename = viz_engine.generate_filename('top_states')
        viz_engine.create_bar_chart(
            data.nlargest(10, 'total'), 'state', 'total',
            'Top 10 States by Total Enrollment', filename
        )
        return f'/api/images/{filename}'
    
    elif trend_id == 'age_distribution':
        age_data = trend_analyzer.get_age_distribution()
        filename = viz_engine.generate_filename('age_dist')
        viz_engine.create_age_distribution(
            age_data, 'Age Group Distribution Across States', filename
        )
        return f'/api/images/{filename}'
    
    elif trend_id == 'district_hotspots':
        districts = trend_analyzer.get_top_districts(15)
        if not districts.empty:
            filename = viz_engine.generate_filename('districts')
            viz_engine.create_bar_chart(
                districts, 'district', 'total_enrollment',
                'Top 15 Districts by Enrollment', filename
            )
            return f'/api/images/{filename}'
    
    elif trend_id == 'monthly_trends':
        monthly = trend_analyzer.get_monthly_trends()
        if not monthly.empty:
            filename = viz_engine.generate_filename('monthly')
            viz_engine.create_line_chart(
                monthly, 'month', 'total_enrollment',
                'Monthly Enrollment Trends', filename
            )
            return f'/api/images/{filename}'
    
    elif trend_id == 'bio_vs_demo':
        comparison = trend_analyzer.compare_bio_demo()
        if not comparison.empty:
            filename = viz_engine.generate_filename('bio_demo')
            viz_engine.create_heatmap(
                comparison, 'Biometric vs Demographic Updates', filename
            )
            return f'/api/images/{filename}'
    
    elif trend_id == 'state_comparison':
        data = data_processor.get_state_summary()
        filename = viz_engine.generate_filename('state_comp')
        viz_engine.create_heatmap(
            data, 'State-wise Comprehensive Comparison', filename
        )
        return f'/api/images/{filename}'
    
    elif trend_id == 'geographic_heatmap':
        data = data_processor.get_state_summary()
        numeric_cols = data.select_dtypes(include=['number']).columns
        data['total'] = data[numeric_cols].sum(axis=1)
        
        filename = viz_engine.generate_filename('india_map') + '.html'
        viz_engine.create_india_map(
            data, 'total', 'Geographic Distribution - India Map', filename
        )
        return f'/api/images/{filename}'
    
    return None


def generate_state_visualization(chart_type: str, parameters: dict, data: list) -> str:
    """Generate visualization for state-specific queries"""
    import pandas as pd
    
    states = parameters.get('states', [])
    
    if chart_type == 'bar_chart':
        df = pd.DataFrame(data)
        if 'district' in df.columns and parameters.get('district_mode'):
            filename = viz_engine.generate_filename('district_bar')
            viz_engine.create_bar_chart(
                df, 'district', 'total',
                f'Top Districts in {", ".join(states)}', filename
            )
        else:
            filename = viz_engine.generate_filename('state_bar')
            viz_engine.create_bar_chart(
                df, 'state', 'total',
                f'Enrollment Data: {", ".join(states)}', filename
            )
        return f'/api/images/{filename}'
    
    elif chart_type == 'comparison':
        df = pd.DataFrame(data)
        metrics = [col for col in df.columns if 'age' in col.lower()][:3]
        filename = viz_engine.generate_filename('comparison')
        viz_engine.create_comparison_chart(
            df, states, metrics, f'State Comparison: {", ".join(states)}', filename
        )
        return f'/api/images/{filename}'
    
    elif chart_type == 'age_distribution':
        df = pd.DataFrame(data)
        filename = viz_engine.generate_filename('age_dist')
        viz_engine.create_age_distribution(
            df, f'Age Distribution: {", ".join(states)}', filename
        )
        return f'/api/images/{filename}'
    
    return None


def generate_fallback_response(user_message: str, query_type: str) -> dict:
    """Generate fallback response when Gemini is unavailable"""
    summary = data_processor.get_state_summary()
    numeric_cols = summary.select_dtypes(include=['number']).columns
    summary['total'] = summary[numeric_cols].sum(axis=1)
    
    if query_type == 'ranking' or 'top' in user_message.lower():
        top_states = summary.nlargest(10, 'total')
        response_lines = ["**Top 10 States by Total Enrollment:**\n"]
        for idx, row in top_states.iterrows():
            rank = list(top_states.index).index(idx) + 1
            response_lines.append(f"{rank}. {row['state']}: {row['total']:,.0f}")
        chart_type = 'bar_chart'
        
    elif query_type == 'trend':
        monthly = trend_analyzer.get_monthly_trends()
        if not monthly.empty:
            response_lines = [f"**Monthly Enrollment Trends:**\n"]
            response_lines.append(f"Total months: {len(monthly)}")
            response_lines.append(f"Latest: {monthly.iloc[-1]['total_enrollment']:,.0f}")
            chart_type = 'line_chart'
        else:
            response_lines = ["Trend data is being processed..."]
            chart_type = None
            
    else:
        total = summary['total'].sum()
        top_state = summary.nlargest(1, 'total').iloc[0]
        response_lines = [
            "**Aadhaar Data Summary:**\n",
            f"📊 Total States: {len(summary)}",
            f"📈 Total Enrollment: {total:,.0f}",
            f"📍 Top State: {top_state['state']} ({top_state['total']:,.0f})"
        ]
        chart_type = 'india_map'
    
    chart_url = None
    if chart_type:
        try:
            chart_url = generate_visualization({'chart_type': chart_type, 'parameters': {}})
        except:
            pass
    
    return {
        'success': True,
        'response': '\n'.join(response_lines),
        'chart_url': chart_url,
        'chart_type': chart_type
    }


if __name__ == '__main__':
    logger.info("Starting Aadhaar Trends Analysis Server...")
    logger.info(f"Server will run on http://localhost:{Config.PORT}")
    
    try:
        logger.info("Pre-loading data...")
        data_processor.load_all_data()
        trend_analyzer = TrendAnalyzer(data_processor)
        query_handler = QueryHandler(data_processor, gemini_analyzer)
        pattern_detector = PatternDetector(data_processor)
        anomaly_detector = AnomalyDetector(data_processor)
        data_loaded = True
        logger.info("Data loaded successfully!")
    except Exception as e:
        logger.warning(f"Failed to pre-load data: {e}")
        logger.info("Data will be loaded on first request")
    
    app.run(host='0.0.0.0', port=Config.PORT, debug=(Config.FLASK_ENV == 'development'))

