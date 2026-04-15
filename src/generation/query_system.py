"""
Query system that retrieves relevant feedback and generates answers using LLM.
Combines semantic search with grounded generation.
"""

import os
import numpy as np
import pandas as pd
from pathlib import Path
import sys
from typing import Dict, List, Optional, Tuple
import json

sys.path.append(str(Path(__file__).parent.parent))
from config import Config
from preprocessing.generate_embeddings import EmbeddingGenerator

# numpy-based similarity search — no FAISS needed

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    print("⚠️  OpenAI not available")
    OPENAI_AVAILABLE = False

# Ollama runs a local OpenAI-compatible server at localhost:11434
OLLAMA_BASE_URL = "http://localhost:11434/v1"


class QuerySystem:
    """End-to-end query system for feedback intelligence."""
    
    def __init__(self, company: str, use_llm: bool = True):
        """
        Initialize query system.
        
        Args:
            company: Company name (spotify, notion, uber)
            use_llm: Whether to use LLM for answer generation
        """
        self.company = company
        self.use_llm = use_llm
        
        # Load embedding generator
        print(f"⏳ Initializing embedding generator...")
        self.embedding_gen = EmbeddingGenerator(method='sentence-transformers')
        
        # Load FAISS index and metadata
        index_dir = Config.EMBEDDINGS_DIR / company
        
        if not index_dir.exists():
            raise FileNotFoundError(
                f"No vector database found for {company} at {index_dir}\n"
                f"Run: python src/retrieval/build_vector_db.py --company {company}"
            )
        
        print(f"📂 Loading vector database for {company}...")
        self.embeddings = np.load(index_dir / "embeddings.npy")
        self.metadata = pd.read_pickle(index_dir / "metadata.pkl")

        print(f"✅ Loaded {company}: {len(self.embeddings):,} vectors")
        print(f"   Date range: {self.metadata['date'].min()} to {self.metadata['date'].max()}")
        
        # Initialize LLM client: prefer Ollama (free/local), fall back to OpenAI
        if use_llm:
            if OPENAI_AVAILABLE:
                try:
                    import urllib.request
                    urllib.request.urlopen(OLLAMA_BASE_URL.replace("/v1", ""), timeout=2)
                    self.client = OpenAI(base_url=OLLAMA_BASE_URL, api_key="ollama")
                    self.llm_model = os.getenv("OLLAMA_MODEL", "llama3.2")
                    print(f"✅ Using Ollama (local, free): {self.llm_model}")
                except Exception:
                    if Config.OPENAI_API_KEY:
                        self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
                        self.llm_model = Config.OPENAI_MODEL
                        print(f"✅ Using OpenAI: {self.llm_model}")
                    else:
                        print("⚠️  No LLM available, falling back to basic output")
                        self.use_llm = False
            else:
                print("⚠️  OpenAI library not installed, falling back to basic output")
                self.use_llm = False
        
        # Load system prompt
        if Config.SYSTEM_PROMPT_PATH.exists():
            self.system_prompt = Config.SYSTEM_PROMPT_PATH.read_text()
        else:
            self.system_prompt = self._get_default_system_prompt()
    
    def _get_default_system_prompt(self) -> str:
        """Get default system prompt if file doesn't exist."""
        return """You are an analyst summarizing user feedback for product teams.

CRITICAL RULES:
1. You may ONLY use the provided feedback excerpts
2. Do NOT invent, assume, or hallucinate any information
3. Every claim must be supported by direct quotes
4. If evidence is insufficient, state this uncertainty

TASK:
Analyze the feedback and create a structured summary.

OUTPUT FORMAT:
1. High-level summary (2-3 sentences)
2. Key themes with supporting quotes
3. Uncertainty statement if needed"""
    
    def search(
        self,
        query: str,
        top_k: int = 20,
        filters: Optional[Dict] = None
    ) -> pd.DataFrame:
        """
        Search for relevant feedback.
        
        Args:
            query: User query
            top_k: Number of results to retrieve
            filters: Metadata filters (sentiment, platform, date_range, etc.)
        
        Returns:
            DataFrame with relevant feedback
        """
        # Generate query embedding and normalize
        query_emb = self.embedding_gen.embed_text(query).astype('float32')
        norm = np.linalg.norm(query_emb)
        if norm > 0:
            query_emb = query_emb / norm

        # Cosine similarity via dot product (embeddings are pre-normalized)
        scores = self.embeddings @ query_emb
        search_k = min(top_k * 3, len(self.embeddings))
        top_indices = np.argsort(scores)[::-1][:search_k]

        # Get metadata for results
        results = self.metadata.iloc[top_indices].copy()
        results['similarity_score'] = scores[top_indices]
        
        # Apply filters
        if filters:
            # Sentiment filter
            if 'sentiment' in filters:
                if filters['sentiment'] == 'positive':
                    results = results[results['sentiment_score'] > 0.1]
                elif filters['sentiment'] == 'negative':
                    results = results[results['sentiment_score'] < -0.1]
                elif filters['sentiment'] == 'neutral':
                    results = results[
                        (results['sentiment_score'] >= -0.1) & 
                        (results['sentiment_score'] <= 0.1)
                    ]
            
            # Platform filter
            if 'platform' in filters and filters['platform'] != 'all':
                results = results[results['platform'] == filters['platform']]
            
            # Date range filter
            if 'date_range' in filters:
                start_date, end_date = filters['date_range']
                results = results[
                    (pd.to_datetime(results['date']) >= pd.to_datetime(start_date)) &
                    (pd.to_datetime(results['date']) <= pd.to_datetime(end_date))
                ]
            
            # Rating filter
            if 'min_rating' in filters and 'rating' in results.columns:
                results = results[results['rating'] >= filters['min_rating']]
            
            if 'max_rating' in filters and 'rating' in results.columns:
                results = results[results['rating'] <= filters['max_rating']]
        
        # Return top-k after filtering
        results = results.head(top_k)
        
        # Sort by similarity
        results = results.sort_values('similarity_score', ascending=False)
        
        return results
    
    def format_feedback_for_llm(self, results: pd.DataFrame, max_items: int = 10) -> str:
        """Format retrieved feedback for LLM prompt."""
        if len(results) == 0:
            return "No relevant feedback found."
        
        formatted = "RETRIEVED FEEDBACK:\n\n"
        
        for i, (idx, row) in enumerate(results.head(max_items).iterrows(), 1):
            rating_str = f", Rating: {row['rating']}" if pd.notna(row.get('rating')) else ""
            formatted += f"[{i}] (Platform: {row['platform']}, Date: {row['date']}{rating_str})\n"
            formatted += f"{row['text']}\n\n"
        
        return formatted
    
    def generate_answer(self, query: str, top_k: int = 10, filters: Optional[Dict] = None) -> Dict:
        """
        Generate complete answer for a query.
        
        Args:
            query: User query
            top_k: Number of feedback items to retrieve
            filters: Metadata filters
        
        Returns:
            Dictionary with answer, sources, and metadata
        """
        # Retrieve relevant feedback
        results = self.search(query, top_k, filters)
        
        if len(results) == 0:
            return {
                'query': query,
                'answer': "No relevant feedback found matching your criteria. Try adjusting your filters or query.",
                'sources': [],
                'num_sources': 0,
                'filters_applied': filters or {}
            }
        
        # Format feedback for LLM
        feedback_text = self.format_feedback_for_llm(results, max_items=10)
        
        # Generate answer
        if self.use_llm:
            try:
                response = self.client.chat.completions.create(
                    model=self.llm_model,
                    messages=[
                        {"role": "system", "content": self.system_prompt},
                        {"role": "user", "content": f"Query: {query}\n\n{feedback_text}"}
                    ],
                    temperature=Config.TEMPERATURE,
                    max_tokens=Config.MAX_TOKENS
                )
                answer = response.choices[0].message.content
            
            except Exception as e:
                answer = f"Error generating LLM response: {e}\n\n{feedback_text}"
        else:
            # Fallback: just return formatted feedback
            answer = f"Query: {query}\n\n{feedback_text}"
        
        # Prepare response
        sources = []
        for idx, row in results.head(10).iterrows():
            sources.append({
                'text': row['text'],
                'platform': row['platform'],
                'date': row['date'],
                'rating': row.get('rating'),
                'sentiment': row['sentiment_score'],
                'similarity': row['similarity_score']
            })
        
        return {
            'query': query,
            'answer': answer,
            'sources': sources,
            'num_sources': len(results),
            'filters_applied': filters or {},
            'company': self.company
        }
    
    def get_statistics(self) -> Dict:
        """Get statistics about the indexed data."""
        return {
            'company': self.company,
            'total_feedback': len(self.embeddings),
            'date_range': {
                'start': self.metadata['date'].min(),
                'end': self.metadata['date'].max()
            },
            'platforms': self.metadata['platform'].value_counts().to_dict(),
            'sentiment_distribution': self.metadata['sentiment_category'].value_counts().to_dict(),
            'avg_sentiment': float(self.metadata['sentiment_score'].mean())
        }


def main():
    """CLI testing interface."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Test query system')
    parser.add_argument('--company', type=str, required=True,
                       choices=['spotify', 'notion', 'uber'],
                       help='Company to query')
    parser.add_argument('--query', type=str,
                       help='Query to test (interactive mode if not provided)')
    parser.add_argument('--no-llm', action='store_true',
                       help='Disable LLM generation')
    
    args = parser.parse_args()
    
    # Initialize query system
    qs = QuerySystem(args.company, use_llm=not args.no_llm)
    
    # Show statistics
    print("\n📊 Data Statistics:")
    stats = qs.get_statistics()
    print(json.dumps(stats, indent=2, default=str))
    print()
    
    # Single query or interactive mode
    if args.query:
        print(f"\n🔍 Query: {args.query}\n")
        result = qs.generate_answer(args.query)
        print("📝 Answer:")
        print(result['answer'])
        print(f"\n📚 Based on {result['num_sources']} feedback items")
    
    else:
        # Interactive mode
        print("🎯 Interactive Query Mode")
        print("Enter queries (or 'quit' to exit):\n")
        
        while True:
            query = input("Query: ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                break
            
            if not query:
                continue
            
            print()
            result = qs.generate_answer(query)
            print("📝 Answer:")
            print(result['answer'])
            print(f"\n📚 Based on {result['num_sources']} feedback items\n")
            print("-" * 60 + "\n")


if __name__ == "__main__":
    main()
