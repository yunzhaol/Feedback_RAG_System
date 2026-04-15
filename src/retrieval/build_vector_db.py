"""
Build vector database from processed data.
Uses numpy for similarity search — no FAISS required.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import sys
import argparse

sys.path.append(str(Path(__file__).parent.parent))
from config import Config


def build_faiss_index(company: str):
    print(f"\n{'='*60}")
    print(f"🔨 BUILDING VECTOR DATABASE: {company.upper()}")
    print(f"{'='*60}\n")

    data_path = Config.get_data_path(company, 'processed')
    if not data_path.exists():
        raise FileNotFoundError(
            f"No processed data found for {company} at {data_path}\n"
            f"Run preprocessing first: python src/preprocessing/pipeline.py"
        )

    print(f"📂 Loading processed data from: {data_path}")
    df = pd.read_pickle(data_path)
    print(f"   Loaded {len(df):,} feedback items\n")

    print("🔢 Extracting and normalizing embeddings...")
    embeddings = np.vstack(df['embedding'].values).astype('float32')
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    norms = np.where(norms == 0, 1, norms)
    embeddings = embeddings / norms
    print(f"   Shape: {embeddings.shape}\n")

    output_dir = Config.EMBEDDINGS_DIR / company
    output_dir.mkdir(parents=True, exist_ok=True)

    np.save(output_dir / "embeddings.npy", embeddings)
    print(f"💾 Saved embeddings to: {output_dir / 'embeddings.npy'}")

    metadata_columns = [
        'feedback_id', 'company', 'product', 'platform', 'version',
        'text', 'rating', 'date', 'sentiment_score', 'sentiment_category',
        'year_month', 'text_length', 'word_count'
    ]
    available_columns = [col for col in metadata_columns if col in df.columns]
    df[available_columns].to_pickle(output_dir / "metadata.pkl")
    print(f"💾 Saved metadata to: {output_dir / 'metadata.pkl'}\n")

    print(f"✅ Vector database built for {company}")
    print(f"   Vectors: {len(embeddings):,}, Dimension: {embeddings.shape[1]}")
    try:
        dates = pd.to_datetime(df['date'], errors='coerce').dropna()
        print(f"   Date range: {dates.min().date()} to {dates.max().date()}")
    except Exception:
        print(f"   Date range: N/A")
    print(f"   Platforms: {df['platform'].value_counts().to_dict()}")


def build_all_indices(companies: list = None):
    if companies is None:
        companies = list(Config.SUPPORTED_APPS.keys())

    print("=" * 60)
    print("🚀 BUILDING VECTOR DATABASES FOR ALL COMPANIES")
    print("=" * 60)

    results = {'success': [], 'failed': []}

    for company in companies:
        try:
            build_faiss_index(company)
            results['success'].append(company)
        except FileNotFoundError as e:
            print(f"⚠️  {e}")
            results['failed'].append(company)
        except Exception as e:
            print(f"❌ Error building index for {company}: {e}")
            import traceback
            traceback.print_exc()
            results['failed'].append(company)

    print("\n" + "=" * 60)
    print("🎉 VECTOR DATABASE BUILD COMPLETE!")
    if results['success']:
        print(f"✅ Built: {', '.join(results['success'])}")
    if results['failed']:
        print(f"⚠️  Failed: {', '.join(results['failed'])}")


def main():
    parser = argparse.ArgumentParser(description='Build vector database indices')
    parser.add_argument('--companies', nargs='+',
                       choices=['spotify', 'notion', 'uber'])
    parser.add_argument('--company', type=str,
                       choices=['spotify', 'notion', 'uber'])
    args = parser.parse_args()

    if args.company:
        build_faiss_index(args.company)
    else:
        build_all_indices(args.companies)


if __name__ == "__main__":
    main()
