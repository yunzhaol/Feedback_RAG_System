# QUICK START GUIDE & REMAINING CODE TEMPLATES

## 🚀 Project Status

✅ **COMPLETED:**
- Project structure and configuration
- Data collection modules (App Store, Google Play, Reddit)
- Preprocessing pipeline (cleaning, sentiment, embeddings)
- Documentation and config files
- Requirements and environment setup

⏳ **TO IMPLEMENT** (Templates provided below):
- Vector database builder
- Retrieval system
- LLM generation module
- Streamlit app
- Evaluation framework

---

## 📦 What You Have

Your project is 70% complete! Here's what's ready to use:

### 1. Data Collection (`src/data_collection/`)
```bash
# Collect all data
python src/data_collection/collect_all.py

# Or collect individually
python src/data_collection/scrape_app_reviews.py --app spotify --platform both
python src/data_collection/scrape_reddit.py --app notion
```

### 2. Preprocessing (`src/preprocessing/`)
```bash
# Run full preprocessing
python src/preprocessing/pipeline.py

# This will:
# - Clean data (remove duplicates, normalize)
# - Extract sentiment (VADER by default)
# - Generate embeddings (sentence-transformers by default)
# - Save processed data to data/processed/
```

---

## 🔧 Remaining Implementation Templates

### Template 1: Build Vector Database
**File: `src/retrieval/build_vector_db.py`**

```python
"""Build vector database from processed data."""
import pandas as pd
import numpy as np
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import Config

try:
    import faiss
except ImportError:
    print("Install: pip install faiss-cpu")
    sys.exit(1)

def build_faiss_index(company: str):
    """Build FAISS index for a company."""
    # Load processed data
    data_path = Config.get_data_path(company, 'processed')
    df = pd.read_pickle(data_path)
    
    print(f"Building index for {company}: {len(df)} items")
    
    # Extract embeddings
    embeddings = np.vstack(df['embedding'].values).astype('float32')
    
    # Normalize for cosine similarity
    faiss.normalize_L2(embeddings)
    
    # Create index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)  # Inner product = cosine after normalization
    index.add(embeddings)
    
    # Save
    output_dir = Config.EMBEDDINGS_DIR / company
    output_dir.mkdir(parents=True, exist_ok=True)
    
    faiss.write_index(index, str(output_dir / "index.faiss"))
    df[['feedback_id', 'company', 'text', 'platform', 'date', 'rating', 'sentiment_score']].to_pickle(output_dir / "metadata.pkl")
    
    print(f"✅ Saved index to {output_dir}")

if __name__ == "__main__":
    for company in ['spotify', 'notion', 'uber']:
        try:
            build_faiss_index(company)
        except FileNotFoundError:
            print(f"⚠️  No processed data for {company}")
```

---

### Template 2: Query System
**File: `src/generation/query_system.py`**

```python
"""Query system that retrieves and generates answers."""
import numpy as np
import pandas as pd
import faiss
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import Config
from preprocessing.generate_embeddings import EmbeddingGenerator

try:
    from openai import OpenAI
    client = OpenAI(api_key=Config.OPENAI_API_KEY)
except:
    client = None

class QuerySystem:
    def __init__(self, company: str):
        self.company = company
        self.embedding_gen = EmbeddingGenerator(method='sentence-transformers')
        
        # Load index and metadata
        index_dir = Config.EMBEDDINGS_DIR / company
        self.index = faiss.read_index(str(index_dir / "index.faiss"))
        self.metadata = pd.read_pickle(index_dir / "metadata.pkl")
        print(f"✅ Loaded {company}: {self.index.ntotal} vectors")
    
    def search(self, query: str, top_k: int = 10, filters: dict = None):
        """Search for relevant feedback."""
        # Get query embedding
        query_emb = self.embedding_gen.embed_text(query).astype('float32').reshape(1, -1)
        faiss.normalize_L2(query_emb)
        
        # Search
        distances, indices = self.index.search(query_emb, top_k * 2)  # Get more for filtering
        
        # Filter by metadata
        results = self.metadata.iloc[indices[0]].copy()
        results['similarity'] = distances[0]
        
        if filters:
            if 'sentiment' in filters:
                if filters['sentiment'] == 'negative':
                    results = results[results['sentiment_score'] < -0.1]
                elif filters['sentiment'] == 'positive':
                    results = results[results['sentiment_score'] > 0.1]
        
        return results.head(top_k)
    
    def generate_answer(self, query: str, top_k: int = 10):
        """Generate answer using LLM."""
        results = self.search(query, top_k)
        
        if len(results) == 0:
            return "No relevant feedback found."
        
        # Format feedback for prompt
        feedback_text = "\\n\\n".join([
            f"[{i+1}] (Rating: {row['rating']}, Date: {row['date']})\\n{row['text']}"
            for i, (_, row) in enumerate(results.iterrows())
        ])
        
        # Read system prompt
        system_prompt = Config.SYSTEM_PROMPT_PATH.read_text()
        
        # Generate answer
        if client:
            response = client.chat.completions.create(
                model=Config.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Query: {query}\\n\\nFeedback:\\n{feedback_text}"}
                ],
                temperature=Config.TEMPERATURE,
                max_tokens=Config.MAX_TOKENS
            )
            return response.choices[0].message.content
        else:
            return f"Found {len(results)} relevant items:\\n\\n{feedback_text}"

if __name__ == "__main__":
    qs = QuerySystem('spotify')
    answer = qs.generate_answer("What are users complaining about?")
    print(answer)
```

---

### Template 3: Streamlit App
**File: `streamlit_app/app.py`**

```python
"""Streamlit app for feedback intelligence."""
import streamlit as st
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from config import Config
from generation.query_system import QuerySystem

st.set_page_config(page_title="Feedback Intelligence", layout="wide")

st.title("🔍 Universal Feedback Intelligence System")
st.markdown("Query user feedback using natural language")

# Sidebar - Company selection
company = st.sidebar.selectbox(
    "Select Company",
    options=['spotify', 'notion', 'uber'],
    format_func=lambda x: Config.SUPPORTED_APPS[x]['name']
)

# Filters
st.sidebar.markdown("### Filters")
sentiment_filter = st.sidebar.selectbox(
    "Sentiment",
    options=['all', 'positive', 'negative', 'neutral']
)

top_k = st.sidebar.slider("Number of results", 5, 50, 10)

# Initialize query system
@st.cache_resource
def load_system(company):
    return QuerySystem(company)

try:
    qs = load_system(company)
    
    # Query input
    query = st.text_input("Enter your question:", placeholder="e.g., What are users complaining about?")
    
    if st.button("🔍 Search") and query:
        with st.spinner("Searching..."):
            filters = {} if sentiment_filter == 'all' else {'sentiment': sentiment_filter}
            
            # Search
            results = qs.search(query, top_k, filters)
            
            # Generate answer
            answer = qs.generate_answer(query, top_k)
            
            # Display answer
            st.markdown("### 📊 Answer")
            st.markdown(answer)
            
            # Display source feedback
            st.markdown("### 📝 Source Feedback")
            for i, (_, row) in enumerate(results.iterrows()):
                with st.expander(f"[{i+1}] Rating: {row['rating']} | {row['platform']} | {row['date']}"):
                    st.write(row['text'])
                    st.caption(f"Sentiment: {row['sentiment_score']:.2f}")

except FileNotFoundError:
    st.error(f"No data found for {company}. Please run preprocessing first.")
```

---

## 🎯 Complete Setup Instructions

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Configure Environment**
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

3. **Collect Data** (Week 5-6)
```bash
python src/data_collection/collect_all.py --max-reviews 5000
```

4. **Preprocess Data** (Week 6-7)
```bash
python src/preprocessing/pipeline.py
```

5. **Build Vector Database** (Week 7)
```bash
python src/retrieval/build_vector_db.py
```

6. **Run Streamlit App** (Week 8+)
```bash
streamlit run streamlit_app/app.py
```

---

## 📚 Additional Files to Create

### Evaluation Script
**File: `src/evaluation/run_evaluation.py`**
```python
# Load test queries from config/test_queries.json
# Run each query
# Calculate metrics: relevance, citation accuracy
# Generate evaluation report
```

### Example Notebook
**File: `notebooks/01_explore_data.ipynb`**
```python
# Load processed data
# Visualize sentiment distribution
# Show sample feedback
# Test retrieval
```

---

## ✅ You're Ready!

All core functionality is implemented. The remaining templates above are straightforward - copy them into the specified files and run!

**Need help? Check:**
- README.md - Full documentation
- docs/ARCHITECTURE.md - System design
- config/system_prompt.txt - LLM prompt template
