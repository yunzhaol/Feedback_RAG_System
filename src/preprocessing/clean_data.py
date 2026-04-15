"""
Data cleaning module for preprocessing raw feedback data.
Handles deduplication, normalization, and quality filtering.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Tuple
import re
from datetime import datetime


class FeedbackCleaner:
    """Clean and normalize raw feedback data."""
    
    def __init__(self, min_text_length: int = 20, max_text_length: int = 5000):
        """
        Initialize cleaner.
        
        Args:
            min_text_length: Minimum characters for valid feedback
            max_text_length: Maximum characters (extremely long texts truncated)
        """
        self.min_text_length = min_text_length
        self.max_text_length = max_text_length
    
    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove duplicate feedback entries.
        
        Args:
            df: Input DataFrame
        
        Returns:
            DataFrame with duplicates removed
        """
        initial_count = len(df)
        
        # Remove exact duplicates based on text
        df = df.drop_duplicates(subset=['text'], keep='first')
        
        # Remove near-duplicates (same text content with minor variations)
        # Use a simple approach: lowercase and remove special chars for comparison
        df['text_normalized'] = df['text'].str.lower().str.replace(r'[^\w\s]', '', regex=True)
        df = df.drop_duplicates(subset=['text_normalized'], keep='first')
        df = df.drop(columns=['text_normalized'])
        
        removed_count = initial_count - len(df)
        print(f"   Removed {removed_count} duplicates ({removed_count/initial_count*100:.1f}%)")
        
        return df
    
    def filter_by_length(self, df: pd.DataFrame) -> pd.DataFrame:
        """Filter out feedback that's too short or too long."""
        initial_count = len(df)
        
        df['text_length'] = df['text'].str.len()
        df = df[
            (df['text_length'] >= self.min_text_length) & 
            (df['text_length'] <= self.max_text_length)
        ]
        df = df.drop(columns=['text_length'])
        
        removed_count = initial_count - len(df)
        print(f"   Filtered {removed_count} by length ({removed_count/initial_count*100:.1f}%)")
        
        return df
    
    def normalize_dates(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize date formats to YYYY-MM-DD."""
        def parse_date(date_str):
            if pd.isna(date_str):
                return None
            
            try:
                # Try parsing different formats
                for fmt in ['%Y-%m-%d', '%Y-%m-%d %H:%M:%S', '%m/%d/%Y']:
                    try:
                        return pd.to_datetime(date_str, format=fmt).strftime('%Y-%m-%d')
                    except:
                        continue
                
                # If all fail, use pandas auto-parsing
                return pd.to_datetime(date_str).strftime('%Y-%m-%d')
            except:
                return None
        
        df['date'] = df['date'].apply(parse_date)
        
        # Remove rows with invalid dates
        valid_dates = df['date'].notna().sum()
        df = df[df['date'].notna()]
        
        print(f"   Normalized dates: {valid_dates} valid dates")
        
        return df
    
    def normalize_versions(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize version strings."""
        def clean_version(version_str):
            if pd.isna(version_str) or version_str == 'unknown':
                return 'unknown'
            
            # Extract version number pattern (e.g., 1.2.3, v1.2, etc.)
            match = re.search(r'(\d+\.?\d*\.?\d*)', str(version_str))
            if match:
                return match.group(1)
            return 'unknown'
        
        df['version'] = df['version'].apply(clean_version)
        
        version_counts = df['version'].value_counts()
        print(f"   Found {len(version_counts)} unique versions")
        
        return df
    
    def clean_text(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean text content while preserving meaning."""
        def clean_text_field(text):
            if pd.isna(text):
                return ""
            
            text = str(text)
            
            # Remove excessive whitespace
            text = re.sub(r'\s+', ' ', text)
            
            # Remove leading/trailing whitespace
            text = text.strip()
            
            # Keep original case and punctuation (important for sentiment)
            return text
        
        df['text'] = df['text'].apply(clean_text_field)
        
        return df
    
    def add_metadata(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add useful metadata fields."""
        # Text statistics
        df['text_length'] = df['text'].str.len()
        df['word_count'] = df['text'].str.split().str.len()
        
        # Date-based features
        df['year'] = pd.to_datetime(df['date']).dt.year
        df['month'] = pd.to_datetime(df['date']).dt.month
        df['year_month'] = pd.to_datetime(df['date']).dt.to_period('M').astype(str)
        
        return df
    
    def clean(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, dict]:
        """
        Run full cleaning pipeline.
        
        Args:
            df: Raw DataFrame
        
        Returns:
            Tuple of (cleaned DataFrame, statistics dict)
        """
        print("🧹 Cleaning data...")
        
        initial_count = len(df)
        stats = {'initial_count': initial_count}
        
        # Step 1: Remove duplicates
        df = self.remove_duplicates(df)
        stats['after_dedup'] = len(df)
        
        # Step 2: Filter by length
        df = self.filter_by_length(df)
        stats['after_length_filter'] = len(df)
        
        # Step 3: Normalize dates
        df = self.normalize_dates(df)
        stats['after_date_normalization'] = len(df)
        
        # Step 4: Normalize versions
        df = self.normalize_versions(df)
        
        # Step 5: Clean text
        df = self.clean_text(df)
        
        # Step 6: Add metadata
        df = self.add_metadata(df)
        
        stats['final_count'] = len(df)
        stats['removal_rate'] = (initial_count - len(df)) / initial_count * 100
        
        print(f"\n✅ Cleaning complete:")
        print(f"   Initial: {initial_count:,} → Final: {len(df):,}")
        print(f"   Removed: {initial_count - len(df):,} ({stats['removal_rate']:.1f}%)")
        
        return df, stats


def load_raw_data(company: str) -> pd.DataFrame:
    """Load raw data for a company (app reviews + Reddit posts)."""
    from config import Config
    
    dfs = []
    
    # Load app reviews
    reviews_path = Config.get_data_path(company, 'raw')
    if reviews_path.exists():
        print(f"📂 Loading app reviews from: {reviews_path}")
        dfs.append(pd.read_csv(reviews_path))
    
    # Load Reddit posts
    reddit_path = Config.RAW_DATA_DIR / f"{company}_reddit.csv"
    if reddit_path.exists():
        print(f"📂 Loading Reddit posts from: {reddit_path}")
        dfs.append(pd.read_csv(reddit_path))
    
    if not dfs:
        raise FileNotFoundError(f"No raw data found for {company}")
    
    # Combine all sources
    combined_df = pd.concat(dfs, ignore_index=True)
    print(f"📊 Loaded {len(combined_df):,} total feedback items for {company}")
    
    return combined_df


if __name__ == "__main__":
    # Test cleaning on one company
    from config import Config
    
    company = 'spotify'
    df = load_raw_data(company)
    
    cleaner = FeedbackCleaner()
    cleaned_df, stats = cleaner.clean(df)
    
    print(f"\nSample cleaned data:")
    print(cleaned_df[['company', 'platform', 'date', 'rating', 'text']].head())
