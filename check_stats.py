import pandas as pd
from pathlib import Path

for c in ['spotify', 'notion', 'uber']:
    p = Path('data/embeddings') / c / 'metadata.pkl'
    if p.exists():
        df = pd.read_pickle(p)
        print(f'{c}: {len(df):,} reviews')
    else:
        print(f'{c}: not found')
