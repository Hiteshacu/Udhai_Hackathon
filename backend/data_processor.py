"""
Data Processor Module - Handles loading and preprocessing of Aadhaar datasets
"""
import pandas as pd
import numpy as np
from pathlib import Path
import pickle
from typing import Dict, List, Optional, Tuple
import logging
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataProcessor:
    """Handles data loading, merging, and preprocessing"""
    
    def __init__(self):
        self.biometric_data = None
        self.demographic_data = None
        self.enrolment_data = None
        self.merged_data = None
        
    def load_all_data(self, use_cache: bool = True) -> pd.DataFrame:
        """Load and merge all Aadhaar datasets"""
        
        # Check cache first
        if use_cache and Config.CACHE_ENABLED and Config.CACHE_FILE.exists():
            logger.info("Loading from cache...")
            try:
                with open(Config.CACHE_FILE, 'rb') as f:
                    self.merged_data = pickle.load(f)
                logger.info(f"Loaded {len(self.merged_data)} records from cache")
                return self.merged_data
            except Exception as e:
                logger.warning(f"Cache load failed: {e}, loading from CSV...")
        
        # Load data from CSVs
        logger.info("Loading data from CSV files...")
        self.biometric_data = self._load_dataset(Config.BIOMETRIC_DIR, "biometric")
        self.demographic_data = self._load_dataset(Config.DEMOGRAPHIC_DIR, "demographic")
        self.enrolment_data = self._load_dataset(Config.ENROLMENT_DIR, "enrolment")
        
        # Merge datasets
        logger.info("Merging datasets...")
        self.merged_data = self._merge_datasets()
        
        # Cache the result
        if Config.CACHE_ENABLED:
            logger.info("Caching processed data...")
            with open(Config.CACHE_FILE, 'wb') as f:
                pickle.dump(self.merged_data, f)
        
        logger.info(f"Total records loaded: {len(self.merged_data)}")
        return self.merged_data
    
    def _load_dataset(self, directory: Path, dataset_type: str) -> pd.DataFrame:
        """Load all CSV files from a directory"""
        csv_files = sorted(directory.glob("*.csv"))
        logger.info(f"Loading {len(csv_files)} {dataset_type} files...")
        
        dfs = []
        for csv_file in csv_files:
            try:
                df = pd.read_csv(csv_file, low_memory=False)
                dfs.append(df)
                logger.info(f"  Loaded {csv_file.name}: {len(df)} records")
            except Exception as e:
                logger.error(f"  Error loading {csv_file.name}: {e}")
        
        if not dfs:
            raise ValueError(f"No data loaded for {dataset_type}")
        
        combined = pd.concat(dfs, ignore_index=True)
        logger.info(f"Combined {dataset_type}: {len(combined)} records")
        return combined
    
    def _merge_datasets(self) -> pd.DataFrame:
        """Merge biometric, demographic, and enrolment data"""
        
        # Add prefix to column names to avoid conflicts
        bio_cols = {col: f'bio_{col}' if col not in ['date', 'state', 'district', 'pincode'] else col 
                    for col in self.biometric_data.columns}
        demo_cols = {col: f'demo_{col}' if col not in ['date', 'state', 'district', 'pincode'] else col 
                     for col in self.demographic_data.columns}
        enrol_cols = {col: f'enrol_{col}' if col not in ['date', 'state', 'district', 'pincode'] else col 
                      for col in self.enrolment_data.columns}
        
        # Aggregate by key columns to ensure uniqueness before merge
        merge_keys = ['date', 'state', 'district', 'pincode']
        
        # Helper to aggregate numeric columns
        def aggregate_df(df, name):
            if df is None or df.empty:
                return df
                
            # Filter only numeric columns plus keys
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            # Ensure keys are present but not double counted if numeric
            keep_cols = list(set(merge_keys + numeric_cols))
            
            # Group by keys and sum numeric values
            try:
                agg_df = df[keep_cols].groupby(merge_keys, as_index=False).sum()
                logger.info(f"Aggregated {name}: {len(df)} -> {len(agg_df)} rows")
                return agg_df
            except Exception as e:
                logger.warning(f"Could not aggregate {name}: {e}")
                return df

        # Aggregate each dataset
        self.biometric_data = aggregate_df(self.biometric_data, "biometric")
        self.demographic_data = aggregate_df(self.demographic_data, "demographic")
        self.enrolment_data = aggregate_df(self.enrolment_data, "enrolment")

        bio_df = self.biometric_data.rename(columns=bio_cols)
        demo_df = self.demographic_data.rename(columns=demo_cols)
        enrol_df = self.enrolment_data.rename(columns=enrol_cols)
        
        # Merge on common keys
        merged = bio_df.merge(demo_df, on=['date', 'state', 'district', 'pincode'], how='outer')
        merged = merged.merge(enrol_df, on=['date', 'state', 'district', 'pincode'], how='outer')
        
        # Parse dates
        merged['date'] = pd.to_datetime(merged['date'], format='%d-%m-%Y', errors='coerce')
        
        # Clean state names
        merged['state'] = merged['state'].str.strip()
        
        return merged
    
    def get_state_summary(self) -> pd.DataFrame:
        """Get aggregated data by state"""
        if self.merged_data is None:
            self.load_all_data()
        
        numeric_cols = self.merged_data.select_dtypes(include=[np.number]).columns
        summary = self.merged_data.groupby('state')[numeric_cols].sum().reset_index()
        return summary
    
    def get_temporal_data(self, metric: str = 'all') -> pd.DataFrame:
        """Get time-series data"""
        if self.merged_data is None:
            self.load_all_data()
        
        temporal = self.merged_data.copy()
        temporal['month'] = temporal['date'].dt.to_period('M')
        
        numeric_cols = temporal.select_dtypes(include=[np.number]).columns
        monthly = temporal.groupby('month')[numeric_cols].sum().reset_index()
        monthly['month'] = monthly['month'].astype(str)
        
        return monthly
    
    def get_district_data(self, state: Optional[str] = None) -> pd.DataFrame:
        """Get district-level aggregated data"""
        if self.merged_data is None:
            self.load_all_data()
        
        data = self.merged_data
        if state:
            data = data[data['state'] == state]
        
        numeric_cols = data.select_dtypes(include=[np.number]).columns
        district_summary = data.groupby(['state', 'district'])[numeric_cols].sum().reset_index()
        
        return district_summary
    
    def search_data(self, query: str) -> pd.DataFrame:
        """Search data based on text query"""
        if self.merged_data is None:
            self.load_all_data()
        
        # Simple text search in state and district
        mask = (
            self.merged_data['state'].str.contains(query, case=False, na=False) |
            self.merged_data['district'].str.contains(query, case=False, na=False)
        )
        return self.merged_data[mask]
    
    def get_top_states(self, metric: str, n: int = 10) -> pd.DataFrame:
        """Get top N states by a specific metric"""
        summary = self.get_state_summary()
        
        if metric not in summary.columns:
            # Try to find similar column
            matching_cols = [col for col in summary.columns if metric.lower() in col.lower()]
            if matching_cols:
                metric = matching_cols[0]
            else:
                raise ValueError(f"Metric '{metric}' not found")
        
        top_states = summary.nlargest(n, metric)[['state', metric]]
        return top_states
    
    def get_enrollment_statistics(self) -> dict:
        """Get comprehensive enrollment statistics for map visualization"""
        if self.merged_data is None:
            self.load_all_data()
        
        state_summary = self.get_state_summary()
        
        # Use only enrol_ columns to avoid duplicate counting
        enrol_cols = [col for col in state_summary.columns if col.startswith('enrol_')]
        
        # If no enrol columns, fall back to age columns
        if not enrol_cols:
            enrol_cols = [col for col in state_summary.columns if 'age' in col.lower()]
        
        # Calculate total enrollments per state using only enrol columns
        if enrol_cols:
            state_summary['total_enrollment'] = state_summary[enrol_cols].sum(axis=1)
        else:
            numeric_cols = state_summary.select_dtypes(include=[np.number]).columns
            state_summary['total_enrollment'] = state_summary[numeric_cols].sum(axis=1)
        
        # Age group totals - use enrol_ prefixed columns
        age_cols = [col for col in enrol_cols if 'age' in col.lower()]
        if age_cols:
            state_summary['age_0_5_total'] = state_summary[[col for col in age_cols if '0' in col or '5' in col]].sum(axis=1)
            state_summary['age_5_17_total'] = state_summary[[col for col in age_cols if '17' in col]].sum(axis=1)
            state_summary['age_18_plus_total'] = state_summary[[col for col in age_cols if '18' in col or 'greater' in col.lower()]].sum(axis=1)
        else:
            state_summary['age_0_5_total'] = 0
            state_summary['age_5_17_total'] = 0
            state_summary['age_18_plus_total'] = 0
        
        # Calculate statistics
        total_enrollment = state_summary['total_enrollment'].sum()
        avg_per_state = state_summary['total_enrollment'].mean()
        
        # Get top and bottom performers
        top_5 = state_summary.nlargest(5, 'total_enrollment')[['state', 'total_enrollment']].to_dict('records')
        bottom_5 = state_summary.nsmallest(5, 'total_enrollment')[['state', 'total_enrollment']].to_dict('records')
        
        return {
            'total_enrollment': int(total_enrollment),
            'total_states': len(state_summary),
            'average_per_state': int(avg_per_state),
            'top_performers': top_5,
            'bottom_performers': bottom_5,
            'state_data': state_summary[['state', 'total_enrollment', 'age_0_5_total', 'age_5_17_total', 'age_18_plus_total']].to_dict('records')
        }
    
    def get_state_rankings(self, metric: str = 'total') -> pd.DataFrame:
        """Get ranked list of states by specified metric"""
        if self.merged_data is None:
            self.load_all_data()
        
        state_summary = self.get_state_summary()
        numeric_cols = state_summary.select_dtypes(include=[np.number]).columns
        
        # Calculate total if metric is 'total'
        if metric == 'total':
            state_summary['total'] = state_summary[numeric_cols].sum(axis=1)
        elif metric not in state_summary.columns:
            # Try to find matching column
            matching = [col for col in numeric_cols if metric.lower() in col.lower()]
            if matching:
                metric = matching[0]
            else:
                state_summary['total'] = state_summary[numeric_cols].sum(axis=1)
                metric = 'total'
        
        # Sort and add rank
        ranked = state_summary.sort_values(metric, ascending=False).reset_index(drop=True)
        ranked['rank'] = range(1, len(ranked) + 1)
        
        return ranked[['rank', 'state', metric]]
    
    def get_map_visualization_data(self) -> dict:
        """Get formatted data specifically for India map visualization"""
        if self.merged_data is None:
            self.load_all_data()
        
        state_summary = self.get_state_summary()
        
        # Use only enrol_ columns to avoid duplicate counting
        enrol_cols = [col for col in state_summary.columns if col.startswith('enrol_')]
        
        # If no enrol columns, fall back to age columns
        if not enrol_cols:
            enrol_cols = [col for col in state_summary.columns if 'age' in col.lower()]
        
        # Calculate totals using only enrol columns
        if enrol_cols:
            state_summary['total_enrollment'] = state_summary[enrol_cols].sum(axis=1)
        else:
            # Fallback: use all numeric columns
            numeric_cols = state_summary.select_dtypes(include=[np.number]).columns
            state_summary['total_enrollment'] = state_summary[numeric_cols].sum(axis=1)
        
        # Age group calculations - use enrol_ prefixed columns
        age_cols = [col for col in enrol_cols if 'age' in col.lower()]
        if age_cols:
            state_summary['age_0_5'] = state_summary[[col for col in age_cols if '0_5' in col or '0-5' in col]].sum(axis=1)
            state_summary['age_5_17'] = state_summary[[col for col in age_cols if '5_17' in col or '5-17' in col]].sum(axis=1)
            state_summary['age_18_plus'] = state_summary[[col for col in age_cols if '18' in col]].sum(axis=1)
        else:
            # Set to zero if no age columns found
            state_summary['age_0_5'] = 0
            state_summary['age_5_17'] = 0
            state_summary['age_18_plus'] = 0
        
        # Sort by enrollment
        state_summary = state_summary.sort_values('total_enrollment', ascending=False)
        
        return {
            'states': state_summary['state'].tolist(),
            'values': state_summary['total_enrollment'].tolist(),
            'age_0_5': state_summary['age_0_5'].tolist(),
            'age_5_17': state_summary['age_5_17'].tolist(),
            'age_18_plus': state_summary['age_18_plus'].tolist(),
            'max_value': float(state_summary['total_enrollment'].max()),
            'min_value': float(state_summary['total_enrollment'].min()),
            'avg_value': float(state_summary['total_enrollment'].mean())
        }
    
    def get_age_range_data(self, state_name: str, min_age: int, max_age: int) -> dict:
        """
        Get district-level data for a specific age range within a state.
        
        Args:
            state_name: Name of the state
            min_age: Minimum age in range
            max_age: Maximum age in range
            
        Returns:
            Dictionary with district-wise counts for the age range
        """
        if self.merged_data is None:
            self.load_all_data()
        
        # Filter for the specific state
        state_data = self.merged_data[self.merged_data['state'] == state_name].copy()
        
        if state_data.empty:
            return {
                'success': False,
                'error': f'No data found for state: {state_name}',
                'districts': []
            }
        
        # Map age range to column names
        age_columns = self._get_age_columns_for_range(min_age, max_age)
        
        if not age_columns:
            return {
                'success': False,
                'error': f'No age columns found for range {min_age}-{max_age}',
                'districts': []
            }
        
        # Group by district and sum the relevant age columns
        district_data = state_data.groupby('district')[age_columns].sum().reset_index()
        
        # Calculate total for each district
        district_data['total_enrollment'] = district_data[age_columns].sum(axis=1)
        
        # Sort by enrollment (highest first)
        district_data = district_data.sort_values('total_enrollment', ascending=False)
        
        # Format results
        districts = []
        for _, row in district_data.iterrows():
            districts.append({
                'district': row['district'],
                'total_enrollment': int(row['total_enrollment']),
                'count': int(row['total_enrollment'])  # Alias for compatibility
            })
        
        # Calculate state total
        state_total = district_data['total_enrollment'].sum()
        
        return {
            'success': True,
            'state': state_name,
            'age_range': {'min': min_age, 'max': max_age},
            'total_count': int(state_total),
            'district_count': len(districts),
            'districts': districts
        }
    
    def _get_age_columns_for_range(self, min_age: int, max_age: int) -> List[str]:
        """
        Map age range to actual column names in the dataset.
        
        Dataset has 3 age columns:
        - enrol_age_0_5: Ages 0-5
        - enrol_age_5_17: Ages 5-17  
        - enrol_age_18_greater: Ages 18+
        
        Returns list of column names that fall within the age range.
        """
        if self.merged_data is None:
            return []
        
        # Get all columns
        all_cols = self.merged_data.columns.tolist()
        age_cols = []
        
        # Map age ranges to actual columns
        # Ages 0-5
        if not (max_age < 0 or min_age > 5):
            if 'enrol_age_0_5' in all_cols:
                age_cols.append('enrol_age_0_5')
        
        # Ages 5-17 (overlaps with 0-5 at age 5)
        if not (max_age < 5 or min_age > 17):
            if 'enrol_age_5_17' in all_cols:
                age_cols.append('enrol_age_5_17')
        
        # Ages 18+
        if max_age >= 18:
            if 'enrol_age_18_greater' in all_cols:
                age_cols.append('enrol_age_18_greater')
        
        return age_cols
