"""
Orchestrator script to collect all data for all companies.
Runs app review scrapers and Reddit scrapers sequentially.
"""

import time
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))
from config import Config
from data_collection.scrape_app_reviews import AppReviewScraper
from data_collection.scrape_reddit import RedditScraper


def collect_all_data(apps: list = None, max_reviews: int = 5000, max_posts: int = 1000):
    """
    Collect data for all specified apps.
    
    Args:
        apps: List of app names (default: all supported apps)
        max_reviews: Max reviews per platform per app
        max_posts: Max Reddit posts per app
    """
    if apps is None:
        apps = list(Config.SUPPORTED_APPS.keys())
    
    print("=" * 60)
    print("🚀 STARTING DATA COLLECTION")
    print("=" * 60)
    print(f"Apps: {', '.join(apps)}")
    print(f"Max reviews per platform: {max_reviews}")
    print(f"Max Reddit posts: {max_posts}")
    print("=" * 60 + "\n")
    
    for i, app in enumerate(apps, 1):
        print(f"\n{'=' * 60}")
        print(f"📱 [{i}/{len(apps)}] COLLECTING DATA FOR: {app.upper()}")
        print(f"{'=' * 60}\n")
        
        # Collect app reviews
        try:
            print(f"▶️  Step 1: Collecting app reviews...")
            review_scraper = AppReviewScraper(app, max_reviews)
            reviews_df = review_scraper.scrape_all()
            
            if len(reviews_df) > 0:
                review_scraper.save_to_csv(reviews_df)
            else:
                print(f"⚠️  No app reviews collected for {app}")
        
        except Exception as e:
            print(f"❌ Error collecting app reviews for {app}: {e}")
        
        time.sleep(2)
        
        # Collect Reddit posts
        try:
            print(f"\n▶️  Step 2: Collecting Reddit posts...")
            reddit_scraper = RedditScraper(app, max_posts)
            reddit_df = reddit_scraper.scrape_all_subreddits()
            
            if len(reddit_df) > 0:
                reddit_scraper.save_to_csv(reddit_df)
            else:
                print(f"⚠️  No Reddit posts collected for {app}")
        
        except Exception as e:
            print(f"❌ Error collecting Reddit posts for {app}: {e}")
        
        print(f"\n✅ Finished collecting data for {app}")
        
        if i < len(apps):
            print(f"\n⏳ Waiting 5 seconds before next app...")
            time.sleep(5)
    
    print("\n" + "=" * 60)
    print("🎉 DATA COLLECTION COMPLETE!")
    print("=" * 60)
    print(f"\n📁 Data saved to: {Config.RAW_DATA_DIR}")
    print("\nNext steps:")
    print("1. Review collected data in data/raw/")
    print("2. Run preprocessing: python src/preprocessing/pipeline.py")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Collect data for all companies')
    parser.add_argument('--apps', nargs='+', choices=['spotify', 'notion', 'uber'],
                       help='Apps to collect (default: all)')
    parser.add_argument('--max-reviews', type=int, default=5000,
                       help='Max reviews per platform')
    parser.add_argument('--max-posts', type=int, default=1000,
                       help='Max Reddit posts')
    
    args = parser.parse_args()
    
    collect_all_data(args.apps, args.max_reviews, args.max_posts)
