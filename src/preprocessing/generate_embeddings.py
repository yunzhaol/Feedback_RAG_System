"""
Embedding generation module for converting text to vector representations.
Supports OpenAI embeddings and sentence-transformers.
"""

import pandas as pd
import numpy as np
from typing import List, Optional
from tqdm import tqdm
import pickle
from pathlib import Path

try:
    import openai
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    print("⚠️  openai not installed")
    OPENAI_AVAILABLE = False

try:
    from transformers import AutoTokenizer, AutoModel
    import torch
    TRANSFORMERS_DIRECT_AVAILABLE = True
except ImportError:
    TRANSFORMERS_DIRECT_AVAILABLE = False

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False

import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import Config


class EmbeddingGenerator:
    """Generate embeddings for text feedback."""
    
    def __init__(self, method: str = 'openai', model_name: Optional[str] = None):
        """
        Initialize embedding generator.
        
        Args:
            method: 'openai' or 'sentence-transformers'
            model_name: Specific model to use (optional)
        """
        self.method = method
        
        if method == 'openai':
            if not OPENAI_AVAILABLE:
                raise ImportError("OpenAI library not installed")
            
            if not Config.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY not set in .env")
            
            self.client = OpenAI(api_key=Config.OPENAI_API_KEY)
            self.model = model_name or Config.OPENAI_EMBEDDING_MODEL
            self.dimension = 1536  # text-embedding-3-small / ada-002 dimension
            print(f"✅ Using OpenAI embeddings: {self.model}")
        
        elif method == 'sentence-transformers':
            self.model_name = model_name or 'sentence-transformers/all-MiniLM-L6-v2'
            if TRANSFORMERS_DIRECT_AVAILABLE:
                import torch
                if torch.backends.mps.is_available():
                    self.device = torch.device('mps')
                elif torch.cuda.is_available():
                    self.device = torch.device('cuda')
                else:
                    self.device = torch.device('cpu')
                print(f"⏳ Loading model on {self.device}: {self.model_name}...")
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
                self.hf_model = AutoModel.from_pretrained(self.model_name).to(self.device)
                self.hf_model.eval()
                self.dimension = 384
                self._use_direct = True
                print(f"✅ Model loaded on {self.device} (dimension: {self.dimension})")
            elif SENTENCE_TRANSFORMERS_AVAILABLE:
                print(f"⏳ Loading sentence-transformers model: {self.model_name}...")
                self.model = SentenceTransformer(self.model_name)
                self.dimension = self.model.get_sentence_embedding_dimension()
                self._use_direct = False
                print(f"✅ Model loaded (dimension: {self.dimension})")
            else:
                raise ImportError("Neither transformers nor sentence-transformers is available")
        
        else:
            raise ValueError(f"Unknown method: {method}")
    
    def embed_text_openai(self, text: str) -> np.ndarray:
        """Generate embedding using OpenAI API."""
        try:
            # Replace newlines (OpenAI API requirement)
            text = text.replace("\n", " ")
            
            response = self.client.embeddings.create(
                input=text,
                model=self.model
            )
            
            return np.array(response.data[0].embedding)
        
        except Exception as e:
            print(f"❌ Error generating OpenAI embedding: {e}")
            return np.zeros(self.dimension)
    
    def _mean_pool(self, model_output, attention_mask):
        """Mean pooling over token embeddings."""
        import torch
        token_emb = model_output.last_hidden_state
        mask = attention_mask.unsqueeze(-1).expand(token_emb.size()).float()
        pooled = torch.sum(token_emb * mask, 1) / torch.clamp(mask.sum(1), min=1e-9)
        return pooled.cpu().detach()

    def embed_batch_direct(self, texts: List[str], batch_size: int = 64) -> List[np.ndarray]:
        """Batch embedding using transformers directly with GPU if available."""
        import torch
        all_embeddings = []
        for i in tqdm(range(0, len(texts), batch_size), desc="Generating embeddings"):
            batch = texts[i:i+batch_size]
            inputs = self.tokenizer(
                batch, return_tensors='pt', truncation=True,
                max_length=256, padding=True
            )
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            with torch.no_grad():
                outputs = self.hf_model(**inputs)
            batch_emb = self._mean_pool(outputs, inputs['attention_mask'])
            if batch_emb.ndim == 1:
                batch_emb = batch_emb[np.newaxis, :]
            all_embeddings.extend(batch_emb.tolist())
        return [np.array(e) for e in all_embeddings]

    def embed_text_direct(self, text: str) -> np.ndarray:
        """Generate embedding using transformers directly (no sentence-transformers)."""
        import torch
        try:
            inputs = self.tokenizer(
                text, return_tensors='pt', truncation=True,
                max_length=512, padding=True
            )
            with torch.no_grad():
                outputs = self.hf_model(**inputs)
            return self._mean_pool(outputs, inputs['attention_mask'])
        except Exception as e:
            print(f"❌ Error generating embedding: {e}")
            return np.zeros(self.dimension)

    def embed_text_sentence_transformer(self, text: str) -> np.ndarray:
        """Generate embedding using sentence-transformers."""
        try:
            return self.model.encode(text, convert_to_numpy=True)
        except Exception as e:
            print(f"❌ Error generating sentence-transformers embedding: {e}")
            return np.zeros(self.dimension)
    
    def embed_text(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text.
        
        Args:
            text: Input text
        
        Returns:
            Embedding vector as numpy array
        """
        if self.method == 'openai':
            return self.embed_text_openai(text)
        elif self.method == 'sentence-transformers' and self._use_direct:
            return self.embed_text_direct(text)
        else:
            return self.embed_text_sentence_transformer(text)
    
    def embed_batch_openai(self, texts: List[str], batch_size: int = 100) -> List[np.ndarray]:
        """Generate embeddings for batch of texts using OpenAI."""
        embeddings = []
        
        for i in tqdm(range(0, len(texts), batch_size), desc="Generating embeddings"):
            batch = texts[i:i+batch_size]
            
            # Clean texts
            batch = [text.replace("\n", " ") for text in batch]
            
            try:
                response = self.client.embeddings.create(
                    input=batch,
                    model=self.model
                )
                
                batch_embeddings = [np.array(item.embedding) for item in response.data]
                embeddings.extend(batch_embeddings)
            
            except Exception as e:
                print(f"❌ Error in batch {i//batch_size}: {e}")
                # Add zero vectors for failed batch
                embeddings.extend([np.zeros(self.dimension) for _ in batch])
        
        return embeddings
    
    def embed_batch_sentence_transformer(self, texts: List[str], batch_size: int = 32) -> List[np.ndarray]:
        """Generate embeddings for batch of texts using sentence-transformers."""
        all_embeddings = []
        for i in tqdm(range(0, len(texts), batch_size), desc="Generating embeddings"):
            batch = texts[i:i+batch_size]
            batch_embeddings = self.model.encode(batch, convert_to_numpy=True, show_progress_bar=False)
            all_embeddings.extend(batch_embeddings)
        return all_embeddings
    
    def embed_dataframe(self, df: pd.DataFrame, text_column: str = 'text', batch_size: int = 100) -> pd.DataFrame:
        """
        Generate embeddings for all texts in DataFrame.
        
        Args:
            df: Input DataFrame
            text_column: Name of column containing text
            batch_size: Batch size for API calls
        
        Returns:
            DataFrame with 'embedding' column added
        """
        print(f"🔢 Generating embeddings for {len(df):,} texts...")
        
        texts = df[text_column].fillna("").tolist()
        
        if self.method == 'openai':
            embeddings = self.embed_batch_openai(texts, batch_size)
        elif self.method == 'sentence-transformers' and self._use_direct:
            embeddings = self.embed_batch_direct(texts, batch_size=32)
        else:
            embeddings = self.embed_batch_sentence_transformer(texts, batch_size)
        
        # Add embeddings to dataframe
        df['embedding'] = embeddings
        df['embedding_dimension'] = self.dimension
        df['embedding_method'] = self.method
        
        print(f"✅ Generated {len(embeddings):,} embeddings (dimension: {self.dimension})")
        
        return df
    
    def save_embeddings(self, df: pd.DataFrame, output_path: Path):
        """Save DataFrame with embeddings to pickle file."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        df.to_pickle(output_path)
        print(f"💾 Saved embeddings to: {output_path}")
    
    @staticmethod
    def load_embeddings(input_path: Path) -> pd.DataFrame:
        """Load DataFrame with embeddings from pickle file."""
        return pd.read_pickle(input_path)


if __name__ == "__main__":
    # Test embedding generation
    test_texts = [
        "This app is amazing!",
        "Terrible experience with crashes.",
        "It's okay, nothing special."
    ]
    
    # Test with sentence-transformers (doesn't require API key)
    try:
        generator = EmbeddingGenerator(method='sentence-transformers')
        
        for text in test_texts:
            embedding = generator.embed_text(text)
            print(f"\nText: {text}")
            print(f"Embedding shape: {embedding.shape}")
            print(f"First 5 values: {embedding[:5]}")
    
    except Exception as e:
        print(f"❌ Error: {e}")
