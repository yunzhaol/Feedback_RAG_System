"""
App Store and Google Play review scraper.
Collects reviews for specified apps from both platforms.
"""

import os
import ssl
import time
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import argparse

# Fix macOS SSL certificate verification issue
try:
    import certifi
    os.environ['SSL_CERT_FILE'] = certifi.where()
    os.environ['REQUESTS_CA_BUNDLE'] = certifi.where()
    ssl.create_default_context = lambda *a, **kw: ssl.create_default_context(
        *a, cafile=certifi.where(), **kw
    )
except ImportError:
    pass

try:
    from google_play_scraper import app as gp_app
    from google_play_scraper import reviews as gp_reviews
    from google_play_scraper import Sort as GPSort
except ImportError:
    print("⚠️  google-play-scraper not installed. Run: pip install google-play-scraper")
    gp_app, gp_reviews, GPSort = None, None, None

try:
    from app_store_scraper import AppStore
except ImportError:
    print("⚠️  app-store-scraper not installed. Run: pip install app-store-scraper")
    AppStore = None

import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import Config


class AppReviewScraper:
    """Scraper for collecting app reviews from iOS App Store and Google Play."""
    
    def __init__(self, app_name: str, max_reviews: int = 5000):
        """
        Initialize the scraper.
        
        Args:
            app_name: Name of the app (spotify, notion, uber)
            max_reviews: Maximum number of reviews to collect per platform
        """
        self.app_name = app_name.lower()
        self.max_reviews = max_reviews
        
        if self.app_name not in Config.SUPPORTED_APPS:
            raise ValueError(f"Unsupported app: {app_name}. Choose from: {list(Config.SUPPORTED_APPS.keys())}")
        
        self.app_config = Config.SUPPORTED_APPS[self.app_name]
        self.all_reviews = []
    
    def scrape_ios_reviews(self) -> List[Dict]:
        """Scrape reviews from iOS App Store."""
        if AppStore is None:
            print("❌ app-store-scraper not available. Skipping iOS reviews.")
            return []
        
        print(f"📱 Scraping iOS reviews for {self.app_config['name']}...")
        
        try:
            app = AppStore(
                country='us',
                app_name=self.app_config['name'].lower(),
                app_id=self.app_config['ios_id']
            )
            
            app.review(how_many=self.max_reviews)
            
            reviews = []
            for review in app.reviews:
                reviews.append({
                    'feedback_id': f"ios_{review['id']}",
                    'company': self.app_name,
                    'product': self.app_config['name'],
                    'platform': 'ios',
                    'version': review.get('version', 'unknown'),
                    'text': review.get('review', ''),
                    'rating': review.get('rating', 0),
                    'date': review.get('date', datetime.now()).strftime('%Y-%m-%d') if isinstance(review.get('date'), datetime) else review.get('date', ''),
                    'username': review.get('userName', 'anonymous'),
                    'title': review.get('title', '')
                })
            
            print(f"✅ Collected {len(reviews)} iOS reviews")
            return reviews
            
        except Exception as e:
            print(f"❌ Error scraping iOS reviews: {e}")
            return []
    
    def scrape_android_reviews(self) -> List[Dict]:
        """Scrape reviews from Google Play Store."""
        if gp_reviews is None:
            print("❌ google-play-scraper not available. Skipping Android reviews.")
            return []
        
        print(f"🤖 Scraping Android reviews for {self.app_config['name']}...")
        
        try:
            result, _ = gp_reviews(
                self.app_config['android_id'],
                lang='en',
                country='us',
                sort=GPSort.NEWEST,
                count=self.max_reviews
            )
            
            reviews = []
            for review in result:
                reviews.append({
                    'feedback_id': f"android_{review['reviewId']}",
                    'company': self.app_name,
                    'product': self.app_config['name'],
                    'platform': 'android',
                    'version': review.get('reviewCreatedVersion', 'unknown'),
                    'text': review.get('content', ''),
                    'rating': review.get('score', 0),
                    'date': review.get('at').strftime('%Y-%m-%d') if review.get('at') else '',
                    'username': review.get('userName', 'anonymous'),
                    'title': ''
                })
            
            print(f"✅ Collected {len(reviews)} Android reviews")
            return reviews
            
        except Exception as e:
            print(f"❌ Error scraping Android reviews: {e}")
            return []
    
    def scrape_all(self, platforms: List[str] = ['ios', 'android']) -> pd.DataFrame:
        """
        Scrape reviews from specified platforms.
        
        Args:
            platforms: List of platforms to scrape ('ios', 'android', or both)
        
        Returns:
            DataFrame with all collected reviews
        """
        all_reviews = []
        
        if 'ios' in platforms:
            all_reviews.extend(self.scrape_ios_reviews())
            time.sleep(Config.SCRAPING_DELAY_SECONDS)
        
        if 'android' in platforms:
            all_reviews.extend(self.scrape_android_reviews())
        
        df = pd.DataFrame(all_reviews)
        
        if len(df) > 0:
            # Add timestamp for when data was collected
            df['collected_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            print(f"\n📊 Total reviews collected: {len(df)}")
            print(f"   iOS: {len(df[df['platform'] == 'ios'])}")
            print(f"   Android: {len(df[df['platform'] == 'android'])}")
            print(f"   Date range: {df['date'].min()} to {df['date'].max()}")
        
        return df
    
    def save_to_csv(self, df: pd.DataFrame, output_path: Optional[Path] = None):
        """Save reviews to CSV file."""
        if output_path is None:
            output_path = Config.get_data_path(self.app_name, 'raw')
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)
        print(f"💾 Saved to: {output_path}")


def main():
    """Main function for CLI usage."""
    parser = argparse.ArgumentParser(description='Scrape app reviews from iOS and Android')
    parser.add_argument('--app', required=True, choices=['spotify', 'notion', 'uber'],
                       help='App to scrape')
    parser.add_argument('--platform', default='both', choices=['ios', 'android', 'both'],
                       help='Platform to scrape')
    parser.add_argument('--max-reviews', type=int, default=5000,
                       help='Maximum reviews per platform')
    
    args = parser.parse_args()
    
    platforms = ['ios', 'android'] if args.platform == 'both' else [args.platform]
    
    scraper = AppReviewScraper(args.app, args.max_reviews)
    df = scraper.scrape_all(platforms)
    
    if len(df) > 0:
        scraper.save_to_csv(df)
    else:
        print("❌ No reviews collected")


if __name__ == "__main__":
    main()
