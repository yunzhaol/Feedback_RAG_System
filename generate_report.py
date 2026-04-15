import pandas as pd
import numpy as np
from pathlib import Path

companies = ['spotify', 'notion', 'uber']

for c in companies:
    p = Path('data/embeddings') / c / 'metadata.pkl'
    if not p.exists():
        print(f'{c}: not found')
        continue

    df = pd.read_pickle(p)
    print(f"\n{'='*50}")
    print(f"  {c.upper()}")
    print(f"{'='*50}")
    print(f"Total reviews: {len(df):,}")

    # Date range
    dates = pd.to_datetime(df['date'], errors='coerce').dropna()
    if len(dates):
        print(f"Date range: {dates.min().date()} to {dates.max().date()}")

    # Platform
    print(f"\nPlatform breakdown:")
    for plat, cnt in df['platform'].value_counts().items():
        print(f"  {plat}: {cnt:,} ({cnt/len(df)*100:.1f}%)")

    # Sentiment
    print(f"\nSentiment distribution:")
    for cat, cnt in df['sentiment_category'].value_counts().items():
        print(f"  {cat}: {cnt:,} ({cnt/len(df)*100:.1f}%)")
    print(f"  Average sentiment score: {df['sentiment_score'].mean():.3f}")

    # Rating
    if 'rating' in df.columns:
        ratings = df['rating'].dropna()
        if len(ratings):
            print(f"\nRating distribution:")
            for r in sorted(ratings.unique()):
                cnt = (ratings == r).sum()
                print(f"  {int(r)} stars: {cnt:,} ({cnt/len(ratings)*100:.1f}%)")
            print(f"  Average rating: {ratings.mean():.2f}")

    # Text length
    if 'word_count' in df.columns:
        print(f"\nReview length:")
        print(f"  Avg words: {df['word_count'].mean():.1f}")
        print(f"  Min words: {df['word_count'].min()}")
        print(f"  Max words: {df['word_count'].max()}")

print(f"\n{'='*50}")
print("OVERALL SUMMARY")
print(f"{'='*50}")
total = sum(len(pd.read_pickle(Path('data/embeddings') / c / 'metadata.pkl')) for c in companies if (Path('data/embeddings') / c / 'metadata.pkl').exists())
print(f"Total reviews across all companies: {total:,}")
