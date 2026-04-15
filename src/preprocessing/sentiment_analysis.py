"""
Sentiment analysis module for extracting sentiment from feedback.
Uses both rule-based and transformer-based approaches.
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple
from tqdm import tqdm

# Check transformers availability without importing pipeline (avoids scipy chain)
try:
    import transformers as _transformers_check
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    print("⚠️  transformers not available. Using fallback sentiment analysis.")
    TRANSFORMERS_AVAILABLE = False

try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    VADER_AVAILABLE = True
except ImportError:
    print("⚠️  vaderSentiment not available. Using basic sentiment analysis.")
    VADER_AVAILABLE = False


class SentimentAnalyzer:
    """Extract sentiment scores from text feedback."""
    
    def __init__(self, method: str = 'vader'):
        """
        Initialize sentiment analyzer.
        
        Args:
            method: Sentiment analysis method ('vader', 'transformer', 'rating')
        """
        self.method = method
        
        if method == 'vader' and VADER_AVAILABLE:
            self.vader = SentimentIntensityAnalyzer()
            print("✅ Using VADER sentiment analyzer")
        
        elif method == 'transformer' and TRANSFORMERS_AVAILABLE:
            print("⏳ Loading transformer model...")
            from transformers import pipeline  # lazy import — avoids scipy at module level
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="distilbert-base-uncased-finetuned-sst-2-english"
            )
            print("✅ Using transformer sentiment analyzer")
        
        elif method == 'rating':
            print("✅ Using rating-based sentiment")
        
        else:
            print(f"⚠️  {method} not available, falling back to rating-based sentiment")
            self.method = 'rating'
    
    def analyze_vader(self, text: str) -> Dict[str, float]:
        """Analyze sentiment using VADER."""
        scores = self.vader.polarity_scores(text)
        
        return {
            'sentiment_score': scores['compound'],  # -1 to +1
            'sentiment_positive': scores['pos'],
            'sentiment_negative': scores['neg'],
            'sentiment_neutral': scores['neu'],
            'sentiment_method': 'vader'
        }
    
    def analyze_transformer(self, text: str) -> Dict[str, float]:
        """Analyze sentiment using transformer model."""
        try:
            result = self.sentiment_pipeline(text[:512])[0]  # Truncate to model max length
            
            score = result['score'] if result['label'] == 'POSITIVE' else -result['score']
            
            return {
                'sentiment_score': score,
                'sentiment_positive': result['score'] if result['label'] == 'POSITIVE' else 0,
                'sentiment_negative': result['score'] if result['label'] == 'NEGATIVE' else 0,
                'sentiment_neutral': 0,
                'sentiment_method': 'transformer'
            }
        except Exception as e:
            return self.analyze_rating(None)
    
    def analyze_rating(self, rating: float) -> Dict[str, float]:
        """Convert rating to sentiment score."""
        if pd.isna(rating) or rating is None:
            # Neutral if no rating
            return {
                'sentiment_score': 0.0,
                'sentiment_positive': 0.0,
                'sentiment_negative': 0.0,
                'sentiment_neutral': 1.0,
                'sentiment_method': 'rating'
            }
        
        # Convert rating (1-5) to sentiment (-1 to +1)
        # 1,2 = negative, 3 = neutral, 4,5 = positive
        if rating <= 2:
            sentiment_score = -0.5 - (2 - rating) * 0.25
            return {
                'sentiment_score': sentiment_score,
                'sentiment_positive': 0.0,
                'sentiment_negative': abs(sentiment_score),
                'sentiment_neutral': 0.0,
                'sentiment_method': 'rating'
            }
        elif rating >= 4:
            sentiment_score = 0.5 + (rating - 4) * 0.25
            return {
                'sentiment_score': sentiment_score,
                'sentiment_positive': sentiment_score,
                'sentiment_negative': 0.0,
                'sentiment_neutral': 0.0,
                'sentiment_method': 'rating'
            }
        else:
            return {
                'sentiment_score': 0.0,
                'sentiment_positive': 0.0,
                'sentiment_negative': 0.0,
                'sentiment_neutral': 1.0,
                'sentiment_method': 'rating'
            }
    
    def analyze_text(self, text: str, rating: float = None) -> Dict[str, float]:
        """
        Analyze sentiment from text or rating.
        
        Args:
            text: Feedback text
            rating: Numerical rating (if available)
        
        Returns:
            Dictionary with sentiment scores
        """
        if self.method == 'vader' and VADER_AVAILABLE:
            return self.analyze_vader(text)
        elif self.method == 'transformer' and TRANSFORMERS_AVAILABLE:
            return self.analyze_transformer(text)
        else:
            return self.analyze_rating(rating)
    
    def analyze_dataframe(self, df: pd.DataFrame, batch_size: int = 32) -> pd.DataFrame:
        """
        Analyze sentiment for all rows in DataFrame.
        
        Args:
            df: Input DataFrame with 'text' and optionally 'rating' columns
            batch_size: Batch size for transformer processing
        
        Returns:
            DataFrame with sentiment columns added
        """
        print(f"🎭 Analyzing sentiment using {self.method}...")
        
        sentiment_results = []
        
        for idx, row in tqdm(df.iterrows(), total=len(df), desc="Sentiment analysis"):
            result = self.analyze_text(
                row.get('text', ''),
                row.get('rating', None)
            )
            sentiment_results.append(result)
        
        # Add sentiment columns to dataframe
        sentiment_df = pd.DataFrame(sentiment_results)
        df = pd.concat([df, sentiment_df], axis=1)
        
        # Add sentiment category
        df['sentiment_category'] = df['sentiment_score'].apply(
            lambda x: 'positive' if x > 0.1 else ('negative' if x < -0.1 else 'neutral')
        )
        
        print(f"\n✅ Sentiment analysis complete:")
        print(f"   Positive: {(df['sentiment_category'] == 'positive').sum():,}")
        print(f"   Neutral:  {(df['sentiment_category'] == 'neutral').sum():,}")
        print(f"   Negative: {(df['sentiment_category'] == 'negative').sum():,}")
        print(f"   Avg score: {df['sentiment_score'].mean():.3f}")
        
        return df


def add_sentiment_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add additional sentiment-based features.
    
    Args:
        df: DataFrame with sentiment_score column
    
    Returns:
        DataFrame with additional features
    """
    # Sentiment strength (absolute value)
    df['sentiment_strength'] = df['sentiment_score'].abs()
    
    # Sentiment polarity bins
    df['sentiment_bin'] = pd.cut(
        df['sentiment_score'],
        bins=[-1, -0.5, -0.1, 0.1, 0.5, 1],
        labels=['very_negative', 'negative', 'neutral', 'positive', 'very_positive']
    )
    
    # Flag extreme sentiments
    df['is_extreme_sentiment'] = (df['sentiment_strength'] > 0.7)
    
    return df


if __name__ == "__main__":
    # Test sentiment analysis
    test_texts = [
        "This app is absolutely amazing! Love it so much!",
        "Terrible experience. Keeps crashing all the time.",
        "It's okay, nothing special.",
        "Great update! Fixed all my issues.",
        "Worst app ever. Completely unusable."
    ]
    
    analyzer = SentimentAnalyzer(method='vader')
    
    for text in test_texts:
        result = analyzer.analyze_text(text)
        print(f"\nText: {text}")
        print(f"Score: {result['sentiment_score']:.3f}")
        print(f"Category: {'positive' if result['sentiment_score'] > 0.1 else ('negative' if result['sentiment_score'] < -0.1 else 'neutral')}")
