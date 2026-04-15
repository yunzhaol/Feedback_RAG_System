"""
Reddit scraper for collecting user feedback from product subreddits.
Supplements app review data with longer-form discussions.
"""

import praw
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
import argparse
import time

import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import Config


class RedditScraper:
    """Scraper for collecting posts and comments from product subreddits."""
    
    # Mapping of apps to relevant subreddits
    APP_SUBREDDITS = {
        'spotify': ['spotify', 'truespotify'],
        'notion': ['Notion'],
        'uber': ['uber', 'uberdrivers']
    }
    
    def __init__(self, app_name: str, max_posts: int = 1000):
        """
        Initialize Reddit scraper.
        
        Args:
            app_name: Name of the app (spotify, notion, uber)
            max_posts: Maximum number of posts to collect
        """
        self.app_name = app_name.lower()
        self.max_posts = max_posts
        
        if self.app_name not in self.APP_SUBREDDITS:
            raise ValueError(f"No subreddits mapped for app: {app_name}")
        
        # Initialize Reddit client
        placeholder_values = {'your-client-id', 'your-client-secret', None, ''}
        if Config.REDDIT_CLIENT_ID in placeholder_values or Config.REDDIT_CLIENT_SECRET in placeholder_values:
            print("⚠️  Reddit credentials not configured — skipping Reddit scraping.")
            print("   Set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET in .env to enable.")
            self.reddit = None
        else:
            try:
                self.reddit = praw.Reddit(
                    client_id=Config.REDDIT_CLIENT_ID,
                    client_secret=Config.REDDIT_CLIENT_SECRET,
                    user_agent=Config.REDDIT_USER_AGENT
                )
                print("✅ Reddit client initialized")
            except Exception as e:
                print(f"❌ Failed to initialize Reddit client: {e}")
                self.reddit = None
    
    def scrape_subreddit(self, subreddit_name: str, time_filter: str = 'all') -> List[Dict]:
        """
        Scrape posts from a specific subreddit.
        
        Args:
            subreddit_name: Name of the subreddit
            time_filter: Time filter (hour, day, week, month, year, all)
        
        Returns:
            List of post dictionaries
        """
        if self.reddit is None:
            return []
        
        print(f"📖 Scraping r/{subreddit_name}...")
        
        posts_data = []
        
        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            
            # Get top posts
            for post in subreddit.top(time_filter=time_filter, limit=self.max_posts):
                # Only include text posts and posts with meaningful content
                if post.selftext and len(post.selftext) > 50:
                    posts_data.append({
                        'feedback_id': f"reddit_{post.id}",
                        'company': self.app_name,
                        'product': Config.SUPPORTED_APPS[self.app_name]['name'],
                        'platform': 'reddit',
                        'version': 'unknown',  # Reddit posts don't have version info
                        'text': f"{post.title}\n\n{post.selftext}",
                        'rating': None,  # Reddit doesn't have ratings
                        'date': datetime.fromtimestamp(post.created_utc).strftime('%Y-%m-%d'),
                        'username': post.author.name if post.author else 'deleted',
                        'title': post.title,
                        'upvotes': post.score,
                        'num_comments': post.num_comments,
                        'url': post.url
                    })
                
                time.sleep(0.1)  # Be respectful to Reddit API
            
            print(f"✅ Collected {len(posts_data)} posts from r/{subreddit_name}")
            
        except Exception as e:
            print(f"❌ Error scraping r/{subreddit_name}: {e}")
        
        return posts_data
    
    def scrape_all_subreddits(self, time_filter: str = 'year') -> pd.DataFrame:
        """
        Scrape all relevant subreddits for the app.
        
        Args:
            time_filter: Time filter for posts
        
        Returns:
            DataFrame with all collected posts
        """
        all_posts = []
        
        for subreddit in self.APP_SUBREDDITS[self.app_name]:
            posts = self.scrape_subreddit(subreddit, time_filter)
            all_posts.extend(posts)
            time.sleep(1)  # Delay between subreddits
        
        df = pd.DataFrame(all_posts)
        
        if len(df) > 0:
            df['collected_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            print(f"\n📊 Total Reddit posts collected: {len(df)}")
            print(f"   Date range: {df['date'].min()} to {df['date'].max()}")
            print(f"   Average upvotes: {df['upvotes'].mean():.1f}")
        
        return df
    
    def save_to_csv(self, df: pd.DataFrame, output_path: Optional[Path] = None):
        """Save Reddit posts to CSV file."""
        if output_path is None:
            output_path = Config.RAW_DATA_DIR / f"{self.app_name}_reddit.csv"
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_path, index=False)
        print(f"💾 Saved to: {output_path}")


def main():
    """Main function for CLI usage."""
    parser = argparse.ArgumentParser(description='Scrape Reddit posts about apps')
    parser.add_argument('--app', required=True, choices=['spotify', 'notion', 'uber'],
                       help='App to scrape Reddit posts for')
    parser.add_argument('--time-filter', default='year',
                       choices=['hour', 'day', 'week', 'month', 'year', 'all'],
                       help='Time filter for posts')
    parser.add_argument('--max-posts', type=int, default=1000,
                       help='Maximum posts per subreddit')
    
    args = parser.parse_args()
    
    scraper = RedditScraper(args.app, args.max_posts)
    df = scraper.scrape_all_subreddits(args.time_filter)
    
    if len(df) > 0:
        scraper.save_to_csv(df)
    else:
        print("❌ No posts collected")


if __name__ == "__main__":
    main()
