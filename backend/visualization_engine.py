"""
Visualization Engine - Generates charts and maps using Seaborn, Matplotlib, and Plotly
"""
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, Dict, List
import logging
from datetime import datetime
from config import Config

logger = logging.getLogger(__name__)

# Set style
sns.set_style("darkgrid")
sns.set_palette(Config.COLOR_PALETTE)


class VisualizationEngine:
    """Generates data visualizations and animations"""
    
    def __init__(self):
        self.output_dir = Config.IMAGES_DIR
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def create_bar_chart(self, data: pd.DataFrame, x_col: str, y_col: str, 
                        title: str, filename: str) -> str:
        """Create an animated bar chart"""
        plt.figure(figsize=Config.FIGURE_SIZE, dpi=Config.DPI)
        
        # Sort by value for better visualization
        data_sorted = data.sort_values(y_col, ascending=False).head(15)
        
        # Create bar plot with custom colors
        colors = sns.color_palette("rocket", len(data_sorted))
        bars = plt.barh(data_sorted[x_col], data_sorted[y_col], color=colors)
        
        # Customize
        plt.xlabel(y_col.replace('_', ' ').title(), fontsize=12, fontweight='bold')
        plt.ylabel(x_col.replace('_', ' ').title(), fontsize=12, fontweight='bold')
        plt.title(title, fontsize=14, fontweight='bold', pad=20)
        plt.gca().invert_yaxis()
        
        # Add value labels
        for i, (idx, row) in enumerate(data_sorted.iterrows()):
            plt.text(row[y_col], i, f" {row[y_col]:,.0f}", 
                    va='center', fontsize=9, fontweight='bold')
        
        plt.tight_layout()
        
        # Save
        filepath = self.output_dir / filename
        plt.savefig(filepath, bbox_inches='tight', facecolor='white')
        plt.close()
        
        logger.info(f"Bar chart saved: {filepath}")
        return str(filepath)
    
    def create_line_chart(self, data: pd.DataFrame, x_col: str, y_col: str,
                         title: str, filename: str, group_col: Optional[str] = None) -> str:
        """Create line chart for time series data"""
        plt.figure(figsize=Config.FIGURE_SIZE, dpi=Config.DPI)
        
        if group_col and group_col in data.columns:
            # Multiple lines
            for group in data[group_col].unique()[:10]:  # Limit to 10 lines
                group_data = data[data[group_col] == group]
                plt.plot(group_data[x_col], group_data[y_col], 
                        marker='o', linewidth=2, label=group, alpha=0.8)
            plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        else:
            # Single line
            plt.plot(data[x_col], data[y_col], marker='o', 
                    linewidth=3, markersize=8, color='#FF6600')
        
        plt.xlabel(x_col.replace('_', ' ').title(), fontsize=12, fontweight='bold')
        plt.ylabel(y_col.replace('_', ' ').title(), fontsize=12, fontweight='bold')
        plt.title(title, fontsize=14, fontweight='bold', pad=20)
        plt.xticks(rotation=45, ha='right')
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        filepath = self.output_dir / filename
        plt.savefig(filepath, bbox_inches='tight', facecolor='white')
        plt.close()
        
        logger.info(f"Line chart saved: {filepath}")
        return str(filepath)
    
    def create_heatmap(self, data: pd.DataFrame, title: str, filename: str) -> str:
        """Create heatmap for correlation or distribution"""
        plt.figure(figsize=(14, 10), dpi=Config.DPI)
        
        # Prepare data - select numeric columns
        numeric_data = data.select_dtypes(include=[np.number])
        
        if 'state' in data.columns:
            numeric_data.index = data['state']
        
        # Create heatmap
        sns.heatmap(numeric_data.head(20).T, annot=True, fmt='.0f', 
                   cmap='YlOrRd', linewidths=0.5, cbar_kws={'label': 'Count'})
        
        plt.title(title, fontsize=14, fontweight='bold', pad=20)
        plt.xlabel('States', fontsize=12, fontweight='bold')
        plt.ylabel('Metrics', fontsize=12, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        plt.yticks(rotation=0)
        
        plt.tight_layout()
        
        filepath = self.output_dir / filename
        plt.savefig(filepath, bbox_inches='tight', facecolor='white')
        plt.close()
        
        logger.info(f"Heatmap saved: {filepath}")
        return str(filepath)
    
    def create_india_map(self, data: pd.DataFrame, metric_col: str, 
                        title: str, filename: str) -> str:
        """Create choropleth map of India with state-wise data"""
        
        # India state codes mapping
        state_codes = {
            'Andhra Pradesh': 'AP', 'Arunachal Pradesh': 'AR', 'Assam': 'AS',
            'Bihar': 'BR', 'Chhattisgarh': 'CT', 'Goa': 'GA', 'Gujarat': 'GJ',
            'Haryana': 'HR', 'Himachal Pradesh': 'HP', 'Jharkhand': 'JH',
            'Karnataka': 'KA', 'Kerala': 'KL', 'Madhya Pradesh': 'MP',
            'Maharashtra': 'MH', 'Manipur': 'MN', 'Meghalaya': 'ML',
            'Mizoram': 'MZ', 'Nagaland': 'NL', 'Odisha': 'OR', 'Punjab': 'PB',
            'Rajasthan': 'RJ', 'Sikkim': 'SK', 'Tamil Nadu': 'TN',
            'Telangana': 'TG', 'Tripura': 'TR', 'Uttar Pradesh': 'UP',
            'Uttarakhand': 'UT', 'West Bengal': 'WB',
            'Andaman and Nicobar Islands': 'AN', 'Chandigarh': 'CH',
            'Dadra and Nagar Haveli and Daman and Diu': 'DH',
            'Delhi': 'DL', 'Jammu and Kashmir': 'JK', 'Ladakh': 'LA',
            'Lakshadweep': 'LD', 'Puducherry': 'PY'
        }
        
        # Prepare data
        df_map = data.copy()
        if 'state' in df_map.columns:
            df_map['state_code'] = df_map['state'].map(state_codes)
            df_map = df_map.dropna(subset=['state_code'])
        
        # Create choropleth using Plotly
        fig = go.Figure(data=go.Choropleth(
            locations=df_map['state_code'],
            z=df_map[metric_col],
            locationmode='ISO-3',
            colorscale='Reds',
            text=df_map['state'],
            colorbar_title=metric_col.replace('_', ' ').title(),
            hovertemplate='<b>%{text}</b><br>' + 
                         f'{metric_col}: %{{z:,.0f}}<extra></extra>'
        ))
        
        fig.update_geos(
            scope='asia',
            projection_type='mercator',
            showland=True,
            landcolor='rgb(243, 243, 243)',
            coastlinecolor='rgb(204, 204, 204)',
            showcountries=True,
            countrycolor='rgb(204, 204, 204)',
            center=dict(lat=22, lon=79),
            lonaxis_range=[68, 98],
            lataxis_range=[6, 38]
        )
        
        fig.update_layout(
            title_text=title,
            title_font_size=18,
            title_x=0.5,
            geo=dict (
                showframe=False,
                showcoastlines=True,
                projection_type='mercator'
            ),
            height=700,
            margin=dict(l=0, r=0, t=50, b=0)
        )
        
        filepath = self.output_dir / filename
        fig.write_html(str(filepath))
        
        logger.info(f"India map saved: {filepath}")
        return str(filepath)
    
    def create_age_distribution(self, data: pd.DataFrame, title: str, filename: str) -> str:
        """Create stacked bar chart for age distribution"""
        plt.figure(figsize=(14, 8), dpi=Config.DPI)
        
        # Find age-related columns
        age_cols = [col for col in data.columns if 'age' in col.lower() and data[col].dtype in [np.int64, np.float64]]
        
        if not age_cols or 'state' not in data.columns:
            logger.warning("Insufficient data for age distribution chart")
            return ""
        
        # Prepare data
        plot_data = data.nlargest(15, age_cols[0])[['state'] + age_cols]
        plot_data = plot_data.set_index('state')
        
        # Create stacked bar chart
        ax = plot_data.plot(kind='bar', stacked=True, figsize=(14, 8), 
                           colormap='viridis', width=0.8)
        
        plt.xlabel('State', fontsize=12, fontweight='bold')
        plt.ylabel('Count', fontsize=12, fontweight='bold')
        plt.title(title, fontsize=14, fontweight='bold', pad=20)
        plt.xticks(rotation=45, ha='right')
        plt.legend(title='Age Groups', bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        
        filepath = self.output_dir / filename
        plt.savefig(filepath, bbox_inches='tight', facecolor='white')
        plt.close()
        
        logger.info(f"Age distribution chart saved: {filepath}")
        return str(filepath)
    
    def create_comparison_chart(self, data: pd.DataFrame, states: List[str], 
                               metrics: List[str], title: str, filename: str) -> str:
        """Create side-by-side comparison chart"""
        if 'state' not in data.columns:
            return ""
        
        # Filter data
        comparison_data = data[data['state'].isin(states)]
        
        if comparison_data.empty:
            logger.warning(f"No data found for states: {states}")
            return ""
        
        fig, axes = plt.subplots(1, len(metrics), figsize=(6 * len(metrics), 6), dpi=Config.DPI)
        
        if len(metrics) == 1:
            axes = [axes]
        
        for idx, metric in enumerate(metrics):
            if metric in comparison_data.columns:
                ax = axes[idx]
                comparison_data.plot(x='state', y=metric, kind='bar', ax=ax, 
                                    color=sns.color_palette("husl", len(states)))
                ax.set_title(metric.replace('_', ' ').title(), fontweight='bold')
                ax.set_xlabel('')
                ax.set_ylabel('Count', fontweight='bold')
                ax.tick_params(axis='x', rotation=45)
        
        plt.suptitle(title, fontsize=16, fontweight='bold', y=1.02)
        plt.tight_layout()
        
        filepath = self.output_dir / filename
        plt.savefig(filepath, bbox_inches='tight', facecolor='white')
        plt.close()
        
        logger.info(f"Comparison chart saved: {filepath}")
        return str(filepath)
    
    def generate_filename(self, chart_type: str) -> str:
        """Generate unique filename for chart"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{chart_type}_{timestamp}.png"
