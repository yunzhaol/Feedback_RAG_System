"""
Main preprocessing pipeline.
Orchestrates data cleaning, sentiment analysis, and embedding generation.
"""

import pandas as pd
from pathlib import Path
import sys
import argparse
from typing import List

sys.path.append(str(Path(__file__).parent.parent))
from config import Config
from preprocessing.clean_data import FeedbackCleaner, load_raw_data
from preprocessing.sentiment_analysis import SentimentAnalyzer, add_sentiment_features
from preprocessing.generate_embeddings import EmbeddingGenerator


class PreprocessingPipeline:
    """Complete preprocessing pipeline for feedback data."""
    
    def __init__(
        self,
        sentiment_method: str = 'vader',
        embedding_method: str = 'sentence-transformers'
    ):
        """
        Initialize pipeline.
        
        Args:
            sentiment_method: Method for sentiment analysis
            embedding_method: Method for embedding generation
        """
        self.cleaner = FeedbackCleaner()
        self.sentiment_analyzer = SentimentAnalyzer(method=sentiment_method)
        self.embedding_generator = EmbeddingGenerator(method=embedding_method)
    
    def process_company(self, company: str) -> pd.DataFrame:
        """
        Run full preprocessing pipeline for one company.
        
        Args:
            company: Company name (spotify, notion, uber)
        
        Returns:
            Processed DataFrame
        """
        print(f"\n{'='*60}")
        print(f"🔄 PREPROCESSING: {company.upper()}")
        print(f"{'='*60}\n")
        
        # Step 1: Load raw data
        print("▶️  Step 1: Loading raw data...")
        df = load_raw_data(company)
        print(f"   Loaded {len(df):,} feedback items\n")
        
        # Step 2: Clean data
        print("▶️  Step 2: Cleaning data...")
        df, clean_stats = self.cleaner.clean(df)
        print()
        
        # Step 3: Sentiment analysis
        print("▶️  Step 3: Analyzing sentiment...")
        df = self.sentiment_analyzer.analyze_dataframe(df)
        df = add_sentiment_features(df)
        print()
        
        # Step 4: Generate embeddings
        print("▶️  Step 4: Generating embeddings...")
        df = self.embedding_generator.embed_dataframe(df, batch_size=100)
        print()
        
        # Step 5: Save processed data
        print("▶️  Step 5: Saving processed data...")
        output_path = Config.get_data_path(company, 'processed')
        df.to_pickle(output_path)
        print(f"   Saved to: {output_path}")
        
        # Also save CSV for easy inspection (without embeddings)
        csv_path = output_path.with_suffix('.csv')
        df.drop(columns=['embedding']).to_csv(csv_path, index=False)
        print(f"   CSV saved to: {csv_path}")
        
        print(f"\n✅ Preprocessing complete for {company}")
        print(f"   Final dataset: {len(df):,} feedback items")
        
        return df
    
    def process_all_companies(self, companies: List[str] = None) -> dict:
        """
        Process all companies.
        
        Args:
            companies: List of company names (default: all)
        
        Returns:
            Dictionary mapping company -> processed DataFrame
        """
        if companies is None:
            companies = list(Config.SUPPORTED_APPS.keys())
        
        results = {}
        
        print("=" * 60)
        print("🚀 STARTING PREPROCESSING PIPELINE")
        print("=" * 60)
        print(f"Companies: {', '.join(companies)}")
        print("=" * 60)
        
        for i, company in enumerate(companies, 1):
            try:
                df = self.process_company(company)
                results[company] = df
                
                if i < len(companies):
                    print(f"\n⏳ Moving to next company...\n")
            
            except FileNotFoundError as e:
                print(f"⚠️  No raw data found for {company}. Skipping.")
                print(f"   Run data collection first: python src/data_collection/collect_all.py")
            
            except Exception as e:
                print(f"❌ Error processing {company}: {e}")
                import traceback
                traceback.print_exc()
        
        print("\n" + "=" * 60)
        print("🎉 PREPROCESSING COMPLETE!")
        print("=" * 60)
        
        if results:
            total_feedback = sum(len(df) for df in results.values())
            print(f"\n📊 Summary:")
            print(f"   Companies processed: {len(results)}")
            print(f"   Total feedback items: {total_feedback:,}")
            
            for company, df in results.items():
                print(f"   - {company}: {len(df):,} items")
            
            print(f"\n📁 Processed data saved to: {Config.PROCESSED_DATA_DIR}")
            print("\nNext steps:")
            print("1. Review processed data in data/processed/")
            print("2. Build vector database: python src/retrieval/build_vector_db.py")
            print("3. Run Streamlit app: streamlit run streamlit_app/app.py")
        
        return results


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(description='Preprocess feedback data')
    parser.add_argument('--companies', nargs='+',
                       choices=['spotify', 'notion', 'uber'],
                       help='Companies to process (default: all)')
    parser.add_argument('--sentiment', default='vader',
                       choices=['vader', 'transformer', 'rating'],
                       help='Sentiment analysis method')
    parser.add_argument('--embeddings', default='sentence-transformers',
                       choices=['openai', 'sentence-transformers'],
                       help='Embedding generation method')
    
    args = parser.parse_args()
    
    pipeline = PreprocessingPipeline(
        sentiment_method=args.sentiment,
        embedding_method=args.embeddings
    )
    
    pipeline.process_all_companies(args.companies)


if __name__ == "__main__":
    main()
