"""
Master script to generate all remaining project files.
Creates retrieval, generation, evaluation, and Streamlit app code.
"""

from pathlib import Path

BASE = Path("/home/claude/feedback-rag-system")

# Dictionary of all files to create
ALL_FILES = {}

# ========================================
# RETRIEVAL MODULE
# ========================================

ALL_FILES["src/retrieval/vector_db.py"] = '''"""
Vector database interface for storing and retrieving embeddings.
Supports both FAISS and ChromaDB.
"""

import numpy as np
import pandas as pd
import pickle
from pathlib import Path
from typing import List, Tuple, Optional, Dict
import sys

sys.path.append(str(Path(__file__).parent.parent))
from config import Config

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False
    print("⚠️  faiss not available")

try:
    import chromadb
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    print("⚠️  chromadb not available")


class VectorDatabase:
    """Interface for vector similarity search."""
    
    def __init__(self, db_type: str = "faiss", dimension: int = 1536):
        """Initialize vector database."""
        self.db_type = db_type
        self.dimension = dimension
        self.index = None
        self.metadata = None
        
        if db_type == "faiss" and not FAISS_AVAILABLE:
            raise ImportError("FAISS not installed")
        elif db_type == "chromadb" and not CHROMADB_AVAILABLE:
            raise ImportError("ChromaDB not installed")
    
    def build_index(self, embeddings: np.ndarray, metadata: pd.DataFrame):
        """Build vector index from embeddings."""
        print(f"🔨 Building {self.db_type} index...")
        
        if self.db_type == "faiss":
            # Use IndexFlatIP for cosine similarity
            self.index = faiss.IndexFlatIP(self.dimension)
            
            # Normalize vectors for cosine similarity
            faiss.normalize_L2(embeddings)
            
            # Add vectors to index
            self.index.add(embeddings.astype(np.float32))
            
            print(f"✅ FAISS index built with {self.index.ntotal:,} vectors")
        
        self.metadata = metadata.copy()
    
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 20,
        filters: Optional[Dict] = None
    ) -> Tuple[List[int], List[float]]:
        """
        Search for similar vectors.
        
        Args:
            query_embedding: Query vector
            top_k: Number of results
            filters: Metadata filters (company, date_range, etc.)
        
        Returns:
            Tuple of (indices, distances)
        """
        if self.index is None:
            raise ValueError("Index not built. Call build_index() first.")
        
        # Normalize query for cosine similarity
        query_embedding = query_embedding.astype(np.float32).reshape(1, -1)
        faiss.normalize_L2(query_embedding)
        
        # Search
        distances, indices = self.index.search(query_embedding, top_k)
        
        indices = indices[0].tolist()
        distances = distances[0].tolist()
        
        # Apply metadata filters if provided
        if filters:
            filtered_results = []
            for idx, dist in zip(indices, distances):
                if self._matches_filters(idx, filters):
                    filtered_results.append((idx, dist))
            
            if filtered_results:
                indices, distances = zip(*filtered_results)
                indices, distances = list(indices), list(distances)
            else:
                indices, distances = [], []
        
        return indices, distances
    
    def _matches_filters(self, idx: int, filters: Dict) -> bool:
        """Check if metadata matches filters."""
        row = self.metadata.iloc[idx]
        
        for key, value in filters.items():
            if key == "company" and row["company"] != value:
                return False
            elif key == "platform" and row["platform"] != value:
                return False
            elif key == "sentiment_min" and row["sentiment_score"] < value:
                return False
            elif key == "sentiment_max" and row["sentiment_score"] > value:
                return False
            elif key == "date_range":
                date = pd.to_datetime(row["date"])
                if date < pd.to_datetime(value[0]) or date > pd.to_datetime(value[1]):
                    return False
        
        return True
    
    def save(self, path: Path):
        """Save index and metadata to disk."""
        path.parent.mkdir(parents=True, exist_ok=True)
        
        if self.db_type == "faiss":
            faiss.write_index(self.index, str(path / "index.faiss"))
        
        # Save metadata
        self.metadata.to_pickle(path / "metadata.pkl")
        
        print(f"💾 Saved vector database to: {path}")
    
    def load(self, path: Path):
        """Load index and metadata from disk."""
        if self.db_type == "faiss":
            self.index = faiss.read_index(str(path / "index.faiss"))
        
        self.metadata = pd.read_pickle(path / "metadata.pkl")
        
        print(f"📂 Loaded vector database from: {path}")
        print(f"   Vectors: {len(self.metadata):,}")
'''

ALL_FILES["src/retrieval/retriever.py"] = '''"""
Retrieval system that combines vector search with metadata filtering.
"""

import numpy as np
import pandas as pd
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import sys

sys.path.append(str(Path(__file__).parent.parent))
from config import Config
from retrieval.vector_db import VectorDatabase
from preprocessing.generate_embeddings import EmbeddingGenerator


class FeedbackRetriever:
    """Retrieve relevant feedback for queries."""
    
    def __init__(self, company: str, vector_db: VectorDatabase, embedding_generator: EmbeddingGenerator):
        """Initialize retriever."""
        self.company = company
        self.vector_db = vector_db
        self.embedding_generator = embedding_generator
    
    def retrieve(
        self,
        query: str,
        top_k: int = 20,
        filters: Optional[Dict] = None,
        rerank: bool = False
    ) -> pd.DataFrame:
        """
        Retrieve relevant feedback for a query.
        
        Args:
            query: User query
            top_k: Number of results
            filters: Metadata filters
            rerank: Whether to rerank results
        
        Returns:
            DataFrame with retrieved feedback
        """
        # Generate query embedding
        query_embedding = self.embedding_generator.embed_text(query)
        
        # Add company filter
        if filters is None:
            filters = {}
        filters["company"] = self.company
        
        # Search vector database
        indices, distances = self.vector_db.search(
            query_embedding,
            top_k=top_k,
            filters=filters
        )
        
        if not indices:
            return pd.DataFrame()
        
        # Get metadata for results
        results = self.vector_db.metadata.iloc[indices].copy()
        results["similarity_score"] = distances
        
        # Sort by similarity
        results = results.sort_values("similarity_score", ascending=False)
        
        return results
    
    def format_for_llm(self, results: pd.DataFrame, max_items: int = 10) -> str:
        """Format retrieved feedback for LLM prompt."""
        if len(results) == 0:
            return "No relevant feedback found."
        
        formatted = "RETRIEVED FEEDBACK:\\n\\n"
        
        for i, row in results.head(max_items).iterrows():
            formatted += f"[{i+1}] ({row['platform']}, {row['date']}, rating: {row.get('rating', 'N/A')})\\n"
            formatted += f"{row['text']}\\n\\n"
        
        return formatted
'''

# Continue in next message...
print("Generating files part 1...")
'''

# Save this batch
for filepath, content in ALL_FILES.items():
    full_path = BASE / filepath
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(content)
    print(f"✅ {filepath}")

print("\\nPart 1 complete! Run part 2 script next...")
